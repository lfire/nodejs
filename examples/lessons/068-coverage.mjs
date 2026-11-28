/**
 * 第 068 讲 · 覆盖率、变异测试与测试有效性
 * 课程页：/engineering/coverage
 * 运行：node examples/lessons/068-coverage.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：说明覆盖率盲区的最小实验 =====
import { readFileSync } from 'node:fs'

function classify(n) {
  if (n > 10) return 'high'
  if (n > 0) return 'low'
  return 'non-positive'
}

// 只执行不断言，也能让行覆盖率看起来不错
const results = [classify(20), classify(5), classify(-1)]
console.log('三种输入:', results.join(','))
console.log('但如果没有断言，把 > 改成 >= 测试仍会通过')

// 边界断言才是有效性的来源
import assert from 'node:assert/strict'
assert.equal(classify(10), 'low')     // 恰好等于边界
assert.equal(classify(0), 'non-positive')
assert.equal(classify(11), 'high')
console.log('边界断言通过：这三个值能杀死边界变异体')

console.log('运行 node --experimental-test-coverage --test 查看覆盖率报告')
console.log('覆盖率文件位置提示:', typeof readFileSync === 'function')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 三种输入: high,low,non-positive
// 但如果没有断言，把 > 改成 >= 测试仍会通过
// 边界断言通过：这三个值能杀死边界变异体
// 运行 node --experimental-test-coverage --test 查看覆盖率报告
// 覆盖率文件位置提示: true
