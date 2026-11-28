/**
 * 第 033 讲 · 并发控制：限流、批次、重试与退避
 * 课程页：/async/concurrency
 * 运行：node examples/lessons/033-concurrency.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：并发池 + 可重试任务 =====
const delay = ms => new Promise(r => setTimeout(r, ms))
let active = 0, peak = 0

async function mapLimit(items, limit, fn) {
  const out = new Array(items.length)
  let cursor = 0
  await Promise.all(Array.from({ length: limit }, async () => {
    while (cursor < items.length) {
      const i = cursor++
      out[i] = await fn(items[i], i)
    }
  }))
  return out
}

async function withRetry(fn, times = 3) {
  for (let i = 0; i < times; i++) {
    try { return await fn() }
    catch (e) {
      if (i === times - 1) throw e
      await delay(10 * 2 ** i + Math.random() * 10)  // 指数退避 + 抖动
    }
  }
}

const result = await mapLimit([1, 2, 3, 4, 5], 2, async (v) => {
  active++; peak = Math.max(peak, active)
  await delay(10)
  active--
  return v * 2
})
console.log('结果:', result.join(','))
console.log('峰值并发:', peak)
console.log('重试示例:', await withRetry(async () => 'ok'))

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 结果: 2,4,6,8,10
// 峰值并发: 2
// 重试示例: ok
