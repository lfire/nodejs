---
title: 第 128 讲 实战三：Express 重构与用户系统
description: 能用中间件与分层结构重构原生服务器；工程实战贯穿线 · 进阶 · 约 65 分钟
---

# 第 128 讲 · 实战三：Express 重构与用户系统

把原生服务器重构成 Express：路由表变 Router、请求体解析变中间件、错误映射变错误中间件。验收标准是上一里程碑的契约测试全部不变，且新增的用户注册接口能通过分层测试。

<StageHeader stage='工程实战贯穿线' level='进阶' time='65 分钟' goal='能用中间件与分层结构重构原生服务器' prereq='第 074 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/128-express-refactor.mjs`，在仓库根目录执行 `node examples/lessons/128-express-refactor.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **贯穿项目落点**：这一讲是七个里程碑之一，示例是同一套系统的一次快照，不是独立小脚本。按[L14 阶段导览](/projects/)的目录约定把它搬进自己的仓库，再用同一组契约测试证明行为没变。
- **时间怎么分配**：这一讲标注约 65 分钟，建议 20 分钟读讲义、32 分钟跑与改示例、13 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 第三个里程碑：用 Express 替换适配层

第三个里程碑：用 Express 替换 HTTP 适配层，验收标准是上一里程碑的契约测试全部不变，且新增的用户系统能通过分层测试。

哪些代码应该原样保留？哪些应该交给框架？中间件顺序怎么定？用户数据先放内存还是直接上数据库？

重构的安全网是「外部行为不变、内部结构变好」。把纯业务规则留在 service/repository，只替换 HTTP 适配层，就能让下一里程碑换数据库时改动面进一步缩小——这正是第 062 讲分层在这里兑现的价值。

**替换对照**

| 原生层 | Express 对应 | 保留什么 |
| --- | --- | --- |
| routes Map | Router | handler 纯逻辑 |
| readBody | `express.json` + limit | 体积上限语义 |
| try/catch 映射 | 错误中间件 | 统一错误结构 |
| `server.listen` | `app.listen` | 契约测试 |

<CheckList id='L128' title='第 128 讲 · 落地自检' :items='["验证「重构时顺手改响应格式」不会复现：一次只改一层，逐次跑测试","验证「把业务规则写进控制器」不会复现：下沉到 service","完成练习「基础：跑契约测试」"]' />


## 原生层与中间件的一一对应

「替换对照」按「原生层」划分：routes Map 对应 Router；readBody 对应 `express.json` + limit；try/catch 映射 对应 错误中间件。后面几项同样落在这套划分里：`server.listen` 对应 `app.listen`。最后一列「保留什么」依次是 handler 纯逻辑；体积上限语义；统一错误结构；契约测试。

填空处要补的是 `next`。错误中间件的第四个参数，是框架识别它的依据。错误中间件必须注册在所有路由之后。

routes Map 换成 Router，readBody 换成 `express.json` 与体积校验，try/catch 映射换成四参数错误中间件；handlers 里的纯逻辑原样保留，只把 req/res 适配挪到控制器层。

「把 repository 抽成接口的主要收益是？」的正确答案是「下一里程碑换数据库时只替换实现」：依赖方向决定改动面。

动手验证时，「基础：跑契约测试」对应的是：把第 127 讲的四个用例原样跑到重构版上，确保状态码与响应体一致。


## Router 取代路由表

关于「示例中 POST /users 返回？」，先自己给出判断再往下看：解析中间件拿到 name，路由 handler 返回新用户。

async handler 的错误要显式转成 `next(err)`，否则 Express 4 不会自动接住 Promise rejection，表现为请求挂住或 unhandledRejection。包装器或支持 Promise 的框架二选一。

动手验证时，「进阶：补分层测试」对应的是：为 service 写纯逻辑单测、为控制器写带内存 repository 的集成测试。


## 用户系统与分层

用户系统与分层，指的是把注册登录这条链路拆成三种职责：控制器只做参数读取与响应拼装，service 放「密码怎么校验、重复邮箱怎么判」这类业务规则，repository 只负责「按 email 查一条记录」这类数据访问。先用内存实现 repository，控制器与 service 就能在不接数据库的情况下跑分层测试；下一里程碑换 MongoDB 时只替换 repository 实现，上面两层与契约测试都不动。把规则写进控制器，换框架时就得连业务逻辑一起重写。


