/**
 * 专题：脚手架与 CLI 工程
 * 课程页：/topics/cli-scaffold
 * 运行：node examples/topics/cli-scaffold.mjs
 */

// 取自第 022 讲的最小示例，其余片段见专题页
import { execFileSync } from 'node:child_process'

console.log('npm 注入的包变量示例:', process.env.npm_package_name || '(直接运行时为空)')
console.log('PATH 含 .bin:', (process.env.PATH || '').includes('node_modules/.bin'))

const out = execFileSync(process.execPath, ['--version'], { encoding: 'utf8' }).trim()
console.log('子进程 node 版本:', out)
console.log('参数透传示意: npm run test -- --grep async')
console.log('生命周期示意: prebuild -> build -> postbuild')
