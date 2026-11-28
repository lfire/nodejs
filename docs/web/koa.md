---
title: 第 075 讲 Koa 洋葱模型与 Context 设计
description: 能解释洋葱模型的执行次序与 ctx 的封装；Web 服务与主流框架 · 进阶 · 约 50 分钟
---

# 第 075 讲 · Koa 洋葱模型与 Context 设计

Koa 用 async/await 把中间件组织成洋葱：请求从外向内穿过每一层，响应再从内向外穿回来。同一个 `next()`，在 Express 里是移交控制权，在 Koa 里是「等待内层全部完成」。

<StageHeader stage='Web 服务与主流框架' level='进阶' time='50 分钟' goal='能解释洋葱模型的执行次序与 ctx 的封装' prereq='第 074 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/075-koa.mjs`，在仓库根目录执行 `node examples/lessons/075-koa.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **框架怎么学**：这一阶段的示例都用 Node 内置模块**还原框架的核心机制**，不需要安装 Express / Koa / Fastify / Nest / Egg / Hono；目的是先看清框架替你承担了哪一段。真要在项目里用，按练习里的等价写法迁移即可。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 同一个 next()，语义完全不同

Koa 用 async/await 把中间件组织成洋葱：请求从外向内穿过每一层，响应再从内向外穿回来。同一个 `next()`，语义与 Express 完全不同。

为什么 Koa 里能在 `next()` 之后统计耗时？为什么忘记 await `next()` 会导致响应提前结束？ctx 为什么要把 req/res 包起来？

**Context 与错误**

ctx 统一封装 request/response、state、params 与常用方法，并委托到底层对象。最外层包一个 try/catch 就能接住所有 await 链上的错误，错误边界比回调式模型清晰得多。

**用原生函数模拟洋葱模型**

```js
// 不引入依赖，用 compose 还原 Koa 的 await next() 语义
function compose(middlewares) {
  return function (ctx) {
    let index = -1
    function dispatch(i) {
      if (i <= index) return Promise.reject(new Error('next() 被调用多次'))
      index = i
      const fn = middlewares[i]
      if (!fn) return Promise.resolve()
      try { return Promise.resolve(fn(ctx, () => dispatch(i + 1))) }
      catch (e) { return Promise.reject(e) }
    }
    return dispatch(0)
  }
}
const app = compose([
  async (ctx, next) => { ctx.log.push('外层-前'); await next(); ctx.log.push('外层-后') },
  async (ctx, next) => { ctx.log.push('内层-前'); await next(); ctx.log.push('内层-后') },
  async (ctx) => { ctx.log.push('业务'); ctx.body = 'done' },
])
const ctx = { log: [], body: '' }
try { await app(ctx); console.log('顺序:', ctx.log.join(' -> ')); console.log('结果:', ctx.body) }
catch (e) { console.log('错误:', e.message) }
```

<OutputBox title='用原生函数模拟洋葱模型 · 运行结果' output='顺序: 外层-前 -&gt; 内层-前 -&gt; 业务 -&gt; 内层-后 -&gt; 外层-后\n结果: done' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## await next() 之前与之后各是一段

<ConceptDiagram type='flow4' title='洋葱模型的去程与回程' labels='请求进入外层::前置逻辑先执行|await next::把控制权交给内层|业务 handler::生成响应|响应回穿外层::后置逻辑再执行' caption='同一个 next() 把一次请求拆成「去程」与「回程」；计时、日志与错误收口可以都写在外层的 await 前后，这正是横切关注点只需一层的原因。' />

**洋葱模型**

中间件是 async (ctx, next)，await `next()` 之前的代码在请求阶段执行，之后的代码在响应阶段执行。因此日志计时、响应头补充、缓存包装都能写在同一层里，而 Express 需要两段中间件配合。

洋葱模型能成立，是因为 `next()` 返回的是一个 Promise，代表「内层所有中间件完成」。外层 await 它，就自然获得了响应阶段的执行位置；这也让「计时」「加头」「catch 错误」这类横切关注点可以写成一层而不是两段。

填空处要补的是 `next`。等待内层中间件全部完成。它返回 Promise，await 之后就是响应阶段。

