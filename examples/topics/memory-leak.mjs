/**
 * 专题：内存泄漏排查实战
 * 课程页：/topics/memory-leak
 * 运行：node examples/topics/memory-leak.mjs
 */

// 取自第 047 讲的最小示例，其余片段见专题页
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
