/**
 * 第 079 讲 · RESTful 设计、幂等与 OpenAPI 契约
 * 课程页：/web/rest-openapi
 * 运行：node examples/lessons/079-rest-openapi.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：幂等键去重的最小实现 =====
const seen = new Map()

function createOrder(body, key) {
  if (key) {
    const prior = seen.get(key)
    if (prior) return { ...prior, replayed: true }
  }
  const order = { id: seen.size + 1, ...body, status: 'created' }
  if (key) seen.set(key, order)
  return { ...order, replayed: false }
}

console.log('首次:', JSON.stringify(createOrder({ sku: 'A', qty: 1 }, 'k-1')))
console.log('重试:', JSON.stringify(createOrder({ sku: 'A', qty: 1 }, 'k-1')))
console.log('不同键:', JSON.stringify(createOrder({ sku: 'A', qty: 1 }, 'k-2')))

const openapi = {
  openapi: '3.0.3',
  paths: { '/orders': { post: { requestBody: { required: true }, responses: { 201: { description: 'created' }, 409: { description: 'conflict' } } } } },
}
console.log('契约片段:', JSON.stringify(openapi.paths['/orders'].post.responses))

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 首次: {"id":1,"sku":"A","qty":1,"status":"created","replayed":false}
// 重试: {"id":1,"sku":"A","qty":1,"status":"created","replayed":true}
// 不同键: {"id":2,"sku":"A","qty":1,"status":"created","replayed":false}
// 契约片段: {"201":{"description":"created"},"409":{"description":"conflict"}}
