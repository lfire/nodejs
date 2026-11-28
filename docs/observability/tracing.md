---
title: 第 106 讲 分布式追踪、OpenTelemetry 与采样
description: 能串起跨服务的 span 并控制采样成本；可观测与线上排查 · 高阶 · 约 55 分钟
---

# 第 106 讲 · 分布式追踪、OpenTelemetry 与采样

一次请求穿过网关、业务服务、数据库与消息队列，单看每个服务的日志都无法还原全貌。分布式追踪用 traceId/spanId 把这条路径显式记录下来，并靠采样把成本控制在可接受范围。

<StageHeader stage='可观测与线上排查' level='高阶' time='55 分钟' goal='能串起跨服务的 span 并控制采样成本' prereq='第 032 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/106-tracing.mjs`，在仓库根目录执行 `node examples/lessons/106-tracing.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。
- **进阶练习**：本讲有练习会用到 postgres 等外部服务或框架；主示例仍然零依赖可跑。没有环境时先跳过进阶练习，按讲义思路用内置模块做等价推演，不必为了这一讲去搭一套集群。


## 每个服务都打了日志，却拼不出链路

为什么每个服务都打了日志却还是拼不出调用链？span 之间怎么表达父子关系？全量采集为什么几乎不可行？

一次请求穿过网关、业务服务、数据库与队列，单看每个服务的日志都拼不出全貌。分布式追踪用 traceId/spanId 把这条路径显式记录下来。

trace 由多个 span 组成，每个 span 带 traceId、spanId、parentSpanId、起止时间、状态与属性。父子关系还原调用路径，属性带上状态码、`db.system`、`http.route` 等标签，才能按维度筛选慢链路。

填空处要补的是 `traceId`。W3C 追踪上下文头的核心字段。下游解析它后创建子 span，链路才不会断。

**用上下文传播构造一条调用链**

```js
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
```

<OutputBox title='用上下文传播构造一条调用链 · 运行结果' output='跨进程传播头: traceparent=00-&lt;traceId&gt;-&lt;spanId&gt;-01\nspan 数: 3\n  gateway parent= root trace= &lt;6 位&gt;\n  order-service parent= &lt;8 位&gt; trace= &lt;6 位&gt;\n  db.query parent= &lt;8 位&gt; trace= &lt;6 位&gt;' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## trace、span、parentSpanId

「追踪概念」按「概念」划分：traceId 对应 整条链路的唯一标识；spanId 对应 单段工作的标识；parentSpanId 对应 表达调用层级。后面几项同样落在这套划分里：采样决策 对应 是否记录整条链路。最后一列「传播方式」依次是 HTTP / 消息头；上下文；ALS 取当前 span；入口头部决策 / 尾部决策。

一次请求是一个 trace，每段工作是一个 span，带 traceId、spanId、parentSpanId、起止时间、状态与属性。跨进程通过 traceparent 头或消息头传播上下文；任何一段漏传，链路就断成两截。

**trace 与 span**

一次请求是一个 trace，其中每段工作是一个 span，带 traceId、spanId、parentSpanId、开始/结束时间、状态与属性。跨进程时通过 HTTP 头（如 traceparent）或消息头传播上下文，服务端取出后创建子 span。

「基础：补 span 属性与错误标记」要验证的是：给 `db.query` span 加 `db.system`、duration 与 status=error，并说明慢查询如何被筛选出来。动手时把 「属性名统一」、「错误要带 code」 作为观察点。结构化属性让「按数据库查慢链路」成为一次查询。

动手验证时，「基础：补 span 属性与错误标记」对应的是：给 `db.query` span 加 `db.system`、duration 与 status=error，并说明慢查询如何被筛选出来。

**追踪概念**

| 概念 | 含义 | 传播方式 |
| --- | --- | --- |
| traceId | 整条链路的唯一标识 | HTTP / 消息头 |
| spanId | 单段工作的标识 | 上下文 |
| parentSpanId | 表达调用层级 | ALS 取当前 span |
| 采样决策 | 是否记录整条链路 | 入口头部决策 / 尾部决策 |


## traceparent 跨进程传播

跨进程传播用 W3C traceparent 头或消息头；任何一段漏传，链路就断成两截。消息队列还要把上下文放进消息属性，异步消费者创建子 span 时才能接上上游。

「traceparent 头的作用是？」的正确答案是「跨进程传播 trace 与 span 上下文」：它让下游能接着同一条链路创建子 span。

「只在本进程生成 traceId」的根因：跨服务链路断裂。按 W3C traceparent 透传。

把 traceparent 与消息头连起来：HTTP 与消息队列两处都要传，异步消费者创建子 span 时才能接上上游。

动手验证时，「进阶：实现采样传播」对应的是：在入口按 1% 头部采样，把决策写进上下文，验证同一 trace 的所有服务保持一致。


## 采样与成本


全量采集在高 QPS 下存储与网络成本极高，常用头部采样（入口决定整条链路采不采）或尾部采样（看完结果再决定保留错误/慢请求）。采样要保证同一 trace 的决策一致，否则链路会断。

span 属性只记必要标签并脱敏：用户 id、请求体、密钥都不该进追踪数据。高基数标签还会让存储与查询成本飙升。

「每个 span 独立采样」的根因：同一 trace 只剩零星片段。采样决策随上下文传播。

把属性脱敏连起来：用户 id、请求体、密钥不进追踪数据，高基数标签还会推高存储成本。

关于「trace 与 span」：一次请求是一个 trace，其中每段工作是一个 span，带 traceId、spanId、parentSpanId、开始/结束时间、状态与属性。


