/**
 * 第 074 讲 · Express：中间件链与路由分层
 * 课程页：/web/express
 * 运行：node examples/lessons/074-express.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用原生 API 模拟中间件链 =====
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

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 正常: {"log":["trace"],"body":"a","status":200,"result":"ok:a"}
// 缺 body: {"log":["trace"],"status":400,"result":"missing body"}
// Express 里中间件的顺序: 日志 -> 解析 -> 鉴权 -> 路由 -> 错误处理
