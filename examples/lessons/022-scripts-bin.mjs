/**
 * 第 022 讲 · npm scripts、生命周期与 bin 全局指令
 * 课程页：/runtime/scripts-bin
 * 运行：node examples/lessons/022-scripts-bin.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：观察脚本注入的环境与 PATH =====
import { execFileSync } from 'node:child_process'

console.log('npm 注入的包变量示例:', process.env.npm_package_name || '(直接运行时为空)')
console.log('PATH 含 .bin:', (process.env.PATH || '').includes('node_modules/.bin'))

const out = execFileSync(process.execPath, ['--version'], { encoding: 'utf8' }).trim()
console.log('子进程 node 版本:', out)
console.log('参数透传示意: npm run test -- --grep async')
console.log('生命周期示意: prebuild -> build -> postbuild')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// npm 注入的包变量示例: (直接运行时为空)
// PATH 含 .bin: false
// 子进程 node 版本: v20.x.x
// 参数透传示意: npm run test -- --grep async
// 生命周期示意: prebuild -> build -> postbuild
