---
title: 第 034 讲 AbortController / AbortSignal 与可取消任务
description: 能让 fetch、定时器与自定义任务响应取消信号；事件循环与异步编程 · 进阶 · 约 45 分钟
---

# 第 034 讲 · AbortController / AbortSignal 与可取消任务

超时、用户取消、连接断开、服务关闭，本质上都是同一个需求：让已经开始的工作停下来。Node 用 AbortController/AbortSignal 提供了统一的协作式取消协议，这一讲把它接到 fetch、定时器和自定义任务上。

<StageHeader stage='事件循环与异步编程' level='进阶' time='45 分钟' goal='能让 fetch、定时器与自定义任务响应取消信号' prereq='第 033 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/034-abort.mjs`，在仓库根目录执行 `node examples/lessons/034-abort.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 45 分钟，建议 14 分钟读讲义、22 分钟跑与改示例、9 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 超时不等于取消

超时、用户取消、连接断开、服务关闭，本质都是让已经开始的工作停下来。JS 无法从外部强制终止一段同步循环，所以取消只能是协作式协议。

客户端断开后，你的聚合查询还在跑吗？SIGTERM 到了，队列里的任务会怎样？「取消」不是让它不可见，而是让资源真的被释放。

`AbortSignal.timeout`(ms) 生成到时自动 abort 的信号；`AbortSignal.any`([...]) 把「用户取消」「服务关闭」「单次超时」合并成一个，reason 还能区分取消来源，便于日志分类。fetch、timers/promises、部分流与数据库驱动都接受 signal。

**把取消贯穿到多个 API**

```js
import { setTimeout as sleep } from 'node:timers/promises'

const controller = new AbortController()
const { signal } = controller

async function job(label) {
  try {
    await sleep(100, label, { signal })
    console.log(label, '正常完成')
  } catch (e) {
    console.log(label, '被取消:', e.name)
  }
}
const jobs = [job('A'), job('B')]
setTimeout(() => controller.abort(), 10)
await Promise.all(jobs)

console.log('signal.aborted:', signal.aborted)
console.log('reason:', signal.reason?.name)

const timeout = AbortSignal.timeout(20)
try { await sleep(100, 'x', { signal: timeout }) }
catch (e) { console.log('超时信号:', e.name) }
```

<OutputBox title='把取消贯穿到多个 API · 运行结果' output='A 被取消: AbortError\nB 被取消: AbortError\nsignal.aborted: true\nreason: AbortError\n超时信号: AbortError' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## signal 只是广播状态

取消是「协议」而不是「中断」：signal 只是广播状态，任务必须在关键点检查它。这就是为什么写长循环时要周期性 throwIfAborted，写流时要监听 abort 去 destroy，写聚合请求时要让所有下游都收到同一个 signal。

**信号如何传播**

`controller.abort()` 把 `signal.aborted` 置真并派发 abort 事件；消费方监听事件或检查 aborted，主动停止工作、关闭句柄、抛出 AbortError。`AbortSignal.any()` 可把多个信号合并，`timeout()` 生成定时信号。

「取消相关 API」按「API」划分：AbortController 对应 创建可取消的信号源；`AbortSignal.timeout` 对应 定时自动 abort；`AbortSignal.any` 对应 合并多个信号。后面几项同样落在这套划分里：`signal.throwIfAborted` 对应 同步检查并抛错。最后一列「备注」依次是 `abort(reason)` 可带原因；适合超时兜底；任一触发即取消；适合循环体里检查。

关于「示例中 `job('A')` 会正常完成吗？」，先自己给出判断再往下看：timers/promises 监听 signal，abort 时以 AbortError 拒绝该次等待。

「`AbortSignal.any`([a, b]) 表示？」的正确答案是「任一触发即取消」：常用于把「用户取消」与「服务关闭」两个来源合并。

动手验证时，「基础：给长循环加检查点」对应的是：写一个处理十万条数据的循环，让它在 abort 后尽快停下并打印已处理数量。

**取消相关 API**

| API | 作用 | 备注 |
| --- | --- | --- |
| AbortController | 创建可取消的信号源 | `abort(reason)` 可带原因 |
| `AbortSignal.timeout` | 定时自动 abort | 适合超时兜底 |
| `AbortSignal.any` | 合并多个信号 | 任一触发即取消 |
| `signal.throwIfAborted` | 同步检查并抛错 | 适合循环体里检查 |


