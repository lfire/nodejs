---
title: 第 030 讲 Promise 深入：thenable、聚合器与 unhandledRejection
description: 能解释 Promise 组合器的失败语义与拒绝兜底；事件循环与异步编程 · 进阶 · 约 50 分钟
---

# 第 030 讲 · Promise 深入：thenable、聚合器与 unhandledRejection

Promise 的基本状态机在 L1 讲过，这里补工程里真正会咬人的部分：thenable 的展开规则、组合器在失败与取消时的行为差异、以及 unhandledRejection 的检测时机。这些细节决定了批量任务、超时与重试是否可靠。

<StageHeader stage='事件循环与异步编程' level='进阶' time='50 分钟' goal='能解释 Promise 组合器的失败语义与拒绝兜底' prereq='第 012 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/030-promise-internals.mjs`，在仓库根目录执行 `node examples/lessons/030-promise-internals.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## race 超时之后原任务还在跑吗

一个返回 { `then(resolve)` { ... } } 的对象能不能被 await？`Promise.race` 里超时之后原请求还在跑吗？为什么有的 rejection 只在下一轮循环才报未处理？把这三个问题答清，才算真的会用 Promise。

race 实现的超时只是「不再等待」，不是「取消」。如果原任务是写库或扣款，超时后它仍可能完成并产生副作用。真正的取消要把 AbortSignal 一路透传到 fetch、定时器、数据库驱动与业务循环，让任务在检查点自行停止。

await 或 `Promise.resolve` 遇到带 then 方法的对象会异步调用它并防重入，所以第三方 thenable 可能永远不 settle。race 只取第一个 settled，其余任务仍在运行；allSettled 永远等全部完成。unhandledRejection 在某轮循环结束时仍无 handler 才判定。

**组合器与未处理拒绝**

race 只取第一个 settled，其它任务仍在运行；any 忽略失败直到全部失败；allSettled 永远等全部完成。unhandledRejection 在「某轮循环结束时仍无 handler」才判定，晚一拍挂 catch 有时能消除告警，但这不该成为写法依赖。

填空处要补的是 `timeout`。生成会在指定时间后自动 abort 的信号。它让超时从「不再等待」变成「请求真的被中止」，且能一路传到下游。

**thenable、race 超时与兜底**

```js
const thenable = {
  then(resolve) { queueMicrotask(() => resolve('来自 thenable')) },
}
console.log('await thenable:', await thenable)

const slow = new Promise(r => setTimeout(() => r('慢请求完成'), 50))
const timeout = new Promise((_, j) =>
  setTimeout(() => j(new Error('timeout')), 10))
try {
  console.log(await Promise.race([slow, timeout]))
} catch (e) {
  console.log('race 结果:', e.message)
}
slow.then(v => console.log('原任务仍在跑:', v))

const settled = await Promise.allSettled([Promise.resolve(1), Promise.reject('x')])
console.log('allSettled:', settled.map(x => x.status).join(','))

process.on('unhandledRejection', r => console.log('兜底:', r))
Promise.reject('未挂 catch')
```

<OutputBox title='thenable、race 超时与兜底 · 运行结果' output='await thenable: 来自 thenable\nrace 结果: timeout\nallSettled: fulfilled,rejected\n兜底: 未挂 catch\n原任务仍在跑: 慢请求完成' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## thenable 的展开规则

**thenable 与展开规则**

await / `Promise.resolve` 遇到带 then 方法的对象会异步调用它，把 resolve/reject 交给对方决定，并且防重入。这是跨库互操作的基础，也意味着一个「看起来像 Promise」的第三方对象可能永远不 settle——所以超时与取消必须自己加。

「组合器对照」按「组合器」划分：all 对应 全部成功；allSettled 对应 永远成功；race 对应 第一个 settled。后面几项同样落在这套划分里：any 对应 第一个成功。最后一列「其它任务」依次是 失败后其余仍继续；等全部结束；其余仍继续；全部失败才 AggregateError。

Promise Resolution Procedure 规定 resolve 收到带 then 方法的对象时要异步调用它并防重入，还要处理 thenable 自我保护与循环引用。于是第三方 thenable 可能永远不 settle，await 它就永远挂住——任何外部来源的异步值都应该有超时兜底。

先把「协作式取消」的范围划清楚：任务主动检查 AbortSignal 并自行停止，而不是被外部强制终止；这是 JS 异步取消的主流模型。后面凡是用到这个词的判断，都以此处定义为准。

验证组合器：构造成功/失败/慢三个任务，分别跑 all/allSettled/race/any，记录结果与耗时；再让被 race 放弃的任务写日志，确认它仍在运行。

动手验证时，「基础：写一个可取消的超时」对应的是：实现 `withTimeout(promise, ms)`，要求超时后既能抛错又能让传入的 AbortController 触发取消。

**组合器对照**

