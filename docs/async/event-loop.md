---
title: 第 026 讲 事件循环六阶段与一次 tick 的完整路径
description: 能逐阶段说清一次 tick 里回调的执行顺序；事件循环与异步编程 · 进阶 · 约 55 分钟
---

# 第 026 讲 · 事件循环六阶段与一次 tick 的完整路径

事件循环常被画成一个圈，但真正有用的是它的六个阶段和阶段之间的边界：每个阶段取出什么回调、微任务在什么时机插入、一次 tick 从哪里开始又在哪里结束。这一讲按一次完整 tick 走一遍。

<StageHeader stage='事件循环与异步编程' level='进阶' time='55 分钟' goal='能逐阶段说清一次 tick 里回调的执行顺序' prereq='第 016 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/026-event-loop.mjs`，在仓库根目录执行 `node examples/lessons/026-event-loop.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 把事件循环画成圈不足以解释输出顺序

读示例时先留意一个命名陷阱：`console.log('[同步结束]')` 虽然叫「同步」，它却写在第二个 `await readFile` 之后，属于微任务阶段，而不是最初的同步栈。示例里两处顶层 await：第一次让出前注册了 timer / immediate / `Promise.then`；第二次让出时，`Promise.then` 的回调先入队执行，IO 完成后又要经过 check 与 timers 阶段，`await` 之后的代码才恢复。所以 `[microtask]`、`[immediate 顶层]`、`[timer]` 都排在 `[同步结束]` 前面。把这一步想清楚，输出顺序题就不用背了。

把事件循环画成一个圈不足以解释输出顺序。真正有用的是六个阶段和阶段之间的边界：每阶段取出什么回调、微任务何时插入、一次 tick 从哪里开始又在哪里结束。

`setTimeout(fn, 0)` 和 `setImmediate(fn)` 谁先？在顶层调用与在 IO 回调里调用，答案可能相反。这不是随机，而是阶段顺序决定的。

先把「tick」的范围划清楚：事件循环从 timers 到 close callbacks 走完一轮的过程；一轮里可能执行多个回调。后面凡是用到这个词的判断，都以此处定义为准。

poll 阶段是否等待由两个因素决定：最近的定时器还有多久到期，以及是否存在 setImmediate/check 任务。队列为空且有 check 任务时，循环结束等待进入 check；有定时器快到期就回到 timers；都没有则阻塞在 poll 直到新事件到来。这解释了空闲服务 CPU 为零却仍存活。

**阶段顺序与 poll 的影响**

```js
import { readFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { writeFile } from 'node:fs/promises'

const file = join(tmpdir(), 'loop-demo.txt')
await writeFile(file, 'ok')

setTimeout(() => console.log('[timer]'), 0)
setImmediate(() => console.log('[immediate 顶层]'))
Promise.resolve().then(() => console.log('[microtask]'))

await readFile(file, 'utf8')
setImmediate(() => console.log('[immediate 在 IO 回调后]'))
setTimeout(() => console.log('[timer 在 IO 回调后]'), 0)
console.log('[同步结束]')
```

<OutputBox title='阶段顺序与 poll 的影响 · 运行结果' output='[microtask]\n[immediate 顶层]\n[timer]\n[同步结束]\n[immediate 在 IO 回调后]\n[timer 在 IO 回调后]' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 六个阶段各取出什么回调

<ConceptDiagram type='hub4' title='poll 等待时长由谁决定' labels='poll 阶段::唯一可能停下来|最近定时器::决定等待上限|有 check 任务::把等待压到 0|微任务::每阶段之间排空' caption='阶段表列出顺序，输出题真正考的是 poll 会等多久：它由最近定时器与是否有 setImmediate 任务共同决定；微任务不属于六阶段，而是在每个阶段之间被排空。' />

**六个阶段**

