/**
 * 第 070 讲 · 版本语义、变更日志与发布 npm
 * 课程页：/engineering/release
 * 运行：node examples/lessons/070-release.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：发布前自检脚本 =====
import { readFileSync, existsSync } from 'node:fs'

const pkg = JSON.parse(readFileSync(new URL('../../package.json', import.meta.url)))
const check = (name, ok) => console.log(ok ? 'PASS' : 'FAIL', name)

check('版本号符合语义化', /^\d+\.\d+\.\d+(?:-[\w.]+)?$/.test(pkg.version))
check('声明了入口或 exports', !!(pkg.main || pkg.exports))
check('private 未误开', pkg.private !== true)
check('声明了 engines', !!pkg.engines)
check('有 check 脚本', !!pkg.scripts?.check)
check('锁文件存在', existsSync(new URL('../../package-lock.json', import.meta.url)))
console.log('当前版本:', pkg.version)
console.log('发布前执行：npm publish --dry-run 查看真实文件清单')
console.log('发布后验证：在临时目录 npm install <pkg> 并运行入口')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// PASS 版本号符合语义化
// FAIL 声明了入口或 exports
// FAIL private 未误开
// FAIL 声明了 engines
// FAIL 有 check 脚本
// PASS 锁文件存在
// 当前版本: 1.0.0
// 发布前执行：npm publish --dry-run 查看真实文件清单
// 发布后验证：在临时目录 npm install <pkg> 并运行入口
