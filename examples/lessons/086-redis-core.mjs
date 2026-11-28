/**
 * 第 086 讲 · Redis 数据结构与 Node 客户端
 * 课程页：/data/redis-core
 * 运行：node examples/lessons/086-redis-core.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用内存结构模拟 Redis 语义 =====
// 模拟原子计数、去重集合与有序集合排行榜
class MiniRedis {
  constructor() { this.kv = new Map(); this.sets = new Map(); this.zsets = new Map() }
  incr(k, by = 1) { const v = (this.kv.get(k) ?? 0) + by; this.kv.set(k, v); return v } // 原子
  sadd(k, v) {
    if (!this.sets.has(k)) this.sets.set(k, new Set())
    const before = this.sets.get(k).size
    this.sets.get(k).add(v)
    return this.sets.get(k).size - before          // 1 表示新增，0 表示重复
  }
  zincrby(k, by, member) {
    if (!this.zsets.has(k)) this.zsets.set(k, new Map())
    const m = this.zsets.get(k)
    m.set(member, (m.get(member) ?? 0) + by)
  }
  top(k, n = 3) {
    return [...this.zsets.get(k).entries()].sort((a, b) => b[1] - a[1]).slice(0, n)
  }
}
const r = new MiniRedis()
console.log('计数:', r.incr('views'), r.incr('views'))
console.log('去重:', r.sadd('seen:u1', 'v1'), r.sadd('seen:u1', 'v1'))
for (const [v, s] of [['a', 3], ['b', 9], ['c', 5], ['a', 4]]) r.zincrby('hot', s, v)
console.log('热度榜:', JSON.stringify(r.top('hot')))
console.log('真实命令: INCR / SADD / ZINCRBY / ZREVRANGE / EXPIRE')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 计数: 1 2
// 去重: 1 0
// 热度榜: [["b",9],["a",7],["c",5]]
// 真实命令: INCR / SADD / ZINCRBY / ZREVRANGE / EXPIRE