「Koa 里 await `next()` 之后的代码在什么时候执行？」的正确答案是「内层全部完成之后、响应返回时」：这正是洋葱模型「一进一出」的含义。

把 ctx 与 req/res 连起来：统一通过 ctx 读写，避免响应头与状态码出现两套来源。

**Express 与 Koa**

| 维度 | Express | Koa |
| --- | --- | --- |
| 中间件模型 | 链式 next 移交 | 洋葱 await next |
| 上下文 | req/res 原生对象 | ctx 统一封装 |
| 异步错误 | 需包装或 `next(err)` | 外层 try/catch 可接住 |
| 内置能力 | 较完整 | 极简，路由等靠中间件 |


## 外层靠 await 拿到响应阶段

洋葱模型成立的原因是 `next()` 返回代表「内层所有中间件完成」的 Promise。外层 await 它，就自然获得响应阶段的执行位置，计时、响应头补充、错误捕获都能写在同一层里。

「中间件里不 await `next()`」的根因：响应阶段代码提前执行，行为错乱。始终 await `next()`。

关于「示例的执行顺序中「外层-后」排在？」，先自己给出判断再往下看：响应阶段从内向外穿回，最外层最后收尾。

把 `next()` 的 Promise 语义连起来：漏 await 的错误会逃出链外，响应阶段代码也可能提前执行。

动手验证时，「基础：写耗时中间件」对应的是：用洋葱模型实现 X-Response-Time，并验证它统计了内层业务耗时。

始终 await `next()`，不要调用两次；Ctx 统一封装 req/res，别混用原生对象。洋葱模型让横切关注点从两段中间件变成一层。


## ctx 把 req/res 收进一个上下文

「Express 与 Koa」按「维度」划分：中间件模型 对应 链式 next 移交；上下文 对应 req/res 原生对象；异步错误 对应 需包装或 `next(err)`。后面几项同样落在这套划分里：内置能力 对应 较完整。最后一列「Koa」依次是 洋葱 await next；ctx 统一封装；外层 try/catch 可接住；极简，路由等靠中间件。

ctx 统一封装 request/response、state、params 与常用方法，并委托到底层对象。把 req/res 与 ctx 混用容易让响应头与状态码出现两套来源；统一通过 ctx 读写才可控。

「把 Koa 当 Express 用」的根因：直接用 req/res 会丢掉 ctx 的能力。统一通过 ctx 读写。

「同一个中间件调用两次 `next()`」的根因：dispatch 检测到并抛错。保持一次调用。

动手验证时，「进阶：对比 Express 实现」对应的是：把同样的计时与错误处理用 Express 写出来，列出代码结构与错误传播差异。


## 最外层 try/catch 接住整条 await 链

最外层 try/catch 能接住整条 await 链上的错误，这是洋葱模型相对回调式中间件最实在的收益。但仍要确保每个中间件都 await `next()`——漏 await 的错误会逃出链外，且响应阶段代码可能提前执行。

「Koa 里统一捕获异步错误通常放在？」的正确答案是「最外层 try/catch 配合 await `next()`」：await 链让错误能一路冒泡到最外层。

验证 compare：同一计时需求在 Express 需要两段中间件，Koa 一层即可；对比代码结构。

关于「洋葱模型」：中间件是 async (ctx, next)，await `next()` 之前的代码在请求阶段执行，之后的代码在响应阶段执行。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 中间件里不 await `next()` | 响应阶段代码提前执行，行为错乱 | 始终 await `next()` |
| 同一个中间件调用两次 `next()` | dispatch 检测到并抛错 | 保持一次调用 |
| 把 Koa 当 Express 用 | 直接用 req/res 会丢掉 ctx 的能力 | 统一通过 ctx 读写 |


## 写一层中间件完成计时与错误收口

对比 Express 实现同样的计时与错误处理：Express 需要两段中间件（前置打点 + `res.on`('finish') 收尾），Koa 一层即可。差异不在语法，而在控制流模型。

同一中间件里 `next()` 只能调用一次；compose 实现通常用 index 指针检测重复调用并抛错。理解这一点，就能解释「为什么有时响应被写两次」这类诡异现象。

