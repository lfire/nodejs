/**
 * 第 127 讲 · 实战二：原生 Node 构建 Web 服务器
 * 课程页：/projects/native-http
 * 运行：node examples/lessons/127-native-http.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：原生服务器的最小分层 =====
import http from 'node:http'
import { writeFile } from 'node:fs/promises'

const routes = new Map()
function route(method, path, fn) { routes.set(`${method} ${path}`, fn) }
route('GET', '/health', async () => ({ status: 200, body: { ok: true } }))
route('POST', '/echo', async (ctx) => ({ status: 200, body: { received: ctx.body } }))
route('GET', '/', async () => ({ status: 200, body: { name: 'native-http', version: 1 } }))

async function readBody(req, max = 1024) {
  let size = 0
  const chunks = []
  for await (const c of req) {
    size += c.length
    if (size > max) { req.destroy(); throw Object.assign(new Error('too large'), { status: 413 }) }
    chunks.push(c)
  }
  return Buffer.concat(chunks).toString('utf8')
}
const server = http.createServer(async (req, res) => {
  try {
    const path = new URL(req.url, 'http://localhost').pathname
    const fn = routes.get(`${req.method} ${path}`)
    if (!fn) { res.writeHead(404); return res.end('not found') }
    const body = req.method === 'POST' ? await readBody(req) : ''
    const out = await fn({ path, body })
    res.writeHead(out.status, { 'content-type': 'application/json' })
    res.end(JSON.stringify(out.body))
  } catch (e) {
    res.writeHead(e.status ?? 500, { 'content-type': 'application/json' })
    res.end(JSON.stringify({ error: e.message }))
  }
})
await new Promise(r => server.listen(0, '127.0.0.1', r))
const base = `http://127.0.0.1:${server.address().port}`
for (const path of ['/', '/health', '/missing']) {
  const r = await fetch(base + path)
  console.log(path, r.status, (await r.text()).slice(0, 40))
}
server.close()
console.log('分层: server / router / body / static / handlers')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// / 200 {"name":"native-http","version":1}
// /health 200 {"ok":true}
// /missing 404 not found
// 分层: server / router / body / static / handlers
