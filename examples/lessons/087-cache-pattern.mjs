/**
 * 第 087 讲 · 缓存穿透 / 击穿 / 雪崩与一致性
 * 课程页：/data/cache-pattern
 * 运行：node examples/lessons/087-cache-pattern.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：三种防护的最小实现 =====
const db = new Map([['hot', 'value-hot']])
const cache = new Map()
const inflight = new Map()
const NULL = '__NULL__'
let dbHits = 0

async function read(key) {
  const hit = cache.get(key)
  if (hit === NULL) return null                       // 空值缓存：防穿透
  if (hit) return hit
  if (inflight.has(key)) return inflight.get(key)    // 互斥重建：防击穿
  const p = (async () => {
    dbHits++
    const v = db.get(key) ?? null
    const ttl = 100 + Math.floor(Math.random() * 50) // 过期打散：防雪崩
    cache.set(key, v ?? NULL)
    setTimeout(() => cache.delete(key), ttl).unref()
    inflight.delete(key)
    return v
  })()
  inflight.set(key, p)
  return p
}
await Promise.all([read('hot'), read('hot'), read('missing'), read('missing')])
console.log('数据库回源次数:', dbHits)
console.log('热点值:', await read('hot'))
console.log('不存在的值:', await read('missing'))
console.log('三种防护: 空值缓存 / 互斥重建 / TTL 打散')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 数据库回源次数: 2
// 热点值: value-hot
// 不存在的值: null
// 三种防护: 空值缓存 / 互斥重建 / TTL 打散
