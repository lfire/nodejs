/**
 * 第 100 讲 · 阶段综合：给服务加一层安全网关
 * 课程页：/security/capstone
 * 运行：node examples/lessons/100-capstone.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：网关中间件的执行顺序 =====
const audit = []
const rate = new Map()

function gateway(ctx) {
  const deny = (status, reason) => {
    audit.push({ reason, status, path: ctx.path, trace: ctx.trace })
    return { status, reason }
  }
  // ① 便宜的检查先短路
  if (ctx.size > 1024) return deny(413, 'payload-too-large')
  const hits = (rate.get(ctx.client) ?? 0) + 1
  rate.set(ctx.client, hits)
  if (hits > 3) return deny(429, 'rate-limited')
  // ② 认证 -> 授权
  if (!ctx.token) return deny(401, 'unauthenticated')
  if (ctx.action === 'delete' && ctx.role !== 'admin') return deny(403, 'forbidden')
  // ③ 边界校验
  if (!ctx.valid) return deny(400, 'validation-failed')
  audit.push({ reason: 'allowed', status: 200, path: ctx.path, trace: ctx.trace })
  return { status: 200, reason: 'allowed' }
}
const base = { size: 100, client: 'c1', token: 't', role: 'user', action: 'read', valid: true, path: '/api', trace: 'tr-1' }
for (const ctx of [
  base,
  { ...base, action: 'delete' },
  { ...base, token: null },
  { ...base, size: 9999 },
  { ...base, client: 'c1' },
]) console.log(ctx.client, ctx.action, '->', JSON.stringify(gateway(ctx)))
console.log('审计条数:', audit.length)

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// c1 read -> {"status":200,"reason":"allowed"}
// c1 delete -> {"status":403,"reason":"forbidden"}
// c1 read -> {"status":401,"reason":"unauthenticated"}
// c1 read -> {"status":413,"reason":"payload-too-large"}
// c1 read -> {"status":429,"reason":"rate-limited"}
// 审计条数: 5