新增注册/登录时把业务规则放到 service、数据访问放到 repository（先用内存实现），控制器只做参数与响应。这样下一里程碑换 MongoDB 时，只需要替换 repository 实现。

验证迁移：一次只换一层、逐次跑契约测试，记录改动文件数与新增依赖。

关于「逐层替换」：`server.mjs` 换成 app + Router；`body.mjs` 换成 `express.json` 与自定义体积校验；错误映射换成四参数中间件；handlers 里的纯逻辑尽量原样保留，只把 req/res 适配挪到控制器层。

重构一次只改一层、逐次跑测试；把业务规则放在 service、数据访问放在 repository，下一里程碑换数据库时只替换 repository 实现。


## 业务规则留在 service/repository

「把业务规则写进控制器」的根因：换框架/换库时要整体重写。下沉到 service。

收束时把这一讲与第 131 讲三框架迁移连起来：第一次分层做对，后面每次换框架都只是换适配层。

**重构后的分层与契约等价性**

```js
// 用最小模型演示「替换框架但保持行为」的结构
const routes = new Map()
function register(method, path, handler) { routes.set(`${method} ${path}`, handler) }
const middlewares = [
  ctx => { ctx.trace = 'tr-1' },                       // 日志
  ctx => { if (ctx.size > 1024) throw Object.assign(new Error('too large'), { status: 413 }) },
  ctx => { ctx.body = ctx.raw ? JSON.parse(ctx.raw) : {} },  // 解析
]
async function dispatch(method, path, raw = '', size = 0) {
  const ctx = { method, path, raw, size, status: 200 }
  try {
    for (const m of middlewares) m(ctx)
    const fn = routes.get(`${method} ${path}`)
    if (!fn) { ctx.status = 404; ctx.body = { error: 'not found' } }
    else ctx.body = await fn(ctx)
  } catch (e) { ctx.status = e.status ?? 500; ctx.body = { error: e.message } }
  return ctx
}
register('GET', '/health', async () => ({ ok: true }))
register('POST', '/users', async ctx => ({ id: 1, name: ctx.body.name }))
for (const [m, p, raw] of [['GET', '/health', ''], ['POST', '/users', '{"name":"Ada"}'], ['GET', '/x', '']]) {
  const r = await dispatch(m, p, raw)
  console.log(m, p, '->', r.status, JSON.stringify(r.body))
}
console.log('注意：中间件顺序 = 日志 -> 体积 -> 解析 -> 路由 -> 错误处理')
```

<OutputBox title='重构后的分层与契约等价性 · 运行结果' output='GET /health -&gt; 200 {&quot;ok&quot;:true}\nPOST /users -&gt; 200 {&quot;id&quot;:1,&quot;name&quot;:&quot;Ada&quot;}\nGET /x -&gt; 404 {&quot;error&quot;:&quot;not found&quot;}\n注意：中间件顺序 = 日志 -&gt; 体积 -&gt; 解析 -&gt; 路由 -&gt; 错误处理' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 中间件顺序不能随意放

中间件顺序不能随意：日志追踪 → 解析 → 鉴权 → 路由 → 错误处理。把 body 解析放在路由之后，handler 读不到 `req.body`；错误中间件放在路由之前，后续抛错接不到。

「中间件顺序随意放」的根因：body 解析晚于路由导致读不到数据。按依赖顺序注册。

「重构时顺手改响应格式」的根因：契约测试失败且无法归因。一次只改一层，逐次跑测试。

把 async 错误包装连起来：Express 4 不自动接 Promise rejection，包装器把 reject 转 `next(err)`。

关于「用户系统与分层」：新增注册/登录时把业务规则放到 service、数据访问放到 repository（先用内存实现），控制器只做参数与响应。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 重构时顺手改响应格式 | 契约测试失败且无法归因 | 一次只改一层，逐次跑测试 |
| 把业务规则写进控制器 | 换框架/换库时要整体重写 | 下沉到 service |
| 中间件顺序随意放 | body 解析晚于路由导致读不到数据 | 按依赖顺序注册 |