| 组合器 | 成功条件 | 其它任务 |
| --- | --- | --- |
| all | 全部成功 | 失败后其余仍继续 |
| allSettled | 永远成功 | 等全部结束 |
| race | 第一个 settled | 其余仍继续 |
| any | 第一个成功 | 全部失败才 AggregateError |


## thenable 永不 settle 时怎么兜底

「超时控制的两种写法」不是两种可以互换的写法：race 包装这一侧，简单，但被放弃的任务仍在后台运行，可能写库或扣配额；AbortSignal这一侧，能把取消一路传到 IO 层，真正停止工作。

「thenable 永不 settle 导致挂死」的根因：第三方对象不调用 resolve。一律加超时兜底。

关于「await { `then(r)` { `r(1)` } } 的结果是？」，先自己给出判断再往下看：await 会把 thenable 异步展开，由对方调用 resolve 决定最终值。

「unhandledRejection 在什么时候被判定？」的正确答案是「某轮循环结束时仍无处理器的 Promise」：晚一拍补 catch 可能消除告警，但依赖这个时序是脆弱写法。

把 thenable 和第三方库连起来：某些库返回带 then 方法的自定义对象，await 时会走展开流程；若它实现不规范，可能永不 settle。对外部来源的异步值一律加超时。

<CodeTabs title='超时控制的两种写法' :tabs='[{"label":"race 包装","code":"await Promise.race([doWork(), timeout(10)])","note":"简单，但被放弃的任务仍在后台运行，可能写库或扣配额。"},{"label":"AbortSignal","code":"await doWork({ signal: AbortSignal.timeout(10) })","note":"能把取消一路传到 IO 层，真正停止工作。"}]' />


## 四种组合器的失败语义

Promise 的基本状态机之外，工程里真正容易咬人的是 thenable 展开、组合器的失败语义以及 unhandledRejection 的判定时机。核心结论是：Promise 没有内建取消，只有协作式协议。

四种组合器的差别在失败与等待：all 任一失败即拒绝但其余任务继续；allSettled 永远等全部结束并给出 status/value/reason；race 取第一个 settled，被放弃的任务仍在跑；any 忽略失败直到全部失败才抛 AggregateError，并带 errors 数组。

把组合语义做成用例很有价值：构造三个任务（成功、失败、慢），分别跑 all/allSettled/race/any，记录结果与耗时；再给 race 的慢任务加一个 AbortSignal，验证超时后它确实停止。前者考语义，后者考取消是否真的落地。

「进阶：对比四种组合器」要验证的是：用同一组「成功/失败/慢」任务跑 all/allSettled/race/any，记录结果与耗时。动手时把 「注意 all 的快速失败」、「注意 any 的 AggregateError」 作为观察点。结果形态与耗时差异，决定了它们在批量接口里的适用场景。

把取消和幂等连起来：超时后若任务仍完成并写库，客户端重试会产生重复副作用。AbortSignal 与幂等键必须一起设计。

动手验证时，「进阶：对比四种组合器」对应的是：用同一组「成功/失败/慢」任务跑 all/allSettled/race/any，记录结果与耗时。


## unhandledRejection 在轮次末尾才判定

「依赖「晚挂 catch」消除告警」的根因：unhandledRejection 判定时机微妙。创建时就挂 catch，或立即 await。

unhandledRejection 在某轮循环结束仍无处理器时才判定，所以晚一拍挂 catch 有时能消除告警，但依赖这个时序很脆弱。生产里创建 Promise 时就挂 catch，或立即 await；进程级兜底只做记录与优雅退出，不做状态恢复。

「用 race 做超时就以为请求被取消」的根因：原任务继续执行，可能产生副作用。透传 AbortSignal 到 IO 层。

本讲的核心结论：await 会异步展开 thenable，需防不 settle 的第三方对象；race/any 放弃的任务仍在运行，取消必须靠 AbortSignal；allSettled 保留部分结果，适合报表与批量导入；unhandledRejection 在轮次末尾判定，创建时就该挂 catch。

<Callout type='warn' title='当心：用 race 做超时就以为请求被取消' text='原任务继续执行，可能产生副作用。修正：透传 AbortSignal 到 IO 层。' />

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 用 race 做超时就以为请求被取消 | 原任务继续执行，可能产生副作用 | 透传 AbortSignal 到 IO 层 |
| 依赖「晚挂 catch」消除告警 | unhandledRejection 判定时机微妙 | 创建时就挂 catch，或立即 await |
| thenable 永不 settle 导致挂死 | 第三方对象不调用 resolve | 一律加超时兜底 |


## 取消必须靠 AbortSignal 协作

「`Promise.race` 超时后，被放弃的任务会？」的正确答案是「继续运行直至完成」：race 只是不再等待它；取消需要 AbortSignal 协作。

race 实现的超时只是「不再等待」，不是「取消」；要真正停手必须把 AbortSignal 一路透传到 fetch、定时器和业务循环。创建 Promise 时就挂 catch，不要依赖晚一拍补处理器消除告警。

