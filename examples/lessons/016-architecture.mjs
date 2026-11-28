/**
 * 第 016 讲 · Node.js 架构总览：V8 / libuv / 标准库
 * 课程页：/runtime/architecture
 * 运行：node examples/lessons/016-architecture.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：测量一次事件循环延迟，定位阻塞层 =====
import { performance } from 'node:perf_hooks'
import { monitorEventLoopDelay } from 'node:perf_hooks'

const h = monitorEventLoopDelay({ resolution: 10 })
h.enable()

function busy(ms) {
  const end = performance.now() + ms
  while (performance.now() < end) { /* 占用主线程 */ }
}
// 刚 enable 时直方图还没有样本，mean 会是 NaN；先让事件循环跑几轮再取基线
await new Promise(r => setTimeout(r, 30))
console.log('基线延迟(ms):', +((h.mean / 1e6).toFixed(2)))
busy(40)
setTimeout(() => {
  console.log('忙等后 P99(ms):', +((h.percentile(99) / 1e6).toFixed(2)))
  h.disable()
}, 80)

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 基线延迟(ms): 0.00
// 忙等后 P99(ms): 约 40.00（具体数值随机器负载变化）
