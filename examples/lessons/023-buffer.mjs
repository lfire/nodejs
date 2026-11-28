/**
 * 第 023 讲 · Buffer、TypedArray 与字符编码
 * 课程页：/runtime/buffer
 * 运行：node examples/lessons/023-buffer.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：共享内存与多字节字符截断 =====
import { StringDecoder } from 'node:string_decoder'

const src = Buffer.from('你好Node', 'utf8')
console.log('字节数:', src.length, '字符数:', src.toString().length)

const view = src.subarray(0, 3)
console.log('前 3 字节直接转字符串:', JSON.stringify(view.toString('utf8')))

const dec = new StringDecoder('utf8')
console.log('StringDecoder 第一段:', JSON.stringify(dec.write(Buffer.from([0xe4, 0xbd]))))
console.log('StringDecoder 补完整:', JSON.stringify(dec.write(Buffer.from([0xa0]))))

const copy = Buffer.from(src.subarray(0, 2))
copy[0] = 0x00
console.log('from 是副本，原 Buffer 不变:', src[0] !== 0)

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 字节数: 11 字符数: 7
// 前 3 字节直接转字符串: "你"
// StringDecoder 第一段: ""
// StringDecoder 补完整: "你"
// from 是副本，原 Buffer 不变: true
