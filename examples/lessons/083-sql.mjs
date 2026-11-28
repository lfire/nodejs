/**
 * 第 083 讲 · SQL 建模、连接池与事务边界
 * 课程页：/data/sql
 * 运行：node examples/lessons/083-sql.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用事务与连接池的思路写伪代码 =====
// 用最小模型演示「短事务 + 必定释放连接」的结构
class Pool {
  constructor(n) { this.free = Array.from({ length: n }, (_, i) => ({ id: i })); this.used = 0 }
  async acquire() {
    if (!this.free.length) throw new Error('连接池耗尽')
    this.used++
    return this.free.pop()
  }
  release(c) { this.free.push(c); this.used-- }
}
async function withConnection(pool, fn) {
  const conn = await pool.acquire()
  try { return await fn(conn) } finally { pool.release(conn) }
}
const pool = new Pool(2)
const rows = new Map([['sku-1', 10]])

async function placeOrder(sku, qty) {
  return withConnection(pool, async (conn) => {
    // BEGIN -> 读取与扣减 -> COMMIT，边界内不调用任何外部服务
    const stock = rows.get(sku)
    if (stock < qty) throw new Error('库存不足')
    rows.set(sku, stock - qty)
    console.log('连接', conn.id, '事务提交，剩余', rows.get(sku))
    return { ok: true }
  })
}
await Promise.all([placeOrder('sku-1', 3), placeOrder('sku-1', 2)])
console.log('最终库存:', rows.get('sku-1'), '在途连接:', pool.used)

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 连接 1 事务提交，剩余 7
// 连接 0 事务提交，剩余 5
// 最终库存: 5 在途连接: 0
