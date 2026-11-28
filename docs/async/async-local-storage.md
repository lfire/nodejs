---
title: 第 032 讲 AsyncLocalStorage 与请求级上下文
description: 能实现跨异步调用透传 traceId 而不污染参数；事件循环与异步编程 · 进阶 · 约 50 分钟
---

# 第 032 讲 · AsyncLocalStorage 与请求级上下文

给每个请求分配 traceId 很容易，难的是让它在几十层异步调用里自动可用，而不必把参数一路手传。AsyncLocalStorage 正是为此设计：它把上下文跟着异步资源走，而不是跟着全局变量走。

<StageHeader stage='事件循环与异步编程' level='进阶' time='50 分钟' goal='能实现跨异步调用透传 traceId 而不污染参数' prereq='第 031 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/032-async-local-storage.mjs`，在仓库根目录执行 `node examples/lessons/032-async-local-storage.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## traceId 不该被逐层手传

给每个请求分配 traceId 很容易，难的是让它在几十层异步调用里自动可用，而不必把参数一路手传。用全局变量在并发下会串，AsyncLocalStorage 解决的就是这件事。

填空处要补的是 `AsyncLocalStorage`。建立一段异步上下文作用域。run 内部创建的所有异步资源都会继承这份 store，是请求级上下文的标准做法。

ALS 的开销来自每个异步资源的 init/before 钩子，热路径上不应无意义嵌套。enterWith 会修改当前执行上下文而非建立明确作用域，容易造成作用域外泄漏；优先用 `run()` 或 `asyncResource.runInAsyncScope`，让作用域边界清晰可见。

**两个并发请求各自的上下文**

```js
import { AsyncLocalStorage } from 'node:async_hooks'

const als = new AsyncLocalStorage()
const delay = ms => new Promise(r => setTimeout(r, ms))

function log(stage) {
  const ctx = als.getStore()
  console.log(`[${ctx?.traceId ?? '-'}] ${stage}`)
}

async function handle(traceId, ms) {
  return als.run({ traceId }, async () => {
    log('收到请求')
    await delay(ms)
    log('下游返回')
    await Promise.resolve().then(() => log('微任务里'))
    return traceId
  })
}

await Promise.all([handle('A-1', 20), handle('B-2', 5)])
log('作用域外')
```

<OutputBox title='两个并发请求各自的上下文 · 运行结果' output='[A-1] 收到请求\n[B-2] 收到请求\n[B-2] 下游返回\n[B-2] 微任务里\n[A-1] 下游返回\n[A-1] 微任务里\n[-] 作用域外' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 全局变量在并发请求下会串

为什么用全局变量存 traceId 在并发请求下会串？为什么 AsyncLocalStorage 能穿过 await、定时器和 Promise，却在线程池回调里需要额外注意？

「上下文方案对照」按「方案」列出 4 项；「并发安全」一列依次是 否，请求之间会串、是、是，对应的「方案」是 全局变量/模块变量、逐层传参、AsyncLocalStorage。

验证上下文隔离有个直观实验：并发跑两个带不同 traceId 的异步流程，每个都跨 await、微任务与定时器打印 store；再故意用全局变量做对照，观察并发下串值。差异能说明为什么 ALS 是请求级上下文的标准做法。

「用模块级变量存当前用户」的根因：并发请求互相覆盖。改用 ALS 或显式传参。

把 ALS 和日志连起来：logger 内部读 store，业务函数签名保持干净；再在指标与追踪里复用同一个 traceId，三类数据才能对齐。

动手验证时，「基础：给日志自动加前缀」对应的是：封装一个 logger，让它自动从 ALS 读 traceId 并加到每条日志，不修改业务函数签名。

**上下文方案对照**

| 方案 | 并发安全 | 代价 |
| --- | --- | --- |
| 全局变量/模块变量 | 否，请求之间会串 | 最低 |
| 逐层传参 | 是 | 侵入所有函数签名 |
| AsyncLocalStorage | 是 | 有异步资源追踪开销 |
| 显式消息头 | 跨进程必需 | 需协议配合 |


## ALS 把 store 挂在异步资源树上

