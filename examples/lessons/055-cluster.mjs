/**
 * 第 055 讲 · cluster 主从模型、端口共享与 sticky session
 * 课程页：/concurrency/cluster
 * 运行：node examples/lessons/055-cluster.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：观察 cluster 主从与句柄分发 =====
import cluster from 'node:cluster'
import { availableParallelism } from 'node:os'
import http from 'node:http'

if (cluster.isPrimary) {
  console.log('主进程 pid:', process.pid, 'CPU 数:', availableParallelism())
  const workers = []
  for (let i = 0; i < 2; i++) workers.push(cluster.fork({ WORKER_ID: String(i) }))
  let ready = 0
  for (const w of workers) w.on('listening', () => {
    if (++ready === workers.length) {
      console.log('全部 worker 就绪，共享同一监听端口')
      for (const w2 of workers) w2.send('shutdown')
    }
  })
  cluster.on('exit', (w, code) => console.log('worker 退出:', w.process.pid, code))
} else {
  const id = process.env.WORKER_ID
  const server = http.createServer((_req, res) => res.end('from ' + id))
  server.listen(0, '127.0.0.1', () => process.send?.('listening'))
  process.on('message', m => { if (m === 'shutdown') { server.close(); process.exit(0) } })
}

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 主进程 pid: <pid> CPU 数: <核数>
// 全部 worker 就绪，共享同一监听端口
// worker 退出: <pid> 0
// worker 退出: <pid> 0