timers 执行到期的 setTimeout/setInterval；pending callbacks 处理上一轮延后的系统回调；idle/prepare 是内部使用；poll 取出就绪 IO 并可能等待；check 执行 setImmediate；close callbacks 处理关闭事件。每个阶段后都会排空微任务队列。

「六阶段速查」按「阶段」划分：timers 对应 到期定时器；pending callbacks 对应 延后的系统回调；idle / prepare 对应 libuv 内部。后面几项同样落在这套划分里：poll 对应 就绪 IO，可能等待；check 对应 立即回调；close callbacks 对应 关闭事件。最后一列「常见 API」依次是 setTimeout / setInterval；TCP 错误等；—；fs / net / http。

「在回调里做长循环」的根因：整个阶段被占住，后续阶段全推迟。拆任务或用 worker。

动手验证时，「基础：画出一次 tick」对应的是：用六个阶段的顺序解释示例输出，标出每一步属于哪个阶段。

**六阶段速查**

| 阶段 | 处理什么 | 常见 API |
| --- | --- | --- |
| timers | 到期定时器 | setTimeout / setInterval |
| pending callbacks | 延后的系统回调 | TCP 错误等 |
| idle / prepare | libuv 内部 | — |
| poll | 就绪 IO，可能等待 | fs / net / http |
| check | 立即回调 | setImmediate |
| close callbacks | 关闭事件 | `socket.on`('close') |


## poll 是唯一可能停下来的地方

poll 阶段是唯一可能「停下来等」的地方：队列为空时，若有 setImmediate 就进入 check，若有定时器快到期就回到 timers，否则阻塞等待新事件。理解这一点，就能解释「服务空闲时 CPU 为 0 但进程仍活着」以及「为什么一个长回调会推迟所有阶段」。

timers 处理到期定时器，pending callbacks 处理延后的系统回调，idle/prepare 内部使用，poll 取就绪 IO 并可能等待，check 执行 setImmediate，close callbacks 处理关闭事件。每个阶段后都会排空微任务队列。poll 是唯一可能停下来等的阶段，是否等待由最近定时器与是否有 check 任务共同决定。

填空处要补的是 `Immediate`。这个 API 的回调固定在 check 阶段执行。它名字里的 immediate 容易误导，实际并不比微任务更快。

把六阶段和 Node API 逐项对应：setTimeout/setInterval → timers，setImmediate → check，socket 就绪 → poll，`server.close` 回调 → close callbacks，Promise → 阶段之间的微任务。能对应上，输出题就不用背。

本讲的核心结论：六阶段顺序：timers → pending → idle/prepare → poll → check → close；每个阶段后都会排空微任务队列；poll 是唯一可能阻塞等待新 IO 的阶段；IO 回调里 setImmediate 一定先于下一轮 timers。


## 一次 tick 的边界


循环从 timers 开始，若 poll 队列为空且没有 setImmediate，会在 poll 阶段等待新 IO；若有 setImmediate 或定时器将到期，则结束等待进入下一阶段。所谓「阻塞」通常就是某个阶段里的回调占住主线程太久。

把阶段顺序做成可复现实验：在同一个 tick 里注册 timer、microtask、nextTick、IO 回调、immediate 与 close 事件，逐行写出预期输出再运行。再把注册位置从顶层移到 `fs.readFile` 回调里，对比顺序变化，比死记六阶段更牢。

长任务的影响是整个阶段被占住：一个同步回调跑 100ms，后续阶段的所有回调都推迟 100ms。这不是「某个请求慢」，而是全局调度延迟。排查时看 monitorEventLoopDelay 的 P99，比看单接口耗时更能反映问题范围。

「基础：画出一次 tick」要验证的是：用六个阶段的顺序解释示例输出，标出每一步属于哪个阶段。动手时把 「区分微任务与宏任务」、「注意顶层 await 引入的微任务边界」 作为观察点。能把输出逐行对上阶段，才算真正读懂循环图。


## 一次 tick 从哪里开始、在哪里结束

