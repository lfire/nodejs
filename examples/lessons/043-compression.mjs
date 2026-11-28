/**
 * 第 043 讲 · zlib、字符集与编码陷阱
 * 课程页：/stream/compression
 * 运行：node examples/lessons/043-compression.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：流式压缩与 BOM 处理 =====
import { createGzip, createGunzip } from 'node:zlib'
import { Readable } from 'node:stream'
import { pipeline } from 'node:stream/promises'
import { Buffer } from 'node:buffer'

const source = Readable.from(['第一行\n', '第二行\n', '第三行\n'])
const chunks = []
await pipeline(
  source,
  createGzip(),
  createGunzip(),
  async function* (it) { for await (const c of it) chunks.push(c) },
)
console.log('往返结果:', Buffer.concat(chunks).toString('utf8').trim().split('\n').length, '行')

const withBom = Buffer.concat([Buffer.from([0xef, 0xbb, 0xbf]), Buffer.from('{"a":1}')])
console.log('直接 parse:', (() => { try { JSON.parse(withBom.toString()) ; return '成功' } catch { return '失败' } })())
const clean = withBom[0] === 0xef ? withBom.subarray(3).toString('utf8') : withBom.toString('utf8')
console.log('剥离 BOM 后:', JSON.parse(clean).a)

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 往返结果: 3 行
// 直接 parse: 失败
// 剥离 BOM 后: 1
