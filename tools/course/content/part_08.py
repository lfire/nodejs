# -*- coding: utf-8 -*-
"""第 071–080 讲：L7 综合、原生 HTTP、请求体、主流框架、API 契约与鉴权。"""

C = {}

C[71] = dict(
    sh="capstone",
    o="把一次性脚本重构成分层、有类型、有测试、可发布的包，是工程化阶段的综合验收。这一讲按「先定边界，再抽依赖，最后补门禁」的顺序走完一遍，产物既是库也是 CLI。",
    l="一个 200 行的脚本里同时有参数解析、业务规则、文件读写和 console.log，要怎么拆才不会拆出一堆互相 import 的模块？测试该从哪里下手？",
    s=[
        ("重构顺序", "先把外部依赖（fs、时间、网络）识别出来并抽成注入点；再把纯业务规则提到领域层；入口层只负责装配与输出。每拆一步都跑一次现有行为对照，避免「重构完结果变了」。"),
        ("补齐交付物", "加类型与 zod 边界校验、为核心规则写单测、把 lint/typecheck/test 合成 check、配置 exports/bin/files/engines，最后用 --dry-run 与干净安装验证。"),
    ],
    c=("从脚本到分层包的结构对照", r"""// 领域层：纯函数，不碰 IO
function summarize(lines) {
  const out = { total: lines.length, errors: 0, warnings: 0 }
  for (const l of lines) {
    if (l.startsWith('ERROR')) out.errors++
    else if (l.startsWith('WARN')) out.warnings++
  }
  return out
}
// 应用层：编排，依赖通过参数注入
async function report(readLines) {
  const lines = await readLines()
  return { ...summarize(lines), generatedAt: '由注入的时钟决定' }
}
// 入口层：装配真实依赖
const demo = await report(async () => ['INFO ok', 'ERROR bad', 'WARN low'])
console.log('汇总:', JSON.stringify(demo))

console.log('交付清单:')
for (const item of ['src/domain', 'src/app', 'bin/cli.mjs', 'test/', 'exports + bin + files', 'npm run check']) {
  console.log(' -', item)
}""", "汇总: {\"total\":3,\"errors\":1,\"warnings\":1,\"generatedAt\":\"由注入的时钟决定\"}\n交付清单:\n - src/domain\n - src/app\n - bin/cli.mjs\n - test/\n - exports + bin + files\n - npm run check"),
    t=[("验收清单", ["项", "判据", "对应讲次"], [
        ["依赖方向", "领域层无 fs/env/fetch", "062"],
        ["类型与边界", "strict + 运行时 schema", "063 / 064"],
        ["测试", "核心规则有边界用例", "066 / 068"],
        ["发布", "dry-run 含 bin/src，干净安装可运行", "070"],
    ])],
    p="重构的目标不是文件变多，而是「变化被隔离」：改数据库不影响业务规则，改输出格式不影响领域层，改配置不影响测试。判断分层是否成功，只要看新增一个需求时需要动几个文件。",
    pf=[
        ("一次性全部重写", "无法逐步对照行为，容易引入回归", "每抽一层就跑一次对照"),
        ("领域层保留 console.log", "测试输出被污染、逻辑难复用", "输出交给入口层"),
        ("先补工具再定边界", "配置堆了一堆但依赖方向仍乱", "先识别外部依赖与纯规则"),
    ],
    q=[
        ("重构时最先应该识别的是？", ["目录名", "外部依赖与纯业务规则的边界", "测试框架", "版本号"], 1,
         "边界决定分层，工具只是把边界固化下来。"),
        ("判断分层有效的实用标准是？", ["文件数量", "新增一个需求时需要改动的文件数", "代码行数", "构建速度"], 1,
         "变化被隔离，才说明依赖方向设计对了。"),
    ],
    pr=("示例中 summarize 收到 3 行日志，errors 是？", ["0", "1", "2", "3"], 1,
        "1", "只有一行以 ERROR 开头，WARN 计入另一个字段。"),
    f=("async function report(___) { const lines = await readLines() ... }", ["readLines"], "把读取能力作为参数注入应用层。",
       "注入点让测试可以传一个返回固定数组的函数，不必碰文件系统。"),
    e=[
        ("基础：抽出领域层", "把示例的 summarize 单独放一个模块，写 5 个边界用例并跑 node --test。", ["空数组", "大小写与前缀"], "assert.deepEqual(summarize([]), { total: 0, errors: 0, warnings: 0 })", "纯函数的测试不需要任何替身，这是分层最直接的收益。"),
        ("进阶：完成发布闭环", "给包补 exports/bin/files/engines 与 check 脚本，跑 dry-run 与 npm pack + 干净安装。", ["检查 bin 首行 shebang", "确认 src 在清单里"], "npm run check && npm publish --dry-run && npm pack", "验证到「别人装完能运行」这一步，才算交付完成。"),
    ],
    c4=["重构顺序：识别外部依赖 → 抽纯规则 → 装配入口 → 补门禁", "领域层无 IO 与全局状态，输出交给入口层", "每拆一层跑一次行为对照，避免回归", "交付物包含类型、测试、check 脚本与可发布配置"],
    sm="工程化阶段收束。从这里开始进入最直观的部分：Web 服务与主流框架。",
)

