---
title: 日志与错误平台搭建
description: ELK 索引建模、检索语法、Sentry 指纹聚合与告警降噪
---

# 日志与错误平台搭建

日志回答「发生了什么」，错误聚合回答「哪一类问题在变多」。两者建模方式不同：一个按字段检索，一个按指纹去重。

<Callout type='idea' title='专题与主线的关系' text='本专题把主线里 4 讲的相关知识收束到一处，便于按问题查；每节都给出回到主线的链接，不会脱节。' />

## 对应的主线讲次

| 讲次 | 主题 | 难度 | 在这里补什么 |
| --- | --- | --- | --- |
| 101 | [结构化日志、级别与 trace 关联](/observability/logging) | 进阶 | 结构化日志把「给人读的文本」变成「给机器检索的数据」：固定字段让聚合、过滤与告警规则稳定，traceId 把分散在多个服… |
| 104 | [ELK 日志平台与检索建模](/observability/elk) | 进阶 | 日志平台的性能由「写入量 × 索引字段数 × 保留时长」共同决定。把高基数但很少用于过滤的字段建索引，会让… |
| 105 | [Sentry 错误聚合、source map 与告警](/observability/sentry) | 进阶 | 错误聚合的关键是把「可变的实例信息」（用户 id、时间、请求参数）从指纹里排除，只保留「稳定的根因特征」（错误类型、栈顶… |
| 108 | [阶段综合：一次线上故障的完整复盘](/observability/capstone) | 资深 | 故障处置的顺序是「先恢复服务，再查根因」：止血动作（回滚、降级、限流）不要求先理解原因，因为用户影响在持续扩大。而定位阶… |

## 关键要点深潜

### 1. 结构化日志、级别与 trace 关联

结构化日志把「给人读的文本」变成「给机器检索的数据」：固定字段让聚合、过滤与告警规则稳定，traceId 把分散在多个服务里的记录串成一条链路。反过来说，日志量必须与采样和级别策略一起设计，否则高并发下写日志本身就会成为瓶颈。

这一点的完整推导、可运行示例与边界条件见[第 101 讲](/observability/logging)。

### 2. ELK 日志平台与检索建模

日志平台的性能由「写入量 × 索引字段数 × 保留时长」共同决定。把高基数但很少用于过滤的字段建索引，会让 mapping 膨胀、写入变慢；按天滚动 + 生命周期策略，则让近期日志查得快、历史日志不无限占存储。

这一点的完整推导、可运行示例与边界条件见[第 104 讲](/observability/elk)。

### 3. Sentry 错误聚合、source map 与告警

错误聚合的关键是把「可变的实例信息」（用户 id、时间、请求参数）从指纹里排除，只保留「稳定的根因特征」（错误类型、栈顶、错误码）。否则同一个 bug 会被拆成几千个 issue，告警也就失去意义。

这一点的完整推导、可运行示例与边界条件见[第 105 讲](/observability/sentry)。

### 4. 一次线上故障的完整复盘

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
| 所有字段都建索引 | mapping 爆炸、写入变慢 | 只给过滤字段 keyword |
| 时间字段格式/时区不统一 | 按时间检索查不到 | 统一 ISO8601 UTC |
| 错误消息里拼随机 id | 指纹发散，同 bug 被拆成无数问题 | 模板化消息，实例信息放上下文 |
| 不上传 source map 或把它公开 | 堆栈不可读或泄露源码 | 上传给平台、生产隐藏文件 |
| 一边查根因一边让用户继续报错 | 影响面持续扩大 | 先止血再定位 |
| 复盘只写「加强监控」 | 无负责人无判据，改进不会发生 | 写具体动作与验证方式 |

## 自检与检测

<CheckList id='TOPIC-elk-sentry' title='日志与错误平台搭建 · 自检' :items='["能说清本专题覆盖的攻击面 / 机制边界，而不只是记住几个工具名","能在自己的项目里复现最小示例并解释输出","能把自检项对应到具体的配置或代码位置"]' />

<Quiz no='T-elk-sentry-1' q='结构化日志相对文本日志的核心优势是？' :options='["字段固定，可被检索、聚合与告警","体积更小","不需要级别","自动加密"]' answer='0' explain='机器可读是后续所有可观测能力的基础。' />

<ConceptDiagram type='flow4' title='日志与错误平台搭建 · 四个关键点' labels='日志结构化|索引与检索|错误指纹聚合|告警降噪' caption='日志按字段查，错误按指纹聚合，两条链路互补' />

[返回专题导览](/topics/) · [返回课程总目录](/guide/curriculum)
