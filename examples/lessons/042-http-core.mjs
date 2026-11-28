/**
 * 第 042 讲 · 原生 http / http2 与分块传输
 * 课程页：/stream/http-core
 * 运行：node examples/lessons/042-http-core.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：原生服务器处理流式请求与分块响应 =====
import http from 'node:http'

const server = http.createServer(async (req, res) => {
  if (req.method === 'POST') {
    let size = 0
    for await (const chunk of req) size += chunk.length
    res.writeHead(200, { 'content-type': 'application/json' })
    res.end(JSON.stringify({ method: req.method, size, url: req.url }))
    return
  }
  res.writeHead(200, { 'content-type': 'text/plain; charset=utf-8' })
  res.write('第一段\n')
  res.write('第二段\n')
  res.end('结束\n')
  console.log('是否使用分块传输:', res.getHeader('transfer-encoding') || '(由 Node 自动处理)')
})

await new Promise(r => server.listen(0, '127.0.0.1', r))
const { port } = server.address()
const get = await fetch(`http://127.0.0.1:${port}/stream`)
console.log('GET:', JSON.stringify(await get.text()))
const post = await fetch(`http://127.0.0.1:${port}/upload`, { method: 'POST', body: 'hello' })
console.log('POST:', await post.json())
server.close()

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 是否使用分块传输: (由 Node 自动处理)
// GET: "第一段\n第二段\n结束\n"
// POST: { method: 'POST', size: 5, url: '/upload' }
