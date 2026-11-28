---
title: 第 101 讲 结构化日志、级别与 trace 关联
description: 能输出可检索、可关联且不打爆磁盘的日志；可观测与线上排查 · 进阶 · 约 50 分钟
---

# 第 101 讲 · 结构化日志、级别与 trace 关联

日志的价值不在「打了多少」，而在「出问题时能不能十分钟内定位」。这一讲把结构化日志、级别、traceId 关联与输出目标讲成一套可检索的约定，并说明为什么 `console.log` 在生产里不够用。

<StageHeader stage='可观测与线上排查' level='进阶' time='50 分钟' goal='能输出可检索、可关联且不打爆磁盘的日志' prereq='第 032 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/101-logging.mjs`，在仓库根目录执行 `node examples/lessons/101-logging.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 日志的价值是十分钟定位，不是打得多

日志的价值不在打了多少，而在出问题时能不能十分钟内定位。结构化日志把「给人读的文本」变成「给机器检索的数据」，字段固定才能稳定聚合。

为什么一行文本日志很难做聚合？为什么每条日志都要带 traceId？为什么日志打太多反而会拖垮服务？

「日志字段」按「字段」划分：traceId 对应 串起一次请求的所有日志；level 对应 决定告警与采样；code / cause 对应 错误分类与根因。后面几项同样落在这套划分里：durationMs 对应 识别慢请求。最后一列「缺失后果」依次是 无法跨服务定位；错误被噪声淹没；只能靠 message 猜；性能问题无证据。

JSON 一行一条，固定 ts、level、msg、traceId、service、path、duration、err；error/warn/info/debug 按是否需要人立即行动划分。用 AsyncLocalStorage 在请求入口注入 traceId，日志库自动带上。

traceId 由入口用 AsyncLocalStorage 注入，logger 内部自动读取；错误要带 code 与 cause 链，日志里才有从表层现象到根因的路径。敏感字段（token、密码、身份证）脱敏后再序列化。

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

<OutputBox title='结构化日志与 trace 关联 · 运行结果' output='{&quot;ts&quot;:&quot;...&quot;,&quot;level&quot;:&quot;info&quot;,&quot;msg&quot;:&quot;request start&quot;,&quot;traceId&quot;:&quot;tr-42&quot;,...}\n{&quot;ts&quot;:&quot;...&quot;,&quot;level&quot;:&quot;info&quot;,&quot;msg&quot;:&quot;request done&quot;,&quot;traceId&quot;:&quot;tr-42&quot;,...}\n{&quot;ts&quot;:&quot;...&quot;,&quot;level&quot;:&quot;error&quot;,&quot;msg&quot;:&quot;upstream failed&quot;,&quot;traceId&quot;:&quot;tr-42&quot;,&quot;code&quot;:&quot;ETIMEDOUT&quot;,&quot;token&quot;:&quot;***&quot;}\n经验: 一行一 JSON、traceId 贯穿、敏感字段脱敏、stdout 交给平台收集' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**日志字段**

| 字段 | 作用 | 缺失后果 |
| --- | --- | --- |
| traceId | 串起一次请求的所有日志 | 无法跨服务定位 |
| level | 决定告警与采样 | 错误被噪声淹没 |
| code / cause | 错误分类与根因 | 只能靠 message 猜 |
| durationMs | 识别慢请求 | 性能问题无证据 |


### 级别按是否需要人行动划分

**结构化与级别**

JSON 一行一条，字段固定（ts、level、msg、traceId、service、path、duration、err），便于检索与聚合。error/warn/info/debug 按「是否需要人立即行动」划分；debug 默认关闭，按需采样开启。


### traceId 由入口统一注入

**关联与输出**

用 AsyncLocalStorage 在请求入口注入 traceId，日志库自动带上；错误要记 code、cause 链与堆栈，但脱敏 token、密码与身份证。日志写 stdout 由平台收集，而不是应用自己轮转文件；同步写会阻塞事件循环。