C[72] = dict(
    o="不借助框架，先亲手把路由、方法分发、响应类型与错误处理写一遍。这样后面看 Express/Koa/Fastify 时，你能准确说出「框架替我承担了哪一段」，而不是只会照抄中间件。",
    l="同一个 URL 用 GET 和 POST 访问要怎么分开处理？404 与 405 有什么区别？为什么响应头要在 writeHead 之前决定？",
    s=[
        ("最小路由分发", "从 req.url 解析 pathname 与查询串，按 method + path 组合查路由表；命中则执行处理函数，未命中路径返回 404，路径存在但方法不支持返回 405 并带 Allow 头。路由表用 Map 比一串 if 更容易扩展。"),
        ("响应与错误边界", "res.writeHead 一旦发出就不能再改头；处理函数要包 try/catch，异步错误必须 await 后才能被捕获。统一错误响应函数负责状态码、日志与 body 格式，避免每个分支各写一套。"),
    ],
    c=("原生路由、方法与错误边界", r"""import http from 'node:http'

const routes = new Map([
  ['GET /', (_req, res) => res.end('home')],
  ['GET /health', (_req, res) => {
    res.writeHead(200, { 'content-type': 'application/json' })
    res.end(JSON.stringify({ ok: true }))
  }],
  ['POST /echo', async (req, res) => {
    let body = ''
    for await (const c of req) body += c
    res.end(body)
  }],
])
const paths = new Set([...routes.keys()].map(k => k.split(' ')[1]))

const server = http.createServer(async (req, res) => {
  const path = new URL(req.url, 'http://localhost').pathname
  const key = `${req.method} ${path}`
  try {
    const handler = routes.get(key)
    if (handler) return await handler(req, res)
    const known = paths.has(path)
    if (known) res.setHeader('Allow', 'GET, POST')   // 头必须在 writeHead 之前设
    res.writeHead(known ? 405 : 404)
    res.end(known ? 'method not allowed' : 'not found')
  } catch (e) {
    res.writeHead(500, { 'content-type': 'text/plain' })
    res.end('internal error: ' + e.message)
  }
})
await new Promise(r => server.listen(0, '127.0.0.1', r))
const base = `http://127.0.0.1:${server.address().port}`
console.log('GET /:', await (await fetch(base + '/')).text())
console.log('GET /health:', await (await fetch(base + '/health')).text())
console.log('DELETE /:', (await fetch(base + '/', { method: 'DELETE' })).status)
server.close()""", "GET /: home\nGET /health: {\"ok\":true}\nDELETE /: 405"),
    t=[("原生服务器要点", ["环节", "做法", "易错"], [
        ["路径解析", "new URL(req.url, base).pathname", "直接字符串 split 忽略查询串"],
        ["方法分发", "Map<`${method} ${path}`, handler>", "405 与 404 混淆"],
        ["响应头", "writeHead 前决定", "已发出后再 setHeader"],
        ["错误", "统一 try/catch + 500", "异步分支漏 await"],
    ])],
    p="HTTP 服务器的核心就是「把报文映射成一次函数调用，再把返回值写回报文」。框架做的事情没有改变这个模型，只是把路由匹配、body 解析、错误与中间件组织成可组合的结构。",
    pf=[
        ("异步 handler 忘记 await", "抛错逃出 try/catch，触发未捕获异常", "await handler 或统一包装"),
        ("405 返回 404", "客户端无法知道允许的方法", "带 Allow 头并区分状态码"),
        ("在 writeHead 之后设头", "头已发出，设置无效或报错", "先准备好状态与头"),
    ],
    q=[
        ("路径存在但方法不支持应返回？", ["404", "405 并带 Allow", "400", "500"], 1,
         "405 明确告诉客户端该资源支持哪些方法。"),
        ("res.writeHead 之后还能改响应头吗？", ["能", "不能，头已进入发送流程", "只有 Content-Type 能", "取决于 Node 版本"], 1,
         "一旦写出响应行与头，就不能再回退。"),
    ],
    pr=("示例中 DELETE / 返回？", ["404", "405", "200", "500"], 1,
        "405", "路径 / 存在于路由表中，但只有 GET 被注册，因此返回 405 与 Allow。"),
    f=("const path = new ___(req.url, 'http://localhost').pathname", ["URL"], "用标准 URL 解析请求路径。",
       "它同时处理查询串、编码与相对路径，比手写 split 可靠。"),
    e=[
        ("基础：加查询参数与动态路由", "给 /users/:id 加一个动态路由，并解析 ?page=2，返回 JSON。", ["用正则或分段匹配", "URLSearchParams 读查询"], "const id = path.split('/')[2]\nconst page = new URL(req.url, base).searchParams.get('page')", "动态路由是框架路由表的最小雏形。"),
        ("进阶：统一错误映射", "定义 AppError(code, status)，让 handler 抛错后由统一函数映射状态码与日志。", ["区分可暴露与内部错误", "500 不回传堆栈"], "catch (e) { res.writeHead(e.status ?? 500); res.end(JSON.stringify({ message: e.message })) }", "错误映射集中在一处，才能避免每个分支各写一套格式。"),
    ],
    c4=["原生服务器 = 路由表 + 方法分发 + 统一错误边界", "405 与 404 语义不同，前者要带 Allow", "响应头必须在 writeHead 前决定", "异步 handler 必须 await，否则错误逃出 try/catch"],
    sm="路由能自己写了，下一讲处理最容易出安全问题的请求体。",
)

