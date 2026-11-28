/**
 * 第 121 讲 · V8 Isolate、嵌入与内存上限
 * 课程页：/advanced/v8-embed
 * 运行：node examples/lessons/121-v8-embed.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：读取 Isolate 相关指标 =====
import { getHeapStatistics, getHeapSpaceStatistics } from 'node:v8'
import { availableParallelism } from 'node:os'
import { isMainThread } from 'node:worker_threads'

const h = getHeapStatistics()
console.log('是否主线程:', isMainThread, '可用并行度:', availableParallelism())
console.log('堆上限 MB:', +(h.heap_size_limit / 1e6).toFixed(0))
console.log('已用 / 总堆 MB:', +(h.used_heap_size / 1e6).toFixed(1), '/', +(h.total_heap_size / 1e6).toFixed(1))
console.log('堆外内存不计入该上限：Buffer、ArrayBuffer 外部存储、原生插件')
for (const s of getHeapSpaceStatistics().slice(0, 3))
  console.log(' 空间:', s.space_name, +(s.space_used_size / 1e6).toFixed(1), 'MB')
console.log('worker_threads 各建一个 Isolate，因此不能共享普通对象引用')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 是否主线程: true 可用并行度: <核数>
// 堆上限 MB: <数值>
// 已用 / 总堆 MB: ...
// 堆外内存不计入该上限：Buffer、ArrayBuffer 外部存储、原生插件
//  空间: new_space ... / old_space ... / code_space ...
// worker_threads 各建一个 Isolate，因此不能共享普通对象引用
