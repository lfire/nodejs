/**
 * 第 073 讲 · 请求体解析、上传与内容协商
 * 课程页：/web/body-parse
 * 运行：node examples/lessons/073-body-parse.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：带体积上限的请求体解析 =====
import http from 'node:http'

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
server.close()

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// JSON: {"received":{"a":1}}
// 表单: {"received":{"a":"1","b":"2"}}
