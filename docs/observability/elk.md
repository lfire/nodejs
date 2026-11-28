---
title: 第 104 讲 ELK 日志平台与检索建模
description: 能设计索引与字段以支持快速检索；可观测与线上排查 · 进阶 · 约 50 分钟
---

# 第 104 讲 · ELK 日志平台与检索建模

单机日志能被 tail，集群日志必须被检索。ELK 的核心不是装三个组件，而是「字段建模 + 索引生命周期」：哪些字段可过滤、保留多久、如何防止日志量把存储打爆。

<StageHeader stage='可观测与线上排查' level='进阶' time='50 分钟' goal='能设计索引与字段以支持快速检索' prereq='第 101 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/104-elk.mjs`，在仓库根目录执行 `node examples/lessons/104-elk.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 集群日志必须能被检索

单机日志能被 tail，集群日志必须能被检索。ELK 的核心不是装三个组件，而是字段建模与索引生命周期。

为什么把整条 message 当 text 建索引还不够？为什么日志索引按天切分？为什么写进去查不出来常常是时间字段或时区问题？

「索引设计」按「字段」列出 4 项；「类型」一列依次是 keyword、keyword、text，对应的「字段」是 traceId、level / service / code、msg。

应用输出 JSON，采集器解析字段，ES 按天滚动索引。traceId、level、service、code 设 keyword 便于精确过滤，message 设 text 做全文；时间字段统一 ISO8601 UTC，否则检索窗口会错位。

**把日志整理成可检索的文档**

```js
const raw = [
  { ts: '2026-11-27T10:00:00.000Z', level: 'info', msg: 'request start', traceId: 'tr-1', service: 'api', durationMs: 0 },
  { ts: '2026-11-27T10:00:00.020Z', level: 'error', msg: 'upstream failed', traceId: 'tr-1', service: 'api', code: 'ETIMEDOUT', durationMs: 20 },
  { ts: '2026-11-27T10:00:01.000Z', level: 'info', msg: 'request done', traceId: 'tr-2', service: 'web', durationMs: 8 },
]
const index = new Map()
for (const doc of raw) {
  const day = doc.ts.slice(0, 10)
  const key = `logs-${day}`
  if (!index.has(key)) index.set(key, [])
  index.get(key).push(doc)
}
function search({ traceId, level, since }) {
  return raw.filter(d => (!traceId || d.traceId === traceId)
    && (!level || d.level === level)
    && (!since || d.ts >= since))
}
console.log('按天索引:', [...index.keys()].join(', '))
console.log('traceId=tr-1 命中:', search({ traceId: 'tr-1' }).length)
console.log('仅 error:', search({ level: 'error' }).map(d => d.code).join(','))
console.log('字段设计: traceId/level/service/code=keyword, msg=text, ts=date')
```

<OutputBox title='把日志整理成可检索的文档 · 运行结果' output='按天索引: logs-2026-11-27\ntraceId=tr-1 命中: 2\n仅 error: ETIMEDOUT\n字段设计: traceId/level/service/code=keyword, msg=text, ts=date' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**索引设计**

| 字段 | 类型 | 用途 |
| --- | --- | --- |
| traceId | keyword | 精确串起一条链路 |
| level / service / code | keyword | 过滤与聚合 |
| msg | text | 全文检索 |
| ts | date | 时间范围与按天滚动 |


### keyword 与 text 的分工

**采集与建模**

应用输出 JSON → 采集器（Filebeat/Fluent Bit）解析字段 → Elasticsearch 索引。traceId、level、service、code 设成 keyword 便于精确过滤，message 设 text 做全文；时间字段必须统一时区与格式，否则检索窗口会错位。


### 索引生命周期


按天/按大小滚动索引，热节点保近期、温节点保历史、超期删除；限制单条日志大小与字段数量防止 mapping 爆炸。检索从 traceId 入手先定位一条链路，再按时间与 level 收窄，而不是全表全文搜。

