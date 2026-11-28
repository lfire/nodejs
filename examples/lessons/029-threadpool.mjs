/**
 * 第 029 讲 · libuv 线程池与阻塞的分界线
 * 课程页：/async/threadpool
 * 运行：node examples/lessons/029-threadpool.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：并发提交线程池任务并观察耗时 =====
import { pbkdf2 } from 'node:crypto'
import { performance } from 'node:perf_hooks'
import { promisify } from 'node:util'

const hash = promisify(pbkdf2)
const N = 8
const t0 = performance.now()
await Promise.all(Array.from({ length: N }, (_, i) =>
  hash('pw', 'salt', 120000, 32, 'sha256').then(() => `job${i}`)))
console.log('并发任务数:', N)
console.log('总耗时(ms):', +(performance.now() - t0).toFixed(1))
console.log('线程池大小:', process.env.UV_THREADPOOL_SIZE || 4, '(默认)')
console.log('提示：分别用 UV_THREADPOOL_SIZE=1 / 4 / 8 运行对比')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 并发任务数: 8
// 总耗时(ms): 视机器与迭代次数而定
// 线程池大小: 4 (默认)
// 提示：分别用 UV_THREADPOOL_SIZE=1 / 4 / 8 运行对比
