/**
 * 第 084 讲 · Prisma / TypeORM / Sequelize 选型与迁移
 * 课程页：/data/orm
 * 运行：node examples/lessons/084-orm.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：识别并修复 N+1 的思路 =====
// 用内存数据模拟 ORM 的两种加载策略
const users = [{ id: 1 }, { id: 2 }, { id: 3 }]
const orders = [{ userId: 1 }, { userId: 1 }, { userId: 2 }]
let queries = 0

// 反例：逐条查（N+1）
for (const u of users) { queries++; u.orders = orders.filter(o => o.userId === u.id) }
console.log('N+1 查询次数:', queries)

// 正解：一次取出后用 Map 分组
queries = 1
const grouped = new Map()
for (const o of orders) {
  if (!grouped.has(o.userId)) grouped.set(o.userId, [])
  grouped.get(o.userId).push(o)
}
const result = users.map(u => ({ ...u, orders: grouped.get(u.id) ?? [] }))
console.log('批量查询次数:', queries, '结果数:', result.length)
console.log('迁移原则：加可空列 -> 双写 -> 回填 -> 切读 -> 收紧约束')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// N+1 查询次数: 3
// 批量查询次数: 1 结果数: 3
// 迁移原则：加可空列 -> 双写 -> 回填 -> 切读 -> 收紧约束
