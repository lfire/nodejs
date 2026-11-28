/**
 * 第 098 讲 · 错误分类、重试策略与兜底
 * 课程页：/security/error-strategy
 * 运行：node examples/lessons/098-error-strategy.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：错误分类驱动的重试决策 =====
function classify(err) {
  if (err.code === 'ETIMEDOUT' || err.code === 'ECONNRESET' || err.status >= 500)
    return { retryable: true, reason: '临时故障' }
  if (err.status >= 400 && err.status < 500)
    return { retryable: false, reason: '客户端错误' }
  if (err instanceof TypeError) return { retryable: false, reason: '编程错误' }
  return { retryable: false, reason: '未知' }
}
const delay = ms => new Promise(r => setTimeout(r, ms))

async function call(fn, { times = 3, budgetMs = 200 } = {}) {
  const started = Date.now()
  for (let i = 0; i < times; i++) {
    try { return await fn() }
    catch (e) {
      const c = classify(e)
      const elapsed = Date.now() - started
      if (!c.retryable || i === times - 1 || elapsed > budgetMs)
        throw Object.assign(e, { decision: c.reason, attempts: i + 1 })
      await delay(10 * 2 ** i + Math.random() * 10)
    }
  }
}
let n = 0
async function flaky() { if (++n < 3) throw Object.assign(new Error('503'), { status: 503 }); return 'ok' }
console.log('可重试:', await call(flaky), '尝试次数:', n)
console.log('不可重试:', await call(async () => { throw Object.assign(new Error('bad'), { status: 400 }) }).catch(e => e.decision))

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 可重试: ok 尝试次数: 3
// 不可重试: 客户端错误
