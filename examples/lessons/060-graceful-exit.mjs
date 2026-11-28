/**
 * 第 060 讲 · 优雅退出：信号、连接排空与 SIGTERM
 * 课程页：/concurrency/graceful-exit
 * 运行：node examples/lessons/060-graceful-exit.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：一次完整的优雅退出 =====
import http from 'node:http'

let ready = true
const server = http.createServer(async (_req, res) => {
  if (!ready) { res.writeHead(503); return res.end('draining') }
  await new Promise(r => setTimeout(r, 20))   // 模拟在途请求
  res.end('ok')
})
await new Promise(r => server.listen(0, '127.0.0.1', r))

async function shutdown(signal) {
  ready = false                               // ① 摘流
  console.log('收到', signal, '就绪状态:', ready)
  const force = setTimeout(() => {
    console.log('清理超时，强制退出'); process.exit(1)
  }, 3000)
  force.unref()
  await new Promise(r => server.close(r))     // ② 等在途完成
  clearTimeout(force)                         // ③ 资源清理已完成
  console.log('连接已排空，进程自然退出')
}
process.on('SIGTERM', shutdown)
console.log('服务器已启动；示例将在 100ms 后自动发送 SIGTERM 演示退出流程')
setTimeout(() => process.kill(process.pid, 'SIGTERM'), 100)

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 服务器已启动；示例将在 100ms 后自动发送 SIGTERM 演示退出流程
// 收到 SIGTERM 就绪状态: false
// 连接已排空，进程自然退出
