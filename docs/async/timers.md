---
title: 第 028 讲 setTimeout / setInterval / setImmediate 的真实语义
description: 能说明定时器为何不精确以及在哪个阶段执行；事件循环与异步编程 · 进阶 · 约 45 分钟
---

# 第 028 讲 · setTimeout / setInterval / setImmediate 的真实语义

setTimeout、setInterval、setImmediate 看起来都是「稍后执行」，但它们分属不同阶段，精度、漂移与清理方式都不一样。这一讲把这些差异落到可测量的代码上，并给出定时任务在服务端里的可靠写法。

<StageHeader stage='事件循环与异步编程' level='进阶' time='45 分钟' goal='能说明定时器为何不精确以及在哪个阶段执行' prereq='第 026 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/028-timers.mjs`，在仓库根目录执行 `node examples/lessons/028-timers.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 45 分钟，建议 14 分钟读讲义、22 分钟跑与改示例、9 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## setTimeout(0) 不是零毫秒

setTimeout、setInterval、setImmediate 看着都是「稍后执行」，但分属不同阶段，精度、漂移与清理方式都不一样。把它们当作定时语义而不是睡眠函数来用，才能写出可靠任务。

`setInterval(fn, 100)` 能保证每 100ms 执行一次吗？如果 fn 自己耗时 150ms 呢？进程退出前忘了清理定时器会发生什么？

「三种 API 对照」按「API」列出 4 项；「阶段」一列依次是 timers、timers、check，对应的「API」是 setTimeout、setInterval、setImmediate。

先把「Timeout」的范围划清楚：Node 定时器返回的对象，持有引用状态、可 clear、可 unref/ref，也参与进程退出判定。后面凡是用到这个词的判断，都以此处定义为准。

**测量漂移并验证 unref**

```js
import { setTimeout as sleep } from 'node:timers/promises'
import { performance } from 'node:perf_hooks'

const t0 = performance.now()
await sleep(30)
console.log('实际等待(ms):', +(performance.now() - t0).toFixed(1), '（>= 30，受调度影响）')

// 递归 setTimeout 按实际结束时间排下一次，避免 setInterval 的堆积
const abort = new AbortController()
let rounds = 0
function schedule() {
  const timer = setTimeout(() => {
    console.log('第', ++rounds, '轮')
    if (rounds < 3) schedule()
    else abort.abort()          // 三轮打完再取消长睡眠，输出不受机器负载影响
  }, 10)
  timer.unref()
}
schedule()

try {
  await sleep(1000, 'done', { signal: abort.signal })
} catch (e) {
  console.log('被取消:', e.name)
}
```

<OutputBox title='测量漂移并验证 unref · 运行结果' output='实际等待(ms): 约 30.5（&gt;= 30）\n第 1 轮\n第 2 轮\n第 3 轮\n被取消: AbortError' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**三种 API 对照**

| API | 阶段 | 要点 |
| --- | --- | --- |
| setTimeout | timers | 延迟是下限，不保证精确 |
| setInterval | timers | 回调耗时会造成漂移与堆积 |
| setImmediate | check | poll 之后立即执行，与 IO 回调关系密切 |
| timers/promises | timers | 可 await，支持 AbortSignal 取消 |


### 延迟只是最早检查时间

**定时器的精度与漂移**

setTimeout 的延迟是「最早检查时间」而不是「精确执行时间」：到期后要等 timers 阶段被轮询、且主线程空闲。setInterval 按固定周期注册，但回调执行耗时会让后续触发推迟甚至被合并；长时间任务更适合用递归 setTimeout 按实际结束时间排下一次。


### 清理、unref 与超时控制


定时器返回 Timeout 对象，clearTimeout/clearInterval 解除；`unref()` 让它不再阻止进程退出，`ref()` 加回。Node 20 起 `AbortSignal.timeout` 与 timers/promises 的 setTimeout 能配合取消语义使用。


## 递归 setTimeout 按实际结束时间排下一次

libuv 按到期时间把定时器组织成最小堆，timers 阶段只取已到期的那批；回调执行耗时会让 setInterval 的后续触发推迟甚至合并。递归 setTimeout 按实际结束时间排下一次，避免堆积。unref 让定时器不参与进程退出判定，clear 才是真正取消。

「周期性任务的两种写法」不是两种可以互换的写法：setInterval这一侧，周期固定，但回调变慢时会堆积或合并触发；递归 setTimeout这一侧，按实际结束时间排下一次，不会堆积，但要自己处理错误与取消。

