/**
 * 专题：TypeScript 工程化深潜
 * 课程页：/topics/ts-nodejs
 * 运行：node examples/topics/ts-nodejs.mjs
 */

// 取自第 063 讲的最小示例，其余片段见专题页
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
