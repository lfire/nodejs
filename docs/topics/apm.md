---
title: APM 与火焰图实战
description: 0x、clinic、Grafana 与 Alinode 的指标口径、采集方式与看板搭建
---

# APM 与火焰图实战

监控不是把图表堆满屏幕，而是让「这个服务是不是快不行了」有一个可判定的答案。这里从指标口径讲到火焰图采样，再到看板与告警联动。

<Callout type='idea' title='专题与主线的关系' text='本专题把主线里 5 讲的相关知识收束到一处，便于按问题查；每节都给出回到主线的链接，不会脱节。' />

## 对应的主线讲次

| 讲次 | 主题 | 难度 | 在这里补什么 |
| --- | --- | --- | --- |
| 101 | [结构化日志、级别与 trace 关联](/observability/logging) | 进阶 | 结构化日志把「给人读的文本」变成「给机器检索的数据」：固定字段让聚合、过滤与告警规则稳定，traceId 把分散在多个服… |
| 102 | [三类指标、StatsD 与 Grafana 看板](/observability/metrics) | 进阶 | 平均值对长尾不敏感：1% 的请求慢 100 倍，平均只涨约一倍，但那 1% 的用户已经完全不可用。Histogram 保… |
| 103 | [APM、0x 火焰图与 CPU 剖析](/observability/apm-flame) | 高阶 | 采样剖析的本质是统计「程序计数器落在哪个栈帧上」。宽度代表占比，所以优化要先确认那一层是「自己消耗 CPU」还是「只是调… |
| 106 | [分布式追踪、OpenTelemetry 与采样](/observability/tracing) | 高阶 | 追踪把「时间都花在哪」从推测变成可测量的树：每个 span 记录起止，父子关系还原调用路径，属性带上状态码与错误。跨进程… |
| 108 | [阶段综合：一次线上故障的完整复盘](/observability/capstone) | 资深 | 故障处置的顺序是「先恢复服务，再查根因」：止血动作（回滚、降级、限流）不要求先理解原因，因为用户影响在持续扩大。而定位阶… |

## 关键要点深潜

### 1. 结构化日志、级别与 trace 关联

结构化日志把「给人读的文本」变成「给机器检索的数据」：固定字段让聚合、过滤与告警规则稳定，traceId 把分散在多个服务里的记录串成一条链路。反过来说，日志量必须与采样和级别策略一起设计，否则高并发下写日志本身就会成为瓶颈。

这一点的完整推导、可运行示例与边界条件见[第 101 讲](/observability/logging)。

### 2. 三类指标、StatsD 与 Grafana 看板

平均值对长尾不敏感：1% 的请求慢 100 倍，平均只涨约一倍，但那 1% 的用户已经完全不可用。Histogram 保留分布，让 P95/P99 可计算；告警条件应尽量贴近用户感知（错误率、长尾延迟），而不是资源使用率这种间接信号。

这一点的完整推导、可运行示例与边界条件见[第 102 讲](/observability/metrics)。

### 3. APM、0x 火焰图与 CPU 剖析

采样剖析的本质是统计「程序计数器落在哪个栈帧上」。宽度代表占比，所以优化要先确认那一层是「自己消耗 CPU」还是「只是调用了很多下层」；后者应该继续往下钻。若 CPU 根本不高，说明瓶颈不在计算，火焰图自然给不出答案。

这一点的完整推导、可运行示例与边界条件见[第 103 讲](/observability/apm-flame)。

### 4. 分布式追踪、OpenTelemetry 与采样

追踪把「时间都花在哪」从推测变成可测量的树：每个 span 记录起止，父子关系还原调用路径，属性带上状态码与错误。跨进程传播是它成立的前提——任何一段没把 traceparent 传下去，链路就会在那里断成两截。

这一点的完整推导、可运行示例与边界条件见[第 106 讲](/observability/tracing)。

### 5. 一次线上故障的完整复盘

故障处置的顺序是「先恢复服务，再查根因」：止血动作（回滚、降级、限流）不要求先理解原因，因为用户影响在持续扩大。而定位阶段必须靠证据链，把指标拐点、版本、trace、配置变更对上，否则「重启后好了」只会让问题重复出现。

这一点的完整推导、可运行示例与边界条件见[第 108 讲](/observability/capstone)。