setInterval 按固定周期注册回调，但回调本身耗时会让后续触发推迟甚至合并；Node 不会为错过的时间片补跑多次。递归 setTimeout 按实际结束时间排下一次，能避免堆积，代价是要自己处理错误、取消与漂移校正。

定时器在 libuv 里按到期时间组织成最小堆，timers 阶段只取出已到期的那批。setTimeout 的 delay 是「最早检查时间」而非精确延迟：还要加上系统时钟粒度、主线程被占住的时间与阶段调度开销，因此实际等待只会大于等于声明值。

「用 setInterval 做耗时不确定的任务」的根因：回调堆积、漂移甚至重入。改递归 setTimeout 或任务队列。

「守护定时器阻止进程退出」的根因：Timeout 仍是引用中的活跃句柄。`unref()` 或退出流程里 clearTimeout。

「以为 `setTimeout(0)` 会比 setImmediate 快」的根因：顶层顺序受启动耗时影响。在 IO 回调里才有确定的 check 先后。

「基础：对比漂移」要验证的是：分别用 setInterval 与递归 setTimeout 跑 5 轮，每轮人为忙等 30ms，打印实际间隔。动手时把 「用 `performance.now()`」、「观察是否堆积」 作为观察点。递归写法把下一次排在这次结束后，间隔更可控。

动手验证时，「基础：对比漂移」对应的是：分别用 setInterval 与递归 setTimeout 跑 5 轮，每轮人为忙等 30ms，打印实际间隔。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 用 setInterval 做耗时不确定的任务 | 回调堆积、漂移甚至重入 | 改递归 setTimeout 或任务队列 |
| 守护定时器阻止进程退出 | Timeout 仍是引用中的活跃句柄 | `unref()` 或退出流程里 clearTimeout |
| 以为 `setTimeout(0)` 会比 setImmediate 快 | 顶层顺序受启动耗时影响 | 在 IO 回调里才有确定的 check 先后 |


## 给定时任务加取消信号

填空处要补的是 `AbortController`。创建可取消的信号源。timers/promises 接受 signal，取消时会以 AbortError 拒绝，便于统一错误边界。

Timeout 对象同时具备 ref()/unref()、`hasRef()` 与 `refresh()`。unref 把定时器从活跃引用计数里摘掉，进程不会因为它而不退出，但它在进程存活期间仍会触发；clearTimeout 才是真正取消。守护任务常用 unref，关键任务必须保持 ref。

把定时器知识落到验证：用 `performance.now()` 测 `sleep(30)` 的实际耗时；再制造一次忙等 100ms，看定时器被推迟多少；最后给定时任务加 SIGTERM 取消路径，确认没有残留句柄拖住进程退出。三项分别对应精度、调度与生命周期。

「想让定时器不再阻止进程退出，用？」的正确答案是「`unref()`」：unref 把句柄从活跃引用计数里摘掉，定时器仍会在进程存活时触发。

关于「await `sleep(30)` 的实际等待时间通常是？」，先自己给出判断再往下看：延迟是最早检查时间，加上系统时钟粒度与调度开销，只会大于等于声明值。

Node 20 的 timers/promises 提供可 await 的 setTimeout 并支持 { signal }，取消时以 AbortError 拒绝。配合 `AbortSignal.timeout` 与 `AbortSignal.any`，可以把「超时」「用户取消」「服务关闭」合并成同一个协作式协议，而不是层层包 race。

「进阶：给定时任务加取消」要验证的是：用 AbortController 在进程收到 SIGTERM 时取消所有在途睡眠，并确认没有残留句柄。动手时把 「监听 `process.on`('SIGTERM')」、「catch AbortError」 作为观察点。优雅退出要求定时任务也能被中断，而不是等它自然到期。

验证精度：跑 `sleep(30)` 十次记录实际耗时分布，再插入一段忙等观察偏移；用 hrtime 或 `performance.now()` 计时，避免 `Date.now()` 受系统时钟调整影响。

**在本机复现这一讲**