C[73] = dict(
    o="请求体是外部不可信数据进入系统的第一道口子：JSON、表单、multipart 各有不同解析方式，而体积、类型与字段校验决定服务会不会被轻易打爆。这一讲不依赖 body-parser 把边界守住。",
    l="为什么 Content-Type 不能直接相信？为什么 multipart 不能整体读进字符串？为什么必须同时检查 Content-Length 与实际累计字节？",
    s=[
        ("三种常见请求体", "application/json 按 UTF-8 解析并校验结构；application/x-www-form-urlencoded 用 URLSearchParams；multipart/form-data 带二进制边界，必须流式解析（生产里用 busboy 之类库）。解析前先按 Content-Type 选择策略，未知类型直接 415。"),
        ("边界防护", "先限制总字节数（Content-Length 只是声明，累计字节才是事实），超限立即 destroy 请求流并返回 413；JSON 解析失败返回 400 而不是 500；最后用 zod 校验字段类型与取值范围，别让校验散落在业务里。"),
    ],
    c=("带体积上限的请求体解析", r"""import http from 'node:http'

const MAX = 1024
async function readBody(req) {
  let size = 0
  const chunks = []
  for await (const chunk of req) {
    size += chunk.length
    if (size > MAX) { req.destroy(); throw Object.assign(new Error('payload too large'), { status: 413 }) }
    chunks.push(chunk)
  }
  return Buffer.concat(chunks).toString('utf8')
}
function parse(text, type) {
  if (type?.startsWith('application/json')) return JSON.parse(text)
  if (type?.startsWith('application/x-www-form-urlencoded'))
    return Object.fromEntries(new URLSearchParams(text))
  throw Object.assign(new Error('unsupported media type'), { status: 415 })
}

const server = http.createServer(async (req, res) => {
  try {
    const body = parse(await readBody(req), req.headers['content-type'])
    res.writeHead(200, { 'content-type': 'application/json' })
    res.end(JSON.stringify({ received: body }))
  } catch (e) {
    res.writeHead(e.status ?? (e instanceof SyntaxError ? 400 : 500))
    res.end(e.message)
  }
})
await new Promise(r => server.listen(0, '127.0.0.1', r))
const url = `http://127.0.0.1:${server.address().port}`
console.log('JSON:', await (await fetch(url, { method: 'POST', headers: { 'content-type': 'application/json' }, body: '{"a":1}' })).text())
console.log('表单:', await (await fetch(url, { method: 'POST', headers: { 'content-type': 'application/x-www-form-urlencoded' }, body: 'a=1&b=2' })).text())
server.close()""", "JSON: {\"received\":{\"a\":1}}\n表单: {\"received\":{\"a\":\"1\",\"b\":\"2\"}}"),
    t=[("请求体策略", ["类型", "解析方式", "风险"], [
        ["application/json", "JSON.parse + schema", "深层嵌套、超大数字"],
        ["x-www-form-urlencoded", "URLSearchParams", "重复键、编码"],
        ["multipart/form-data", "流式解析器", "整体读入会 OOM"],
        ["未知类型", "415 拒绝", "误当文本处理"],
    ])],
    p="请求体解析的安全边界由三件事组成：体积（防止资源耗尽）、类型（防止误解析）、结构（防止非法字段进入业务）。Content-Length 只是客户端声明，服务端必须以实际读到的字节数为准，否则一个说 10 字节实际发 1GB 的请求就能绕过检查。",
    pf=[
        ("只信 Content-Length", "声明可被伪造或省略（chunked）", "按累计字节实时判断并 destroy"),
        ("multipart 整体转字符串", "二进制被破坏且内存暴涨", "用流式解析器落盘"),
        ("JSON.parse 失败返回 500", "客户端错误被记成服务端故障", "解析失败返回 400"),
    ],
    q=[
        ("限制上传体积时，最可靠的判据是？", ["Content-Length 请求头", "实际累计读到的字节数", "请求时间", "User-Agent"], 1,
         "头部只是声明，chunked 甚至没有长度头。"),
        ("multipart 上传应该用？", ["整体 toString", "流式解析并落盘", "JSON.parse", "URLSearchParams"], 1,
         "二进制载荷既不能当文本，也不该整体驻留内存。"),
    ],
    pr=("JSON 格式错误时示例返回？", ["200", "400", "413", "500"], 1,
        "400", "SyntaxError 被映射为 400，表示客户端数据有问题。"),
    f=("if (size > MAX) { req.___(); throw error413 }", ["destroy"], "超限后立即停止读取请求流。",
       "只回 413 但不停止读取，连接仍会继续消耗带宽与内存。"),
    e=[
        ("基础：补 schema 校验", "在 parse 之后加一层字段校验，拒绝缺字段、类型错误与超长字符串。", ["用 zod 或手写断言", "区分 400 与 422"], "if (typeof body.a !== 'number') throw Object.assign(new Error('bad a'), { status: 400 })", "把校验集中在边界，业务层就能只处理可信数据。"),
        ("进阶：测试体积上限", "发一个超过 MAX 的请求，确认服务端立即返回 413 且没有继续读取。", ["用 chunked 请求测试", "观察连接是否关闭"], "fetch(url, { method: 'POST', body: 'x'.repeat(5000) })", "chunked 没有 Content-Length，是验证累计字节检查的最佳用例。"),
    ],
    c4=["请求体三道边界：体积、类型、结构", "以实际累计字节为准，超限 destroy 并返回 413", "未知 Content-Type 返回 415，JSON 解析失败返回 400", "multipart 用流式解析，校验集中在系统边界"],
    sm="边界守住了，下一讲看第一个框架如何把这些步骤组织成中间件链。",
)

C[74] = dict(
    o="Express 的核心不是路由语法，而是「中间件按注册顺序组成一条链，next() 决定控制权往哪走」。理解这条链，才能解释为什么错误中间件必须放在最后、为什么忘记 next 会挂起请求。",
    l="为什么日志中间件要放最前？为什么 next(err) 会跳过所有普通中间件？为什么把 body 解析放在路由之后就读不到 req.body？",
    s=[
        ("中间件链与顺序", "每个中间件是 (req, res, next)，调用 next() 把控制权交给下一个；不调用也不响应，请求就永远挂着。顺序决定能力：日志/追踪 → 解析/校验 → 鉴权 → 路由 → 业务 → 错误处理。"),
        ("错误处理与路由分层", "四个参数的 (err, req, res, next) 是错误中间件，必须注册在所有路由之后；next(err) 会跳过普通中间件直达它。路由用 Router 按资源拆分，避免把所有 handler 堆在一个文件里。"),
    ],
    c=("用原生 API 模拟中间件链", r"""import http from 'node:http'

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
console.log('Express 里中间件的顺序: 日志 -> 解析 -> 鉴权 -> 路由 -> 错误处理')""", "正常: {\"log\":[\"trace\"],\"body\":\"a\",\"status\":200,\"result\":\"ok:a\"}\n缺 body: {\"log\":[\"trace\"],\"status\":400,\"result\":\"missing body\"}\nExpress 里中间件的顺序: 日志 -> 解析 -> 鉴权 -> 路由 -> 错误处理"),
    t=[("中间件职责", ["位置", "职责", "漏放后果"], [
        ["最前", "traceId、日志、计时", "错误请求没有链路信息"],
        ["靠前", "body 解析、校验", "路由里读不到数据"],
        ["中部", "鉴权与限流", "未授权请求打到业务"],
        ["最后", "错误处理", "异常变成默认 HTML 或崩溃"],
    ])],
    p="Express 的中间件模型本质是「一个按序执行的函数数组 + 显式移交控制权」。错误处理之所以要四参数签名，是为了让框架能在 next(err) 时区分「继续正常流程」与「跳到错误分支」。",
    pf=[
        ("中间件里忘记 next 或响应", "请求永久挂起", "每条分支都要有明确出口"),
        ("错误中间件注册在路由之前", "后续路由抛的错它接不到", "放在所有路由之后"),
        ("body 解析放路由后", "handler 里 req.body 为空", "按依赖顺序注册"),
    ],
    q=[
        ("Express 错误中间件的识别特征是？", ["函数名", "四个参数 (err, req, res, next)", "用 async", "注册在最前"], 1,
         "框架靠参数个数区分普通与错误中间件。"),
        ("中间件不调用 next 也不响应会？", ["自动 200", "请求挂起", "抛错", "跳到错误处理"], 1,
         "链上没有后续动作，客户端只能等到超时。"),
    ],
    pr=("示例中缺 body 的请求会走到第三个中间件吗？", ["会", "不会，第二个中间件直接返回", "会但报错", "不确定"], 1,
        "不会，第二个中间件直接返回", "它设置了 400 且没有调用 next，链在此终止。"),
    f=("app.use((req, res, ___) => { /* ... */ })", ["next"], "把控制权交给下一个中间件。",
       "不调用它也不结束响应，请求就会一直挂着。"),
    e=[
        ("基础：迁移原生路由", "把第 072 讲的路由表改写成 Express 的 Router，并保持 404/405 行为。", ["按资源拆 Router", "最后挂 404 与错误处理"], "app.use('/users', userRouter)\napp.use((req, res) => res.status(404).end())", "对比改写前后，能看清框架替你承担了什么。"),
        ("进阶：写统一错误处理", "定义 AppError，让 async handler 的错误经 next(err) 到统一中间件，映射状态码与日志。", ["async 错误要包装", "500 不回传堆栈"], "app.use((err, req, res, next) => res.status(err.status ?? 500).json({ message: err.message }))", "错误格式集中在一处，前端与监控才好消费。"),
    ],
    c4=["Express = 按注册顺序执行的中间件链，next() 移交控制权", "顺序：日志 → 解析 → 鉴权 → 路由 → 错误处理", "错误中间件四参数且必须放最后", "每条分支都要 next 或响应，否则请求挂起"],
    sm="链式模型清楚了，下一讲对照 Koa 的洋葱模型与 Context 设计。",
)

