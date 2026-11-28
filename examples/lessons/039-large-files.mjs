/**
 * 第 039 讲 · 大文件处理、逐行解析与内存边界
 * 课程页：/stream/large-files
 * 运行：node examples/lessons/039-large-files.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：流式统计一个大文件 =====
import { createReadStream, createWriteStream } from 'node:fs'
import { createInterface } from 'node:readline'
import { Transform } from 'node:stream'
import { pipeline } from 'node:stream/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { writeFile } from 'node:fs/promises'

const src = join(tmpdir(), 'big-lines-demo.log')
await writeFile(src, Array.from({ length: 5000 }, (_, i) =>
  `${i % 7 === 0 ? 'ERROR' : 'INFO'} line ${i}`).join('\n'))

const rl = createInterface({ input: createReadStream(src), crlfDelay: Infinity })
let errors = 0, total = 0
for await (const line of rl) {
  total++
  if (line.startsWith('ERROR')) errors++
}
console.log('总行数:', total, 'ERROR:', errors)
console.log('峰值内存只与单行长度相关，不随总行数增长')

const out = join(tmpdir(), 'big-lines-summary.txt')
await pipeline(
  createReadStream(src),
  new Transform({ transform(c, _e, cb) { cb(null, String(c).toUpperCase()) } }),
  createWriteStream(out),
)
console.log('转换写出完成')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 总行数: 5000 ERROR: 715
// 峰值内存只与单行长度相关，不随总行数增长
// 转换写出完成
