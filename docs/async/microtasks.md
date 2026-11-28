---
title: 第 027 讲 微任务队列、nextTick 与饥饿问题
description: 能解释微任务插队导致的定时器饥饿；事件循环与异步编程 · 进阶 · 约 50 分钟
---

# 第 027 讲 · 微任务队列、nextTick 与饥饿问题

微任务队列优先级高于所有宏任务，但这不是「越快越好」：一个不断产生微任务的链可以把事件循环彻底饿死，定时器与 IO 永远得不到执行。这一讲把 nextTick 与 Promise 微任务的差别、以及饥饿的边界讲清。

<StageHeader stage='事件循环与异步编程' level='进阶' time='50 分钟' goal='能解释微任务插队导致的定时器饥饿' prereq='第 026 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/027-microtasks.mjs`，在仓库根目录执行 `node examples/lessons/027-microtasks.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## nextTick 比 Promise 还要早

「调度优先级」按「机制」划分：同步代码 对应 调用栈；`process.nextTick` 对应 nextTickQueue；`Promise.then` / queueMicrotask 对应 microTaskQueue。后面几项同样落在这套划分里：`setTimeout(0)` 对应 timers 阶段；setImmediate 对应 check 阶段。最后一列「相对顺序」依次是 最先；栈清空后最先排空；nextTick 之后；下一轮循环。

**两个队列，两个优先级**

Node 有 nextTickQueue 与 microTaskQueue。在同一个宏任务回调内，当前操作结束后先排空 nextTickQueue，再排空 Promise/queueMicrotask 微任务队列，然后才进入下一个事件循环阶段。例外是 ESM 模块顶层：求值本身就在微任务里，nextTick 会排到当前微任务之后。nextTick 优先级更高，因此递归调用会直接饿死 IO。

在同一个宏任务回调内，当前操作结束后先排空 nextTickQueue，再排空 microTaskQueue，然后才进入下一阶段；ESM 模块顶层求值本身是微任务，此时 nextTick 会排到当前微任务之后。nextTick 名字容易误导，它其实在当前操作尾部执行。递归 queueMicrotask 会让新任务在同一轮继续排空，循环无法前进。

setImmediate 是让出当前轮的标准手段：每批处理固定数量的任务后 await 一个 setImmediate，让 poll 与 timers 有机会推进。分批大小要按任务耗时调，太小切换开销占比高，太大仍会占住阶段。

**观察两个队列的先后顺序**

```js
let tick = 0

Promise.resolve().then(() => console.log('[3] Promise 微任务'))
process.nextTick(() => console.log('[2] nextTick'))
queueMicrotask(() => console.log('[4] queueMicrotask'))
setTimeout(() => console.log('[6] timer'), 0)
setImmediate(() => console.log('[7] check'))

console.log('[1] 同步结束')

// 用 setImmediate 把递归切成多个 tick，避免饥饿
function chunk(n) {
  if (n === 0) return console.log('[5] 分批完成')
  process.nextTick(() => console.log('  nextTick 剩余', n))
  setImmediate(() => chunk(n - 1))
}
chunk(2)
```

<OutputBox title='观察两个队列的先后顺序 · 运行结果' output='[1] 同步结束\n[3] Promise 微任务\n[4] queueMicrotask\n[2] nextTick\n  nextTick 剩余 2\n[6] timer\n[7] check\n  nextTick 剩余 1\n[5] 分批完成' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**调度优先级**

| 机制 | 所在队列 | 相对顺序 |
| --- | --- | --- |
| 同步代码 | 调用栈 | 最先 |
| `process.nextTick` | nextTickQueue | 栈清空后最先排空 |
| `Promise.then` / queueMicrotask | microTaskQueue | nextTick 之后 |
| `setTimeout(0)` | timers 阶段 | 下一轮循环 |
| setImmediate | check 阶段 | poll 之后 |


## 两个队列、两个优先级

Node 有两套高优先级队列：在同一个宏任务回调内，nextTickQueue 在当前操作结束后最先排空，microTaskQueue 紧随其后，之后才进入下一个事件循环阶段。`process.nextTick` 的命名容易误解——它执行得比 Promise 微任务更早，且插在当前操作尾部而不是「下一轮」。注意 ESM 模块顶层求值本身就在一个微任务里，此时 nextTick 要等当前微任务结束，`Promise.then` 反而先打印；把注册放进 setImmediate 回调即可观察到标准的 nextTick 优先顺序。

验证优先级有个稳妥实验：注册 nextTick、`Promise.then`、queueMicrotask、`setTimeout(0)`、setImmediate 各一个，观察输出；再写一个有上限的递归微任务循环（比如 100 万次），观察定时器是否被推迟到循环结束。两个实验分别说明顺序与饥饿。

nextTick 的设计初衷是让 API 在构造后、事件触发前完成回调注册（例如 EventEmitter 在构造后立即 emit），新代码多数场景应优先 queueMicrotask。ALS 与 async_hooks 都建立在异步资源追踪之上，钩子用得多时 nextTick 的调度顺序也会影响可观测数据。


## nextTickQueue 先被排空