「以为 `setTimeout(0)` 精确为 0ms」的根因：它只是最快在下一次 timers 阶段被检查。需要精确时序用 hrtime 测量，不要依赖 0。

「微任务在什么时机执行？」的正确答案是「每个阶段结束后且调用栈清空时」：每个阶段之后都会排空微任务队列，Promise 回调因此优先于下一个宏任务。

关于「示例中 [同步结束] 会排在 [microtask] 前面吗？」，先自己给出判断再往下看：[同步结束] 这行写在第二个 await 之后，本身已是微任务 continuation；`Promise.then` 的回调比它更早入队，所以先打印。把它移到第一个 await 之前，才会看到同步输出排在微任务前面。

动手验证时，「进阶：测量阶段延迟」对应的是：用 monitorEventLoopDelay 分别在空闲、忙等、密集 IO 三种情况下采样，解释 P99 差异。


## 顶层调用与 IO 回调里的顺序不一样

顶层调用 `setTimeout(0)` 与 setImmediate 的顺序不确定，受进程启动耗时与系统时钟粒度影响；但在 IO 回调里二者同时注册时，setImmediate 一定先执行，因为当前就在 poll 阶段，之后必到 check，再下一轮才回 timers。

「两处调用位置，先后顺序不同」不是两种可以互换的写法：顶层这一侧，从 timers 阶段开始，顺序受系统时钟与启动耗时影响，常见 t 先；IO 回调内这一侧，poll 之后必到 check，因此 i 一定先于 t。

「把 setImmediate 当成「同步之后马上」」的根因：它固定在 check 阶段。在 IO 回调里它先于 timer，在顶层不一定。

验证 IO 回调内的顺序：在 `fs.readFile` 回调里同时注册 setImmediate 与 `setTimeout(0)`，观察前者先执行；把同样代码移到顶层再跑，结果可能不同。差异来自所处阶段。

关于「六个阶段」：timers 执行到期的 setTimeout/setInterval；pending callbacks 处理上一轮延后的系统回调；idle/prepare 是内部使用；poll 取出就绪 IO 并可能等待；check 执行 setImmediate；close callbacks 处理关闭事件。


## 长回调为什么会推迟所有阶段

「在 `fs.readFile` 的回调里同时注册 setImmediate 与 `setTimeout(0)`，通常？」的正确答案是「immediate 先」：IO 回调在 poll 阶段执行，之后必经 check 阶段，才回到下一轮 timers。

在 IO 回调里 setImmediate 一定先于下一轮 timers，顶层调用则受启动耗时影响可能相反。`setTimeout(0)` 是最早检查时间而非精确延迟。长回调会占住整个阶段，把后续所有阶段推迟，所以要拆任务或交给 worker。

「进阶：测量阶段延迟」要验证的是：用 monitorEventLoopDelay 分别在空闲、忙等、密集 IO 三种情况下采样，解释 P99 差异。动手时把 「用 `percentile(99)`」、「对比三种负载」 作为观察点。P99 反映的是「回调被推迟多久」，直接对应服务长尾延迟。

关于「一次 tick 的边界」：循环从 timers 开始，若 poll 队列为空且没有 setImmediate，会在 poll 阶段等待新 IO；若有 setImmediate 或定时器将到期，则结束等待进入下一阶段。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 以为 `setTimeout(0)` 精确为 0ms | 它只是最快在下一次 timers 阶段被检查 | 需要精确时序用 hrtime 测量，不要依赖 0 |
| 把 setImmediate 当成「同步之后马上」 | 它固定在 check 阶段 | 在 IO 回调里它先于 timer，在顶层不一定 |
| 在回调里做长循环 | 整个阶段被占住，后续阶段全推迟 | 拆任务或用 worker |