C[75] = dict(
    o="Koa 用 async/await 把中间件组织成洋葱：请求从外向内穿过每一层，响应再从内向外穿回来。同一个 next()，在 Express 里是移交控制权，在 Koa 里是「等待内层全部完成」。",
    l="为什么 Koa 里能在 next() 之后统计耗时？为什么忘记 await next() 会导致响应提前结束？ctx 为什么要把 req/res 包起来？",
    s=[
        ("洋葱模型", "中间件是 async (ctx, next)，await next() 之前的代码在请求阶段执行，之后的代码在响应阶段执行。因此日志计时、响应头补充、缓存包装都能写在同一层里，而 Express 需要两段中间件配合。"),
        ("Context 与错误", "ctx 统一封装 request/response、state、params 与常用方法，并委托到底层对象。最外层包一个 try/catch 就能接住所有 await 链上的错误，错误边界比回调式模型清晰得多。"),
    ],
    c=("用原生函数模拟洋葱模型", r"""// 不引入依赖，用 compose 还原 Koa 的 await next() 语义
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
catch (e) { console.log('错误:', e.message) }""", "顺序: 外层-前 -> 内层-前 -> 业务 -> 内层-后 -> 外层-后\n结果: done"),
    t=[("Express 与 Koa", ["维度", "Express", "Koa"], [
        ["中间件模型", "链式 next 移交", "洋葱 await next"],
        ["上下文", "req/res 原生对象", "ctx 统一封装"],
        ["异步错误", "需包装或 next(err)", "外层 try/catch 可接住"],
        ["内置能力", "较完整", "极简，路由等靠中间件"],
    ])],
    p="洋葱模型能成立，是因为 next() 返回的是一个 Promise，代表「内层所有中间件完成」。外层 await 它，就自然获得了响应阶段的执行位置；这也让「计时」「加头」「catch 错误」这类横切关注点可以写成一层而不是两段。",
    pf=[
        ("中间件里不 await next()", "响应阶段代码提前执行，行为错乱", "始终 await next()"),
        ("同一个中间件调用两次 next()", "dispatch 检测到并抛错", "保持一次调用"),
        ("把 Koa 当 Express 用", "直接用 req/res 会丢掉 ctx 的能力", "统一通过 ctx 读写"),
    ],
    q=[
        ("Koa 里 await next() 之后的代码在什么时候执行？", ["请求进入时", "内层全部完成之后、响应返回时", "进程退出时", "从不执行"], 1,
         "这正是洋葱模型「一进一出」的含义。"),
        ("Koa 里统一捕获异步错误通常放在？", ["每个中间件里", "最外层 try/catch 配合 await next()", "路由之后", "无法捕获"], 1,
         "await 链让错误能一路冒泡到最外层。"),
    ],
    pr=("示例的执行顺序中「外层-后」排在？", ["最前", "业务之前", "最后", "第二"], 2,
        "最后", "响应阶段从内向外穿回，最外层最后收尾。"),
    f=("app.use(async (ctx, ___) => { await next(); ctx.set('X-Time', ms) })", ["next"], "等待内层中间件全部完成。",
       "它返回 Promise，await 之后就是响应阶段。"),
    e=[
        ("基础：写耗时中间件", "用洋葱模型实现 X-Response-Time，并验证它统计了内层业务耗时。", ["await next() 前后取 hrtime", "设置响应头"], "const t = performance.now()\nawait next()\nctx.set('X-Response-Time', (performance.now()-t)+'ms')", "一层中间件就能完成计时，是洋葱模型最典型的优势。"),
        ("进阶：对比 Express 实现", "把同样的计时与错误处理用 Express 写出来，列出代码结构与错误传播差异。", ["Express 需两段中间件", "async 错误要包装"], "app.use((req,res,next) => { const t=Date.now(); res.on('finish', ...); next() })", "对比之后能说清「框架差异」不是语法偏好，而是控制流模型不同。"),
    ],
    c4=["Koa 洋葱模型：await next() 前请求阶段、后响应阶段", "next() 返回内层完成的 Promise，只能调用一次", "ctx 统一封装 req/res/state，横切逻辑写一层即可", "最外层 try/catch 能统一接住 await 链上的错误"],
    sm="控制流模型看过两种，下一讲看以 schema 和序列化性能为卖点的 Fastify。",
)

