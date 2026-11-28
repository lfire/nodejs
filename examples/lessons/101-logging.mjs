/**
 * 第 101 讲 · 结构化日志、级别与 trace 关联
 * 课程页：/observability/logging
 * 运行：node examples/lessons/101-logging.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：结构化日志与 trace 关联 =====
import { AsyncLocalStorage } from 'node:async_hooks'
const als = new AsyncLocalStorage()

const REDACT = [/token=[^&\s]+/gi, /password":"[^"]+/gi]
function log(level, msg, extra = {}) {
  const line = JSON.stringify({
    ts: new Date().toISOString(),
    level, msg,
    traceId: als.getStore()?.traceId ?? '-',
    ...extra,
  })
  console.log(REDACT.reduce((s, r) => s.replace(r, '***'), line))
}
await als.run({ traceId: 'tr-42' }, async () => {
  log('info', 'request start', { path: '/orders', durationMs: 0 })
  const t = Date.now()
  await new Promise(r => setTimeout(r, 5))
  log('info', 'request done', { path: '/orders', durationMs: Date.now() - t })
  log('error', 'upstream failed', { code: 'ETIMEDOUT', token: 'token=secret' })
})
console.log('经验: 一行一 JSON、traceId 贯穿、敏感字段脱敏、stdout 交给平台收集')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// {"ts":"...","level":"info","msg":"request start","traceId":"tr-42",...}
// {"ts":"...","level":"info","msg":"request done","traceId":"tr-42",...}
// {"ts":"...","level":"error","msg":"upstream failed","traceId":"tr-42","code":"ETIMEDOUT","token":"***"}
// 经验: 一行一 JSON、traceId 贯穿、敏感字段脱敏、stdout 交给平台收集
