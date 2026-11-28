/**
 * 第 017 讲 · CommonJS 加载原理、模块包装与 require 缓存
 * 课程页：/runtime/commonjs
 * 运行：node examples/lessons/017-commonjs.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：观察 require 缓存与包装 =====
import { createRequire } from 'node:module'
const require = createRequire(import.meta.url)

// 用内置模块观察缓存对象与解析结果
console.log('解析:', require.resolve('node:fs'))
const fs1 = require('node:fs')
const fs2 = require('node:fs')
console.log('同一引用:', fs1 === fs2)

console.log('module 包装注入了这些参数（示意）:')
console.log(['exports', 'require', 'module', '__filename', '__dirname'].join(', '))

const cacheKeys = Object.keys(require.cache).length
console.log('当前进程缓存条目数:', cacheKeys)
console.log('删除缓存可强制下次重新执行: delete require.cache[id]')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 解析: node:fs
// 同一引用: true
// module 包装注入了这些参数（示意）:
// exports, require, module, __filename, __dirname
// 当前进程缓存条目数: <数字>
// 删除缓存可强制下次重新执行: delete require.cache[id]
