/**
 * 第 066 讲 · node:test 与单元测试的组织方式
 * 课程页：/engineering/node-test
 * 运行：node examples/lessons/066-node-test.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用 node:test 写一组可重复用例 =====
import test, { describe, it, beforeEach } from 'node:test'
import assert from 'node:assert/strict'

function parsePort(raw) {
  const n = Number(raw)
  if (!Number.isInteger(n) || n < 1 || n > 65535) throw new RangeError('bad port')
  return n
}

describe('parsePort', () => {
  let calls
  beforeEach(() => { calls = 0 })
  it('接受合法端口', () => {
    calls++
    assert.equal(parsePort('3000'), 3000)
    assert.equal(calls, 1)
  })
  it('拒绝 0、负数与越界', () => {
    for (const bad of ['0', '-1', '70000']) assert.throws(() => parsePort(bad), RangeError)
  })
  it('拒绝非整数与空值', () => {
    for (const bad of ['3.5', '', 'abc']) assert.throws(() => parsePort(bad), RangeError)
  })
  it('异步分支也要被 await', async () => {
    await assert.rejects(async () => { throw new Error('x') }, /x/)
  })
})
console.log('运行：node --test examples/lessons/066-node-test.mjs')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 运行：node --test examples/lessons/066-node-test.mjs
// （node --test 会输出 4 个通过用例的 TAP 结果）
