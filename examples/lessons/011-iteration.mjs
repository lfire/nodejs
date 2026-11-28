/**
 * 第 011 讲 · 迭代协议、生成器与惰性求值
 * 课程页：/basics/iteration
 * 运行：node examples/lessons/011-iteration.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：手写可迭代对象与惰性管道 =====
const range = {
  *[Symbol.iterator]() {
    for (let i = 1; i <= 5; i++) yield i
  },
}
console.log([...range], Math.max(...range))

function* take(iterable, n) {
  let i = 0
  for (const v of iterable) {
    if (i++ >= n) return
    yield v
  }
}
function* map(iterable, fn) {
  for (const v of iterable) yield fn(v)
}
const pipeline = take(map(range, x => x * x), 3)
console.log([...pipeline])

function* withCleanup() {
  try { yield 1; yield 2 } finally { console.log('finally: 释放资源') }
}
for (const v of withCleanup()) { if (v === 1) break }

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// [ 1, 2, 3, 4, 5 ] 5
// [ 1, 4, 9 ]
// finally: 释放资源
