/**
 * 第 108 讲 · 阶段综合：一次线上故障的完整复盘
 * 课程页：/observability/capstone
 * 运行：node examples/lessons/108-capstone.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：从指标拐点定位到具体版本 =====
const timeline = [
  { t: '02:00', event: '发布 v1.8.0', p99: 120, err: 0.002, note: 'baseline' },
  { t: '02:05', event: '流量回升', p99: 130, err: 0.002, note: '' },
  { t: '02:12', event: '依赖超时', p99: 480, err: 0.031, note: '拐点' },
  { t: '02:15', event: '回滚 v1.7.9', p99: 125, err: 0.003, note: '止血' },
]
console.log('时间线:')
for (const x of timeline) console.log(` ${x.t} ${x.event.padEnd(12)} P99=${String(x.p99).padEnd(4)} err=${x.err}`)

const peak = timeline.reduce((a, b) => b.p99 > a.p99 ? b : a)
const fixed = timeline.at(-1)
console.log('拐点事件:', peak.event, 'P99', peak.p99)
console.log('止血后恢复:', fixed.p99 < 150 && fixed.err < 0.01)
console.log('证据链: 指标拐点 -> release -> trace 慢 span -> 连接池配置 -> 回归用例')
console.log('改进项需有负责人与可验证判据，禁止只写「加强监控」')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 时间线:
//  02:00 发布 v1.8.0   P99=120  err=0.002
//  02:05 流量回升       P99=130  err=0.002
//  02:12 依赖超时       P99=480  err=0.031
//  02:15 回滚 v1.7.9   P99=125  err=0.003
// 拐点事件: 依赖超时 P99 480
// 止血后恢复: true
// 证据链: 指标拐点 -> release -> trace 慢 span -> 连接池配置 -> 回归用例
// 改进项需有负责人与可验证判据，禁止只写「加强监控」