C[76] = dict(
    o="Fastify 把 JSON Schema 放在核心位置：同一份 schema 既做入参校验，又用于快速序列化响应。理解「校验即文档、序列化可预编译」，就能明白它为什么在高吞吐 JSON API 上表现好。",
    l="为什么 Fastify 要你先写 schema 再写 handler？为什么响应序列化能比 JSON.stringify 更快？钩子和 Express 中间件有什么不同？",
    s=[
        ("Schema 驱动", "路由上声明 body/querystring/params/response 的 JSON Schema；Fastify 在 handler 之前完成校验，并用 fast-json-stringify 按 response schema 预编译序列化器。校验失败自动返回 400，不会把非法数据带进业务。"),
        ("生命周期与插件", "Fastify 的钩子按明确阶段划分（onRequest、preValidation、preHandler、onSend、onResponse），顺序由框架定义而非注册顺序，可预测性更强。插件通过封装作用域隔离，避免全局中间件互相污染。"),
    ],
    c=("用 schema 表达一次校验与序列化", r"""import { readFileSync } from 'node:fs'

// 演示 schema 的双重作用：校验入参 + 约束响应形状
const schema = {
  body: {
    type: 'object',
    required: ['name'],
    additionalProperties: false,
    properties: { name: { type: 'string', minLength: 1 }, age: { type: 'integer', minimum: 0 } },
  },
  response: {
    200: {
      type: 'object',
      properties: { id: { type: 'integer' }, name: { type: 'string' } },
    },
  },
}
function validate(body) {
  const errors = []
  if (!body || typeof body.name !== 'string' || !body.name.length) errors.push('name 必填')
  if (body?.age !== undefined && !Number.isInteger(body.age)) errors.push('age 必须是整数')
  return errors
}
console.log('合法:', validate({ name: 'Ada', age: 36 }))
console.log('非法:', validate({ name: '', age: 'x' }))
console.log('schema 关键字:', Object.keys(schema).join(', '))
console.log('Fastify 会按 response schema 预编译序列化器，省去通用遍历')
console.log('配置文件可读:', typeof readFileSync === 'function')""", "合法: []\n非法: [ 'name 必填', 'age 必须是整数' ]\nschema 关键字: body, response\nFastify 会按 response schema 预编译序列化器，省去通用遍历\n配置文件可读: true"),
    t=[("生命周期钩子", ["阶段", "时机", "典型用途"], [
        ["onRequest", "最早", "traceId、限流"],
        ["preValidation", "校验前", "归一化输入"],
        ["preHandler", "handler 前", "鉴权"],
        ["onSend", "发送前", "改写响应体"],
        ["onResponse", "发送后", "日志与指标"],
    ])],
    p="通用 JSON.stringify 需要遍历对象、逐个判断类型；已知输出形状时，序列化器可以提前生成一段只处理固定字段的代码。这类优化的前提是「契约先行」——用 schema 把不确定性挡在边界外，才换来热路径上的确定性。",
    pf=[
        ("不写 response schema", "退回通用序列化，性能优势打折", "为核心接口补响应契约"),
        ("把钩子当中间件随意排序", "阶段由框架固定，顺序不如预期", "按生命周期选对应钩子"),
        ("在 handler 里重复校验", "逻辑重复且可能不一致", "交给 schema，业务只处理可信数据"),
    ],
    q=[
        ("Fastify 的 response schema 主要带来？", ["更小体积", "预编译序列化器，减少通用遍历", "自动缓存", "自动鉴权"], 1,
         "形状已知才能跳过通用对象遍历。"),
        ("校验失败时 Fastify 会？", ["把非法数据交给 handler", "在 handler 之前返回 400", "抛未捕获异常", "自动修复数据"], 1,
         "边界校验在生命周期早期完成。"),
    ],
    pr=("示例中 validate({ name: 'Ada', age: 36 }) 返回？", ["错误列表", "空数组", "对象", "抛错"], 1,
        "空数组", "两个字段都满足 schema 约束，没有校验错误。"),
    f=("fastify.post('/user', { ___ }, handler)", ["schema"], "把请求与响应契约挂到路由上。",
       "它同时驱动入参校验、文档生成与响应序列化。"),
    e=[
        ("基础：补全 schema", "为分页查询写 querystring schema（page/limit 有默认值与上限），并生成 OpenAPI 片段。", ["coerceTypes 行为要想清楚", "默认值放 schema"], "querystring: { type:'object', properties: { page: { type:'integer', default:1 } } }", "契约写清后，校验、文档、客户端类型都能复用。"),
        ("进阶：对比序列化开销", "对固定形状对象分别用 JSON.stringify 与预编译思路做基准，说明差异来源。", ["预热 JIT", "多轮取中位数"], "const hot = o => `{\"id\":${o.id},\"name\":${JSON.stringify(o.name)}}`", "预编译把通用遍历换成固定字段拼接，代价是失去灵活性。"),
    ],
    c4=["Fastify 以 JSON Schema 为核心：校验、文档、序列化共用一份契约", "response schema 让序列化器可预编译", "生命周期钩子阶段固定，顺序由框架定义", "契约先行是把不确定性挡在热路径之外的手段"],
    sm="看完以性能为卖点的框架，下一讲转向以工程结构为卖点的 Nest。",
)

C[77] = dict(
    o="Nest 把模块化、依赖注入与装饰器带进 Node 服务端：控制器只声明路由，业务逻辑放在可注入的 Provider 里。理解 DI 容器的解析方式，比记住一堆装饰器更重要。",
    l="为什么 Nest 里很少看到 new Service()？为什么一个模块要显式 imports/exports？为什么装饰器能在运行时决定路由元数据？",
    s=[
        ("模块、控制器与 Provider", "Module 是组织边界，用 imports 引入别的模块、providers 注册可注入对象、exports 决定对外暴露什么。Controller 负责 HTTP 层，Provider（Service/Repository）承载逻辑，依赖通过构造函数声明，由容器创建并注入。"),
        ("装饰器与元数据", "装饰器在类定义时把路由、参数、守卫等元数据写到目标上，容器启动时读取它们构建路由表。DI 的价值在于替换实现：测试里把真实 Repository 换成内存版，不需要改调用方。"),
    ],
    c=("用原生代码模拟 DI 容器", r"""// 演示容器按构造函数声明解析依赖，不引入框架
class Container {
  constructor() { this.registry = new Map() }
  register(token, factory, deps = []) { this.registry.set(token, { factory, deps }) }
  resolve(token) {
    const rec = this.registry.get(token)
    if (!rec) throw new Error('未注册: ' + token)
    return rec.factory(...rec.deps.map(d => this.resolve(d)))
  }
}
class Repo { find(id) { return { id, name: 'Ada' } } }
class Service {
  constructor(repo) { this.repo = repo }
  get(id) { return this.repo.find(id) }
}
class Controller {
  constructor(service) { this.service = service }
  handle(id) { return this.service.get(id) }
}
const c = new Container()
c.register('Repo', () => new Repo())
c.register('Service', repo => new Service(repo), ['Repo'])
c.register('Controller', svc => new Controller(svc), ['Service'])
console.log('解析结果:', JSON.stringify(c.resolve('Controller').handle(7)))

// 测试里替换实现，调用方无需改动
c.register('Repo', () => ({ find: id => ({ id, name: 'fake' }) }))
console.log('替换后:', JSON.stringify(c.resolve('Controller').handle(7)))""", "解析结果: {\"id\":7,\"name\":\"Ada\"}\n替换后: {\"id\":7,\"name\":\"fake\"}"),
    t=[("Nest 概念", ["概念", "职责", "类比"], [
        ["Module", "组织与可见性边界", "包"],
        ["Controller", "HTTP 入出口", "路由层"],
        ["Provider", "可注入的业务实现", "服务/仓库"],
        ["Guard / Pipe / Interceptor", "鉴权、校验、横切", "中间件链"],
    ])],
    p="DI 的本质是把「构造依赖」从调用方移到容器：调用方只声明需要什么，容器决定给哪个实现。由此带来两个收益——测试可替换实现、模块可显式声明边界；代价是多了一层间接，调试时要能读懂容器的解析路径。",
    pf=[
        ("在 Controller 里直接 new Repository", "失去可替换性，测试要连真库", "构造函数声明依赖"),
        ("模块不写 exports 却到处 import", "运行时解析失败", "显式声明对外暴露的 Provider"),
        ("把业务逻辑堆在 Controller", "难以复用与单测", "下沉到 Provider"),
    ],
    q=[
        ("依赖注入最主要的收益是？", ["代码更少", "调用方不构造依赖，实现可替换、易测试", "自动并行", "免写类型"], 1,
         "解耦构造与消费，是大型项目可维护性的基础。"),
        ("装饰器在 Nest 中主要用于？", ["压缩代码", "在类定义时写入路由与注入元数据", "加密响应", "生成锁文件"], 1,
         "容器启动时读取这些元数据构建路由与依赖图。"),
    ],
    pr=("示例中把 Repo 替换成 fake 后 Controller 会？", ["报错", "返回 fake 的数据，代码不变", "仍返回 Ada", "需要重新编译"], 1,
        "返回 fake 的数据，代码不变", "Controller 只依赖 Repository 的接口，不关心具体实现。"),
    f=("constructor(private readonly ___: UserService) {}", ["service"], "声明该类需要的依赖。",
       "容器读到构造参数类型后，会解析对应 Provider 并注入实例。"),
    e=[
        ("基础：加一个 Guard", "用原生函数模拟鉴权守卫：在 handler 前检查 token，失败直接返回 401。", ["守卫是可组合的横切逻辑", "与业务解耦"], "const guard = (ctx) => ctx.headers.authorization ? true : 401", "把它抽成独立层，Controller 就只处理业务。"),
        ("进阶：写可替换 Repository 的测试", "给 Service 注入内存 Repository，测试查询逻辑而不启动服务器或数据库。", ["依赖通过构造函数传入", "断言行为而非实现"], "const svc = new Service({ find: async id => ({ id }) })", "这正是 DI 在测试里兑现价值的地方。"),
    ],
    c4=["Nest = Module 组织边界 + Controller 处理 HTTP + Provider 承载逻辑", "DI 把依赖构造移到容器，实现可替换", "装饰器写入元数据，容器启动时构建路由与依赖图", "业务逻辑下沉到 Provider，测试可注入内存实现"],
    sm="三种设计哲学都看过了，下一讲补上约定式框架与边缘运行时。",
)

