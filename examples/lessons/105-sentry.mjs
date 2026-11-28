/**
 * 第 105 讲 · Sentry 错误聚合、source map 与告警
 * 课程页：/observability/sentry
 * 运行：node examples/lessons/105-sentry.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：按指纹聚合错误 =====
function fingerprint(err) {
  const top = (err.stack || '').split('\n')[1]?.trim().replace(/:\d+:\d+/g, '') ?? 'no-stack'
  return `${err.name}|${top}|${err.code ?? ''}`
}
const events = Array.from({ length: 6 }, (_, i) => ({
  name: 'TypeError', code: 'BAD_INPUT',
  stack: `TypeError: cannot read x\n    at parseOrder (app.js:10:${i})`,
  userId: 'u' + i,
}))
const issues = new Map()
for (const e of events) {
  const fp = fingerprint(e)
  if (!issues.has(fp)) issues.set(fp, { count: 0, users: new Set(), first: 'v1.2.0' })
  const issue = issues.get(fp)
  issue.count++
  issue.users.add(e.userId)
}
for (const [fp, issue] of issues)
  console.log('issue:', fp, '次数:', issue.count, '影响用户:', issue.users.size, '引入版本:', issue.first)
console.log('6 条事件 ->', issues.size, '个问题；告警按问题而非条数')
console.log('生产上传 source map 但要隐藏文件，才能还原压缩栈')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// issue: TypeError|at parseOrder (app.js)|BAD_INPUT 次数: 6 影响用户: 6 引入版本: v1.2.0
// 6 条事件 -> 1 个问题；告警按问题而非条数
// 生产上传 source map 但要隐藏文件，才能还原压缩栈