## 跑契约测试并补分层测试

「重构验收最可靠的依据是？」的正确答案是「上一里程碑的黑盒契约测试全绿」：行为不变是重构的定义。

「进阶：补分层测试」要验证的是：为 service 写纯逻辑单测、为控制器写带内存 repository 的集成测试。动手时把 「纯逻辑不启动服务器」、「控制器用替身」 作为观察点。两层测试能分别定位「规则错」与「适配错」。

「基础：跑契约测试」要验证的是：把第 127 讲的四个用例原样跑到重构版上，确保状态码与响应体一致。动手时把 「同一份测试文件」、「不修改断言」 作为观察点。测试不改，才能证明是重构而不是改写。

<Exercise title='基础：跑契约测试' task='把第 127 讲的四个用例原样跑到重构版上，确保状态码与响应体一致。' :hints='["同一份测试文件","不修改断言"]' solution='node --test test/contract.mjs' explain='测试不改，才能证明是重构而不是改写。' />

<Exercise title='进阶：补分层测试' task='为 service 写纯逻辑单测、为控制器写带内存 repository 的集成测试。' :hints='["纯逻辑不启动服务器","控制器用替身"]' solution='const svc = new UserService(new MemoryRepo())' explain='两层测试能分别定位「规则错」与「适配错」。' />

<Predict no='128-1' q='示例中 POST /users 返回？' :options='["404","413","{id:1,name:Ada}","500"]' answer='2' output='{id:1,name:Ada}' explain='解析中间件拿到 name，路由 handler 返回新用户。' />

<FillBlank no='128-2' tpl='app.use((err, req, res, ___) =&gt; res.status(err.status ?? 500).json(...))' :answers='["next"]' hint='错误中间件的第四个参数，是框架识别它的依据。' explain='错误中间件必须注册在所有路由之后。' />

<Quiz no='128-3' q='重构验收最可靠的依据是？' :options='["代码变短","启动更快","依赖变少","上一里程碑的黑盒契约测试全绿"]' answer='3' explain='行为不变是重构的定义。' />

<Quiz no='128-4' q='把 repository 抽成接口的主要收益是？' :options='["下一里程碑换数据库时只替换实现","少写文件","自动提速","免测试"]' answer='0' explain='依赖方向决定改动面。' />


## repository 抽象让换库只改一处

本讲的核心结论：重构只替换 HTTP 适配层，业务规则留在 service/repository；中间件顺序：日志 → 体积 → 解析 → 路由 → 错误处理；契约测试不改断言，全绿才算重构成功；repository 抽象让下一里程碑换库只改一处。

把 repository 抽象连起来：下一里程碑换 MongoDB 时只替换实现，控制器零改动。

把重构和验收连起来：记录改动文件数、代码量与新增依赖，作为「框架侵入度」的量化指标。改动面小说明分层有效；若每个路由都要改，说明抽象没画对。

<KnowledgeCard title='第 128 讲 · 一页纸速记' :points='["重构只替换 HTTP 适配层，业务规则留在 service/repository","中间件顺序：日志 → 体积 → 解析 → 路由 → 错误处理","契约测试不改断言，全绿才算重构成功","repository 抽象让下一里程碑换库只改一处"]' :pitfalls='["重构时顺手改响应格式","把业务规则写进控制器","中间件顺序随意放"]' summary='第四个里程碑：接持久化、校验与 JWT 鉴权。' />


<CheckList id='LESSON-128' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「重构只替换 HTTP 适配层，业务规则留在 service/repository」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/128-express-refactor.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：跑契约测试」：把第 127 讲的四个用例原样跑到重构版上，确保状态码与响应体一致。","遇到「重构时顺手改响应格式」时，能说出原因并给出修正：一次只改一层，逐次跑测试"]' />

---

配套示例：`examples/lessons/128-express-refactor.mjs`，运行 `node examples/lessons/128-express-refactor.mjs` 即可复现本讲主示例。

[上一讲](/projects/native-http) · [返回课程总目录](/guide/curriculum) · [下一讲](/projects/data-layer)
