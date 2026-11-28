/**
 * 第 031 讲 · 异步错误传播、边界与进程兜底
 * 课程页：/async/async-errors
 * 运行：node examples/lessons/031-async-errors.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：三种错误边界对照 =====
import { EventEmitter } from 'node:events'

async function awaited() { throw new Error('可捕获') }
try { await awaited() } catch (e) { console.log('await 边界:', e.message) }

const em = new EventEmitter()
em.on('error', e => console.log('error 事件:', e.message))
em.emit('error', new Error('来自 emitter'))

function wrap(cb) {
  return new Promise((resolve, reject) => {
    cb((err, value) => {
      if (err) return reject(err)   // 必须 return
      resolve(value)
    })
  })
}
try { await wrap(done => done(new Error('回调错误'))) }
catch (e) { console.log('包装后:', e.message) }

process.on('unhandledRejection', reason => console.log('兜底记录:', String(reason)))
Promise.reject(new Error('漏网'))

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// await 边界: 可捕获
// error 事件: 来自 emitter
// 包装后: 回调错误
// 兜底记录: Error: 漏网
