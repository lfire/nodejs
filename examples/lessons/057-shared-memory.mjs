/**
 * 第 057 讲 · SharedArrayBuffer、Atomics 与数据竞争
 * 课程页：/concurrency/shared-memory
 * 运行：node examples/lessons/057-shared-memory.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：对比普通累加与 Atomics 原子累加 =====
import { Worker, isMainThread, workerData } from 'node:worker_threads'

if (isMainThread) {
  const N = 4, LOOP = 20000
  const sab = new SharedArrayBuffer(4)
  const view = new Int32Array(sab)
  const workers = Array.from({ length: N }, () => new Worker(new URL(import.meta.url), {
    workerData: { sab, loop: LOOP },
  }))
  await Promise.all(workers.map(w => new Promise((res, rej) => {
    w.on('exit', res)
    w.on('error', rej)
  })))
  console.log('原子累加结果:', Atomics.load(view, 0), '期望:', N * LOOP)

  const plain = new Int32Array(new SharedArrayBuffer(4))
  for (let i = 0; i < N * LOOP; i++) plain[0]++   // 单线程对照
  console.log('单线程普通累加:', plain[0])
  console.log('多线程普通累加会丢失更新，故这里用 Atomics 保证正确')
} else {
  const { sab, loop } = workerData
  const v = new Int32Array(sab)
  for (let i = 0; i < loop; i++) Atomics.add(v, 0, 1)
}

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 原子累加结果: 80000 期望: 80000
// 单线程普通累加: 80000
// 多线程普通累加会丢失更新，故这里用 Atomics 保证正确
