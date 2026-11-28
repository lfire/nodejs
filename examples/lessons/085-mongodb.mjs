/**
 * 第 085 讲 · MongoDB、Mongoose 与文档建模
 * 课程页：/data/mongodb
 * 运行：node examples/lessons/085-mongodb.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用内存文档对比两种建模 =====
// 方案 A：评论嵌入（读快，但会无限增长）
const postA = { _id: 'p1', title: 'Node 入门', comments: [] }
for (let i = 0; i < 5; i++) postA.comments.push({ id: i, text: 'c' + i })
console.log('嵌入读取一次拿到:', postA.comments.length, '条评论')

// 方案 B：评论独立集合 + 按 postId 查询（可分页、可无限增长）
const comments = Array.from({ length: 5 }, (_, i) => ({ postId: 'p1', id: i, text: 'c' + i }))
const page1 = comments.filter(c => c.postId === 'p1').slice(0, 2)
console.log('引用分页:', page1.length, '条')
console.log('索引建议: 评论集合建 { postId: 1, createdAt: -1 }')

// 唯一约束要在写入前建立
const users = new Set(['a@x.com'])
function insert(email) {
  if (users.has(email)) throw new Error('E11000 duplicate key')
  users.add(email)
}
console.log('重复写入:', (() => { try { insert('a@x.com'); return '成功' } catch (e) { return e.code || 'E11000' } })())

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 嵌入读取一次拿到: 5 条评论
// 引用分页: 2 条
// 索引建议: 评论集合建 { postId: 1, createdAt: -1 }
// 重复写入: E11000
