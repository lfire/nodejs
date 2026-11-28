/**
 * 第 035 讲 · 阶段综合：带并发上限与取消能力的任务队列
 * 课程页：/async/capstone
 * 运行：node examples/lessons/035-capstone.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：带上限、重试与取消的调度器 =====
const delay = ms => new Promise(r => setTimeout(r, ms))

async function schedule(tasks, { limit = 3, retries = 1, signal } = {}) {
  const out = new Array(tasks.length).fill(null)
  const stats = { ok: 0, failed: 0, cancelled: 0, retries: 0 }
  let cursor = 0

  async function worker() {
    while (cursor < tasks.length) {
      if (signal?.aborted) return
      const i = cursor++
      let attempt = 0
      while (true) {
        try {
          out[i] = await tasks[i](signal)
          stats.ok++
          break
        } catch (e) {
          if (e.name === 'AbortError' || signal?.aborted) { stats.cancelled++; break }
          if (attempt++ >= retries) { stats.failed++; out[i] = { error: e.message }; break }
          stats.retries++
          await delay(5 * attempt)
        }
      }
    }
  }
  await Promise.all(Array.from({ length: limit }, worker))
  return { out, stats }
}

const tasks = Array.from({ length: 8 }, (_, i) => async () => {
  await delay(10)
  return i * i
})
const { out, stats } = await schedule(tasks, { limit: 3, retries: 1 })
console.log('结果:', out.join(','))
console.log('统计:', JSON.stringify(stats))

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 结果: 0,1,4,9,16,25,36,49
// 统计: {"ok":8,"failed":0,"cancelled":0,"retries":0}
