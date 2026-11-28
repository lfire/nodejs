/**
 * 第 113 讲 · RPC 负载均衡与服务发现
 * 课程页：/deploy/rpc-balance
 * 运行：node examples/lessons/113-rpc-balance.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：带权重与失败摘除的客户端选路 =====
const registry = [
  { id: 'a', weight: 1, fails: 0, healthy: true },
  { id: 'b', weight: 3, fails: 0, healthy: true },
  { id: 'c', weight: 1, fails: 0, healthy: true },
]
function pick() {
  const alive = registry.filter(x => x.healthy)
  const pool = alive.flatMap(x => Array(x.weight).fill(x))
  return pool[Math.floor(Math.random() * pool.length)]
}
function report(inst, ok) {
  if (ok) { inst.fails = 0; return }
  if (++inst.fails >= 3) { inst.healthy = false; console.log('摘除实例:', inst.id) }
}
for (let i = 0; i < 3; i++) report(registry[1], false)
console.log('剩余实例:', registry.filter(x => x.healthy).map(x => x.id).join(','))
console.log('10 次选路:', Array.from({ length: 10 }, () => pick().id).join(' '))
console.log('新实例先小权重预热，再逐步提升到目标权重')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 摘除实例: b
// 剩余实例: a,c
// 10 次选路: <随机序列，每次运行不同>
// 新实例先小权重预热，再逐步提升到目标权重