### 协作式而非强制式


JS 无法从外部强行终止一段同步 CPU 循环，取消只能由任务自己检查信号。因此要把 signal 透传到 fetch、定时器、流式读取与业务循环，并在 finally 里释放资源。

把同一个 signal 透传到所有下游，并在 finally 里释放临时文件、流和连接。race 超时之后原任务仍在跑，可能写库或扣配额，这不是取消。长循环要设检查点，检查点密度决定取消响应延迟。


## 协作式取消的四个落点

协作式取消的四个落点是 fetch/HTTP 客户端、定时器与睡眠、流式读取（要 destroy）、业务循环（检查点）。漏掉任何一个，取消都会退化成「不再等待」而不是「真正停手」，残留的写操作还可能造成副作用。

填空处要补的是 `throwIfAborted`。在同步循环里设置取消检查点。没有检查点的 CPU 循环无法响应 abort，这是协作式取消的固有约束。

AbortController/AbortSignal 提供的是协作式取消：`abort()` 只把 `signal.aborted` 置真并派发 abort 事件，任务必须自己检查并停止。JS 没有从外部强制终止一段同步 CPU 循环的机制，所以长循环要周期性调用 `throwIfAborted()` 设置检查点。

「AbortController 的取消属于？」的正确答案是「协作式：任务自己检查信号并停止」：JS 没有从外部终止同步代码的机制，任务必须配合。

「abort 后没清理句柄」的根因：临时文件、流、连接残留。finally 里统一释放。

动手验证时，「进阶：把关闭信号与请求信号合并」对应的是：用 `AbortSignal.any` 组合 SIGTERM 关闭信号与单次请求超时，验证任一方触发都能取消任务。


## 同步长循环没有检查点就停不下来

「同步长循环无法响应取消」的根因：没有检查点。循环里周期性 `signal.throwIfAborted()`。

验证取消是否落地，可以在超时后观察原任务的副作用计数是否还增长；再给一个同步长循环加/不加 throwIfAborted 对比响应时间。前者验证「停止」，后者验证「检查点密度决定取消延迟」。

「用 race 实现超时就以为取消了」的根因：被放弃的任务仍在跑。把 signal 透传到下游。

验证检查点密度：写一个一亿次的同步循环，分别每 1000 次与每 100 万次检查 throwIfAborted，对比取消响应延迟。

把 signal 与 finally 连起来：清理动作放 finally，无论成功、失败还是取消都执行；在途 Map 也要在这里删除，避免另一类泄漏。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 用 race 实现超时就以为取消了 | 被放弃的任务仍在跑 | 把 signal 透传到下游 |
| 同步长循环无法响应取消 | 没有检查点 | 循环里周期性 `signal.throwIfAborted()` |
| abort 后没清理句柄 | 临时文件、流、连接残留 | finally 里统一释放 |


## 把信号透传到 fetch 与定时器

`abort()` 把 `signal.aborted` 置真并派发事件；消费方监听事件或周期性调用 throwIfAborted 主动停止。`AbortSignal.any` 合并多个信号，timeout 生成定时信号。fetch、timers/promises 和流式读取都接受 signal。

finally 里统一释放资源：临时文件、打开的连接、订阅与定时器。abort 之后要清理在途 Map 里的记录，否则会形成另一类内存泄漏。取消与错误要分开统计，指标才能反映真实状态。

「进阶：把关闭信号与请求信号合并」要验证的是：用 `AbortSignal.any` 组合 SIGTERM 关闭信号与单次请求超时，验证任一方触发都能取消任务。动手时把 「SIGTERM 里 abort controller」、「注意 reason 区分来源」 作为观察点。reason 能告诉你取消来自哪里，便于日志分类与指标统计。

「基础：给长循环加检查点」要验证的是：写一个处理十万条数据的循环，让它在 abort 后尽快停下并打印已处理数量。动手时把 「每 1000 条检查一次」、「捕获 AbortError」 作为观察点。检查点密度决定取消响应延迟，要在开销与灵敏度之间取平衡。

把取消和流连起来：AbortSignal 触发时要 destroy 流、关闭连接、删除临时文件，只置一个标志位等于什么都没停。

