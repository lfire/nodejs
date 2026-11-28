/**
 * 专题：测试体系深潜
 * 课程页：/topics/testing-deep
 * 运行：node examples/topics/testing-deep.mjs
 */

// 取自第 066 讲的最小示例，其余片段见专题页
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
