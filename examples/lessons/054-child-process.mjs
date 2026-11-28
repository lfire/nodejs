/**
 * 第 054 讲 · spawn / exec / fork 与 stdio 管道
 * 课程页：/concurrency/child-process
 * 运行：node examples/lessons/054-child-process.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：安全地启动子进程并消费输出 =====
import { spawn, execFile } from 'node:child_process'
import { promisify } from 'node:util'

const run = promisify(execFile)
const { stdout } = await run(process.execPath, ['--version'])
console.log('execFile 输出:', stdout.trim())

const ps = spawn(process.execPath, ['-e', "console.log('a');console.error('e')"])
let out = '', err = ''
ps.stdout.on('data', c => out += c)
ps.stderr.on('data', c => err += c)
const { code, signal } = await new Promise(resolve => ps.on('close', (...a) =>
  resolve({ code: a[0], signal: a[1] })))
console.log('stdout:', JSON.stringify(out.trim()))
console.log('stderr:', JSON.stringify(err.trim()))
console.log('退出码/信号:', code, signal)
console.log('注入风险提示：永远不要把用户输入拼进 shell 命令字符串')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// execFile 输出: v20.x.x
// stdout: "a"
// stderr: "e"
// 退出码/信号: 0 null
// 注入风险提示：永远不要把用户输入拼进 shell 命令字符串