按天滚动加热/温/删的 ILM 策略控制存储成本；高基数但很少过滤的字段不建索引，避免 mapping 爆炸。排障先按 traceId 精确过滤再收窄时间与级别，比全库全文搜索快几个量级。


## 索引生命周期控制存储成本

日志平台的性能由「写入量 × 索引字段数 × 保留时长」共同决定。把高基数但很少用于过滤的字段建索引，会让 mapping 膨胀、写入变慢；按天滚动 + 生命周期策略，则让近期日志查得快、历史日志不无限占存储。

填空处要补的是 `day`。把日期作为索引名的一部分。这样生命周期策略可以直接按索引整批滚动或删除。

「按天滚动索引的主要收益是？」的正确答案是「便于按保留期整批删除与冷热分层」：生命周期管理以索引为单位，成本可控。

「基础：设计一份 mapping」要验证的是：为示例日志写 index mapping，标注每个字段的类型与是否索引。动手时把 「高基数字段谨慎」、「ts 明确 format」 作为观察点。mapping 一旦定错，回填成本很高。

把采集链路连起来：stdout → Filebeat/Fluent Bit → ES，采集器要有缓冲与重试，避免平台抖动丢日志。

动手验证时，「基础：设计一份 mapping」对应的是：为示例日志写 index mapping，标注每个字段的类型与是否索引。


## mapping 爆炸与大字段

索引按天或按大小滚动，配 ILM 让热节点存近期、温节点存历史、超期删除。写入量 × 索引字段数 × 保留时长共同决定成本；把高基数但很少过滤的字段建索引会造成 mapping 爆炸。

「所有字段都建索引」的根因：mapping 爆炸、写入变慢。只给过滤字段 keyword。

「时间字段格式/时区不统一」的根因：按时间检索查不到。统一 ISO8601 UTC。

「日志无限期保留」的根因：存储成本失控。设 ILM 热/温/删策略。

采集链路是应用 stdout → Filebeat/Fluent Bit 解析字段 → ES 索引。采集器要有缓冲与重试，避免日志平台抖动时丢日志；背压与丢弃策略要显式配置。

动手验证时，「进阶：写一条排障查询」对应的是：给出「查某 traceId 的全部日志 → 按时间排序 → 找第一条 error」的查询步骤与等价 DSL。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 所有字段都建索引 | mapping 爆炸、写入变慢 | 只给过滤字段 keyword |
| 时间字段格式/时区不统一 | 按时间检索查不到 | 统一 ISO8601 UTC |
| 日志无限期保留 | 存储成本失控 | 设 ILM 热/温/删策略 |


## 从 traceId 入手写一条排障查询

检索从 traceId 入手先定位一条链路，再按时间与 level 收窄，比全库全文搜索快几个量级。给常用查询建视图与仪表盘，故障时才不用临时拼 DSL。

关于「示例中按 traceId=tr-1 检索命中几条？」，先自己给出判断再往下看：start 与 error 两条日志共享同一个 traceId。

「traceId 在 ES 里更适合？」的正确答案是「keyword 精确过滤」：链路查询是精确匹配，不需要分词。

「进阶：写一条排障查询」要验证的是：给出「查某 traceId 的全部日志 → 按时间排序 → 找第一条 error」的查询步骤与等价 DSL。动手时把 「先精确过滤再排序」、「限制返回条数」 作为观察点。从链路入手比全库全文搜索快几个量级。

验证 ILM：按天滚动索引，检查热/温/删策略是否按保留期生效。

**在本机复现这一讲**



