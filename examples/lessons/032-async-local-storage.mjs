/**
 * 第 032 讲 · AsyncLocalStorage 与请求级上下文
 * 课程页：/async/async-local-storage
 * 运行：node examples/lessons/032-async-local-storage.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：两个并发请求各自的上下文 =====
import { AsyncLocalStorage } from 'node:async_hooks'

const als = new AsyncLocalStorage()
const delay = ms => new Promise(r => setTimeout(r, ms))

function log(stage) {
  const ctx = als.getStore()
  console.log(`[${ctx?.traceId ?? '-'}] ${stage}`)
}

async function handle(traceId, ms) {
  return als.run({ traceId }, async () => {
    log('收到请求')
    await delay(ms)
    log('下游返回')
    await Promise.resolve().then(() => log('微任务里'))
    return traceId
  })
}

await Promise.all([handle('A-1', 20), handle('B-2', 5)])
log('作用域外')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// [A-1] 收到请求
// [B-2] 收到请求
// [B-2] 下游返回
// [B-2] 微任务里
// [A-1] 下游返回
// [A-1] 微任务里
// [-] 作用域外
