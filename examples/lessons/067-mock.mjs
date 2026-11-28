/**
 * 第 067 讲 · 测试替身：时间、网络、随机与模块替换
 * 课程页：/engineering/mock
 * 运行：node examples/lessons/067-mock.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用注入与 mock.timers 写稳定测试 =====
import test, { mock } from 'node:test'
import assert from 'node:assert/strict'

// 把时钟与下游作为注入点，测试里给可控实现
function createService({ now = () => Date.now(), fetchUser = async () => ({ id: 1 }) } = {}) {
  return {
    async describe(id) {
      const user = await fetchUser(id)
      return { ...user, at: now() }
    },
  }
}

test('时间与下游都被替换，结果稳定', async () => {
  const svc = createService({ now: () => 1000, fetchUser: async id => ({ id, name: 'Ada' }) })
  assert.deepEqual(await svc.describe(7), { id: 7, name: 'Ada', at: 1000 })
})

test('mock.timers 推进虚拟时间，不用真的等待', () => {
  mock.timers.enable({ apis: ['setTimeout'] })
  let fired = false
  setTimeout(() => { fired = true }, 60_000)
  mock.timers.tick(60_000)
  assert.equal(fired, true)
  mock.timers.reset()
})
console.log('运行：node --test examples/lessons/067-mock.mjs')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 运行：node --test examples/lessons/067-mock.mjs
// （以下省略 TAP 明细；两个用例通过，第二个不需要真的等 60 秒）
