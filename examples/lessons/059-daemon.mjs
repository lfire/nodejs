/**
 * 第 059 讲 · 进程守护、PM2 与崩溃重启策略
 * 课程页：/concurrency/daemon
 * 运行：node examples/lessons/059-daemon.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：带限频的重启守护 =====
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

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 守护策略: { MAX: 3, WINDOW: 10000, restarts: 0 }
// 真实项目用 PM2 / systemd / K8s 承担这一层
// 健康检查应基于业务可用性，而不只是进程存在
