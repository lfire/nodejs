/**
 * 专题：五大框架对照重构
 * 课程页：/topics/framework-compare
 * 运行：node examples/topics/framework-compare.mjs
 */

// 取自第 074 讲的最小示例，其余片段见专题页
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