关于「信号如何传播」：`controller.abort()` 把 `signal.aborted` 置真并派发 abort 事件；消费方监听事件或检查 aborted，主动停止工作、关闭句柄、抛出 AbortError。

**在本机复现这一讲**



```bash

node examples/lessons/034-abort.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/034-abort.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：给长循环加检查点' task='写一个处理十万条数据的循环，让它在 abort 后尽快停下并打印已处理数量。' :hints='["每 1000 条检查一次","捕获 AbortError"]' solution='for (let i = 0; i &lt; 1e5; i++) { if (i % 1000 === 0) signal.throwIfAborted(); work(i) }' explain='检查点密度决定取消响应延迟，要在开销与灵敏度之间取平衡。' />

<Exercise title='进阶：把关闭信号与请求信号合并' task='用 AbortSignal.any 组合 SIGTERM 关闭信号与单次请求超时，验证任一方触发都能取消任务。' :hints='["SIGTERM 里 abort controller","注意 reason 区分来源"]' solution='const signal = AbortSignal.any([shutdown.signal, AbortSignal.timeout(1000)])' explain='reason 能告诉你取消来自哪里，便于日志分类与指标统计。' />

<Predict no='034-1' q='示例中 job(&#39;A&#39;) 会正常完成吗？' :options='["不会，10ms 后被 abort","会","取决于机器","会打印两次"]' answer='0' output='不会，10ms 后被 abort' explain='timers/promises 监听 signal，abort 时以 AbortError 拒绝该次等待。' />

<FillBlank no='034-2' tpl='for (const row of rows) {\n  signal.___()  // 同步检查取消\n  process(row)\n}' :answers='["throwIfAborted"]' hint='在同步循环里设置取消检查点。' explain='没有检查点的 CPU 循环无法响应 abort，这是协作式取消的固有约束。' />

<Quiz no='034-3' q='AbortController 的取消属于？' :options='["强制中断线程","协作式：任务自己检查信号并停止","垃圾回收","进程信号"]' answer='1' explain='JS 没有从外部终止同步代码的机制，任务必须配合。' />

<Quiz no='034-4' q='AbortSignal.any([a, b]) 表示？' :options='["两个都触发才取消","忽略所有信号","任一触发即取消","合并成新超时"]' answer='2' explain='常用于把「用户取消」与「服务关闭」两个来源合并。' />


## 把同一个 signal 交给所有下游

本讲的核心结论：取消是协作式协议，signal 只广播状态；`AbortSignal.timeout` / any / throwIfAborted 覆盖常见场景；长循环要有检查点，流要在 abort 时 destroy；把同一个 signal 透传到所有下游，finally 里统一清理。

取消做对之后，L3 用一个带并发上限和取消能力的任务队列收束。

收束时把取消和第 60 讲优雅退出、第 98 讲超时降级连起来：SIGTERM、客户端断开、超时本质是同一需求；统一的 signal 让三条路径共用一套清理逻辑。

关于「协作式而非强制式」：JS 无法从外部强行终止一段同步 CPU 循环，取消只能由任务自己检查信号。

<KnowledgeCard title='第 034 讲 · 一页纸速记' :points='["取消是协作式协议，signal 只广播状态","AbortSignal.timeout / any / throwIfAborted 覆盖常见场景","长循环要有检查点，流要在 abort 时 destroy","把同一个 signal 透传到所有下游，finally 里统一清理"]' :pitfalls='["用 race 实现超时就以为取消了","同步长循环无法响应取消","abort 后没清理句柄"]' summary='取消做对之后，L3 用一个带并发上限和取消能力的任务队列收束。' />


<CheckList id='LESSON-034' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「取消是协作式协议，signal 只广播状态」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/034-abort.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：给长循环加检查点」：写一个处理十万条数据的循环，让它在 abort 后尽快停下并打印已处理数量。","遇到「用 race 实现超时就以为取消了」时，能说出原因并给出修正：把 signal 透传到下游"]' />

---

配套示例：`examples/lessons/034-abort.mjs`，运行 `node examples/lessons/034-abort.mjs` 即可复现本讲主示例。

[上一讲](/async/concurrency) · [返回课程总目录](/guide/curriculum) · [下一讲](/async/capstone)
