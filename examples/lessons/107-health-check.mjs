/**
 * 第 107 讲 · 健康检查、就绪探针与优雅摘流
 * 课程页：/observability/health-check
 * 运行：node examples/lessons/107-health-check.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：把存活与就绪分开 =====
let dbReady = true, inFlight = 0, draining = false

function liveness() {
  return { status: 200, body: { alive: true } }   // 只看进程本身
}
function readiness() {
  if (draining) return { status: 503, body: { ready: false, reason: 'draining' } }
  if (!dbReady) return { status: 503, body: { ready: false, reason: 'db-unavailable' } }
  if (inFlight > 1000) return { status: 503, body: { ready: false, reason: 'overloaded' } }
  return { status: 200, body: { ready: true, inFlight } }
}
console.log('正常:', JSON.stringify(readiness()))
dbReady = false
console.log('数据库故障:', JSON.stringify(readiness()), '存活仍为:', liveness().status)
dbReady = true; draining = true
console.log('发布摘流:', JSON.stringify(readiness()))
console.log('顺序: readiness=false -> 等上游摘流 -> SIGTERM -> 排空在途连接')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 正常: {"status":200,"body":{"ready":true,"inFlight":0}}
// 数据库故障: {"status":503,"body":{"ready":false,"reason":"db-unavailable"}} 存活仍为: 200
// 发布摘流: {"status":503,"body":{"ready":false,"reason":"draining"}}
// 顺序: readiness=false -> 等上游摘流 -> SIGTERM -> 排空在途连接
