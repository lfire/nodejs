/**
 * 第 082 讲 · 阶段综合：生产级短链服务
 * 课程页：/web/capstone
 * 运行：node examples/lessons/082-capstone.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：短链服务核心链路 =====
import { createHash } from 'node:crypto'

const store = new Map()        // 真实项目里换成带唯一索引的数据库
const cache = new Map()        // 真实项目里换成 Redis
const clicks = []
const ALPHABET = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'

function base62(n) {
  let s = ''
  do { s = ALPHABET[n % 62] + s; n = Math.floor(n / 62) } while (n > 0)
  return s
}
function codeFor(url) {
  const h = createHash('sha256').update(url).digest()
  return base62(h.readUInt32BE(0)).padStart(6, '0').slice(0, 6)
}
function validate(url) {
  let u
  try { u = new URL(url) } catch { throw new Error('非法 URL') }
  if (!['http:', 'https:'].includes(u.protocol)) throw new Error('协议不允许')
  return u.toString()
}
function create(url) {
  const safe = validate(url)
  let code = codeFor(safe), i = 0
  while (store.has(code)) code = codeFor(safe + '#' + ++i)   // 冲突线性探测
  store.set(code, safe)
  return code
}
function resolve(code) {
  let target = cache.get(code)
  if (!target) { target = store.get(code); if (target) cache.set(code, target) }
  if (target) clicks.push({ code, at: 1 })                  // 异步记点击
  return target
}
const code = create('https://example.com/a?b=1')
console.log('短码:', code)
console.log('缓存未命中后解析:', resolve(code))
console.log('缓存命中:', cache.has(code))
console.log('404 场景:', resolve('nope') ?? 'not found')
console.log('点击记录数:', clicks.length)

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 短码: <6 位 Base62 字符串，每次运行不同>
// 缓存未命中后解析: https://example.com/a?b=1
// 缓存命中: true
// 404 场景: not found
// 点击记录数: 1