C[78] = dict(
    o="Egg 用约定式目录与插件机制降低团队协作成本，Hono 则面向边缘运行时与 Web 标准 API。把它们放在一起看，能更清楚地回答「框架到底在替谁做取舍」。",
    l="为什么 Egg 不需要你写一堆 app.use？为什么 Hono 能在 Cloudflare Workers 上跑，而 Express 不能直接用？约定与灵活之间的代价是什么？",
    s=[
        ("约定式与插件", "Egg 按目录加载 router/controller/service/config，内置对象（app/ctx/service）随生命周期注入，插件通过统一配置启用。收益是团队结构一致、上手成本低；代价是目录与命名必须遵守约定，定制要沿框架提供的扩展点走。"),
        ("边缘运行时", "Hono 基于 Web 标准的 Request/Response 与 fetch 事件模型，不依赖 node: 内置模块，因此能跑在 Workers、Deno、Bun 与 Node 上。代价是文件、流、进程等 Node 能力不可用，需要按运行时适配。"),
    ],
    c=("对比 Node API 与 Web 标准 API", r"""// Egg 约定：目录即结构（示意）
const eggLayout = [
  'app/router.js -> 声明 URL 到 controller 的映射',
  'app/controller/user.js -> 处理请求与响应',
  'app/service/user.js -> 业务逻辑，可被复用',
  'config/config.default.js -> 配置与插件开关',
]
console.log('Egg 约定式目录:')
for (const line of eggLayout) console.log(' -', line)

// Hono 风格：基于 Web 标准的 Request/Response
const handler = async (request) => {
  const url = new URL(request.url)
  const name = url.searchParams.get('name') ?? 'world'
  return new Response(JSON.stringify({ message: 'hi ' + name }), {
    status: 200, headers: { 'content-type': 'application/json' },
  })
}
const res = await handler(new Request('http://x/hello?name=Node'))
console.log('Web 标准响应:', res.status, await res.text())
console.log('Node 专有 API（fs/net/process）在边缘运行时不可用')""", "Egg 约定式目录:\n - app/router.js -> 声明 URL 到 controller 的映射\n - app/controller/user.js -> 处理请求与响应\n - app/service/user.js -> 业务逻辑，可被复用\n - config/config.default.js -> 配置与插件开关\nWeb 标准响应: 200 {\"message\":\"hi Node\"}\nNode 专有 API（fs/net/process）在边缘运行时不可用"),
    t=[("运行时能力对照", ["能力", "Node.js", "边缘运行时"], [
        ["文件与进程", "fs / child_process / process", "不可用"],
        ["HTTP 接口", "IncomingMessage / ServerResponse", "Request / Response"],
        ["流", "node:stream", "Web Streams"],
        ["包生态", "npm 全量", "受运行时限制"],
    ])],
    p="框架的差异往往来自目标运行时：Egg 假定有完整的 Node 进程与文件系统，才能做约定式加载与插件；Hono 假定只有 Web 标准 API，才能一份代码跨多个边缘平台。选框架前先确定运行时边界，比比较语法更重要。",
    pf=[
        ("在边缘运行时里 import node:fs", "打包或运行直接失败", "改用 Web API 或平台提供的 KV/存储"),
        ("把 Egg 约定当成限制随意绕过", "团队结构不一致，插件生态失效", "沿框架扩展点定制"),
        ("同一份代码假设所有运行时能力一致", "迁移时才暴露依赖", "把运行时相关能力隔离到适配层"),
    ],
    q=[
        ("Hono 能跨运行时的主要原因是？", ["性能极高", "基于 Web 标准 Request/Response，不依赖 node: 模块", "自带数据库", "使用 CommonJS"], 1,
         "能力边界来自标准 API，而不是 Node 专有接口。"),
        ("约定式框架的主要收益是？", ["灵活定制", "团队结构一致，减少重复决策", "更小的包体积", "免测试"], 1,
         "代价是必须遵守目录与命名约定。"),
    ],
    pr=("示例中 handler 收到 ?name=Node 返回？", ["hi world", "hi Node", "404", "报错"], 1,
        "hi Node", "URLSearchParams 读到 name，拼进响应 JSON。"),
    f=("return new ___(JSON.stringify(data), { status: 200 })", ["Response"], "边缘运行时里的标准响应对象。",
       "它与 Node 的 ServerResponse 不是同一套接口，代码不能混用。"),
    e=[
        ("基础：把 Node handler 改成 Web 标准", "把第 072 讲的一个 GET 路由改写成 (Request) => Response，列出需要替换的 API。", ["req.url → Request.url", "res.end → new Response"], "const res = new Response('ok', { status: 200 })", "列出替换清单，是评估迁移成本的第一步。"),
        ("进阶：做运行时能力探测", "写一段代码判断当前环境是否支持 node:fs、process 与 Web Streams，并输出可运行的能力矩阵。", ["用动态 import + try/catch", "不要静态 import 不可用模块"], "try { await import('node:fs'); hasFs = true } catch {}", "能力探测比假设运行时更可靠，适合多目标构建的库。"),
    ],
    c4=["Egg 用约定目录与插件换团队一致性，定制要走扩展点", "Hono 基于 Web 标准 API，可跨 Node/Deno/Bun/Workers", "文件系统、进程与 node: 模块是边缘运行时的硬边界", "先确定运行时能力，再选框架，而不是反过来"],
    sm="框架横向对照结束，下一讲把 API 契约本身设计好：RESTful、幂等与 OpenAPI。",
)