「基础：写一个可取消的超时」要验证的是：实现 `withTimeout(promise, ms)`，要求超时后既能抛错又能让传入的 AbortController 触发取消。动手时把 「race + `controller.abort()`」、「finally 清理定时器」 作为观察点。关键是把 signal 交给任务本身，而不是只包一层 race。

关于「thenable 与展开规则」：await / `Promise.resolve` 遇到带 then 方法的对象会异步调用它，把 resolve/reject 交给对方决定，并且防重入。

<Exercise title='基础：写一个可取消的超时' task='实现 withTimeout(promise, ms)，要求超时后既能抛错又能让传入的 AbortController 触发取消。' :hints='["race + controller.abort()","finally 清理定时器"]' solution='async function withTimeout(p, ms) {\n  const c = new AbortController()\n  const t = setTimeout(() =&gt; c.abort(), ms)\n  try { return await p(c.signal) } finally { clearTimeout(t) }\n}' explain='关键是把 signal 交给任务本身，而不是只包一层 race。' />

<Exercise title='进阶：对比四种组合器' task='用同一组「成功/失败/慢」任务跑 all/allSettled/race/any，记录结果与耗时。' :hints='["注意 all 的快速失败","注意 any 的 AggregateError"]' solution='console.log(await Promise.allSettled([ok(), bad(), slow()]))' explain='结果形态与耗时差异，决定了它们在批量接口里的适用场景。' />

<Predict no='030-1' q='await { then(r) { r(1) } } 的结果是？' :options='["1","对象本身","undefined","报错"]' answer='0' output='1' explain='await 会把 thenable 异步展开，由对方调用 resolve 决定最终值。' />

<FillBlank no='030-2' tpl='const signal = AbortSignal.___(1000)\nawait fetch(url, { signal })' :answers='["timeout"]' hint='生成会在指定时间后自动 abort 的信号。' explain='它让超时从「不再等待」变成「请求真的被中止」，且能一路传到下游。' />

<Quiz no='030-3' q='Promise.race 超时后，被放弃的任务会？' :options='["被自动取消","继续运行直至完成","抛 AbortError","转为 allSettled"]' answer='1' explain='race 只是不再等待它；取消需要 AbortSignal 协作。' />

<Quiz no='030-4' q='unhandledRejection 在什么时候被判定？' :options='["reject 的瞬间","进程退出时","某轮循环结束时仍无处理器的 Promise","第一次 await 时"]' answer='2' explain='晚一拍补 catch 可能消除告警，但依赖这个时序是脆弱写法。' />


## Promise 没有内建取消，只有协作式协议

Promise 没有内建取消：一个 Promise 一旦开始，除非它自己响应外部信号，否则无法从外部终止。因此 race 实现的是「不再等待」，不是「取消」。生产里应把 AbortSignal 透传到 fetch、定时器、数据库驱动与业务循环，让取消成为协作式协议。

到这里，事件循环阶段的四块基石（循环、微任务、定时器、线程池）与 Promise 细节都齐了。下一讲进入全站最实用的一节：跨异步调用的上下文透传。

收束时把这一讲与第 12 讲状态机、第 13 讲并发组合、第 34 讲取消连成一条链：语义、组合、生命周期三层缺一不可。

关于「组合器与未处理拒绝」：race 只取第一个 settled，其它任务仍在运行；any 忽略失败直到全部失败；allSettled 永远等全部完成。

<KnowledgeCard title='第 030 讲 · 一页纸速记' :points='["await 会异步展开 thenable，需防不 settle 的第三方对象","race/any 放弃的任务仍在运行，取消必须靠 AbortSignal","allSettled 保留部分结果，适合报表与批量导入","unhandledRejection 在轮次末尾判定，创建时就该挂 catch"]' :pitfalls='["用 race 做超时就以为请求被取消","依赖「晚挂 catch」消除告警","thenable 永不 settle 导致挂死"]' summary='到这里，事件循环阶段的四块基石（循环、微任务、定时器、线程池）与 Promise 细节都齐了。下一讲进入全站最实用的一节：跨异步调用的上下文透传。' />


<CheckList id='LESSON-030' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「await 会异步展开 thenable，需防不 settle 的第三方对象」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/030-promise-internals.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：写一个可取消的超时」：实现 withTimeout(promise, ms)，要求超时后既能抛错又能让传入的 AbortController 触发取消。","遇到「用 race 做超时就以为请求被取消」时，能说出原因并给出修正：透传 AbortSignal 到 IO 层"]' />

---

配套示例：`examples/lessons/030-promise-internals.mjs`，运行 `node examples/lessons/030-promise-internals.mjs` 即可复现本讲主示例。

[上一讲](/async/threadpool) · [返回课程总目录](/guide/curriculum) · [下一讲](/async/async-errors)