日志写 stdout 交给平台收集，应用别自己同步轮转文件；敏感字段脱敏，错误带 code 与 cause 链。采样按请求而不是按行，否则链路会断；error 永不采样丢弃。


## 结构化让聚合与告警规则稳定

结构化日志把「给人读的文本」变成「给机器检索的数据」：固定字段让聚合、过滤与告警规则稳定，traceId 把分散在多个服务里的记录串成一条链路。反过来说，日志量必须与采样和级别策略一起设计，否则高并发下写日志本身就会成为瓶颈。

结构化日志的固定字段至少包含 ts、level、msg、traceId、service、path、duration、err。字段稳定才能做聚合与告警；自由文本日志只能靠正则，规则随文案改动就失效。

级别按「是否需要人立即行动」划分：error 需要行动，warn 需关注，info 记录正常关键事件，debug 默认关闭按需采样。把所有请求都打成 error 会让告警失去意义。

填空处要补的是 `traceId`。把链路标识写进每条日志。它由 AsyncLocalStorage 在请求入口注入，业务代码无需层层传参。

「结构化日志相对文本日志的核心优势是？」的正确答案是「字段固定，可被检索、聚合与告警」：机器可读是后续所有可观测能力的基础。

「在日志里打印完整请求体」的根因：泄露敏感信息且放大 IO。只记必要字段并脱敏。

「用字符串拼接日志」的根因：字段难以解析，正则脆弱。一行一 JSON，字段固定。

动手验证时，「基础：补字段与脱敏」对应的是：给日志加上 service、path、durationMs 与 `err.code`，并扩展脱敏规则覆盖手机号与身份证。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 用字符串拼接日志 | 字段难以解析，正则脆弱 | 一行一 JSON，字段固定 |
| 在日志里打印完整请求体 | 泄露敏感信息且放大 IO | 只记必要字段并脱敏 |
| 应用内同步写文件并轮转 | 阻塞事件循环、容器里易丢 | 写 stdout 交给平台收集 |


## 写 stdout 交给平台收集

「应用内同步写文件并轮转」的根因：阻塞事件循环、容器里易丢。写 stdout 交给平台收集。

写 stdout 交给平台收集，应用不要自己同步轮转文件：同步写会阻塞事件循环，容器里本地文件还可能随重建丢失。日志量要配采样，按请求而不是按行采样，保证同一链路不被拆断。

关于「示例中 error 日志里的 token 会？」，先自己给出判断再往下看：REDACT 正则在输出前对敏感模式做脱敏。

「进阶：加采样与限流」要验证的是：让 debug 日志默认关闭、按 traceId 哈希采样 1%，并在日志量突增时自动降级。动手时把 「采样保持同一请求一致」、「error 永不采样丢弃」 作为观察点。采样要按请求而不是按行，否则链路会断。

「基础：补字段与脱敏」要验证的是：给日志加上 service、path、durationMs 与 `err.code`，并扩展脱敏规则覆盖手机号与身份证。动手时把 「脱敏在序列化之后」、「避免误伤普通数字」 作为观察点。脱敏规则要可测试，避免把订单号也打码。

本讲的核心结论：一行一 JSON、固定字段、级别按「是否要行动」划分；traceId 由入口注入、ALS 透传，贯穿所有服务；敏感字段脱敏，错误带 code 与 cause；写 stdout 交给平台收集，日志量要配采样与降级。

**在本机复现这一讲**



