/**
 * 第 013 讲 · async / await、错误传播与并发组合
 * 课程页：/basics/async-await
 * 运行：node examples/lessons/013-async-await.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：串行、并行与分批的实际耗时 =====
const delay = (ms, v) => new Promise(r => setTimeout(() => r(v), ms))

async function serial() {
  const a = await delay(30, 'A')
  const b = await delay(30, 'B')
  return a + b
}
async function parallel() {
  const pa = delay(30, 'A')
  const pb = delay(30, 'B')
  return (await pa) + (await pb)
}
async function batched(items, limit) {
  const out = []
  for (let i = 0; i < items.length; i += limit) {
    out.push(...await Promise.all(items.slice(i, i + limit).map(delay30)))
  }
  return out
}
const delay30 = (v) => delay(30, v)
console.time('serial'); console.log(await serial()); console.timeEnd('serial')
console.time('parallel'); console.log(await parallel()); console.timeEnd('parallel')
console.log(await batched([1, 2, 3, 4, 5], 2))

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// AB
// serial: 约 60ms
// AB
// parallel: 约 30ms
// [ 1, 2, 3, 4, 5 ]
