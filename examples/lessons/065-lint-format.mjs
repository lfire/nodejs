/**
 * 第 065 讲 · ESLint / Prettier / editorconfig 与门禁
 * 课程页：/engineering/lint-format
 * 运行：node examples/lessons/065-lint-format.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：一条命令检查格式与规范 =====
import { readFileSync } from 'node:fs'

// 用真实文件演示「门禁要检查什么」，避免依赖额外工具链
const file = new URL('./eslint.config.js', import.meta.url)
const demo = `export default [
  { files: ['**/*.mjs'], rules: { 'no-unused-vars': 'error' } },
]`
console.log('扁平配置示例:', demo.split('\n')[0])
console.log('规则数:', (demo.match(/'/g) || []).length / 2)

const pkg = JSON.parse(readFileSync(new URL('../../package.json', import.meta.url)))
console.log('现有 scripts:', Object.keys(pkg.scripts || {}).join(', '))
console.log('建议聚合命令: "check": "npm run lint && npm run typecheck && npm run test"')
console.log('提交前只跑快检查，重测试留给 CI')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 扁平配置示例: export default [
// 规则数: 4
// 现有 scripts: dev, build, preview
// 建议聚合命令: "check": "npm run lint && npm run typecheck && npm run test"
// 提交前只跑快检查，重测试留给 CI
