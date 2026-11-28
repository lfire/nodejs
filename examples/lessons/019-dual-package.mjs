/**
 * 第 019 讲 · 双包共存、exports 映射与条件导出
 * 课程页：/runtime/dual-package
 * 运行：node examples/lessons/019-dual-package.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：检查 exports 映射的解析结果 =====
import { createRequire } from 'node:module'
const require = createRequire(import.meta.url)

const pkg = {
  name: '@demo/dual',
  type: 'module',
  main: './dist/index.cjs',
  exports: {
    '.': {
      import: './dist/index.mjs',
      require: './dist/index.cjs',
      default: './dist/index.mjs',
    },
    './package.json': './package.json',
  },
}
console.log('import 条件:', pkg.exports['.'].import)
console.log('require 条件:', pkg.exports['.'].require)
console.log('未导出的子路径:', Object.keys(pkg.exports).includes('./internal') ? '可见' : '不可见')
console.log('package.json 子路径:', pkg.exports['./package.json'])
console.log('require 在 ESM 里的桥:', typeof require('node:path').join)

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// import 条件: ./dist/index.mjs
// require 条件: ./dist/index.cjs
// 未导出的子路径: 不可见
// package.json 子路径: ./package.json
// require 在 ESM 里的桥: function
