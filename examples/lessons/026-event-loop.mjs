/**
 * 第 026 讲 · 事件循环六阶段与一次 tick 的完整路径
 * 课程页：/async/event-loop
 * 运行：node examples/lessons/026-event-loop.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：阶段顺序与 poll 的影响 =====
import { readFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { writeFile } from 'node:fs/promises'

const file = join(tmpdir(), 'loop-demo.txt')
await writeFile(file, 'ok')

setTimeout(() => console.log('[timer]'), 0)
setImmediate(() => console.log('[immediate 顶层]'))
Promise.resolve().then(() => console.log('[microtask]'))

await readFile(file, 'utf8')
setImmediate(() => console.log('[immediate 在 IO 回调后]'))
setTimeout(() => console.log('[timer 在 IO 回调后]'), 0)
console.log('[同步结束]')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// [microtask]
// [immediate 顶层]
// [timer]
// [同步结束]
// [immediate 在 IO 回调后]
// [timer 在 IO 回调后]
