/**
 * 第 012 讲 · Promise 状态机与 then 的调度语义
 * 课程页：/basics/promise-state
 * 运行：node examples/lessons/012-promise-state.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：把状态机与调度顺序跑一遍 =====
const p = new Promise((resolve) => {
  console.log('[1] executor 同步执行')
  resolve('A')
})
console.log('[2] resolve 之后仍是同步代码')

p.then(v => { console.log('[4] then:', v); return v + 'B' })
 .then(v => console.log('[5] 链式:', v))

Promise.reject(new Error('boom'))
  .catch(e => { console.log('[6] catch:', e.message); return 'recovered' })
  .then(v => console.log('[7] 恢复:', v))

setTimeout(() => console.log('[8] 定时器'), 0)
console.log('[3] 同步栈结束')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// [1] executor 同步执行
// [2] resolve 之后仍是同步代码
// [3] 同步栈结束
// [4] then: A
// [6] catch: boom
// [5] 链式: AB
// [7] 恢复: recovered
// [8] 定时器
