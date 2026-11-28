/**
 * 第 045 讲 · V8 编译流水线：解析、Ignition 与 TurboFan
 * 课程页：/core/v8-pipeline
 * 运行：node examples/lessons/045-v8-pipeline.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：观察类型反馈失效 =====
import { performance } from 'node:perf_hooks'

function hot(x) { return x + 1 }
function bench(label, fn) {
  const t = performance.now()
  let sum = 0
  for (let i = 0; i < 2e6; i++) sum += fn(i)
  console.log(label, +(performance.now() - t).toFixed(1), 'ms', sum > 0)
}
bench('纯数字', hot)
hot('字符串')                    // 打破类型反馈，可能触发 deopt
bench('混合后', hot)
console.log('提示：用 node --trace-opt --trace-deopt 文件名 观察优化日志')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 纯数字 <约 8–20 ms> true
// 混合后 <约 8–25 ms> true
// 提示：用 node --trace-opt --trace-deopt 文件名 观察优化日志
