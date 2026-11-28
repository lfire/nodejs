/**
 * 第 056 讲 · worker_threads、消息传递与线程池
 * 课程页：/concurrency/worker-threads
 * 运行：node examples/lessons/056-worker-threads.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用 worker 计算 CPU 密集任务 =====
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads'

if (isMainThread) {
  const run = (n) => new Promise((resolve, reject) => {
    const w = new Worker(new URL(import.meta.url), { workerData: n })
    w.on('message', resolve)
    w.on('error', reject)
    w.on('exit', code => { if (code !== 0) reject(new Error('worker 退出 ' + code)) })
  })
  console.log('主线程仍可响应:', typeof setImmediate)
  console.log('worker 计算结果:', await run(2e7))
} else {
  let sum = 0
  for (let i = 0; i < workerData; i++) sum += Math.sqrt(i) % 2
  parentPort.postMessage(+sum.toFixed(0))
}

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 主线程仍可响应: function
// worker 计算结果: 约 10000000（数值随浮点累加略有差异）