C[79] = dict(
    o="接口设计不是给 URL 起名字，而是定义资源、状态、错误与幂等语义，并把它们写成机器可读的契约。这一讲把 RESTful 设计、幂等键与 OpenAPI 串成一套能驱动测试与文档的做法。",
    l="为什么 PUT 与 POST 的语义不能互换？为什么支付接口必须带幂等键？为什么手写文档总会和代码漂移？",
    s=[
        ("资源与状态码", "URL 描述资源（复数名词）、HTTP 方法描述操作：GET 读、POST 创建、PUT 全量替换、PATCH 部分更新、DELETE 删除。状态码要落在正确语义上：200/201/204、400/401/403/404/409/422/429/5xx，错误体用统一结构。"),
        ("幂等与契约", "GET/PUT/DELETE 应天然幂等；POST 不幂等，重试可能重复创建，因此用 Idempotency-Key 在服务端去重并缓存首次结果。OpenAPI 把路径、参数、schema、响应与错误写成一份 YAML/JSON，用来生成文档、客户端与契约测试。"),
    ],
    c=("幂等键去重的最小实现", r"""const seen = new Map()

function createOrder(body, key) {
  if (key) {
    const prior = seen.get(key)
    if (prior) return { ...prior, replayed: true }
  }
  const order = { id: seen.size + 1, ...body, status: 'created' }
  if (key) seen.set(key, order)
  return { ...order, replayed: false }
}

console.log('首次:', JSON.stringify(createOrder({ sku: 'A', qty: 1 }, 'k-1')))
console.log('重试:', JSON.stringify(createOrder({ sku: 'A', qty: 1 }, 'k-1')))
console.log('不同键:', JSON.stringify(createOrder({ sku: 'A', qty: 1 }, 'k-2')))

const openapi = {
  openapi: '3.0.3',
  paths: { '/orders': { post: { requestBody: { required: true }, responses: { 201: { description: 'created' }, 409: { description: 'conflict' } } } } },
}
console.log('契约片段:', JSON.stringify(openapi.paths['/orders'].post.responses))""", "首次: {\"id\":1,\"sku\":\"A\",\"qty\":1,\"status\":\"created\",\"replayed\":false}\n重试: {\"id\":1,\"sku\":\"A\",\"qty\":1,\"status\":\"created\",\"replayed\":true}\n不同键: {\"id\":2,\"sku\":\"A\",\"qty\":1,\"status\":\"created\",\"replayed\":false}\n契约片段: {\"201\":{\"description\":\"created\"},\"409\":{\"description\":\"conflict\"}}"),
    t=[("方法与幂等", ["方法", "语义", "幂等"], [
        ["GET", "读取", "是"],
        ["POST", "创建/触发", "否，需幂等键"],
        ["PUT", "全量替换", "是"],
        ["PATCH", "部分更新", "视实现"],
        ["DELETE", "删除", "是"],
    ])],
    p="幂等不是「结果相同」这么简单：它要求重复请求不产生额外副作用，并且最好返回首次结果，这样客户端超时重试才安全。契约（OpenAPI）则把「双方对接口的约定」从人脑和文档搬进机器可读文件，测试、mock、SDK 才能自动派生。",
    pf=[
        ("用 POST 承载所有操作", "语义丢失，缓存与重试都难做", "按资源与方法建模"),
        ("幂等键只在客户端生成不落库", "进程重启后去重失效", "服务端持久化键与首次结果"),
        ("文档手写不进 CI", "必然与实现漂移", "契约驱动生成与测试"),
    ],
    q=[
        ("POST 创建订单超时重试，避免重复下单靠？", ["缩短超时", "服务端按 Idempotency-Key 去重并缓存结果", "客户端不重试", "改用 GET"], 1,
         "幂等键必须由服务端持久化，才能跨进程与重启生效。"),
        ("OpenAPI 的核心价值是？", ["美化文档", "把接口契约变成机器可读，驱动文档/SDK/测试", "压缩响应", "替代鉴权"], 1,
         "契约是单一数据源，避免文档与实现漂移。"),
    ],
    pr=("示例中同一个幂等键第二次调用返回？", ["新建订单", "首次结果且 replayed=true", "409", "报错"], 1,
        "首次结果且 replayed=true", "服务端命中已记录的键，不再产生新副作用。"),
    f=("请求头 ___: <客户端生成的唯一键>", ["Idempotency-Key"], "让非幂等的 POST 具备可重试性。",
       "键要由客户端在发起业务动作前生成，服务端负责持久化与结果复用。"),
    e=[
        ("基础：给接口写 OpenAPI", "为 /orders 的创建与查询写完整契约，包含参数、请求体、成功与错误响应。", ["错误响应也要写", "用 $ref 复用 schema"], "paths:\n  /orders:\n    post:\n      responses:\n        201: ...", "契约覆盖错误路径，客户端才知道怎么处理失败。"),
        ("进阶：实现持久化幂等", "把 seen Map 换成数据库唯一索引 + 结果缓存，说明并发下如何避免竞态。", ["唯一索引兜底", "冲突时返回首次结果"], "CREATE UNIQUE INDEX ON idempotency(key)", "内存 Map 只在单进程有效，生产必须靠数据库约束。"),
    ],
    c4=["URL 描述资源、方法描述操作，状态码要落在正确语义上", "POST 重试靠服务端持久化的 Idempotency-Key", "OpenAPI 是机器可读契约，驱动文档、SDK 与契约测试", "契约要覆盖错误响应，别只写成功路径"],
    sm="契约设计好了，下一讲解决「谁在调用」：Session、JWT 与 OAuth2。",
)

