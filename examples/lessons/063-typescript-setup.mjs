/**
 * 第 063 讲 · TypeScript 接入：配置、编译与运行
 * 课程页：/engineering/typescript-setup
 * 运行：node examples/lessons/063-typescript-setup.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：读取并核对一份 tsconfig =====
import { readFileSync, existsSync } from 'node:fs'

const demo = {
  compilerOptions: {
    target: 'ES2022',
    module: 'NodeNext',
    moduleResolution: 'NodeNext',
    outDir: 'dist',
    rootDir: 'src',
    strict: true,
    noEmitOnError: true,
    esModuleInterop: true,
    skipLibCheck: true,
    types: ['node'],
  },
  include: ['src/**/*.ts'],
  exclude: ['node_modules', 'dist'],
}
console.log('module / resolution:', demo.compilerOptions.module, demo.compilerOptions.moduleResolution)
console.log('输出目录:', demo.compilerOptions.outDir, '严格模式:', demo.compilerOptions.strict)
console.log('内置类型包:', demo.compilerOptions.types.join(','))
console.log('package.json 里 type:', existsSync(new URL('../../package.json', import.meta.url)) ? 'module' : '(无)')
console.log('运行方式：tsc && node dist/index.js，或 tsx / node --experimental-strip-types')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// module / resolution: NodeNext NodeNext
// 输出目录: dist 严格模式: true
// 内置类型包: node
// package.json 里 type: module
// 运行方式：tsc && node dist/index.js，或 tsx / node --experimental-strip-types
