/**
 * 第 001 讲 · 开篇：Node.js 是什么，为什么值得学
 * 课程页：/guide/what-is-nodejs
 * 运行：node examples/lessons/001-what-is-nodejs.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：一次自包含的请求：看清运行时站在哪 =====
import http from 'node:http'

const server = http.createServer((req, res) => {
  res.writeHead(200, { 'content-type': 'application/json; charset=utf-8' })
  res.end(JSON.stringify({
    url: req.url,
    method: req.method,
    runtime: process.versions.node,
    pid: process.pid,
  }))
})

server.listen(0, '127.0.0.1', async () => {
  const { port } = server.address()
  const response = await fetch(`http://127.0.0.1:${port}/hello?from=cli`)
  console.log(response.status, await response.json())
  server.close()
})

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 200 {
//   url: '/hello?from=cli',
//   method: 'GET',
//   runtime: '<Node 版本>',
//   pid: <本机进程号>
// }
