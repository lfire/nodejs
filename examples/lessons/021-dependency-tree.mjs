/**
 * 第 021 讲 · 依赖树、锁文件与 npm / pnpm / yarn
 * 课程页：/runtime/dependency-tree
 * 运行：node examples/lessons/021-dependency-tree.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：读出本机依赖树的形状 =====
import { readFileSync, existsSync } from 'node:fs'
import { createRequire } from 'node:module'

const require = createRequire(import.meta.url)
const lockPath = new URL('../../package-lock.json', import.meta.url)
const lock = existsSync(lockPath) ? JSON.parse(readFileSync(lockPath)) : null

console.log('锁文件版本:', lock?.lockfileVersion ?? '(无)')
console.log('记录包数:', lock ? Object.keys(lock.packages || {}).length : 0)
console.log('根包:', lock?.packages?.['']?.name ?? '(无)')

// 演示解析优先级：内置模块 -> node_modules -> 抛错
console.log('内置模块解析:', require.resolve('node:fs'))
try { require.resolve('some-package-not-installed') }
catch (e) { console.log('未安装时的错误码:', e.code) }

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 锁文件版本: 3
// 记录包数: 127
// 根包: nodejs-zero-to-builder
// 内置模块解析: node:fs
// 未安装时的错误码: MODULE_NOT_FOUND