```bash

node examples/lessons/101-logging.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/101-logging.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：补字段与脱敏' task='给日志加上 service、path、durationMs 与 err.code，并扩展脱敏规则覆盖手机号与身份证。' :hints='["脱敏在序列化之后","避免误伤普通数字"]' solution='REDACT.push(/1[3-9]\d{9}/g)' explain='脱敏规则要可测试，避免把订单号也打码。' />

<Exercise title='进阶：加采样与限流' task='让 debug 日志默认关闭、按 traceId 哈希采样 1%，并在日志量突增时自动降级。' :hints='["采样保持同一请求一致","error 永不采样丢弃"]' solution='if (level === &#39;debug&#39; &amp;&amp; hash(traceId) % 100 !== 0) return' explain='采样要按请求而不是按行，否则链路会断。' />

<Predict no='101-1' q='示例中 error 日志里的 token 会？' :options='["原样输出","被替换成 ***","导致报错","被截断"]' answer='1' output='被替换成 ***' explain='REDACT 正则在输出前对敏感模式做脱敏。' />

<FillBlank no='101-2' tpl='const line = JSON.stringify({ ts, level, msg, ___: als.getStore()?.traceId })' :answers='["traceId"]' hint='把链路标识写进每条日志。' explain='它由 AsyncLocalStorage 在请求入口注入，业务代码无需层层传参。' />

<Quiz no='101-3' q='结构化日志相对文本日志的核心优势是？' :options='["体积更小","不需要级别","字段固定，可被检索、聚合与告警","自动加密"]' answer='2' explain='机器可读是后续所有可观测能力的基础。' />

<Quiz no='101-4' q='traceId 应该由谁注入？' :options='["每个函数自己生成","前端每次随机构造","数据库生成","请求入口统一生成并通过 ALS 透传"]' answer='3' explain='入口统一生成，才能保证同一请求的所有日志一致。' />


## 日志量必须与采样策略一起设计

日志量必须与采样策略一起设计：一行结构化日志带上 traceId、字段与上下文后，体积远大于早期的一句纯文本，高 QPS 服务全量采集会先压垮网络与存储，再拖慢应用本身。常用做法是入口做头部采样、或看完结果后做尾部采样（保留错误与慢请求），但同一条链路上的采样决策必须一致，否则追踪会在中途断掉。还要注意debug 日志默认关闭、按需开启并限流，错误日志则不能采样掉。先估算单请求日志字节数乘以峰值 QPS，再决定保留比例，比上线后被动扩容便宜得多。

「traceId 应该由谁注入？」的正确答案是「请求入口统一生成并通过 ALS 透传」：入口统一生成，才能保证同一请求的所有日志一致。

验证采样：按请求而不是按行采样，确认同一 traceId 的日志不会被拆断。

把日志和第 104–106 讲连起来：ES 按 traceId 检索、Sentry 按 fingerprint 聚合、追踪按 span 串链路，三者共享同一个 id 才能在故障排查时拼出完整现场。

收束时把这一讲与第 104 讲检索、第 105 讲聚合、第 106 讲追踪共享同一个 id，故障现场才拼得起来。

把字段固定与聚合连起来：ts/level/traceId/service/path/duration/err 稳定，告警规则才不会随文案改动失效。

把级别与告警连起来：把所有请求打成 error 会让值班同学学会忽略告警。

动手验证时，「进阶：加采样与限流」对应的是：让 debug 日志默认关闭、按 traceId 哈希采样 1%，并在日志量突增时自动降级。

<KnowledgeCard title='第 101 讲 · 一页纸速记' :points='["一行一 JSON、固定字段、级别按「是否要行动」划分","traceId 由入口注入、ALS 透传，贯穿所有服务","敏感字段脱敏，错误带 code 与 cause","写 stdout 交给平台收集，日志量要配采样与降级"]' :pitfalls='["用字符串拼接日志","在日志里打印完整请求体","应用内同步写文件并轮转"]' summary='日志能被检索了，下一讲决定「该看哪些指标」。' />


<CheckList id='LESSON-101' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「一行一 JSON、固定字段、级别按「是否要行动」划分」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/101-logging.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：补字段与脱敏」：给日志加上 service、path、durationMs 与 err.code，并扩展脱敏规则覆盖手机号与身份证。","遇到「用字符串拼接日志」时，能说出原因并给出修正：一行一 JSON，字段固定"]' />

---

配套示例：`examples/lessons/101-logging.mjs`，运行 `node examples/lessons/101-logging.mjs` 即可复现本讲主示例。

[上一讲](/security/capstone) · [返回课程总目录](/guide/curriculum) · [下一讲](/observability/metrics)
