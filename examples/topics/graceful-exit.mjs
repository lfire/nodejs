/**
 * 专题：优雅退出与发布策略
 * 课程页：/topics/graceful-exit
 * 运行：node examples/topics/graceful-exit.mjs
 */

// 取自第 059 讲的最小示例，其余片段见专题页
import { fork } from 'node:child_process'
import { fileURLToPath } from 'node:url'

const MAX = 3, WINDOW = 10_000
const history = []
let running = true, restarts = 0

function allowRestart() {
  const now = Date.now()
  while (history.length && now - history[0] > WINDOW) history.shift()
  if (history.length >= MAX) return false
  history.push(now)
  return true
}
function start() {
  const child = fork(fileURLToPath(new URL(import.meta.url)), [], { stdio: 'ignore' })
  child.on('exit', (code, signal) => {
    if (!running || code === 0) return
    if (!allowRestart()) { console.log('重启过频，停止拉起并告警'); return }
    console.log('异常退出，准备重启:', { code, signal, n: ++restarts })
    start()
  })
}
console.log('守护策略:', { MAX, WINDOW, restarts })
console.log('真实项目用 PM2 / systemd / K8s 承担这一层')
console.log('健康检查应基于业务可用性，而不只是进程存在')
running = false
