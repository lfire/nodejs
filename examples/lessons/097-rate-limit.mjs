/**
 * 第 097 讲 · 限流算法与熔断降级
 * 课程页：/security/rate-limit
 * 运行：node examples/lessons/097-rate-limit.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：令牌桶与熔断状态机 =====
class TokenBucket {
  constructor(capacity, refillPerSec) { this.capacity = capacity; this.rate = refillPerSec; this.tokens = capacity; this.last = Date.now() }
  take(n = 1) {
    const now = Date.now()
    this.tokens = Math.min(this.capacity, this.tokens + (now - this.last) / 1000 * this.rate)
    this.last = now
    if (this.tokens < n) return false
    this.tokens -= n
    return true
  }
}
const bucket = new TokenBucket(3, 1)
console.log('连续 5 次:', Array.from({ length: 5 }, () => bucket.take() ? '放行' : '限流').join(' '))

class Breaker {
  constructor(threshold, cooldown) { this.threshold = threshold; this.cooldown = cooldown; this.fail = 0; this.state = 'closed'; this.openedAt = 0 }
  call(ok) {
    const now = Date.now()
    if (this.state === 'open') {
      if (now - this.openedAt < this.cooldown) return 'fast-fail'
      this.state = 'half-open'
    }
    if (!ok) {
      this.fail++
      if (this.fail >= this.threshold) { this.state = 'open'; this.openedAt = now }
      return 'failed'
    }
    this.fail = 0
    if (this.state === 'half-open') this.state = 'closed'
    return 'ok'
  }
}
const b = new Breaker(2, 50)
console.log('熔断序列:', [b.call(false), b.call(false), b.call(true), b.state].join(' -> '))

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 连续 5 次: 放行 放行 放行 限流 限流
// 熔断序列: failed -> failed -> fast-fail -> open
