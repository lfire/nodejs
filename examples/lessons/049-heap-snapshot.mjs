/**
 * 第 049 讲 · 堆快照、分配时间线与对比分析
 * 课程页：/core/heap-snapshot
 * 运行：node examples/lessons/049-heap-snapshot.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用内置 API 生成堆快照 =====
import { getHeapSnapshot } from 'node:v8'
import { createWriteStream } from 'node:fs'
import { pipeline } from 'node:stream/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const file = join(tmpdir(), 'nodejs-heap-demo.heapsnapshot')
await pipeline(getHeapSnapshot(), createWriteStream(file))
console.log('已生成:', file)
console.log('提示：真实排查要拍「业务前 / 业务后 / 清理后」三张做对比')
console.log('Chrome DevTools → Memory → Load 导入 .heapsnapshot')
console.log('对比视图按 Delta / Retained Size 排序，沿 retaining path 回追')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 已生成: /var/folders/.../T/nodejs-heap-demo.heapsnapshot
// 提示：真实排查要拍「业务前 / 业务后 / 清理后」三张做对比
// Chrome DevTools → Memory → Load 导入 .heapsnapshot
// 对比视图按 Delta / Retained Size 排序，沿 retaining path 回追
