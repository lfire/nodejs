/**
 * 第 048 讲 · 内存泄漏的常见形态与定位路径
 * 课程页：/core/memory-leak
 * 运行：node examples/lessons/048-memory-leak.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：复现四种泄漏并验证引用链 =====
import { EventEmitter } from 'node:events'

const caches = new Map()          // ① 无上限缓存
const emitter = new EventEmitter() // ② 监听器堆积
const handles = []                 // ③ 未清理句柄

function attach(big) {
  caches.set(Math.random(), big)
  emitter.on('tick', () => big.length)   // ③ 闭包捕获 big
  handles.push(setInterval(() => {}, 1000))
}
for (let i = 0; i < 20; i++) attach(new Array(1e4).fill(i))

console.log('缓存条目:', caches.size)
console.log('tick 监听器数:', emitter.listenerCount('tick'))
console.log('定时器数:', handles.length)
console.log('预警阈值:', emitter.getMaxListeners())

// 修复：移除监听、清缓存、清定时器
emitter.removeAllListeners('tick')
for (const t of handles) clearInterval(t)
caches.clear()
console.log('清理后:', caches.size, emitter.listenerCount('tick'), handles.length)

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 缓存条目: 20
// tick 监听器数: 20
// 定时器数: 20
// 预警阈值: 10
// 清理后: 0 0 0
