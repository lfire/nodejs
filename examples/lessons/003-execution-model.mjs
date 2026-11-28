/**
 * 第 003 讲 · 从源码到执行：一次 node 命令的完整链路
 * 课程页：/guide/execution-model
 * 运行：node examples/lessons/003-execution-model.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用一次启动把阶段打点 =====
import { getHeapStatistics } from 'node:v8'

console.log('[1] 用户模块开始求值')
const heapMB = +(getHeapStatistics().total_heap_size / 1024 ** 2).toFixed(1)
console.log('[2] V8 堆已分配约', heapMB, 'MB')

const t = setTimeout(() => console.log('[4] 定时器回调'), 10)
Promise.resolve().then(() => console.log('[3] 微任务先于定时器'))
t.unref()  // 只影响「进程能否被它拖住」，不影响回调本身
console.log('[5] 同步代码结束，准备进入事件循环')

// 留一个仍被引用的定时器，进程才不会在 [4] 触发前退出
setTimeout(() => {}, 30)

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// [1] 用户模块开始求值
// [2] V8 堆已分配约 5.2 MB
// [5] 同步代码结束，准备进入事件循环
// [3] 微任务先于定时器
// [4] 定时器回调
