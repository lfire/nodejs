/**
 * 第 080 讲 · Session / JWT / OAuth2 与鉴权中间件
 * 课程页：/web/auth
 * 运行：node examples/lessons/080-auth.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：签名、过期与签发者校验 =====
import { createHmac, timingSafeEqual } from 'node:crypto'

const secret = 'demo-secret'
const b64 = o => Buffer.from(JSON.stringify(o)).toString('base64url')
function sign(payload) {
  const head = b64({ alg: 'HS256', typ: 'JWT' })
  const body = b64(payload)
  const sig = createHmac('sha256', secret).update(head + '.' + body).digest('base64url')
  return `${head}.${body}.${sig}`
}
function verify(token, { issuer = 'demo', now = Date.now() / 1000 } = {}) {
  const [h, p, s] = token.split('.')
  const meta = JSON.parse(Buffer.from(h, 'base64url').toString())
  if (meta.alg !== 'HS256') throw new Error('算法不被允许')
  const expected = createHmac('sha256', secret).update(h + '.' + p).digest()
  if (!timingSafeEqual(expected, Buffer.from(s, 'base64url'))) throw new Error('签名不符')
  const claims = JSON.parse(Buffer.from(p, 'base64url').toString())
  if (claims.iss !== issuer) throw new Error('签发者不符')
  if (claims.exp <= now) throw new Error('已过期')
  return claims
}
const now = Math.floor(Date.now() / 1000)
const token = sign({ sub: 'u1', iss: 'demo', exp: now + 60, role: 'user' })
console.log('校验通过:', JSON.stringify(verify(token)))
console.log('过期令牌:', (() => { try { verify(sign({ sub:'u1', iss:'demo', exp: now - 1 })); return '通过' } catch (e) { return e.message } })())
console.log('提示：生产用成熟库，且始终用 timingSafeEqual 比较签名')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 校验通过: {"sub":"u1","iss":"demo","exp":...,"role":"user"}
// 过期令牌: 已过期
// 提示：生产用成熟库，且始终用 timingSafeEqual 比较签名
