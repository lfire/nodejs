/**
 * 第 081 讲 · WebSocket / SSE / 长轮询与实时推送
 * 课程页：/web/realtime
 * 运行：node examples/lessons/081-realtime.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用原生 HTTP 实现 SSE 推送 =====
import http from 'node:http'

const server = http.createServer((req, res) => {
  if (req.url !== '/events') { res.writeHead(404); return res.end() }
  res.writeHead(200, {
    'content-type': 'text/event-stream',
    'cache-control': 'no-cache, no-transform',
    connection: 'keep-alive',
  })
  let i = 0
  const timer = setInterval(() => {
    res.write(`id: ${++i}\nevent: tick\ndata: ${JSON.stringify({ at: i })}\n\n`)
  }, 20)
  req.on('close', () => { clearInterval(timer); console.log('客户端断开，已清理') })
})
await new Promise(r => server.listen(0, '127.0.0.1', r))
const url = `http://127.0.0.1:${server.address().port}/events`

const controller = new AbortController()
const resp = await fetch(url, { signal: controller.signal })
const reader = resp.body.getReader()
const decoder = new TextDecoder()
let text = ''
for (let k = 0; k < 3; k++) {
  const { value } = await reader.read()
  text += decoder.decode(value, { stream: true })
}
controller.abort()
server.close()
console.log('收到事件片段:', text.trim().split('\n').slice(0, 3).join(' | '))
console.log('SSE 自带 Last-Event-ID 续传，WebSocket 需要自己实现心跳与重连')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 收到事件片段: id: 1 | event: tick | data: {"at":1}
// SSE 自带 Last-Event-ID 续传，WebSocket 需要自己实现心跳与重连
// 客户端断开，已清理
