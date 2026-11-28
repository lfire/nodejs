/**
 * 第 015 讲 · 阶段综合：手写符合 A+ 的 Promise
 * 课程页：/basics/capstone
 * 运行：node examples/lessons/015-capstone.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：最小 A+ 实现与自检 =====
class MyPromise {
  constructor(executor) {
    this.state = 'pending'; this.value = undefined
    this.onFulfilled = []; this.onRejected = []
    const resolve = (v) => {
      if (v instanceof MyPromise) return v.then(resolve, reject)
      if (this.state !== 'pending') return
      this.state = 'fulfilled'; this.value = v
      this.onFulfilled.forEach(fn => fn())
    }
    const reject = (r) => {
      if (this.state !== 'pending') return
      this.state = 'rejected'; this.value = r
      this.onRejected.forEach(fn => fn())
    }
    try { executor(resolve, reject) } catch (e) { reject(e) }
  }
  then(onOk, onErr) {
    const next = new MyPromise((resolve, reject) => {
      const run = (fn, fallback) => queueMicrotask(() => {
        if (typeof fn !== 'function') return fallback()
        try { resolve(fn(this.value)) } catch (e) { reject(e) }
      })
      if (this.state === 'fulfilled') run(onOk, () => resolve(this.value))
      else if (this.state === 'rejected') run(onErr, () => reject(this.value))
      else {
        this.onFulfilled.push(() => run(onOk, () => resolve(this.value)))
        this.onRejected.push(() => run(onErr, () => reject(this.value)))
      }
    })
    return next
  }
  catch(fn) { return this.then(undefined, fn) }
  static resolve(v) { return new MyPromise(r => r(v)) }
  static all(list) {
    return new MyPromise((resolve, reject) => {
      const out = []; let left = list.length
      if (!left) return resolve(out)
      list.forEach((p, i) => MyPromise.resolve(p).then(
        v => { out[i] = v; if (--left === 0) resolve(out) }, reject))
    })
  }
}

new MyPromise(r => r(1)).then(v => v + 1).then(console.log)
new MyPromise((_, j) => j(new Error('x'))).catch(e => e.message).then(console.log)
console.log('同步结束，回调应在之后打印')
MyPromise.all([MyPromise.resolve('A'), MyPromise.resolve('B')]).then(console.log)

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 同步结束，回调应在之后打印
// 2
// x
// [ 'A', 'B' ]
