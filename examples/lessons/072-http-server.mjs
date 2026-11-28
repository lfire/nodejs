/**
 * 第 072 讲 · 原生 http 服务器：请求、路由与响应
 * 课程页：/web/http-server
 * 运行：node examples/lessons/072-http-server.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：原生路由、方法与错误边界 =====
import http from 'node:http'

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
server.close()

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// GET /: home
// GET /health: {"ok":true}
// DELETE /: 405
