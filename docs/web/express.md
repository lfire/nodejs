---
title: 第 074 讲 Express：中间件链与路由分层
description: 能组织中间件顺序、错误处理与路由模块；Web 服务与主流框架 · 基础 · 约 50 分钟
---

# 第 074 讲 · Express：中间件链与路由分层

Express 的核心不是路由语法，而是「中间件按注册顺序组成一条链，`next()` 决定控制权往哪走」。理解这条链，才能解释为什么错误中间件必须放在最后、为什么忘记 next 会挂起请求。

<StageHeader stage='Web 服务与主流框架' level='基础' time='50 分钟' goal='能组织中间件顺序、错误处理与路由模块' prereq='第 072 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/074-express.mjs`，在仓库根目录执行 `node examples/lessons/074-express.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **框架怎么学**：这一阶段的示例都用 Node 内置模块**还原框架的核心机制**，不需要安装 Express / Koa / Fastify / Nest / Egg / Hono；目的是先看清框架替你承担了哪一段。真要在项目里用，按练习里的等价写法迁移即可。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## Express 的核心是 next() 的移交顺序

Express 的核心不是路由语法，而是「中间件按注册顺序组成一条链，`next()` 决定控制权往哪走」。理解这条链，错误中间件与 `req.body` 的时机问题都有答案。

为什么日志中间件要放最前？为什么 `next(err)` 会跳过所有普通中间件？为什么把 body 解析放在路由之后就读不到 `req.body`？

**用原生 API 模拟中间件链**

```js
import http from 'node:http'

// 用一条函数链模拟 Express 的 next 语义（不引入额外依赖）
const chain = [
  async (ctx, next) => { ctx.log.push('trace'); await next() },
  async (ctx, next) => {
    if (!ctx.body) { ctx.status = 400; ctx.result = 'missing body'; return }
    await next()
  },
  async (ctx, next) => { ctx.status = 200; ctx.result = 'ok:' + ctx.body; await next() },
]
async function run(ctx) {
  let i = 0
  const next = async () => {
    if (i >= chain.length) return
    await chain[i++](ctx, next)
  }
  await next()
  return ctx
}
console.log('正常:', JSON.stringify(await run({ log: [], body: 'a' })))
console.log('缺 body:', JSON.stringify(await run({ log: [] })))

const server = http.createServer((_req, res) => res.end('ok'))
console.log('Express 里中间件的顺序: 日志 -> 解析 -> 鉴权 -> 路由 -> 错误处理')
```

<OutputBox title='用原生 API 模拟中间件链 · 运行结果' output='正常: {&quot;log&quot;:[&quot;trace&quot;],&quot;body&quot;:&quot;a&quot;,&quot;status&quot;:200,&quot;result&quot;:&quot;ok:a&quot;}\n缺 body: {&quot;log&quot;:[&quot;trace&quot;],&quot;status&quot;:400,&quot;result&quot;:&quot;missing body&quot;}\nExpress 里中间件的顺序: 日志 -&gt; 解析 -&gt; 鉴权 -&gt; 路由 -&gt; 错误处理' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 中间件链按注册顺序执行

中间件链按注册顺序执行，`next()` 把控制权交给下一个；不调用 next 也不结束响应，请求就永远挂着。四参数的 (err, req, res, next) 被框架识别为错误中间件，`next(err)` 会跳过所有普通中间件直达它。

「中间件职责」按「位置」列出 4 项；「职责」一列依次是 traceId、日志、计时、body 解析、校验、鉴权与限流，对应的「位置」是 最前、靠前、中部。

Router 按资源拆分，避免所有 handler 堆在入口文件；路由参数与查询串分别用 `req.params` 与 URLSearchParams 读，别混用。错误处理中间件必须注册在所有路由之后，否则后续路由抛的错它接不到。

「进阶：写统一错误处理」要验证的是：定义 AppError，让 async handler 的错误经 `next(err)` 到统一中间件，映射状态码与日志。动手时把 「async 错误要包装」、「500 不回传堆栈」 作为观察点。错误格式集中在一处，前端与监控才好消费。

**中间件职责**

