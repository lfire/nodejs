/**
 * 第 007 讲 · 作用域、词法环境与闭包的真实代价
 * 课程页：/basics/scope-closure
 * 运行：node examples/lessons/007-scope-closure.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：闭包持有的是绑定，不是快照 =====
function makeCounter() {
  let n = 0
  return () => ++n
}
const count = makeCounter()
console.log(count(), count(), count())

function captureLoop() {
  const fns = []
  for (var i = 0; i < 3; i++) fns.push(() => i)
  for (let j = 0; j < 3; j++) fns.push(() => j)
  return fns.map(f => f()).join(',')
}
console.log(captureLoop())

function hold(name) {
  const big = new Array(1000).fill(name)
  return () => big.length
}
console.log(hold('req').call(null))

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 1 2 3
// 3,3,3,0,1,2
// 1000
