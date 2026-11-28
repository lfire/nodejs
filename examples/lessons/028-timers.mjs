/**
 * 第 028 讲 · setTimeout / setInterval / setImmediate 的真实语义
 * 课程页：/async/timers
 * 运行：node examples/lessons/028-timers.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：测量漂移并验证 unref =====
import { setTimeout as sleep } from 'node:timers/promises'
import { performance } from 'node:perf_hooks'

const t0 = performance.now()
await sleep(30)
console.log('实际等待(ms):', +(performance.now() - t0).toFixed(1), '（>= 30，受调度影响）')

// 递归 setTimeout 按实际结束时间排下一次，避免 setInterval 的堆积
const abort = new AbortController()
let rounds = 0
function schedule() {
  const timer = setTimeout(() => {
    console.log('第', ++rounds, '轮')
    if (rounds < 3) schedule()
    else abort.abort()          // 三轮打完再取消长睡眠，输出不受机器负载影响
  }, 10)
  timer.unref()
}
schedule()

try {
  await sleep(1000, 'done', { signal: abort.signal })
} catch (e) {
  console.log('被取消:', e.name)
}

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 实际等待(ms): 约 30.5（>= 30）
// 第 1 轮
// 第 2 轮
// 第 3 轮
// 被取消: AbortError