| 位置 | 职责 | 漏放后果 |
| --- | --- | --- |
| 最前 | traceId、日志、计时 | 错误请求没有链路信息 |
| 靠前 | body 解析、校验 | 路由里读不到数据 |
| 中部 | 鉴权与限流 | 未授权请求打到业务 |
| 最后 | 错误处理 | 异常变成默认 HTML 或崩溃 |


## 不 next 也不响应就永远挂着

**中间件链与顺序**

每个中间件是 (req, res, next)，调用 `next()` 把控制权交给下一个；不调用也不响应，请求就永远挂着。顺序决定能力：日志/追踪 → 解析/校验 → 鉴权 → 路由 → 业务 → 错误处理。

每个中间件是 (req,res,next)，不 next 也不响应请求就永远挂着。四参数的 (err,req,res,next) 被框架识别为错误中间件，`next(err)` 会跳过所有普通中间件直达它，因此必须注册在路由之后。

填空处要补的是 `next`。把控制权交给下一个中间件。不调用它也不结束响应，请求就会一直挂着。

async handler 的错误不会自动进 Express 的错误链（取决于版本），需要包装器把 reject 转成 `next(err)`，或用支持 Promise 的框架。漏掉这层会让失败请求挂住或触发 unhandledRejection。

动手验证时，「基础：迁移原生路由」对应的是：把第 072 讲的路由表改写成 Express 的 Router，并保持 404/405 行为。


## 四参数签名识别错误中间件

Express 的中间件模型本质是「一个按序执行的函数数组 + 显式移交控制权」。错误处理之所以要四参数签名，是为了让框架能在 `next(err)` 时区分「继续正常流程」与「跳到错误分支」。

「Express 错误中间件的识别特征是？」的正确答案是「四个参数 (err, req, res, next)」：框架靠参数个数区分普通与错误中间件。

验证 async 包装：让 handler reject，对比有/无 `next(err)` 包装时请求是挂住还是返回 500。

把错误中间件与注册顺序连起来：四参数签名必须放最后，`next(err)` 会跳过所有普通中间件。

动手验证时，「进阶：写统一错误处理」对应的是：定义 AppError，让 async handler 的错误经 `next(err)` 到统一中间件，映射状态码与日志。


## 顺序决定能力：解析早于路由

顺序决定能力：日志/追踪 → 解析/校验 → 鉴权 → 路由 → 业务 → 错误处理。把 body 解析放在路由之后，handler 里就读不到 `req.body`；把鉴权放在解析之前，则无法基于请求体做细粒度判断。

「body 解析放路由后」的根因：handler 里 `req.body` 为空。按依赖顺序注册。

「中间件不调用 next 也不响应会？」的正确答案是「请求挂起」：链上没有后续动作，客户端只能等到超时。

收束时把这一讲与第 75 讲 Koa、第 131 讲三框架迁移对照连起来：控制流模型决定横切逻辑怎么写。

关于「中间件链与顺序」：每个中间件是 (req, res, next)，调用 `next()` 把控制权交给下一个；不调用也不响应，请求就永远挂着。


## Router 按资源拆分

**错误处理与路由分层**

四个参数的 (err, req, res, next) 是错误中间件，必须注册在所有路由之后；`next(err)` 会跳过普通中间件直达它。路由用 Router 按资源拆分，避免把所有 handler 堆在一个文件里。

「中间件里忘记 next 或响应」的根因：请求永久挂起。每条分支都要有明确出口。

顺序是日志追踪 → 解析校验 → 鉴权 → 路由 → 业务 → 错误处理。把控制器里的纯逻辑下沉到 service，Router 按资源拆分，避免所有 handler 堆在一个文件里。

把 Router 与分层连起来：控制器只做参数与响应，业务下沉 service，下一里程碑换库只动 repository。

关于「错误处理与路由分层」：四个参数的 (err, req, res, next) 是错误中间件，必须注册在所有路由之后；`next(err)` 会跳过普通中间件直达它。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 中间件里忘记 next 或响应 | 请求永久挂起 | 每条分支都要有明确出口 |
| 错误中间件注册在路由之前 | 后续路由抛的错它接不到 | 放在所有路由之后 |
| body 解析放路由后 | handler 里 `req.body` 为空 | 按依赖顺序注册 |


