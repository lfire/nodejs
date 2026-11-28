/**
 * 第 047 讲 · 堆布局、新生代 / 老生代与 GC 触发
 * 课程页：/core/heap-gc
 * 运行：node examples/lessons/047-heap-gc.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：读取堆指标并触发一次 GC =====
import { getHeapStatistics, getHeapSpaceStatistics } from 'node:v8'

function show(label) {
  const h = getHeapStatistics()
  console.log(label, {
    usedMB: +(h.used_heap_size / 1e6).toFixed(1),
    totalMB: +(h.total_heap_size / 1e6).toFixed(1),
    limitMB: +(h.heap_size_limit / 1e6).toFixed(0),
  })
}
show('初始')
const hold = []
for (let i = 0; i < 2e5; i++) hold.push({ i, tag: 'x'.repeat(20) })
show('分配后')
hold.length = 0
if (global.gc) { global.gc(); show('GC 后') }
else console.log('GC 后: 用 node --expose-gc 运行可观察回落')

for (const s of getHeapSpaceStatistics().slice(0, 3))
  console.log('空间:', s.space_name, +(s.space_used_size / 1e6).toFixed(1), 'MB')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 初始: { usedMB: 约 5, totalMB: 约 6, limitMB: 约 500+ }
// 分配后: { usedMB: 明显上升, totalMB: 上升, limitMB: 不变 }
// GC 后: usedMB 回落（需 --expose-gc）
// 空间: new_space / old_space / code_space 等
