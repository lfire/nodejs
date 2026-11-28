/**
 * 专题：参考课程对照与学习路线
 * 课程页：/topics/reference-map
 * 运行：node examples/topics/reference-map.mjs
 */

// 取自第 001 讲的最小示例，其余片段见专题页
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
