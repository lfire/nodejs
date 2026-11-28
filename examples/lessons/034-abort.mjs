/**
 * 第 034 讲 · AbortController / AbortSignal 与可取消任务
 * 课程页：/async/abort
 * 运行：node examples/lessons/034-abort.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：把取消贯穿到多个 API =====
import { setTimeout as sleep } from 'node:timers/promises'

const controller = new AbortController()
const { signal } = controller

async function job(label) {
  try {
    await sleep(100, label, { signal })
    console.log(label, '正常完成')
  } catch (e) {
    console.log(label, '被取消:', e.name)
  }
}
const jobs = [job('A'), job('B')]
setTimeout(() => controller.abort(), 10)
await Promise.all(jobs)

console.log('signal.aborted:', signal.aborted)
console.log('reason:', signal.reason?.name)

const timeout = AbortSignal.timeout(20)
try { await sleep(100, 'x', { signal: timeout }) }
catch (e) { console.log('超时信号:', e.name) }

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// A 被取消: AbortError
// B 被取消: AbortError
// signal.aborted: true
// reason: AbortError
// 超时信号: AbortError
