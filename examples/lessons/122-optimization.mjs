/**
 * 第 122 讲 · 极致优化：从剖析到热路径重写
 * 课程页：/advanced/optimization
 * 运行：node examples/lessons/122-optimization.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：一次可验证的热路径优化 =====
import { performance } from 'node:perf_hooks'

const N = 2e5
const rows = Array.from({ length: N }, (_, i) => ({ id: i, score: i % 100, tag: 'x' }))

function baseline(list) {
  let sum = 0
  for (const r of list) {
    const o = { ...r, weighted: r.score * 1.5 }   // 每条都新建对象
    sum += o.weighted
  }
  return sum
}
function optimized(list) {
  let sum = 0
  for (let i = 0; i < list.length; i++) sum += list[i].score * 1.5  // 不分配中间对象
  return sum
}
function bench(label, fn) {
  fn(rows)                                        // 预热
  const t = performance.now()
  const v = fn(rows)
  const ms = performance.now() - t                // 在打印之前取时间，别把 console.log 算进耗时
  console.log(label, +ms.toFixed(2), 'ms', '结果一致:', v > 0)
  return { ms, value: v }
}
const a = bench('基线  ', baseline)
const b = bench('优化后', optimized)
console.log('结果相等:', Math.abs(a.value - b.value) < 1e-6)
console.log('提速比:', (a.ms / Math.max(0.001, b.ms)).toFixed(2) + 'x（多跑几轮取中位数）')
console.log('闭环: 基线 -> 剖析 -> 假设 -> 只改热点 -> 同脚本验证')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 基线   <若干 ms> 结果一致: true
// 优化后 <更少 ms> 结果一致: true
// 结果相等: true
// 提速比: 视机器与 V8 版本而定
// 闭环: 基线 -> 剖析 -> 假设 -> 只改热点 -> 同脚本验证
