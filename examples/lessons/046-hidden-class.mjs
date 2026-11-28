/**
 * 第 046 讲 · 隐藏类、内联缓存与可优化写法
 * 课程页：/core/hidden-class
 * 运行：node examples/lessons/046-hidden-class.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：形状稳定与否的耗时对比 =====
import { performance } from 'node:perf_hooks'

const N = 1e6
const stable = Array.from({ length: N }, (_, i) => ({ a: i, b: i + 1, c: 0 }))
const mixed = Array.from({ length: N }, (_, i) => i % 2 ? { a: i, b: i + 1 } : { b: i + 1, a: i })

function sum(list) {
  let s = 0
  for (const o of list) s += o.a + o.b
  return s
}
function bench(label, fn) {
  const t = performance.now(); const v = fn()
  console.log(label, +(performance.now() - t).toFixed(1), 'ms', v > 0)
}
bench('形状单一', () => sum(stable))
bench('两种形状交错', () => sum(mixed))

const deleted = stable.slice(0, 1000)
for (const o of deleted) delete o.c    // 触发隐藏类转换
console.log('delete 后属性数:', Object.keys(deleted[0]).length)

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 形状单一 <约 5–15 ms> true
// 两种形状交错 <略慢，数值随机器变化> true
// delete 后属性数: 2