```bash

node examples/lessons/104-elk.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/104-elk.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<StepBox title='ELK 日志平台与检索建模 · 排查顺序' :steps='[{"title":"排查：所有字段都建索引","body":"根因：mapping 爆炸、写入变慢。修正：只给过滤字段 keyword。"},{"title":"排查：时间字段格式/时区不统一","body":"根因：按时间检索查不到。修正：统一 ISO8601 UTC。"},{"title":"排查：日志无限期保留","body":"根因：存储成本失控。修正：设 ILM 热/温/删策略。"}]' startLabel='从第一步开始' />

<Exercise title='基础：设计一份 mapping' task='为示例日志写 index mapping，标注每个字段的类型与是否索引。' :hints='["高基数字段谨慎","ts 明确 format"]' solution='traceId: { type: &#39;keyword&#39; }, msg: { type: &#39;text&#39; }' explain='mapping 一旦定错，回填成本很高。' />

<Exercise title='进阶：写一条排障查询' task='给出「查某 traceId 的全部日志 → 按时间排序 → 找第一条 error」的查询步骤与等价 DSL。' :hints='["先精确过滤再排序","限制返回条数"]' solution='GET logs-*/_search { &quot;query&quot;: { &quot;term&quot;: { &quot;traceId&quot;: &quot;tr-1&quot; } } }' explain='从链路入手比全库全文搜索快几个量级。' />

<Predict no='104-1' q='示例中按 traceId=tr-1 检索命中几条？' :options='["1","3","2","0"]' answer='2' output='2' explain='start 与 error 两条日志共享同一个 traceId。' />

<FillBlank no='104-2' tpl='const key = `logs-${___}`  // 按天滚动索引' :answers='["day"]' hint='把日期作为索引名的一部分。' explain='这样生命周期策略可以直接按索引整批滚动或删除。' />

<Quiz no='104-3' q='traceId 在 ES 里更适合？' :options='["text","object","nested","keyword 精确过滤"]' answer='3' explain='链路查询是精确匹配，不需要分词。' />

<Quiz no='104-4' q='按天滚动索引的主要收益是？' :options='["便于按保留期整批删除与冷热分层","日志更准确","压缩率更高","自动去重"]' answer='0' explain='生命周期管理以索引为单位，成本可控。' />


## 字段类型决定检索能力

字段建模决定检索能力：traceId、level、service、code 用 keyword 做精确过滤，message 用 text 做全文，ts 用 date 并统一 ISO8601 UTC。时间格式或时区不统一，按时间窗口查询会静默查不到。

本讲的核心结论：结构化日志经采集器进 ES，字段类型决定检索能力；traceId/level/service/code 用 keyword，msg 用 text，ts 用 date；按天滚动 + ILM 控制存储成本；排障先按 traceId 精确过滤，再收窄时间与级别。

把字段类型与检索连起来：keyword 精确过滤、text 全文、date 时间范围；时区不统一会让窗口查询静默查不到。

把日志平台和 Sentry/追踪连起来：日志回答「发生了什么」，错误聚合回答「哪一类问题在变多」，追踪回答「时间花在哪一段」。三者用同一 traceId 关联，才构成完整可观测。

收束时把这一讲与第 101 讲日志、第 105 讲聚合、第 106 讲追踪连起来：同一 traceId 是三者关联的关键。

关于「采集与建模」：应用输出 JSON → 采集器（Filebeat/Fluent Bit）解析字段 → Elasticsearch 索引。

<KnowledgeCard title='第 104 讲 · 一页纸速记' :points='["结构化日志经采集器进 ES，字段类型决定检索能力","traceId/level/service/code 用 keyword，msg 用 text，ts 用 date","按天滚动 + ILM 控制存储成本","排障先按 traceId 精确过滤，再收窄时间与级别"]' :pitfalls='["所有字段都建索引","时间字段格式/时区不统一","日志无限期保留"]' summary='日志平台讲完，下一讲把错误从日志里按「类」聚合出来。' />


<CheckList id='LESSON-104' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「结构化日志经采集器进 ES，字段类型决定检索能力」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/104-elk.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：设计一份 mapping」：为示例日志写 index mapping，标注每个字段的类型与是否索引。","遇到「所有字段都建索引」时，能说出原因并给出修正：只给过滤字段 keyword"]' />

---

配套示例：`examples/lessons/104-elk.mjs`，运行 `node examples/lessons/104-elk.mjs` 即可复现本讲主示例。

[上一讲](/observability/apm-flame) · [返回课程总目录](/guide/curriculum) · [下一讲](/observability/sentry)
