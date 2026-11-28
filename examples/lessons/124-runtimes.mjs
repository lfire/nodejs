/**
 * 第 124 讲 · Bun / Deno / Node 的取舍与迁移
 * 课程页：/advanced/runtimes
 * 运行：node examples/lessons/124-runtimes.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：运行时能力探测 =====
// node:test 不能靠 process.versions 猜，动态 import + try/catch 才是真探测
// 静态 import 在不支持该模块的运行时里会直接让整个文件加载失败
let nodeTest = false
try { await import('node:test'); nodeTest = true } catch {}
const caps = {
  node: typeof process !== 'undefined' && !!process.versions?.node,
  bun: typeof process !== 'undefined' && !!process.versions?.bun,
  deno: typeof globalThis.Deno !== 'undefined',
  fetch: typeof globalThis.fetch === 'function',
  webStreams: typeof globalThis.ReadableStream === 'function',
  nodeTest,
}
console.log('能力矩阵:', JSON.stringify(caps, null, 2))
console.log('迁移核对清单:')
for (const x of ['node: 内置模块覆盖', '原生插件 / N-API', '流与 TLS 行为', '测试与覆盖率',
                 'APM 探针与日志 SDK', '定时与信号处理', '回滚方案']) console.log(' -', x)

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 能力矩阵: {
//   "node": true,
//   "bun": false,
//   "deno": false,
//   "fetch": true,
//   "webStreams": true,
//   "nodeTest": true
// }
// 迁移核对清单:
//  - node: 内置模块覆盖
//  - 原生插件 / N-API
//  - 流与 TLS 行为
//  - 测试与覆盖率
//  - APM 探针与日志 SDK
//  - 定时与信号处理
//  - 回滚方案
