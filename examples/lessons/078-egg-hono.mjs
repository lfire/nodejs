/**
 * 第 078 讲 · Egg 约定式与 Hono 边缘运行时
 * 课程页：/web/egg-hono
 * 运行：node examples/lessons/078-egg-hono.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：对比 Node API 与 Web 标准 API =====
// Egg 约定：目录即结构（示意）
const eggLayout = [
  'app/router.js -> 声明 URL 到 controller 的映射',
  'app/controller/user.js -> 处理请求与响应',
  'app/service/user.js -> 业务逻辑，可被复用',
  'config/config.default.js -> 配置与插件开关',
]
console.log('Egg 约定式目录:')
for (const line of eggLayout) console.log(' -', line)

// Hono 风格：基于 Web 标准的 Request/Response
const handler = async (request) => {
  const url = new URL(request.url)
  const name = url.searchParams.get('name') ?? 'world'
  return new Response(JSON.stringify({ message: 'hi ' + name }), {
    status: 200, headers: { 'content-type': 'application/json' },
  })
}
const res = await handler(new Request('http://x/hello?name=Node'))
console.log('Web 标准响应:', res.status, await res.text())
console.log('Node 专有 API（fs/net/process）在边缘运行时不可用')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// Egg 约定式目录:
//  - app/router.js -> 声明 URL 到 controller 的映射
//  - app/controller/user.js -> 处理请求与响应
//  - app/service/user.js -> 业务逻辑，可被复用
//  - config/config.default.js -> 配置与插件开关
// Web 标准响应: 200 {"message":"hi Node"}
// Node 专有 API（fs/net/process）在边缘运行时不可用