## 一个可以直接跑的最小示例

**结构化日志与 trace 关联**

```js
import { AsyncLocalStorage } from 'node:async_hooks'
const als = new AsyncLocalStorage()

const REDACT = [/token=[^&\s]+/gi, /password":"[^"]+/gi]
function log(level, msg, extra = {}) {
  const line = JSON.stringify({
    ts: new Date().toISOString(),
    level, msg,
    traceId: als.getStore()?.traceId ?? '-',
    ...extra,
  })
  console.log(REDACT.reduce((s, r) => s.replace(r, '***'), line))
}
await als.run({ traceId: 'tr-42' }, async () => {
  log('info', 'request start', { path: '/orders', durationMs: 0 })
  const t = Date.now()
  await new Promise(r => setTimeout(r, 5))
  log('info', 'request done', { path: '/orders', durationMs: Date.now() - t })
  log('error', 'upstream failed', { code: 'ETIMEDOUT', token: 'token=secret' })
})
console.log('经验: 一行一 JSON、traceId 贯穿、敏感字段脱敏、stdout 交给平台收集')
```

<OutputBox title='运行结果' output='{&quot;ts&quot;:&quot;...&quot;,&quot;level&quot;:&quot;info&quot;,&quot;msg&quot;:&quot;request start&quot;,&quot;traceId&quot;:&quot;tr-42&quot;,...}\n{&quot;ts&quot;:&quot;...&quot;,&quot;level&quot;:&quot;info&quot;,&quot;msg&quot;:&quot;request done&quot;,&quot;traceId&quot;:&quot;tr-42&quot;,...}\n{&quot;ts&quot;:&quot;...&quot;,&quot;level&quot;:&quot;error&quot;,&quot;msg&quot;:&quot;upstream failed&quot;,&quot;traceId&quot;:&quot;tr-42&quot;,&quot;code&quot;:&quot;ETIMEDOUT&quot;,&quot;token&quot;:&quot;***&quot;}\n经验: 一行一 JSON、traceId 贯穿、敏感字段脱敏、stdout 交给平台收集' note='示例只用 Node 内置模块，完整文件见配套示例代码索引。' />

## 常见误区汇总

| 现象 | 原因 | 修正 |
| --- | --- | --- |
| 用字符串拼接日志 | 字段难以解析，正则脆弱 | 一行一 JSON，字段固定 |
| 在日志里打印完整请求体 | 泄露敏感信息且放大 IO | 只记必要字段并脱敏 |
| 只监控 CPU 与内存 | 无法发现下游变慢与队列积压 | 补齐 RED 四个信号 |
| 应用里预先算平均延迟 | 丢失分布，无法回算分位数 | 上报直方图分桶 |
| 按宽度直接优化最宽的库函数 | 可能只是被调用频繁 | 找宽且平的自消耗栈顶 |
| CPU 不高还一直看火焰图 | 瓶颈在 IO 或事件循环 | 改看延迟直方图与异步资源 |
| 只在本进程生成 traceId | 跨服务链路断裂 | 按 W3C traceparent 透传 |
| 每个 span 独立采样 | 同一 trace 只剩零星片段 | 采样决策随上下文传播 |
| 一边查根因一边让用户继续报错 | 影响面持续扩大 | 先止血再定位 |
| 复盘只写「加强监控」 | 无负责人无判据，改进不会发生 | 写具体动作与验证方式 |

## 自检与检测

<CheckList id='TOPIC-apm' title='APM 与火焰图实战 · 自检' :items='["能说清本专题覆盖的攻击面 / 机制边界，而不只是记住几个工具名","能在自己的项目里复现最小示例并解释输出","能把自检项对应到具体的配置或代码位置"]' />

<Quiz no='T-apm-1' q='结构化日志相对文本日志的核心优势是？' :options='["字段固定，可被检索、聚合与告警","体积更小","不需要级别","自动加密"]' answer='0' explain='机器可读是后续所有可观测能力的基础。' />

<ConceptDiagram type='flow4' title='APM 与火焰图实战 · 四个关键点' labels='定义指标口径|采集与采样|火焰图定位|看板与告警' caption='先让指标可判定，再让定位有证据' />

[返回专题导览](/topics/) · [返回课程总目录](/guide/curriculum)
