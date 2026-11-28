/**
 * 第 128 讲 · 实战三：Express 重构与用户系统
 * 课程页：/projects/express-refactor
 * 运行：node examples/lessons/128-express-refactor.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：重构后的分层与契约等价性 =====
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

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// GET /health -> 200 {"ok":true}
// POST /users -> 200 {"id":1,"name":"Ada"}
// GET /x -> 404 {"error":"not found"}
// 注意：中间件顺序 = 日志 -> 体积 -> 解析 -> 路由 -> 错误处理
