/**
 * 第 104 讲 · ELK 日志平台与检索建模
 * 课程页：/observability/elk
 * 运行：node examples/lessons/104-elk.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：把日志整理成可检索的文档 =====
const raw = [
  { ts: '2026-11-27T10:00:00.000Z', level: 'info', msg: 'request start', traceId: 'tr-1', service: 'api', durationMs: 0 },
  { ts: '2026-11-27T10:00:00.020Z', level: 'error', msg: 'upstream failed', traceId: 'tr-1', service: 'api', code: 'ETIMEDOUT', durationMs: 20 },
  { ts: '2026-11-27T10:00:01.000Z', level: 'info', msg: 'request done', traceId: 'tr-2', service: 'web', durationMs: 8 },
]
const index = new Map()
for (const doc of raw) {
  const day = doc.ts.slice(0, 10)
  const key = `logs-${day}`
  if (!index.has(key)) index.set(key, [])
  index.get(key).push(doc)
}
function search({ traceId, level, since }) {
  return raw.filter(d => (!traceId || d.traceId === traceId)
    && (!level || d.level === level)
    && (!since || d.ts >= since))
}
console.log('按天索引:', [...index.keys()].join(', '))
console.log('traceId=tr-1 命中:', search({ traceId: 'tr-1' }).length)
console.log('仅 error:', search({ level: 'error' }).map(d => d.code).join(','))
console.log('字段设计: traceId/level/service/code=keyword, msg=text, ts=date')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 按天索引: logs-2026-11-27
// traceId=tr-1 命中: 2
// 仅 error: ETIMEDOUT
// 字段设计: traceId/level/service/code=keyword, msg=text, ts=date
