/**
 * 第 129 讲 · 实战四：持久化、校验与 JWT 鉴权
 * 课程页：/projects/data-layer
 * 运行：node examples/lessons/129-data-layer.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：注册 / 登录 / 鉴权的状态机 =====
import { scryptSync, timingSafeEqual, randomUUID } from 'node:crypto'

const users = new Map()          // 真实项目换成 MongoDB + 唯一索引
// 用带迭代与内存成本的慢哈希；MD5/SHA 这类快速哈希不能用来存密码
function hash(pw, salt) { return scryptSync(pw, salt, 32) }
function register(email, pw) {
  if (!/^[^@]+@[^@]+\.[^@]+$/.test(email)) throw Object.assign(new Error('bad email'), { status: 400 })
  if (!pw || pw.length < 8) throw Object.assign(new Error('weak password'), { status: 400 })
  if (users.has(email)) throw Object.assign(new Error('email exists'), { status: 409 })
  const salt = randomUUID()
  users.set(email, { salt, digest: hash(pw, salt), id: users.size + 1 })
  return { id: users.size }
}
function login(email, pw) {
  const u = users.get(email)
  if (!u) throw Object.assign(new Error('invalid credentials'), { status: 401 })
  const ok = timingSafeEqual(u.digest, hash(pw, u.salt))
  if (!ok) throw Object.assign(new Error('invalid credentials'), { status: 401 })
  // 最小模型：只演示 sub/iss/exp 三个字段，没有签名；真实 JWT 必须签名并校验签名
  return { sub: String(u.id), iss: 'demo', exp: Math.floor(Date.now() / 1000) + 60 }
}
function authorize(token, resourceOwner) {
  if (!token || token.exp <= Date.now() / 1000 || token.iss !== 'demo')
    throw Object.assign(new Error('unauthorized'), { status: 401 })
  if (token.sub !== String(resourceOwner)) throw Object.assign(new Error('forbidden'), { status: 403 })
  return true
}
console.log('注册:', JSON.stringify(register('a@x.com', 'password123')))
const token = login('a@x.com', 'password123')
console.log('登录签发:', token.iss, 'exp 有效:', token.exp > Date.now() / 1000)
console.log('同资源授权:', authorize(token, 1))
console.log('他人资源:', (() => { try { authorize(token, 2); return '通过' } catch (e) { return e.message } })())
console.log('统一错误文案可避免账号枚举；唯一索引兜并发注册')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 注册: {"id":1}
// 登录签发: demo exp 有效: true
// 同资源授权: true
// 他人资源: forbidden
// 统一错误文案可避免账号枚举；唯一索引兜并发注册
