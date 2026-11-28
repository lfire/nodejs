/**
 * 第 020 讲 · package.json 全字段与发布清单
 * 课程页：/runtime/package-json
 * 运行：node examples/lessons/020-package-json.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用 npm 自带能力检查发布清单 =====
import { readFileSync } from 'node:fs'
import { createRequire } from 'node:module'

const require = createRequire(import.meta.url)
const pkg = JSON.parse(readFileSync(new URL('../../package.json', import.meta.url)))

console.log('name/version:', pkg.name, pkg.version)
console.log('type:', pkg.type || '(默认 commonjs)')
console.log('scripts:', Object.keys(pkg.scripts || {}).join(', '))
console.log('devDependencies:', Object.keys(pkg.devDependencies || {}).join(', '))
console.log('files 白名单:', (pkg.files || ['(未声明，按 .gitignore 排除)']).join(', '))
console.log('bin 指令:', Object.keys(pkg.bin || {}).join(', ') || '(无)')
console.log('提示：用 npm publish --dry-run 查看真实发布文件列表')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// name/version: nodejs-zero-to-builder 1.0.0
// type: module
// scripts: dev, build, preview
// devDependencies: vitepress
// files 白名单: (未声明，按 .gitignore 排除)
// bin 指令: (无)
// 提示：用 npm publish --dry-run 查看真实发布文件列表
