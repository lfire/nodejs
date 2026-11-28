/**
 * 第 106 讲 · 分布式追踪、OpenTelemetry 与采样
 * 课程页：/observability/tracing
 * 运行：node examples/lessons/106-tracing.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用上下文传播构造一条调用链 =====
import { AsyncLocalStorage } from 'node:async_hooks'
import { randomUUID } from 'node:crypto'

const als = new AsyncLocalStorage()
const spans = []
function startSpan(name) {
  const parent = als.getStore()
  const span = {
    traceId: parent?.traceId ?? randomUUID().slice(0, 16),
    spanId: randomUUID().slice(0, 8),
    parentSpanId: parent?.spanId ?? null,
    name, start: 1,
  }
  spans.push(span)
  return { span, ctx: { traceId: span.traceId, spanId: span.spanId } }
}
async function withSpan(name, fn) {
  const { ctx } = startSpan(name)
  return als.run(ctx, async () => {
    const out = await fn(ctx)
    spans.at(-1).end = 2
    return out
  })
}
await withSpan('gateway', async (ctx) => {
  await withSpan('order-service', async () => {
    await withSpan('db.query', async () => {})
  })
  console.log('跨进程传播头: traceparent=00-' + ctx.traceId + '-' + ctx.spanId + '-01')
})
console.log('span 数:', spans.length)
for (const s of spans) console.log(' ', s.name, 'parent=', s.parentSpanId ?? 'root', 'trace=', s.traceId.slice(0, 6))

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 跨进程传播头: traceparent=00-<traceId>-<spanId>-01
// span 数: 3
//   gateway parent= root trace= <6 位>
//   order-service parent= <8 位> trace= <6 位>
//   db.query parent= <8 位> trace= <6 位>