「基础：写耗时中间件」要验证的是：用洋葱模型实现 X-Response-Time，并验证它统计了内层业务耗时。动手时把 「await `next()` 前后取 hrtime」、「设置响应头」 作为观察点。一层中间件就能完成计时，是洋葱模型最典型的优势。

「进阶：对比 Express 实现」要验证的是：把同样的计时与错误处理用 Express 写出来，列出代码结构与错误传播差异。动手时把 「Express 需两段中间件」、「async 错误要包装」 作为观察点。对比之后能说清「框架差异」不是语法偏好，而是控制流模型不同。

<Exercise title='基础：写耗时中间件' task='用洋葱模型实现 X-Response-Time，并验证它统计了内层业务耗时。' :hints='["await next() 前后取 hrtime","设置响应头"]' solution='const t = performance.now()\nawait next()\nctx.set(&#39;X-Response-Time&#39;, (performance.now()-t)+&#39;ms&#39;)' explain='一层中间件就能完成计时，是洋葱模型最典型的优势。' />

<Exercise title='进阶：对比 Express 实现' task='把同样的计时与错误处理用 Express 写出来，列出代码结构与错误传播差异。' :hints='["Express 需两段中间件","async 错误要包装"]' solution='app.use((req,res,next) =&gt; { const t=Date.now(); res.on(&#39;finish&#39;, ...); next() })' explain='对比之后能说清「框架差异」不是语法偏好，而是控制流模型不同。' />

<Predict no='075-1' q='示例的执行顺序中「外层-后」排在？' :options='["最前","业务之前","第二","最后"]' answer='3' output='最后' explain='响应阶段从内向外穿回，最外层最后收尾。' />

<FillBlank no='075-2' tpl='app.use(async (ctx, ___) =&gt; { await next(); ctx.set(&#39;X-Time&#39;, ms) })' :answers='["next"]' hint='等待内层中间件全部完成。' explain='它返回 Promise，await 之后就是响应阶段。' />

<Quiz no='075-3' q='Koa 里 await next() 之后的代码在什么时候执行？' :options='["内层全部完成之后、响应返回时","请求进入时","进程退出时","从不执行"]' answer='0' explain='这正是洋葱模型「一进一出」的含义。' />

<Quiz no='075-4' q='Koa 里统一捕获异步错误通常放在？' :options='["每个中间件里","最外层 try/catch 配合 await next()","路由之后","无法捕获"]' answer='1' explain='await 链让错误能一路冒泡到最外层。' />


## 洋葱模型让横切关注点只需一层

控制流模型看过两种，下一讲看以 schema 和序列化性能为卖点的 Fastify。

本讲的核心结论：Koa 洋葱模型：await `next()` 前请求阶段、后响应阶段；`next()` 返回内层完成的 Promise，只能调用一次；ctx 统一封装 req/res/state，横切逻辑写一层即可；最外层 try/catch 能统一接住 await 链上的错误。

收束时把这一讲与第 74 讲链式中件、第 131 讲迁移连起来：模型差异比语法差异更值得比较。

关于「Context 与错误」：ctx 统一封装 request/response、state、params 与常用方法，并委托到底层对象。

<KnowledgeCard title='第 075 讲 · 一页纸速记' :points='["Koa 洋葱模型：await next() 前请求阶段、后响应阶段","next() 返回内层完成的 Promise，只能调用一次","ctx 统一封装 req/res/state，横切逻辑写一层即可","最外层 try/catch 能统一接住 await 链上的错误"]' :pitfalls='["中间件里不 await next()","同一个中间件调用两次 next()","把 Koa 当 Express 用"]' summary='控制流模型看过两种，下一讲看以 schema 和序列化性能为卖点的 Fastify。' />


<CheckList id='LESSON-075' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「Koa 洋葱模型：await next() 前请求阶段、后响应阶段」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/075-koa.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：写耗时中间件」：用洋葱模型实现 X-Response-Time，并验证它统计了内层业务耗时。","遇到「中间件里不 await next()」时，能说出原因并给出修正：始终 await next()"]' />

---

配套示例：`examples/lessons/075-koa.mjs`，运行 `node examples/lessons/075-koa.mjs` 即可复现本讲主示例。

[上一讲](/web/express) · [返回课程总目录](/guide/curriculum) · [下一讲](/web/fastify)
