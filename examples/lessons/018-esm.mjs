/**
 * 第 018 讲 · Node 中的 ESM：解析、实例化与求值
 * 课程页：/runtime/esm
 * 运行：node examples/lessons/018-esm.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：观察活绑定与动态导入 =====
import { createRequire } from 'node:module'
const require = createRequire(import.meta.url)

// 用内置模块演示 import() 的动态导入形态
const path = await import('node:path')
console.log('动态导入:', typeof path.join)

// ESM 的 import.meta.url 是模块自身的 URL
console.log('当前模块 URL:', import.meta.url.startsWith('file:'))

// 顶层 await 只在 ESM 求值阶段合法
const started = await Promise.resolve('求值完成')
console.log(started)

// createRequire 是在 ESM 里加载 CommonJS 的官方桥
console.log('桥接 CJS:', typeof require('node:os').platform)

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 动态导入: function
// 当前模块 URL: true
// 求值完成
// 桥接 CJS: function