```bash

node examples/lessons/028-timers.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/028-timers.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：对比漂移' task='分别用 setInterval 与递归 setTimeout 跑 5 轮，每轮人为忙等 30ms，打印实际间隔。' :hints='["用 performance.now()","观察是否堆积"]' solution='const t = performance.now()\nsetInterval(() =&gt; console.log(performance.now() - t), 100)' explain='递归写法把下一次排在这次结束后，间隔更可控。' />

<Exercise title='进阶：给定时任务加取消' task='用 AbortController 在进程收到 SIGTERM 时取消所有在途睡眠，并确认没有残留句柄。' :hints='["监听 process.on(&#39;SIGTERM&#39;)","catch AbortError"]' solution='process.on(&#39;SIGTERM&#39;, () =&gt; controller.abort())' explain='优雅退出要求定时任务也能被中断，而不是等它自然到期。' />

<Predict no='028-1' q='await sleep(30) 的实际等待时间通常是？' :options='["恰好 30.000ms","小于 30ms","略大于 30ms","随机"]' answer='2' output='略大于 30ms' explain='延迟是最早检查时间，加上系统时钟粒度与调度开销，只会大于等于声明值。' />

<FillBlank no='028-2' tpl='const { signal } = new ___( )\nawait sleep(1000, &#39;x&#39;, { signal })' :answers='["AbortController"]' hint='创建可取消的信号源。' explain='timers/promises 接受 signal，取消时会以 AbortError 拒绝，便于统一错误边界。' />

<Quiz no='028-3' q='setInterval(fn, 100) 中 fn 耗时 150ms，会发生？' :options='["仍严格每 100ms 一次","抛错","自动并行执行两次","后续触发被推迟或合并，产生漂移"]' answer='3' explain='事件循环阶段被占住时，到期回调只能等待主线程空闲。' />

<Quiz no='028-4' q='想让定时器不再阻止进程退出，用？' :options='["unref()","clearTimeout","ref()","setImmediate"]' answer='0' explain='unref 把句柄从活跃引用计数里摘掉，定时器仍会在进程存活时触发。' />


## 定时任务不能当精确节流用

定时器在 libuv 里按到期时间组织成最小堆，timers 阶段只取出已到期的那批。所谓「不精确」有两层原因：系统时钟粒度与主线程是否被占住。因此定时任务不能用来做精确节流，也不能假设回调会按声明间隔被调度。

「`setInterval(fn, 100)` 中 fn 耗时 150ms，会发生？」的正确答案是「后续触发被推迟或合并，产生漂移」：事件循环阶段被占住时，到期回调只能等待主线程空闲。

定时任务不能当精确节流：延迟只是下限，还要加上主线程被占住的时间。timers/promises 配合 AbortSignal 能写出可取消的等待。优雅退出时要让在途睡眠响应取消信号，而不是等它自然到期。

定时器讲完，下一讲看另一条隐藏的并发通道：libuv 线程池。

本讲的核心结论：setTimeout 的延迟是最早检查时间，不是精确执行时间；setInterval 在回调变慢时会漂移/堆积，递归 setTimeout 更可控；unref 让定时器不阻止退出，clear* 才是真正取消；timers/promises 配合 AbortSignal 可写出可取消的等待。

把定时器和 TCP 超时连起来：应用层 setTimeout 到时只是把回调排进 timers，若主线程被占住仍会推迟。给关键调用设 `AbortSignal.timeout` 也只是发出信号，任务要自己检查。

把生命周期和优雅退出连起来：SIGTERM 时遍历在途定时器，能取消的取消、不能取消的 unref，确保没有句柄拖住进程。

收束时把三种 API 与第 27 讲微任务、第 26 讲阶段顺序串起来：定时器属于 timers，Immediate 属于 check，微任务插在阶段之间。三条队列的位置决定一切输出顺序。

动手验证时，「进阶：给定时任务加取消」对应的是：用 AbortController 在进程收到 SIGTERM 时取消所有在途睡眠，并确认没有残留句柄。

<KnowledgeCard title='第 028 讲 · 一页纸速记' :points='["setTimeout 的延迟是最早检查时间，不是精确执行时间","setInterval 在回调变慢时会漂移/堆积，递归 setTimeout 更可控","unref 让定时器不阻止退出，clear* 才是真正取消","timers/promises 配合 AbortSignal 可写出可取消的等待"]' :pitfalls='["用 setInterval 做耗时不确定的任务","守护定时器阻止进程退出","以为 setTimeout(0) 会比 setImmediate 快"]' summary='定时器讲完，下一讲看另一条隐藏的并发通道：libuv 线程池。' />


<CheckList id='LESSON-028' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「setTimeout 的延迟是最早检查时间，不是精确执行时间」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/028-timers.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：对比漂移」：分别用 setInterval 与递归 setTimeout 跑 5 轮，每轮人为忙等 30ms，打印实际间隔。","遇到「用 setInterval 做耗时不确定的任务」时，能说出原因并给出修正：改递归 setTimeout 或任务队列"]' />

---

配套示例：`examples/lessons/028-timers.mjs`，运行 `node examples/lessons/028-timers.mjs` 即可复现本讲主示例。

[上一讲](/async/microtasks) · [返回课程总目录](/guide/curriculum) · [下一讲](/async/threadpool)
