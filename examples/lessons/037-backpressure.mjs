/**
 * 第 037 讲 · highWaterMark、pipe 与背压传播
 * 课程页：/stream/backpressure
 * 运行：node examples/lessons/037-backpressure.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：手写一次带背压的写入 =====
import { Writable } from 'node:stream'
import { once } from 'node:events'

const slow = new Writable({
  highWaterMark: 4,
  write(chunk, _enc, cb) { setTimeout(cb, 5) },  // 模拟慢消费
})

let written = 0, waits = 0
for (let i = 0; i < 20; i++) {
  const ok = slow.write(`row-${i}\n`)
  written++
  if (!ok) { waits++; await once(slow, 'drain') }
}
slow.end()
await once(slow, 'finish')
console.log('写入行数:', written)
console.log('等待 drain 次数:', waits)
console.log('水位线:', slow.writableHighWaterMark)

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 写入行数: 20
// 等待 drain 次数: 若干次（取决于写入节奏）
// 水位线: 4
