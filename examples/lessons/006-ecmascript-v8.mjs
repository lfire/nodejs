/**
 * 第 006 讲 · ECMAScript、宿主环境与 V8 的分工
 * 课程页：/basics/ecmascript-v8
 * 运行：node examples/lessons/006-ecmascript-v8.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：区分语言内置与宿主注入 =====
import inspector from 'node:inspector'

console.log('语言内置:', typeof Object, typeof Promise, typeof Array.from)
console.log('Node 注入:', typeof process, typeof Buffer, typeof setImmediate)
console.log('浏览器没有 node: 前缀模块:', typeof globalThis.document)

const src = 'function add(a, b) { return a + b }'
console.log('这段源码由 V8 解析并编译，长度', src.length)
console.log('Inspector 可用，可做 CPU/堆采样:', typeof inspector.Session === 'function')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 语言内置: function function function
// Node 注入: object function function
// 浏览器没有 node: 前缀模块: undefined
// 这段源码由 V8 解析并编译，长度 36
// Inspector 可用，可做 CPU/堆采样: true
