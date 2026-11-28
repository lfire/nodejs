/**
 * 第 089 讲 · 幂等、分布式锁与最终一致
 * 课程页：/data/idempotency
 * 运行：node examples/lessons/089-idempotency.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：幂等去重 + 带租约的锁 =====
import { randomUUID } from 'node:crypto'

const store = new Map()      // 模拟 Redis：key -> { value, expireAt }
const results = new Map()    // 幂等键 -> 首次结果
function now() { return Date.now() }

function setNX(key, value, ttl) {
  const cur = store.get(key)
  if (cur && cur.expireAt > now()) return false
  store.set(key, { value, expireAt: now() + ttl })
  return true
}
function releaseIfOwner(key, token) {
  const cur = store.get(key)
  if (cur?.value === token) store.delete(key)   // 真实环境用 Lua 保证原子
}
async function pay(orderId, idempotencyKey) {
  if (results.has(idempotencyKey)) return { ...results.get(idempotencyKey), replayed: true }
  const token = randomUUID()
  if (!setNX('lock:' + orderId, token, 100)) throw new Error('正在处理中，请稍后重试')
  try {
    const result = { orderId, status: 'paid', at: 1 }
    results.set(idempotencyKey, result)
    return { ...result, replayed: false }
  } finally { releaseIfOwner('lock:' + orderId, token) }
}
console.log('首次:', JSON.stringify(await pay('o1', 'k1')))
console.log('重复:', JSON.stringify(await pay('o1', 'k1')))
console.log('不同键:', JSON.stringify(await pay('o1', 'k2')))

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 首次: {"orderId":"o1","status":"paid","at":1,"replayed":false}
// 重复: {"orderId":"o1","status":"paid","at":1,"replayed":true}
// 不同键: {"orderId":"o1","status":"paid","at":1,"replayed":false}