nextTickQueue 在同一个宏任务回调内先于 microTaskQueue 排空，因此常说「nextTick 比 Promise 微任务更早」。但这条结论有前提：ESM 模块顶层求值本身就发生在一个微任务里，此时 nextTick 要等当前微任务结束才轮到，本讲示例里 [3] Promise 反而先于 [2] 打印。想稳定观察 nextTick 优先，应把注册放进 setImmediate 或 IO 回调这类宏任务回调里；递归使用还会无限延长当前操作，使 poll 阶段永远得不到机会。

「在 setImmediate 回调里同时注册 nextTick 与 `Promise.then`，谁先执行？」的正确答案是「nextTick」：nextTickQueue 在同一个宏任务回调内先于微任务队列排空；ESM 模块顶层求值是微任务，属于例外。

「以为 nextTick 是「下一个 tick」」的根因：它其实在当前操作尾部执行。命名误导，按「当前操作结束前」理解。

动手验证时，「基础：写出完整输出顺序」对应的是：不运行代码，按队列规则推导示例每一行的顺序，再运行核对。


## 微任务在同一轮里继续追加

**饥饿与递推边界**

微任务是在「当前栈清空后」执行的，如果在微任务里又注册微任务，新任务会在同一轮里继续排空，循环不会前进。递归 Promise 链、无终止条件的 queueMicrotask 都会造成这种效果；正确做法是把长任务切到 setImmediate 或流式分批处理。

「递归 queueMicrotask 会造成？」的正确答案是「事件循环饥饿，IO 与定时器得不到执行」：新注册的微任务在同一轮继续排空，循环无法前进到下一个阶段。

「用微任务做大批数据处理」的根因：同一轮里排空不完，IO 被饿死。流式处理或按批切换宏任务。

「进阶：复现并修复饥饿」要验证的是：写一个递归 queueMicrotask 的循环，观察定时器不再触发；用计数器 + setImmediate 改成可控分批。动手时把 「别让示例真的无限跑」、「加计数上限」 作为观察点。修复思路是每批处理固定数量后让出一轮循环。


## 饥饿：循环永远前进不到 poll

递归 nextTick 或 queueMicrotask 会让新任务在同一轮里继续排空，循环永远前进不到 poll，定时器与 IO 回调全部饿死。这类故障表现为进程 CPU 打满但请求完全无响应，日志里看不到报错，只能靠事件循环延迟指标发现。

先把「事件循环饥饿」的范围划清楚：微任务或同步任务持续占满当前轮，使 timers/poll/check 等阶段永远得不到执行机会。后面凡是用到这个词的判断，都以此处定义为准。

大批量数据处理用 setImmediate 切批，让每轮循环都能推进到 poll。nextTick 主要留给需要在事件触发前完成回调注册的兼容场景，新代码优先 queueMicrotask。监控事件循环延迟的 P99，能及时发现这类饥饿。

验证饥饿：写一个有上限的递归 queueMicrotask 循环，观察定时器被推迟到循环结束；再每 1000 次让出一个 setImmediate，确认定时器按批得到执行。


## 递归微任务为什么让服务无响应

为什么 `process.nextTick` 比 `Promise.then` 还早？为什么一个递归的 queueMicrotask 会让服务停止响应？为什么 Node 官方文档建议多数场景优先用 queueMicrotask？

「递归 nextTick 导致服务无响应」的根因：nextTickQueue 在本轮被反复填满。改成 setImmediate 分批，让每轮循环都能推进。

「基础：写出完整输出顺序」要验证的是：不运行代码，按队列规则推导示例每一行的顺序，再运行核对。动手时把 「先同步，再 Promise/queueMicrotask 微任务（ESM 顶层）」、「nextTick 随后，最后才是 timer/check」 作为观察点。能推导输出说明队列模型已经建立，而不是靠试。

把 nextTick 和 async_hooks 连起来：ALS 依赖异步资源树，钩子大量使用时会放大 nextTick 的调度影响。热路径上要克制，采样而不是全量追踪。

动手验证时，「进阶：复现并修复饥饿」对应的是：写一个递归 queueMicrotask 的循环，观察定时器不再触发；用计数器 + setImmediate 改成可控分批。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 递归 nextTick 导致服务无响应 | nextTickQueue 在本轮被反复填满 | 改成 setImmediate 分批，让每轮循环都能推进 |
| 以为 nextTick 是「下一个 tick」 | 它其实在当前操作尾部执行 | 命名误导，按「当前操作结束前」理解 |
| 用微任务做大批数据处理 | 同一轮里排空不完，IO 被饿死 | 流式处理或按批切换宏任务 |


## 用 setImmediate 把长任务切批

填空处要补的是 `Immediate`。让事件循环有机会推进到 poll 与 IO 回调。setImmediate 是「让出当前轮」的常用手段，比递归微任务安全得多。

关于「示例中 [2] nextTick 会排在 [3] Promise 微任务之前吗？」，先自己给出判断再往下看：示例是 .mjs，顶层求值本身发生在一个微任务里；nextTick 要等当前微任务结束才排空，所以 [3] 先于 [2]。把注册移进 setImmediate 回调，才会看到 nextTick 优先。

