/**
 * 第 061 讲 · 阶段综合：多进程任务调度器
 * 课程页：/concurrency/capstone
 * 运行：node examples/lessons/061-capstone.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：进程池 + 重入队 + 平滑关闭 =====
const queue = Array.from({ length: 12 }, (_, i) => ({ id: i, n: i }))
const pending = new Map()
const results = new Array(queue.length)
let accepting = true

async function workerLoop(wid) {
  while (true) {
    if (!accepting && pending.size === 0) return
    const task = queue.shift()
    if (!task) { await new Promise(r => setImmediate(r)); continue }
    pending.set(task.id, { ...task, wid })
    try {
      // 模拟 CPU 密集计算；真实项目里这里换成 worker_threads
      const value = await new Promise(r => setImmediate(() => r(task.n * task.n)))
      results[task.id] = value
    } catch {
      queue.push(task)              // 失败重入队，要求任务幂等
    } finally {
      pending.delete(task.id)
    }
  }
}

const workers = Array.from({ length: 4 }, (_, i) => workerLoop(i))
setTimeout(() => { accepting = false }, 5)   // 模拟收到关闭信号
await Promise.all(workers)
console.log('结果序列:', results.join(','))
console.log('在途任务:', pending.size, '剩余队列:', queue.length)

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 结果序列: 0,1,4,9,16,25,36,49,64,81,100,121
// 在途任务: 0 剩余队列: 0
