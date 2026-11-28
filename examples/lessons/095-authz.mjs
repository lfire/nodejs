/**
 * 第 095 讲 · 越权、会话固定与 JWT 常见误用
 * 课程页：/security/authz
 * 运行：node examples/lessons/095-authz.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：把归属校验放进查询 =====
const docs = new Map([
  ['d1', { owner: 'u1', title: 'A 的文档' }],
  ['d2', { owner: 'u2', title: 'B 的文档' }],
])

// 反例：先按 id 取出再判断，容易在新增接口时漏掉
function getUnsafe(id, caller) {
  const d = docs.get(id)
  if (!d) return null
  return d.owner === caller ? d : null
}
// 正解：把归属作为查询条件的一部分，从数据层就隔离
function getSafe(id, caller) {
  return [...docs.entries()].find(([k, v]) => k === id && v.owner === caller)?.[1] ?? null
}
console.log('u1 读 d1:', getSafe('d1', 'u1')?.title ?? '拒绝')
console.log('u1 读 d2（水平越权）:', getSafe('d2', 'u1') ?? '拒绝')

function authorize(user, action, resource) {
  const rules = { 'doc:read': ['user', 'admin'], 'doc:delete': ['admin'] }
  return (rules[action] ?? []).includes(user.role)
}
console.log('普通用户删文档:', authorize({ role: 'user' }, 'doc:delete', 'd1'))
console.log('管理员删文档:', authorize({ role: 'admin' }, 'doc:delete', 'd1'))
console.log('原则：服务端、按资源、每次都校验')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// u1 读 d1: A 的文档
// u1 读 d2（水平越权）: 拒绝
// 普通用户删文档: false
// 管理员删文档: true
// 原则：服务端、按资源、每次都校验
