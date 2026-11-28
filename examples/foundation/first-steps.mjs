/**
 * 编程地基配套示例：把变量、函数、数组、条件与异步串成一条链路。
 * 运行：node examples/foundation/first-steps.mjs
 * 课程页：/foundation/
 */
const users = [
  { name: 'Ada', score: 92 },
  { name: 'Lin', score: 75 },
]
const level = (s) => s >= 90 ? '优秀' : '继续'
for (const u of users) {
  console.log(`${u.name}: ${level(u.score)}`)
}
await new Promise(r => setTimeout(r, 20))
console.log('异步步骤完成，共', users.length, '人')
