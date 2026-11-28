---
title: 第 031 讲 异步错误传播、边界与进程兜底
description: 能设计不会吞错的异步错误边界与进程级兜底；事件循环与异步编程 · 进阶 · 约 50 分钟
---

# 第 031 讲 · 异步错误传播、边界与进程兜底

异步错误最麻烦的不是抛出来，而是「从哪个栈、以什么形态」到达你面前。这一讲把 await 边界、EventEmitter 的 error 事件、进程级兜底和结构化日志串成一条完整的错误链，让每一次失败都能被定位、分类与收尾。

<StageHeader stage='事件循环与异步编程' level='进阶' time='50 分钟' goal='能设计不会吞错的异步错误边界与进程级兜底' prereq='第 014 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/031-async-errors.mjs`，在仓库根目录执行 `node examples/lessons/031-async-errors.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## try/catch 为什么接不住定时器里的抛错

try/catch 为什么接不住 setTimeout 里的抛错？EventEmitter  `emit('error')` 没有监听器为什么会直接崩进程？兜底 handler 里该做什么、不该做什么？

异步错误最麻烦的是「从哪个栈、以什么形态」到达你面前。await 边界、EventEmitter 的 error 事件和进程级兜底是三条不同的路径，混着处理就会吞错或崩进程。

await 会把 rejection 带回当前 async 函数的栈交给 catch；回调式 API 的异常发生在另一个调用栈，只能通过 error-first 回调或 error 事件传递。包装回调成 Promise 时 reject 之后必须 return，且 executor 内的同步抛错要用 try/catch 兜住。

填空处要补的是 `unhandledRejection`。进程级最后一道错误防线之一。它与 uncaughtException 成对使用；两者都应以记录与退出为主，不做业务恢复。

**三种错误边界对照**

```js
import { EventEmitter } from 'node:events'

async function awaited() { throw new Error('可捕获') }
try { await awaited() } catch (e) { console.log('await 边界:', e.message) }

const em = new EventEmitter()
em.on('error', e => console.log('error 事件:', e.message))
em.emit('error', new Error('来自 emitter'))

function wrap(cb) {
  return new Promise((resolve, reject) => {
    cb((err, value) => {
      if (err) return reject(err)   // 必须 return
      resolve(value)
    })
  })
}
try { await wrap(done => done(new Error('回调错误'))) }
catch (e) { console.log('包装后:', e.message) }

process.on('unhandledRejection', reason => console.log('兜底记录:', String(reason)))
Promise.reject(new Error('漏网'))
```

<OutputBox title='三种错误边界对照 · 运行结果' output='await 边界: 可捕获\nerror 事件: 来自 emitter\n包装后: 回调错误\n兜底记录: Error: 漏网' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 三种错误边界分别在哪一层

「错误路径」按「来源」划分：await 表达式 对应 rejection 回到当前栈；回调式 API 对应 独立调用栈；EventEmitter 对应 error 事件。后面几项同样落在这套划分里：未处理分支 对应 轮次末尾判定。最后一列「正确接法」依次是 try/catch 或 .catch；包装成 Promise 或 error-first；必须注册监听器；unhandledRejection 兜底。

Node 对「没有 error 监听器的 emitter」选择直接抛错而不是静默忽略，是刻意的安全默认：一个没人处理的错误往往意味着状态已损坏。同理，进程级兜底的目标不是继续服务，而是让失败可见、可重启、可复盘。

EventEmitter 对没有 error 监听器的 `emit('error')` 直接抛未捕获异常，是刻意的安全默认，迫使调用方显式处理。`events.once` 与 { signal } 选项能自动解绑监听器，避免错误监听器堆积成 MaxListenersExceededWarning。

「基础：给 emitter 补错误边界」要验证的是：写一个会 `emit('error')` 的模块，分别在有/无监听器时运行，记录差异。动手时把 「对比两次输出」、「说明为何选择抛错」 作为观察点。无监听器时进程以非零码退出，这个默认能及早暴露漏处理。

验证兜底：分别触发 unhandledRejection 与 uncaughtException，确认日志带 `err.code` 与 traceId，且进程以非零码退出而不是继续服务。

动手验证时，「基础：给 emitter 补错误边界」对应的是：写一个会 `emit('error')` 的模块，分别在有/无监听器时运行，记录差异。

**错误路径**

| 来源 | 到达方式 | 正确接法 |
| --- | --- | --- |
| await 表达式 | rejection 回到当前栈 | try/catch 或 .catch |
| 回调式 API | 独立调用栈 | 包装成 Promise 或 error-first |
| EventEmitter | error 事件 | 必须注册监听器 |
| 未处理分支 | 轮次末尾判定 | unhandledRejection 兜底 |