C[80] = dict(
    o="认证回答「你是谁」，授权回答「你能做什么」。这一讲把 Session、JWT、OAuth2 三种方案的信任模型讲清，并给出令牌校验里最常见的几个致命误用。",
    l="为什么把 JWT 存在 localStorage 有风险？为什么服务端必须校验签名、过期与签发者？为什么「注销」对无状态令牌不天然成立？",
    s=[
        ("三种信任模型", "Session 把状态放服务端、Cookie 只带一个 id，天然可撤销但需共享存储；JWT 把声明签名后交给客户端，服务端无状态、易横向扩展，但撤销与权限变更麻烦；OAuth2 解决的是「第三方在用户授权下访问资源」，不要把它当成登录协议本身。"),
        ("校验清单与存储", "验签名（算法固定、拒绝 none）、exp/nbf、iss/aud，密钥要轮换；访问令牌短寿命、刷新令牌长寿命且可撤销。浏览器侧优先 HttpOnly + Secure + SameSite Cookie，避免 XSS 直接读到令牌。"),
    ],
    c=("签名、过期与签发者校验", r"""import { createHmac, timingSafeEqual } from 'node:crypto'

const secret = 'demo-secret'
const b64 = o => Buffer.from(JSON.stringify(o)).toString('base64url')
function sign(payload) {
  const head = b64({ alg: 'HS256', typ: 'JWT' })
  const body = b64(payload)
  const sig = createHmac('sha256', secret).update(head + '.' + body).digest('base64url')
  return `${head}.${body}.${sig}`
}
function verify(token, { issuer = 'demo', now = Date.now() / 1000 } = {}) {
  const [h, p, s] = token.split('.')
  const meta = JSON.parse(Buffer.from(h, 'base64url').toString())
  if (meta.alg !== 'HS256') throw new Error('算法不被允许')
  const expected = createHmac('sha256', secret).update(h + '.' + p).digest()
  if (!timingSafeEqual(expected, Buffer.from(s, 'base64url'))) throw new Error('签名不符')
  const claims = JSON.parse(Buffer.from(p, 'base64url').toString())
  if (claims.iss !== issuer) throw new Error('签发者不符')
  if (claims.exp <= now) throw new Error('已过期')
  return claims
}
const now = Math.floor(Date.now() / 1000)
const token = sign({ sub: 'u1', iss: 'demo', exp: now + 60, role: 'user' })
console.log('校验通过:', JSON.stringify(verify(token)))
console.log('过期令牌:', (() => { try { verify(sign({ sub:'u1', iss:'demo', exp: now - 1 })); return '通过' } catch (e) { return e.message } })())
console.log('提示：生产用成熟库，且始终用 timingSafeEqual 比较签名')""", "校验通过: {\"sub\":\"u1\",\"iss\":\"demo\",\"exp\":...,\"role\":\"user\"}\n过期令牌: 已过期\n提示：生产用成熟库，且始终用 timingSafeEqual 比较签名"),
    t=[("方案对照", ["方案", "状态", "撤销", "适用"], [
        ["Session", "服务端", "容易", "传统 Web、需要即时下线"],
        ["JWT", "客户端", "需黑名单/短过期", "微服务、无状态 API"],
        ["OAuth2", "授权服务器", "令牌可撤销", "第三方授权与 SSO"],
    ])],
    p="JWT 的安全性完全依赖「服务端真的验签并核对声明」。只 base64 解码就信任 payload、接受客户端指定的 alg、或不校验 aud，都等于把身份交给调用方自报。签名比较必须用恒定时间函数，避免计时侧信道。",
    pf=[
        ("不校验 alg 或允许 none", "攻击者可伪造令牌", "服务端固定允许的算法白名单"),
        ("令牌长期有效且无刷新机制", "泄漏后长期可用", "短过期 + 可撤销刷新令牌"),
        ("把 JWT 放 localStorage", "XSS 可直接读取", "优先 HttpOnly + SameSite Cookie"),
    ],
    q=[
        ("JWT 相比 Session 最主要的取舍是？", ["一定更安全", "服务端无状态易扩展，但撤销与权限变更更麻烦", "体积更小", "不需要 HTTPS"], 1,
         "无状态是优势也是代价，需要黑名单或短过期补偿。"),
        ("校验 JWT 时必须检查？", ["只要能 base64 解码", "签名、exp、iss/aud 与算法白名单", "只要长度", "只要 sub"], 1,
         "少一项都可能让伪造或过期令牌被接受。"),
    ],
    pr=("示例中 exp 为 now-1 的令牌会？", ["校验通过", "抛「已过期」", "被自动续期", "返回 undefined"], 1,
        "抛「已过期」", "verify 在签名通过之后仍会核对 exp 与 iss。"),
    f=("if (!___(expected, actualSig)) throw new Error('签名不符')", ["timingSafeEqual"], "用恒定时间比较签名。",
       "普通 === 的比较时间随首个不同字节变化，可能被计时攻击利用。"),
    e=[
        ("基础：补 aud 与算法白名单", "给 verify 增加 audience 校验与 alg 白名单，写出针对 alg=none 的拒绝用例。", ["白名单写在服务端", "不要信任 header"], "if (!['HS256','RS256'].includes(meta.alg)) throw new Error('bad alg')", "算法来自令牌头，属于不可信输入，必须由服务端限定。"),
        ("进阶：实现可撤销令牌", "给 JWT 加 jti 与短过期，用 Redis 黑名单实现即时注销，并说明存储成本。", ["黑名单只保留到 exp 为止", "刷新令牌单独撤销"], "await redis.set(`revoked:${jti}`, '1', { EX: ttl })", "黑名单把无状态方案拉回一点状态，换取可撤销性。"),
    ],
    c4=["认证与授权是两件事，JWT 只解决前者的一部分", "Session 易撤销、JWT 易扩展、OAuth2 管第三方授权", "必须验签名、alg 白名单、exp/nbf、iss/aud", "短过期 + 可撤销刷新令牌 + HttpOnly Cookie 是浏览器侧默认组合"],
    sm="鉴权闭环完成，下一讲处理实时通信：WebSocket、SSE 与长轮询。",
)
