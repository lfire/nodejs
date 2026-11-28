/**
 * 专题：日志与错误平台搭建
 * 课程页：/topics/elk-sentry
 * 运行：node examples/topics/elk-sentry.mjs
 */

// 取自第 101 讲的最小示例，其余片段见专题页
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
