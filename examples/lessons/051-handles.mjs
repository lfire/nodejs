/**
 * 第 051 讲 · 句柄、请求与异步资源的生命周期
 * 课程页：/core/handles
 * 运行：node examples/lessons/051-handles.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用 async_hooks 观察资源生命周期 =====
import { createHook } from 'node:async_hooks'
import { getActiveResourcesInfo } from 'node:process'
import { createServer } from 'node:net'

const seen = new Map()
const hook = createHook({
  init(id, type, triggerId) { seen.set(type, (seen.get(type) || 0) + 1) },
  destroy() { /* 资源真正回收时才触发 */ },
})
hook.enable()

const server = createServer(s => s.end('bye'))
await new Promise(r => server.listen(0, '127.0.0.1', r))
console.log('监听后活跃资源类型:', getActiveResourcesInfo().join(','))
console.log('已创建的异步资源类型 Top5:',
  [...seen.entries()].sort((a, b) => b[1] - a[1]).slice(0, 5).map(([k, v]) => `${k}:${v}`).join(' '))

server.close(() => console.log('close 回调：句柄已回收'))
hook.disable()

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 监听后活跃资源类型: <…>
// 已创建的异步资源类型 Top5: <…>
// close 回调：句柄已回收
