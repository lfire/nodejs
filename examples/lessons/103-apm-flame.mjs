/**
 * 第 103 讲 · APM、0x 火焰图与 CPU 剖析
 * 课程页：/observability/apm-flame
 * 运行：node examples/lessons/103-apm-flame.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用 Inspector 做一次 CPU 采样 =====
import inspector from 'node:inspector'
import { writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const session = new inspector.Session()
session.connect()
await new Promise((res, rej) => session.post('Profiler.enable', (e) => e ? rej(e) : res()))
await new Promise((res, rej) => session.post('Profiler.start', (e) => e ? rej(e) : res()))

// 制造一个明显的 CPU 热点
let sum = 0
for (let i = 0; i < 3e6; i++) sum += Math.sqrt(i) % 2

const { profile } = await new Promise((res, rej) =>
  session.post('Profiler.stop', (e, r) => e ? rej(e) : res(r)))
const file = join(tmpdir(), 'nodejs-cpu.cpuprofile')
writeFileSync(file, JSON.stringify(profile))
console.log('采样节点数:', profile.nodes?.length ?? 0, 'sum>0:', sum > 0)
console.log('已写入:', file)
console.log('DevTools → Performance → Load profile；找宽且平的自消耗栈顶')
console.log('CPU 不高却慢时改看事件循环延迟与异步资源')
session.disconnect()

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 采样节点数: 若干 sum>0: true
// 已写入: /var/folders/.../T/nodejs-cpu.cpuprofile
// DevTools → Performance → Load profile；找宽且平的自消耗栈顶
// CPU 不高却慢时改看事件循环延迟与异步资源
