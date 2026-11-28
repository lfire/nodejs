/**
 * 第 036 讲 · 四种流、状态机与事件契约
 * 课程页：/stream/stream-model
 * 运行：node examples/lessons/036-stream-model.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：流动模式与拉取模式 =====
import { Readable } from 'node:stream'

const flowing = Readable.from(['a', 'b', 'c'])
flowing.on('data', chunk => console.log('flowing:', chunk))
flowing.on('end', () => console.log('flowing end'))
await new Promise(r => flowing.on('end', r))

const paused = Readable.from(['x', 'y', 'z'])
for await (const chunk of paused) console.log('paused:', chunk)

const duplexish = Readable.from([1, 2, 3])
console.log('是否 Readable:', duplexish.readable === true)
console.log('对象模式:', duplexish.readableObjectMode)

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// flowing: a
// flowing: b
// flowing: c
// flowing end
// paused: x
// paused: y
// paused: z
// 是否 Readable: true
// 对象模式: true
