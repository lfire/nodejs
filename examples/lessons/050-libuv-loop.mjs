/**
 * 第 050 讲 · libuv 源码视角：句柄、请求与循环
 * 课程页：/core/libuv-loop
 * 运行：node examples/lessons/050-libuv-loop.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用进程 API 观察活跃句柄 =====
import { getActiveResourcesInfo } from 'node:process'
import { createServer } from 'node:net'

console.log('启动时的活跃资源:', getActiveResourcesInfo())

const server = createServer(() => {})
await new Promise(r => server.listen(0, '127.0.0.1', r))
console.log('监听后:', getActiveResourcesInfo().join(',') || '(内部句柄不全部暴露)')

const timer = setInterval(() => {}, 1000)
console.log('加定时器后:', getActiveResourcesInfo().includes('Timeout'))

timer.unref()
server.close(() => console.log('server 已关闭'))
console.log('unref + close 之后进程可以自然退出')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 启动时的活跃资源: <…>
// 监听后: <…>
// 加定时器后: true
// unref + close 之后进程可以自然退出
// server 已关闭