ALS 的 store 挂在异步资源的层级上，而不是调用栈上：await 之后函数帧已经换过，但它创建的 Promise 续体仍属于同一棵异步树，所以能取回原 store。这也解释了为什么它无法跨越 worker_threads 与子进程——那是全新的资源树。

ALS 基于 async_hooks 的异步资源树：`run()` 建立作用域，内部创建的所有异步资源继承同一份 store，所以 await 之后的续体、定时器和 Promise 回调都能读回上下文。跨 worker_threads 与子进程是全新的资源树，不会自动传播。

跨 worker_threads、child_process 与外部服务时 ALS 不会自动传播，因为那是全新的异步资源树或进程。必须把 traceId 显式放进 workerData、IPC 消息头或 HTTP 头，消费端再用 `run()` 重建作用域——这正是分布式追踪的起点。

收束时把 ALS 和第 106 讲分布式追踪连起来：进程内靠异步资源树，进程间靠 traceparent 头。两者是同一条链路在不同边界上的实现。


## await 之后仍能读回同一份上下文

AsyncLocalStorage 基于 async_hooks 的异步资源树：`run()` 建立一段作用域，内部创建的所有异步资源都继承同一份 store。await 之后的续体、Promise 回调、定时器都能读回上下文，而不同请求之间互不干扰——这是它优于模块级全局变量的地方。

「AsyncLocalStorage 的上下文靠什么传播？」的正确答案是「异步资源树（async_hooks）」：因此 await 之后的续体仍能读到同一份 store。

「用 enterWith 导致作用域外泄漏」的根因：它修改当前执行上下文而非建立明确作用域。优先用 `als.run`(fn)。

把 traceId 注入放在请求入口（中间件或网关层），logger 内部直接 `als.getStore()` 读取，业务函数签名就不需要层层传 context。日志、指标与追踪共享同一个 id，才能在故障排查时把三条数据串成一条链路。


## 跨进程与跨线程不会自动传播

**边界与成本**

ALS 有额外开销，热路径里不要无意义地嵌套；在 enterWith 与 run 之间优先选 run（作用域清晰）。跨进程、跨线程不会自动传播，需要把 traceId 放进消息头或任务载荷里显式传递。

「以为 traceId 会自动跨进程」的根因：ALS 只在同一进程内传播。在消息头/任务载荷里显式携带。

「跨 worker_threads 传递 traceId 需要？」的正确答案是「显式放进任务载荷或消息头」：不同线程是独立的异步资源树，上下文不会自动跟着走。

验证跨边界：把任务发给 worker 与子进程，观察消费端是否还能读到 traceId；补上显式传递后重建作用域，确认链路不断。

动手验证时，「进阶：把上下文带到队列消息」对应的是：模拟把任务发给另一个进程/worker，要求消费端日志里的 traceId 与生产端一致。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 用模块级变量存当前用户 | 并发请求互相覆盖 | 改用 ALS 或显式传参 |
| 用 enterWith 导致作用域外泄漏 | 它修改当前执行上下文而非建立明确作用域 | 优先用 `als.run`(fn) |
| 以为 traceId 会自动跨进程 | ALS 只在同一进程内传播 | 在消息头/任务载荷里显式携带 |


## 让 logger 自己带上 traceId

关于「示例中 B-2 会先打印「下游返回」吗？」，先自己给出判断再往下看：B 的延迟更短；两个请求的 ALS 作用域互不干扰，只由真实异步时序决定先后。

「基础：给日志自动加前缀」要验证的是：封装一个 logger，让它自动从 ALS 读 traceId 并加到每条日志，不修改业务函数签名。动手时把 「logger 内部 `getStore()`」、「没有上下文时回退 '-'」 作为观察点。上下文在基础设施层注入，业务代码无需感知。

「进阶：把上下文带到队列消息」要验证的是：模拟把任务发给另一个进程/worker，要求消费端日志里的 traceId 与生产端一致。动手时把 「消息里带 traceId」、「消费端用 `als.run` 重建作用域」 作为观察点。跨边界必须显式序列化上下文，这是分布式追踪的起点。

把 traceId 注入放在请求入口，让 logger 自动读取，业务函数签名保持干净。ALS 有额外开销，热路径不要无意义嵌套；优先用 `run()` 建立明确作用域而不是 enterWith。跨边界时把 traceId 放进消息头或任务载荷显式传递。