### await 能把 rejection 带回当前栈

**错误如何跨边界传播**

await 会把 rejection 带回当前 async 函数的栈并交给 catch；回调式 API 的异常发生在另一个调用栈，只能通过 error-first 回调或 error 事件传递。把回调包装成 Promise 时，务必在 reject 之后 return，避免继续执行。


### 进程级兜底与收尾


unhandledRejection / uncaughtException 是最后一道防线：写结构化日志、停止接收新请求、排空连接、以非零码退出，由守护进程重启。不要在兜底里尝试「恢复业务状态」，因为进程状态已经不可信。

EventEmitter 没有 error 监听器会直接抛未捕获异常，这是刻意的安全默认。unhandledRejection/uncaughtException 里只做结构化日志、停止接流、优雅退出，不在那里恢复业务状态。错误按 code 分类，日志和告警才能稳定聚合。


## 包装回调时最容易漏的两行

包装回调成 Promise 时，错误分支必须 return，否则 reject 之后的代码仍会执行并可能产生二次副作用；executor 内部还要 try/catch 包住回调调用，把同步抛错转成 reject。这两行是手写 promisify 最常见的漏项。

「包装回调时漏掉同步抛错」的根因：executor 内的 throw 需要 catch。用 try/catch 包住回调调用。

关于「回调包装里 if (err) `reject(err)` 少了 return 会？」，先自己给出判断再往下看：Promise 状态虽只认第一次，但后面的代码仍会真实执行。

进程级兜底的动作顺序固定：结构化日志（带 `err.code` 与 cause 链）、就绪探针置失败停止接流、排空在途连接、非零码退出，由守护进程重启。不要在兜底里重试或恢复业务状态，进程状态已经不可信。

「reject 之后没 return」的根因：后续代码继续执行，产生二次副作用。错误分支里立即 return。


## 进程级兜底只做记录与优雅退出

「在兜底里继续处理请求」的根因：进程状态不确定，可能放大故障。记录 → 停止接流 → 优雅退出 → 重启。

「兜底 handler 里更合理的动作是？」的正确答案是「记录并优雅退出，让守护进程重启」：未捕获异常后进程状态不可信，重启比硬撑更安全。

本讲的核心结论：await 能把 rejection 带回当前栈，回调与事件不能；error 事件必须注册监听器，否则进程抛未捕获异常；包装回调时错误分支要 return，executor 要 try/catch；兜底 handler 只做记录与优雅退出，不做状态恢复。

把错误分类和告警连起来：4xx 增长可能是客户端变更，5xx 增长才是服务故障；把两者混在一个错误率指标里，告警会失去指向性。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 在兜底里继续处理请求 | 进程状态不确定，可能放大故障 | 记录 → 停止接流 → 优雅退出 → 重启 |
| reject 之后没 return | 后续代码继续执行，产生二次副作用 | 错误分支里立即 return |
| 包装回调时漏掉同步抛错 | executor 内的 throw 需要 catch | 用 try/catch 包住回调调用 |

<StepBox title='异步错误传播、边界与进程兜底 · 排查顺序' :steps='[{"title":"排查：在兜底里继续处理请求","body":"根因：进程状态不确定，可能放大故障。修正：记录 → 停止接流 → 优雅退出 → 重启。"},{"title":"排查：reject 之后没 return","body":"根因：后续代码继续执行，产生二次副作用。修正：错误分支里立即 return。"},{"title":"排查：包装回调时漏掉同步抛错","body":"根因：executor 内的 throw 需要 catch。修正：用 try/catch 包住回调调用。"}]' startLabel='从第一步开始' />


## 给 emitter 补错误边界并验证

验证错误边界可以做三组对照：await 一个 rejection 看是否被 catch 接住；在 setTimeout 回调里抛错看外层 try/catch 是否无效；给 emitter 补/不补 error 监听器看进程行为差异。三组跑完，四类通道的边界就清楚了。

「EventEmitter 没有 error 监听器会？」的正确答案是「抛出未捕获异常」：这是 Node 的安全默认值，迫使调用方显式处理错误。

「进阶：实现优雅兜底」要验证的是：在 uncaughtException 里记录日志、关闭服务器、设置 exitCode，并说明为什么不用 `process.exit()`。动手时把 「`server.close` 要等待」、「给清理设超时」 作为观察点。`process.exit` 会截断未完成的异步写日志与连接排空。

