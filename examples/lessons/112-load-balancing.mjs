/**
 * 第 112 讲 · 四层七层、LVS / Nginx 与负载均衡算法
 * 课程页：/deploy/load-balancing
 * 运行：node examples/lessons/112-load-balancing.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：对比四种分发算法 =====
const backends = [
  { name: 'a', weight: 1, active: 0 },
  { name: 'b', weight: 2, active: 0 },
  { name: 'c', weight: 1, active: 0 },
]
function roundRobin(n) { return Array.from({ length: n }, (_, i) => backends[i % 3].name) }
function weighted(n) {
  const pool = backends.flatMap(b => Array(b.weight).fill(b.name))
  return Array.from({ length: n }, (_, i) => pool[i % pool.length])
}
function leastConn(n) {
  return Array.from({ length: n }, () => {
    const b = backends.reduce((x, y) => y.active < x.active ? y : x)
    b.active++
    return b.name
  })
}
console.log('轮询:', roundRobin(6).join(' '))
console.log('加权:', weighted(6).join(' '))
console.log('最少连接(未释放):', leastConn(4).join(' '))
console.log('一致性哈希适合缓存亲和，sticky 会造成热点，状态应外置到 Redis')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 轮询: a b c a b c
// 加权: a b b c a b
// 最少连接(未释放): a b c a
// 一致性哈希适合缓存亲和，sticky 会造成热点，状态应外置到 Redis