## 把原生路由迁移过来并跑契约测试

把原生路由迁移过来时，一次只换一层、逐次跑契约测试。把业务规则下沉到 service，Router 只做参数与响应适配；下一里程碑换数据库时只替换 repository 实现。

关于「示例中缺 body 的请求会走到第三个中间件吗？」，先自己给出判断再往下看：它设置了 400 且没有调用 next，链在此终止。

「基础：迁移原生路由」要验证的是：把第 072 讲的路由表改写成 Express 的 Router，并保持 404/405 行为。动手时把 「按资源拆 Router」、「最后挂 404 与错误处理」 作为观察点。对比改写前后，能看清框架替你承担了什么。

**在本机复现这一讲**



```bash

node examples/lessons/074-express.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/074-express.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：迁移原生路由' task='把第 072 讲的路由表改写成 Express 的 Router，并保持 404/405 行为。' :hints='["按资源拆 Router","最后挂 404 与错误处理"]' solution='app.use(&#39;/users&#39;, userRouter)\napp.use((req, res) =&gt; res.status(404).end())' explain='对比改写前后，能看清框架替你承担了什么。' />

<Exercise title='进阶：写统一错误处理' task='定义 AppError，让 async handler 的错误经 next(err) 到统一中间件，映射状态码与日志。' :hints='["async 错误要包装","500 不回传堆栈"]' solution='app.use((err, req, res, next) =&gt; res.status(err.status ?? 500).json({ message: err.message }))' explain='错误格式集中在一处，前端与监控才好消费。' />

<Predict no='074-1' q='示例中缺 body 的请求会走到第三个中间件吗？' :options='["不会，第二个中间件直接返回","会","会但报错","不确定"]' answer='0' output='不会，第二个中间件直接返回' explain='它设置了 400 且没有调用 next，链在此终止。' />

<FillBlank no='074-2' tpl='app.use((req, res, ___) =&gt; { /* ... */ })' :answers='["next"]' hint='把控制权交给下一个中间件。' explain='不调用它也不结束响应，请求就会一直挂着。' />

<Quiz no='074-3' q='Express 错误中间件的识别特征是？' :options='["函数名","四个参数 (err, req, res, next)","用 async","注册在最前"]' answer='1' explain='框架靠参数个数区分普通与错误中间件。' />

<Quiz no='074-4' q='中间件不调用 next 也不响应会？' :options='["自动 200","抛错","请求挂起","跳到错误处理"]' answer='2' explain='链上没有后续动作，客户端只能等到超时。' />


## 错误中间件必须放在所有路由之后

「错误中间件注册在路由之前」的根因：后续路由抛的错它接不到。放在所有路由之后。

本讲的核心结论：Express = 按注册顺序执行的中间件链，`next()` 移交控制权；顺序：日志 → 解析 → 鉴权 → 路由 → 错误处理；错误中间件四参数且必须放最后；每条分支都要 next 或响应，否则请求挂起。

链式模型清楚了，下一讲对照 Koa 的洋葱模型与 Context 设计。

<KnowledgeCard title='第 074 讲 · 一页纸速记' :points='["Express = 按注册顺序执行的中间件链，next() 移交控制权","顺序：日志 → 解析 → 鉴权 → 路由 → 错误处理","错误中间件四参数且必须放最后","每条分支都要 next 或响应，否则请求挂起"]' :pitfalls='["中间件里忘记 next 或响应","错误中间件注册在路由之前","body 解析放路由后"]' summary='链式模型清楚了，下一讲对照 Koa 的洋葱模型与 Context 设计。' />


<CheckList id='LESSON-074' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「Express = 按注册顺序执行的中间件链，next() 移交控制权」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/074-express.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：迁移原生路由」：把第 072 讲的路由表改写成 Express 的 Router，并保持 404/405 行为。","遇到「中间件里忘记 next 或响应」时，能说出原因并给出修正：每条分支都要有明确出口"]' />

---

配套示例：`examples/lessons/074-express.mjs`，运行 `node examples/lessons/074-express.mjs` 即可复现本讲主示例。

[上一讲](/web/body-parse) · [返回课程总目录](/guide/curriculum) · [下一讲](/web/koa)
