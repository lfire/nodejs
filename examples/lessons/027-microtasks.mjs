/**
 * 第 027 讲 · 微任务队列、nextTick 与饥饿问题
 * 课程页：/async/microtasks
 * 运行：node examples/lessons/027-microtasks.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：观察两个队列的先后顺序 =====
let tick = 0

Promise.resolve().then(() => console.log('[3] Promise 微任务'))
process.nextTick(() => console.log('[2] nextTick'))
queueMicrotask(() => console.log('[4] queueMicrotask'))
setTimeout(() => console.log('[6] timer'), 0)
setImmediate(() => console.log('[7] check'))

console.log('[1] 同步结束')

// 用 setImmediate 把递归切成多个 tick，避免饥饿
function chunk(n) {
  if (n === 0) return console.log('[5] 分批完成')
  process.nextTick(() => console.log('  nextTick 剩余', n))
  setImmediate(() => chunk(n - 1))
}
chunk(2)

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// [1] 同步结束
// [3] Promise 微任务
// [4] queueMicrotask
// [2] nextTick
//   nextTick 剩余 2
// [6] timer
// [7] check
//   nextTick 剩余 1
// [5] 分批完成
