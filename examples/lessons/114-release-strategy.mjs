/**
 * 第 114 讲 · 金丝雀 / 蓝绿 / 滚动与灰度回滚
 * 课程页：/deploy/release-strategy
 * 运行：node examples/lessons/114-release-strategy.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：金丝雀流量与自动回滚判定 =====
const versions = { v1: '稳定版', v2: '候选版' }
let canaryPercent = 1
const metrics = { v1: { err: 0.002, p99: 120 }, v2: { err: 0.002, p99: 125 } }

function route(i) { return i % 100 < canaryPercent ? 'v2' : 'v1' }
function shouldRollback() {
  const m = metrics.v2
  return m.err > 0.01 || m.p99 > 300
}
function step() {
  if (shouldRollback()) { canaryPercent = 0; return '触发回滚' }
  canaryPercent = Math.min(100, canaryPercent * 5)
  return `放大到 ${canaryPercent}%`
}
console.log('初始流量:', canaryPercent + '%', versions.v2)
console.log('第 1 步:', step())
metrics.v2.err = 0.04
console.log('第 2 步:', step(), '最终比例:', canaryPercent + '%')
console.log('策略对照: 滚动省资源 / 蓝绿回滚快 / 金丝雀风险最细')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 初始流量: 1% 候选版
// 第 1 步: 放大到 5%
// 第 2 步: 触发回滚 最终比例: 0%
// 策略对照: 滚动省资源 / 蓝绿回滚快 / 金丝雀风险最细