本讲的核心结论：在宏任务回调内 nextTickQueue 先于 microTaskQueue 排空；ESM 模块顶层是例外；微任务里再生微任务会在同一轮继续排空，可能饿死 IO；递归长任务用 setImmediate 切批，让事件循环推进；多数新代码优先用 queueMicrotask，nextTick 留给需要更早执行的兼容场景。

把切批和第 33 讲并发控制连起来：切批是「让事件循环推进」，并发池是「限制在途数」，两者常一起用；批大小决定延迟，池大小决定容量。

<Exercise title='基础：写出完整输出顺序' task='不运行代码，按队列规则推导示例每一行的顺序，再运行核对。' :hints='["先同步，再 Promise/queueMicrotask 微任务（ESM 顶层）","nextTick 随后，最后才是 timer/check"]' solution='// 按优先级列表逐项标注' explain='能推导输出说明队列模型已经建立，而不是靠试。' />

<Exercise title='进阶：复现并修复饥饿' task='写一个递归 queueMicrotask 的循环，观察定时器不再触发；用计数器 + setImmediate 改成可控分批。' :hints='["别让示例真的无限跑","加计数上限"]' solution='let i = 0\nfunction loop() { if (i++ &lt; 1e6) queueMicrotask(loop) }\nloop()\nsetTimeout(() =&gt; console.log(&#39;永远看不到&#39;), 0)' explain='修复思路是每批处理固定数量后让出一轮循环。' />

<Predict no='027-1' q='示例中 [2] nextTick 会排在 [3] Promise 微任务之前吗？' :options='["会","取决于 Node 版本","不确定","不会，Promise 微任务先"]' answer='3' output='不会，Promise 微任务先' explain='示例是 .mjs，顶层求值本身发生在一个微任务里；nextTick 要等当前微任务结束才排空，所以 [3] 先于 [2]。把注册移进 setImmediate 回调，才会看到 nextTick 优先。' />

<FillBlank no='027-2' tpl='// 把长任务切到下一轮 check 阶段\nset___(() =&gt; doNextChunk())' :answers='["Immediate"]' hint='让事件循环有机会推进到 poll 与 IO 回调。' explain='setImmediate 是「让出当前轮」的常用手段，比递归微任务安全得多。' />

<Quiz no='027-3' q='在 setImmediate 回调里同时注册 nextTick 与 Promise.then，谁先执行？' :options='["nextTick","Promise.then","随机","都不执行"]' answer='0' explain='nextTickQueue 在同一个宏任务回调内先于微任务队列排空；ESM 模块顶层求值是微任务，属于例外。' />

<Quiz no='027-4' q='递归 queueMicrotask 会造成？' :options='["栈溢出报错后恢复","事件循环饥饿，IO 与定时器得不到执行","自动切换到 setImmediate","没有任何影响"]' answer='1' explain='新注册的微任务在同一轮继续排空，循环无法前进到下一个阶段。' />


## 优先级越高，越要给它设边界

微任务优先级高不代表「越快越好」：一个不断产生微任务的链能把事件循环彻底饿死，定时器与 IO 永远得不到执行。在宏任务回调里还有比 Promise 更早的 nextTick 队列；ESM 顶层求值是微任务，属于例外，本讲会专门拆这个边界。

优先级队列清楚了，下一讲把定时器三种 API 的真实语义与常见误差讲透。

收束时把优先级与退出判定连起来：高优先级队列不参与进程退出判定，活跃句柄才参与。两条规则容易混，写守护逻辑时要分开记。

关于「两个队列，两个优先级」：Node 有 nextTickQueue 与 microTaskQueue。

<KnowledgeCard title='第 027 讲 · 一页纸速记' :points='["在宏任务回调内 nextTickQueue 先于 microTaskQueue 排空；ESM 模块顶层是例外","微任务里再生微任务会在同一轮继续排空，可能饿死 IO","递归长任务用 setImmediate 切批，让事件循环推进","多数新代码优先用 queueMicrotask，nextTick 留给需要更早执行的兼容场景"]' :pitfalls='["递归 nextTick 导致服务无响应","以为 nextTick 是「下一个 tick」","用微任务做大批数据处理"]' summary='优先级队列清楚了，下一讲把定时器三种 API 的真实语义与常见误差讲透。' />


<CheckList id='LESSON-027' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「在宏任务回调内 nextTickQueue 先于 microTaskQueue 排空；ESM 模块顶层是例外」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/027-microtasks.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：写出完整输出顺序」：不运行代码，按队列规则推导示例每一行的顺序，再运行核对。","遇到「递归 nextTick 导致服务无响应」时，能说出原因并给出修正：改成 setImmediate 分批，让每轮循环都能推进"]' />

---

配套示例：`examples/lessons/027-microtasks.mjs`，运行 `node examples/lessons/027-microtasks.mjs` 即可复现本讲主示例。

[上一讲](/async/event-loop) · [返回课程总目录](/guide/curriculum) · [下一讲](/async/timers)