<Exercise title='基础：画出一次 tick' task='用六个阶段的顺序解释示例输出，标出每一步属于哪个阶段。' :hints='["区分微任务与宏任务","注意顶层 await 引入的微任务边界"]' solution='// 在每段输出里标注阶段名' explain='能把输出逐行对上阶段，才算真正读懂循环图。' />

<Exercise title='进阶：测量阶段延迟' task='用 monitorEventLoopDelay 分别在空闲、忙等、密集 IO 三种情况下采样，解释 P99 差异。' :hints='["用 percentile(99)","对比三种负载"]' solution='const h = monitorEventLoopDelay({ resolution: 10 }); h.enable()\n// ...负载...\nconsole.log(h.percentile(99) / 1e6)' explain='P99 反映的是「回调被推迟多久」，直接对应服务长尾延迟。' />

<Predict no='026-1' q='示例中 [同步结束] 会排在 [microtask] 前面吗？' :options='["不会，微任务先","会","不确定","都不会打印"]' answer='0' output='不会，微任务先' explain='[同步结束] 这行写在第二个 await 之后，本身已是微任务 continuation；Promise.then 的回调比它更早入队，所以先打印。把它移到第一个 await 之前，才会看到同步输出排在微任务前面。' />

<FillBlank no='026-2' tpl='// poll 之后必经的阶段\nset___(() =&gt; console.log(&#39;check&#39;))' :answers='["Immediate"]' hint='这个 API 的回调固定在 check 阶段执行。' explain='它名字里的 immediate 容易误导，实际并不比微任务更快。' />

<Quiz no='026-3' q='在 fs.readFile 的回调里同时注册 setImmediate 与 setTimeout(0)，通常？' :options='["timer 先","immediate 先","随机","都不执行"]' answer='1' explain='IO 回调在 poll 阶段执行，之后必经 check 阶段，才回到下一轮 timers。' />

<Quiz no='026-4' q='微任务在什么时机执行？' :options='["只在 check 阶段","只在进程退出前","每个阶段结束后且调用栈清空时","由线程池决定"]' answer='2' explain='每个阶段之后都会排空微任务队列，Promise 回调因此优先于下一个宏任务。' />


## 阶段顺序是后面所有异步题的坐标

阶段图立住了，下一讲专门拆最容易造成饥饿与顺序意外的微任务队列。

收束时把事件循环和全站连起来：第 27 讲微任务、第 28 讲定时器、第 29 讲线程池、第 50 讲 libuv 源码都是这一张图的局部放大。先有全局坐标，再逐层钻。

把长任务和指标连起来：monitorEventLoopDelay 的 P99 反映回调被推迟多久；CPU 使用率看不出调度延迟。生产告警应基于前者，而不是等到 CPU 打满。

<KnowledgeCard title='第 026 讲 · 一页纸速记' :points='["六阶段顺序：timers → pending → idle/prepare → poll → check → close","每个阶段后都会排空微任务队列","poll 是唯一可能阻塞等待新 IO 的阶段","IO 回调里 setImmediate 一定先于下一轮 timers"]' :pitfalls='["以为 setTimeout(0) 精确为 0ms","把 setImmediate 当成「同步之后马上」","在回调里做长循环"]' summary='阶段图立住了，下一讲专门拆最容易造成饥饿与顺序意外的微任务队列。' />


<CheckList id='LESSON-026' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「六阶段顺序：timers → pending → idle/prepare → poll → check → close」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/026-event-loop.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：画出一次 tick」：用六个阶段的顺序解释示例输出，标出每一步属于哪个阶段。","遇到「以为 setTimeout(0) 精确为 0ms」时，能说出原因并给出修正：需要精确时序用 hrtime 测量，不要依赖 0"]' />

---

配套示例：`examples/lessons/026-event-loop.mjs`，运行 `node examples/lessons/026-event-loop.mjs` 即可复现本讲主示例。

[上一讲](/runtime/capstone) · [返回课程总目录](/guide/curriculum) · [下一讲](/async/microtasks)