## 采样决策必须沿链路一致

采样有头部与尾部两种：头部在入口决定整条链路采不采，实现简单；尾部先看结果再决定保留错误与慢请求，价值密度高但需要缓冲。无论哪种，决策必须沿链路一致，否则会出现半条 trace。

验证采样一致性：入口决定整条链路采不采，决策不随下游变化；否则会出现半条 trace。

收束时把这一讲与第 32 讲 ALS、第 101 讲日志连起来：进程内、进程间、日志侧三层上下文要对齐。

关于「采样与成本」：全量采集在高 QPS 下存储与网络成本极高，常用头部采样（入口决定整条链路采不采）或尾部采样（看完结果再决定保留错误/慢请求）。


## 头部采样与尾部采样的取舍

「尾部采样的优势是？」的正确答案是「看到结果后优先保留错误与慢请求」：代价是要先缓冲一段时间的数据。

「把用户隐私写进 span 属性」的根因：追踪数据成为泄露面。只记必要标签并脱敏。

全量采集成本极高，用头部采样（入口决定整条链路）或尾部采样（看完结果再保留错误与慢请求）；采样决策必须沿链路一致。span 属性只记必要标签并脱敏。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 只在本进程生成 traceId | 跨服务链路断裂 | 按 W3C traceparent 透传 |
| 每个 span 独立采样 | 同一 trace 只剩零星片段 | 采样决策随上下文传播 |
| 把用户隐私写进 span 属性 | 追踪数据成为泄露面 | 只记必要标签并脱敏 |


## 给 span 补属性并实现采样传播

关于「示例中三个 span 的 traceId 是否相同？」，先自己给出判断再往下看：子 span 从 ALS 继承父上下文的 traceId。

「进阶：实现采样传播」要验证的是：在入口按 1% 头部采样，把决策写进上下文，验证同一 trace 的所有服务保持一致。动手时把 「决策随 traceparent 传播」、「错误链路强制保留」 作为观察点。同一链路决策不一致会造成「半条 trace」。

本讲的核心结论：trace 由多个 span 组成，父子关系还原调用路径；跨进程靠 traceparent / 消息头传播上下文；采样决策要沿链路一致，尾部采样优先保留错误与慢请求；span 属性只记必要标签并脱敏。

<Exercise title='基础：补 span 属性与错误标记' task='给 db.query span 加 db.system、duration 与 status=error，并说明慢查询如何被筛选出来。' :hints='["属性名统一","错误要带 code"]' solution='span.setAttribute(&#39;db.system&#39;, &#39;postgres&#39;)\nspan.setStatus({ code: 2 })' explain='结构化属性让「按数据库查慢链路」成为一次查询。' />

<Exercise title='进阶：实现采样传播' task='在入口按 1% 头部采样，把决策写进上下文，验证同一 trace 的所有服务保持一致。' :hints='["决策随 traceparent 传播","错误链路强制保留"]' solution='const sampled = hash(traceId) % 100 &lt; 1' explain='同一链路决策不一致会造成「半条 trace」。' />

<Predict no='106-1' q='示例中三个 span 的 traceId 是否相同？' :options='["相同","各不相同","只有两个相同","随机"]' answer='0' output='相同' explain='子 span 从 ALS 继承父上下文的 traceId。' />

<FillBlank no='106-2' tpl='traceparent: 00-${___}-${spanId}-01' :answers='["traceId"]' hint='W3C 追踪上下文头的核心字段。' explain='下游解析它后创建子 span，链路才不会断。' />

<Quiz no='106-3' q='traceparent 头的作用是？' :options='["加密请求","跨进程传播 trace 与 span 上下文","限流","压缩响应"]' answer='1' explain='它让下游能接着同一条链路创建子 span。' />

<Quiz no='106-4' q='尾部采样的优势是？' :options='["实现最简单","不需要上下文","看到结果后优先保留错误与慢请求","零开销"]' answer='2' explain='代价是要先缓冲一段时间的数据。' />


## 任何一段漏传上下文，链路就断成两截

追踪把「时间都花在哪」从推测变成可测量的树：每个 span 记录起止，父子关系还原调用路径，属性带上状态码与错误。跨进程传播是它成立的前提——任何一段没把 traceparent 传下去，链路就会在那里断成两截。

把追踪和第 32 讲的 ALS、第 101 讲的日志连起来：ALS 在进程内传上下文，traceparent 在进程间传，traceId 让日志与指标可关联。三层共同构成一次请求的完整现场。

<KnowledgeCard title='第 106 讲 · 一页纸速记' :points='["trace 由多个 span 组成，父子关系还原调用路径","跨进程靠 traceparent / 消息头传播上下文","采样决策要沿链路一致，尾部采样优先保留错误与慢请求","span 属性只记必要标签并脱敏"]' :pitfalls='["只在本进程生成 traceId","每个 span 独立采样","把用户隐私写进 span 属性"]' summary='链路能串起来了，下一讲把「存活」与「就绪」分开。' />


<CheckList id='LESSON-106' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「trace 由多个 span 组成，父子关系还原调用路径」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/106-tracing.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：补 span 属性与错误标记」：给 db.query span 加 db.system、duration 与 status=error，并说明慢查询如何被筛选出来。","遇到「只在本进程生成 traceId」时，能说出原因并给出修正：按 W3C traceparent 透传"]' />

---

配套示例：`examples/lessons/106-tracing.mjs`，运行 `node examples/lessons/106-tracing.mjs` 即可复现本讲主示例。

[上一讲](/observability/sentry) · [返回课程总目录](/guide/curriculum) · [下一讲](/observability/health-check)
