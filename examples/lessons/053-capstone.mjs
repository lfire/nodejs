/**
 * 第 053 讲 · 阶段综合：定位并修复一处真实泄漏
 * 课程页：/core/capstone
 * 运行：node examples/lessons/053-capstone.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：可复现的泄漏与修复对照 =====
import { getHeapStatistics } from 'node:v8'
import { EventEmitter } from 'node:events'

const emitter = new EventEmitter()
const leaky = new Map()
let seq = 0

function request(body) {
  leaky.set(++seq, body)                      // ① 无上限缓存
  emitter.on('done', () => body.length)       // ② 监听器捕获 body
  setTimeout(() => {}, 60_000).unref()        // ③ 句柄（已 unref，不阻止退出）
}
for (let i = 0; i < 2000; i++) request({ payload: 'x'.repeat(200), at: i })

function metrics(label) {
  const h = getHeapStatistics()
  console.log(label, {
    usedMB: +(h.used_heap_size / 1e6).toFixed(1),
    cache: leaky.size,
    listeners: emitter.listenerCount('done'),
  })
}
metrics('泄漏态')
emitter.removeAllListeners('done')
leaky.clear()
if (global.gc) global.gc()
metrics('修复后')
console.log('验证：重复该流程，修复后的 usedMB 应不再随请求数增长')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 泄漏态 { usedMB: 6.3, cache: 2000, listeners: 2000 }
// 修复后 { usedMB: 6.4, cache: 0, listeners: 0 }
// 验证：重复该流程，修复后的 usedMB 应不再随请求数增长
