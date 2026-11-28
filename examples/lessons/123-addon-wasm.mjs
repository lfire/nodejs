/**
 * 第 123 讲 · 原生插件、N-API 与 WASM 插件沙箱
 * 课程页：/advanced/addon-wasm
 * 运行：node examples/lessons/123-addon-wasm.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：一份可执行的选型评分表 =====
const options = [
  { name: '纯 JS + worker', perf: 3, isolation: 4, portable: 5, ops: 5 },
  { name: 'WASM 模块',      perf: 4, isolation: 5, portable: 4, ops: 3 },
  { name: 'N-API 插件',     perf: 5, isolation: 1, portable: 2, ops: 2 },
  { name: '换运行时',       perf: 4, isolation: 3, portable: 2, ops: 2 },
]
const weights = { perf: 0.3, isolation: 0.25, portable: 0.25, ops: 0.2 }
console.log('方案 / 加权得分（满分 5）')
for (const o of options) {
  const score = Object.entries(weights).reduce((s, [k, w]) => s + o[k] * w, 0)
  console.log(` ${o.name.padEnd(14)} ${score.toFixed(2)}`)
}
console.log('评分只是结构化讨论的起点，必须用真实负载基准验证')
console.log('迁移检查: 依赖兼容 -> 测试覆盖 -> 可观测 -> 回滚方案')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 方案 / 加权得分（满分 5）
//  纯 JS + worker  4.15
//  WASM 模块        4.05
//  N-API 插件       2.65
//  换运行时         2.85
// 评分只是结构化讨论的起点，必须用真实负载基准验证
// 迁移检查: 依赖兼容 -> 测试覆盖 -> 可观测 -> 回滚方案
