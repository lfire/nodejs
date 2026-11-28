/**
 * 专题：高频面试与异步执行逻辑
 * 课程页：/topics/interview
 * 运行：node examples/topics/interview.mjs
 */

// 取自第 007 讲的最小示例，其余片段见专题页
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
