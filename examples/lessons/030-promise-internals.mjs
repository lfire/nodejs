/**
 * 第 030 讲 · Promise 深入：thenable、聚合器与 unhandledRejection
 * 课程页：/async/promise-internals
 * 运行：node examples/lessons/030-promise-internals.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：thenable、race 超时与兜底 =====
const thenable = {
  then(resolve) { queueMicrotask(() => resolve('来自 thenable')) },
}
console.log('await thenable:', await thenable)

const slow = new Promise(r => setTimeout(() => r('慢请求完成'), 50))
const timeout = new Promise((_, j) =>
  setTimeout(() => j(new Error('timeout')), 10))
try {
  console.log(await Promise.race([slow, timeout]))
} catch (e) {
  console.log('race 结果:', e.message)
}
slow.then(v => console.log('原任务仍在跑:', v))

const settled = await Promise.allSettled([Promise.resolve(1), Promise.reject('x')])
console.log('allSettled:', settled.map(x => x.status).join(','))

process.on('unhandledRejection', r => console.log('兜底:', r))
Promise.reject('未挂 catch')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// await thenable: 来自 thenable
// race 结果: timeout
// allSettled: fulfilled,rejected
// 兜底: 未挂 catch
// 原任务仍在跑: 慢请求完成