动手验证时，「进阶：实现优雅兜底」对应的是：在 uncaughtException 里记录日志、关闭服务器、设置 exitCode，并说明为什么不用 `process.exit()`。

<Exercise title='基础：给 emitter 补错误边界' task='写一个会 emit(&#39;error&#39;) 的模块，分别在有/无监听器时运行，记录差异。' :hints='["对比两次输出","说明为何选择抛错"]' solution='const em = new EventEmitter()\nsetImmediate(() =&gt; em.emit(&#39;error&#39;, new Error(&#39;boom&#39;)))' explain='无监听器时进程以非零码退出，这个默认能及早暴露漏处理。' />

<Exercise title='进阶：实现优雅兜底' task='在 uncaughtException 里记录日志、关闭服务器、设置 exitCode，并说明为什么不用 process.exit()。' :hints='["server.close 要等待","给清理设超时"]' solution='process.on(&#39;uncaughtException&#39;, e =&gt; {\n  log(e); server.close(() =&gt; { process.exitCode = 1 })\n})' explain='process.exit 会截断未完成的异步写日志与连接排空。' />

<Predict no='031-1' q='回调包装里 if (err) reject(err) 少了 return 会？' :options='["无影响","Promise 永远 pending","自动抛错","可能继续执行 resolve 路径产生二次副作用"]' answer='3' output='可能继续执行 resolve 路径产生二次副作用' explain='Promise 状态虽只认第一次，但后面的代码仍会真实执行。' />

<FillBlank no='031-2' tpl='process.on(&#39;___&#39;, r =&gt; logger.error(r))  // 未处理的 Promise 拒绝' :answers='["unhandledRejection"]' hint='进程级最后一道错误防线之一。' explain='它与 uncaughtException 成对使用；两者都应以记录与退出为主，不做业务恢复。' />

<Quiz no='031-3' q='EventEmitter 没有 error 监听器会？' :options='["抛出未捕获异常","静默忽略","自动注册空监听器","转为警告"]' answer='0' explain='这是 Node 的安全默认值，迫使调用方显式处理错误。' />

<Quiz no='031-4' q='兜底 handler 里更合理的动作是？' :options='["重试失败请求","记录并优雅退出，让守护进程重启","重置模块缓存","关闭日志"]' answer='1' explain='未捕获异常后进程状态不可信，重启比硬撑更安全。' />


## 异步错误先看它从哪个栈来

异步错误的传播要看它从哪个栈来：await 能把 rejection 带回当前 async 函数交给 catch；回调式 API 的抛错发生在另一个调用栈；EventEmitter 的 error 事件是一条独立通道；定时器回调里的异常则直接落到进程级兜底。混用四类通道最容易吞错。

错误边界立住后，下一讲解决日志与链路追踪的关键：请求上下文如何跨异步调用自动透传。

把错误通道和框架连起来：Express 用 `next(err)` 走错误中间件，Koa 用最外层 try/catch 接 await 链；回调式 API 用 error 事件。写适配器时要显式把一条通道转成另一条。

收束时把错误设计和第 101 讲结构化日志、第 105 讲错误聚合连起来：cause 链、code 分类、fingerprint 都建立在「错误对象先设计好」这一步上。

<KnowledgeCard title='第 031 讲 · 一页纸速记' :points='["await 能把 rejection 带回当前栈，回调与事件不能","error 事件必须注册监听器，否则进程抛未捕获异常","包装回调时错误分支要 return，executor 要 try/catch","兜底 handler 只做记录与优雅退出，不做状态恢复"]' :pitfalls='["在兜底里继续处理请求","reject 之后没 return","包装回调时漏掉同步抛错"]' summary='错误边界立住后，下一讲解决日志与链路追踪的关键：请求上下文如何跨异步调用自动透传。' />


<CheckList id='LESSON-031' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「await 能把 rejection 带回当前栈，回调与事件不能」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/031-async-errors.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：给 emitter 补错误边界」：写一个会 emit(&#39;error&#39;) 的模块，分别在有/无监听器时运行，记录差异。","遇到「在兜底里继续处理请求」时，能说出原因并给出修正：记录 → 停止接流 → 优雅退出 → 重启"]' />

---

配套示例：`examples/lessons/031-async-errors.mjs`，运行 `node examples/lessons/031-async-errors.mjs` 即可复现本讲主示例。

[上一讲](/async/promise-internals) · [返回课程总目录](/guide/curriculum) · [下一讲](/async/async-local-storage)
