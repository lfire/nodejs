/**
 * 第 058 讲 · 进程间通信、序列化与协议设计
 * 课程页：/concurrency/ipc
 * 运行：node examples/lessons/058-ipc.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：带 id 关联与超时的最小 RPC =====
import { fork } from 'node:child_process'
import { fileURLToPath } from 'node:url'

if (process.send) {
  // 子进程分支：按 method 分派并回传结构化结果或错误
  const handlers = {
    sum: (xs) => xs.reduce((a, b) => a + b, 0),
    boom: () => { throw new Error('boom: 故意失败') },
  }
  process.on('message', ({ id, method, params }) => {
    try { process.send({ id, result: handlers[method](params) }) }
    catch (e) { process.send({ id, error: e.message }) }
  })
} else {
  const child = fork(fileURLToPath(new URL(import.meta.url)), [], {
    stdio: ['ignore', 'inherit', 'inherit', 'ipc'],
  })
  const pending = new Map()
  let seq = 0
  child.on('message', ({ id, result, error }) => {
    const p = pending.get(id)
    if (!p) return
    clearTimeout(p.timer); pending.delete(id)
    error ? p.reject(new Error(error)) : p.resolve(result)
  })
  function call(method, params, ms = 1000) {
    const id = ++seq
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        pending.delete(id); reject(new Error('timeout ' + id))
      }, ms)
      pending.set(id, { resolve, reject, timer })
      child.send({ id, method, params })
    })
  }
  console.log('RPC sum:', await call('sum', [1, 2, 3]))
  console.log('RPC 错误:', await call('boom', []).catch(e => e.message))
  child.disconnect()
}

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// RPC sum: 6
// RPC 错误: boom: 故意失败