<Exercise title='基础：给日志自动加前缀' task='封装一个 logger，让它自动从 ALS 读 traceId 并加到每条日志，不修改业务函数签名。' :hints='["logger 内部 getStore()","没有上下文时回退 &#39;-&#39;"]' solution='function info(msg) { console.log(`[${als.getStore()?.traceId ?? &#39;-&#39;}] ${msg}`) }' explain='上下文在基础设施层注入，业务代码无需感知。' />

<Exercise title='进阶：把上下文带到队列消息' task='模拟把任务发给另一个进程/worker，要求消费端日志里的 traceId 与生产端一致。' :hints='["消息里带 traceId","消费端用 als.run 重建作用域"]' solution='queue.push({ traceId: als.getStore().traceId, payload })' explain='跨边界必须显式序列化上下文，这是分布式追踪的起点。' />

<Predict no='032-1' q='示例中 B-2 会先打印「下游返回」吗？' :options='["不确定","不会，A 先","会","都不会"]' answer='2' output='会' explain='B 的延迟更短；两个请求的 ALS 作用域互不干扰，只由真实异步时序决定先后。' />

<FillBlank no='032-2' tpl='const als = new ___( )\nals.run({ traceId }, handler)' :answers='["AsyncLocalStorage"]' hint='建立一段异步上下文作用域。' explain='run 内部创建的所有异步资源都会继承这份 store，是请求级上下文的标准做法。' />

<Quiz no='032-3' q='AsyncLocalStorage 的上下文靠什么传播？' :options='["调用栈","V8 堆快照","全局变量","异步资源树（async_hooks）"]' answer='3' explain='因此 await 之后的续体仍能读到同一份 store。' />

<Quiz no='032-4' q='跨 worker_threads 传递 traceId 需要？' :options='["显式放进任务载荷或消息头","什么都不做","用全局变量","加大 ALS 作用域"]' answer='0' explain='不同线程是独立的异步资源树，上下文不会自动跟着走。' />


## 上下文传播是可观测体系的地基

**异步资源与上下文传播**

ALS 基于 async_hooks 的异步资源树：`run()` 建立一段作用域，其内部创建的所有异步资源都会继承这份 store。因此 await 之后的续体、setTimeout 回调都能读到同一个上下文，不同请求之间互不干扰。

上下文打通了，下一讲把它用在最实际的场景：并发上限、重试与退避。

本讲的核心结论：ALS 基于异步资源树传播上下文，能穿过 await 与微任务；并发请求互不影响，替代全局变量与逐层传参；优先用 `run()` 建立明确作用域，避免 enterWith 泄漏；跨进程/线程必须显式序列化 traceId。

把上下文和性能连起来：async_hooks 的 init/before 有开销，热路径不要无意义嵌套 run；enterWith 作用域不清晰，优先用 run。

<KnowledgeCard title='第 032 讲 · 一页纸速记' :points='["ALS 基于异步资源树传播上下文，能穿过 await 与微任务","并发请求互不影响，替代全局变量与逐层传参","优先用 run() 建立明确作用域，避免 enterWith 泄漏","跨进程/线程必须显式序列化 traceId"]' :pitfalls='["用模块级变量存当前用户","用 enterWith 导致作用域外泄漏","以为 traceId 会自动跨进程"]' summary='上下文打通了，下一讲把它用在最实际的场景：并发上限、重试与退避。' />


<CheckList id='LESSON-032' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「ALS 基于异步资源树传播上下文，能穿过 await 与微任务」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/032-async-local-storage.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：给日志自动加前缀」：封装一个 logger，让它自动从 ALS 读 traceId 并加到每条日志，不修改业务函数签名。","遇到「用模块级变量存当前用户」时，能说出原因并给出修正：改用 ALS 或显式传参"]' />

---

配套示例：`examples/lessons/032-async-local-storage.mjs`，运行 `node examples/lessons/032-async-local-storage.mjs` 即可复现本讲主示例。

[上一讲](/async/async-errors) · [返回课程总目录](/guide/curriculum) · [下一讲](/async/concurrency)
