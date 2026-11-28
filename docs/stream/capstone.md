---
title: 第 044 讲 阶段综合：可背压的日志 ETL 管道
description: 能把读取、解析、转换、写出串成有背压的管道；Stream、Buffer 与网络 IO · 高阶 · 约 60 分钟
---

# 第 044 讲 · 阶段综合：可背压的日志 ETL 管道

把 Readable、Transform、背压、编码与错误传播拼成一条日志 ETL 管道：读取 → 逐行解析 → 过滤脱敏 → 聚合 → 压缩写出。验收标准是内存有界、错误不静默、结果可复现。

<StageHeader stage='Stream、Buffer 与网络 IO' level='高阶' time='60 分钟' goal='能把读取、解析、转换、写出串成有背压的管道' prereq='第 038 讲；需综合本阶段全部讲次' />

**动手前先看这里**

- **示例**：`examples/lessons/044-capstone.mjs`，在仓库根目录执行 `node examples/lessons/044-capstone.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 60 分钟，建议 18 分钟读讲义、30 分钟跑与改示例、12 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 一条日志 ETL 管道的四段职责

一条日志 ETL 管道把读取、成帧、过滤脱敏、聚合、压缩写出串起来，考查的不是命令，而是四个正交问题有没有被分开解决：记录边界、状态、背压、错误传播。

如果解析到一半遇到脏行，整条管道该停下还是跳过？如果写出端变慢，读取端会不会继续灌数据？如果最后少了一行没有换行符，结果会不会丢？

「管道验收」按「项」列出 4 项；「判据」一列依次是 不做全量收集，按行推进、_flush 输出 rest、pipeline 统一拒绝并销毁，对应的「项」是 内存有界、不丢尾行、错误可见。

填空处要补的是 `push`。收尾时输出最后一条无分隔符的记录。漏掉 _flush 是流式解析里最隐蔽的数据丢失来源。

**管道验收**

| 项 | 判据 | 对应讲次 |
| --- | --- | --- |
| 内存有界 | 不做全量收集，按行推进 | 037 / 039 |
| 不丢尾行 | _flush 输出 rest | 038 |
| 错误可见 | pipeline 统一拒绝并销毁 | 036 |
| 背压 | 写出变慢时读取自动减速 | 037 |


## 成帧、过滤、聚合、写出分别管什么

每段只做一件事：Lines 对齐记录边界，Filter 做业务过滤，Aggregator 维护累加状态并在 _flush 输出汇总，最后 gzip 加文件写入。pipeline 串联后，任一环节出错会统一拒绝并销毁整条链路。

Lines 用 rest 保留跨 chunk 的半行，_flush 输出尾段；Filter 对脏行分流到 dirty 计数并继续，不让一条坏数据毁掉整批；Aggregator 只维护累加器，_flush 里输出不足一批的尾数；最后 gzip + 文件写出遵守背压。

验证收尾：接 100MB 日志，采样 rss 峰值；再注入超长行与脏行，确认上限与分流生效，最后对比输出行数与输入行数确认 _flush 没丢尾段。

把 ETL 和可观测连起来：处理行数、脏行数、溢出次数、写出耗时分别打点，才能在数据量变化时判断是否仍在健康区间。


### Lines 对齐记录边界

**分段与职责**

每段只做一件事：LineParser 对齐记录边界，Filter 做业务过滤与脱敏，Aggregator 维护累加状态并在 _flush 输出汇总，最后是 gzip + 文件写入。用 pipeline 串联后，错误与销毁由框架统一处理。


### 聚合器只留累加状态


任何一段都不做全量收集；聚合只保留计数与分组摘要。脏行按策略记录到单独通道并继续，不让一条坏数据毁掉整批；所有状态在 _flush 里收尾，保证同一输入得到同一输出。


## 背压与错误传播由 pipeline 统一

一条 ETL 管道把四个正交问题分开：成帧（记录边界）、转换（业务规则）、聚合（状态）、写出（背压与编码）。每段只做一件事，组合起来才既有界又可靠。pipeline 负责把错误与销毁统一到整条链路。

这个管道把「记录边界」「状态」「背压」「错误传播」四个正交问题分开：每一段只解决一个，组合起来才既有界又可靠。任何一段偷偷 collect 成数组，或者忽略 callback，整套性质立刻失效。

「pipeline 相比手写 pipe 链的关键收益是？」的正确答案是「统一错误传播与销毁整条链路」：任一环节出错会拒绝 Promise 并销毁其它段，避免句柄泄漏。

验收要跑真实规模：接 100MB 日志，采样 rss 峰值，确认与文件大小无关；再注入一条超长行与一条脏行，验证上限与分流都生效；最后对比输出行数与输入行数，确认 _flush 没有丢尾段。

把脏行策略连起来：记录原始行到单独通道、计入指标、继续处理，比终止整批或静默跳过都更可控；下游也要知道这批数据不完整。

动手验证时，「基础：加脏行分流」对应的是：让不合法行计入 dirty 并写入单独的 stderr/warn 通道，主流程继续。

**一条可背压的日志 ETL 管道**

```js
import { Readable, Transform } from 'node:stream'
import { pipeline } from 'node:stream/promises'
import { createGzip } from 'node:zlib'
import { Writable } from 'node:stream'

const logs = [
  'INFO user=1 cost=12\nERROR user=2 ',
  'cost=30 phone=13800138000\nINFO user=3 cost=8\nERROR user=1 cost=44',
]

class Lines extends Transform {
  constructor() { super({ readableObjectMode: true }); this.rest = '' }
  _transform(c, _e, cb) {
    const parts = (this.rest + String(c)).split('\n')
    this.rest = parts.pop()
    for (const l of parts) if (l) this.push(l)
    cb()
  }
  _flush(cb) { if (this.rest) this.push(this.rest); cb() }
}

const stats = { errors: 0, info: 0, totalCost: 0, dirty: 0 }
const out = []
await pipeline(
  Readable.from(logs),
  new Lines(),
  new Transform({
    writableObjectMode: true,   // 输入是对象，输出回到字节流
    transform(line, _e, cb) {
      if (!/^(INFO|ERROR)/.test(line)) { stats.dirty++; return cb() }
      const level = line.startsWith('ERROR') ? 'errors' : 'info'
      const cost = Number(/cost=(\d+)/.exec(line)?.[1] ?? 0)
      stats[level]++; stats.totalCost += cost
      cb(null, line.replace(/phone=\d+/, 'phone=***') + '\n')
    },
  }),
  createGzip(),
  new Writable({ write(c, _e, cb) { out.push(c.length); cb() } }),
)
console.log('压缩后分块数:', out.length)
console.log('统计:', JSON.stringify(stats))
```

<OutputBox title='一条可背压的日志 ETL 管道 · 运行结果' output='压缩后分块数: 1（gzip 输出块数随实现而变）\n统计: {&quot;errors&quot;:2,&quot;info&quot;:2,&quot;totalCost&quot;:94,&quot;dirty&quot;:0}' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 脏行分流而不是终止整批

脏数据策略要显式：记录原始行到单独通道、计入指标、继续处理后续记录。终止整批的代价是丢失已处理结果，静默跳过则无法对账。两者之间还有第三种——降级标记后继续，但要让下游知道这批数据不完整。

「脏行直接抛错终止整批」的根因：一条坏数据毁掉全量结果。分流到 dirty 计数并继续。

「基础：加脏行分流」要验证的是：让不合法行计入 dirty 并写入单独的 stderr/warn 通道，主流程继续。动手时把 「注意 callback 必须调用」、「不要 push 到主流」 作为观察点。错误分支里最容易漏 cb，一漏整条流就挂住。

本讲的核心结论：ETL 管道 = 成帧 → 过滤脱敏 → 聚合 → 压缩写出；pipeline 统一错误与销毁，脏行分流而不是终止；聚合只留状态，内存与输入总量无关；_flush 收尾保证最后一条记录不丢。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 脏行直接抛错终止整批 | 一条坏数据毁掉全量结果 | 分流到 dirty 计数并继续 |
| 聚合器攒所有行 | 内存随输入增长 | 只保留累加状态 |
| 忘记 _flush | 最后一行丢失 | 收尾输出残留 |


## 接 100MB 真实文件测内存曲线

「聚合器内存有界的关键是？」的正确答案是「只保留累加状态，不保存原始记录」：状态大小与输入总量无关，内存才有界。

关于「示例中跨 chunk 的 'ERROR user=2 cost=30...' 会被？」，先自己给出判断再往下看：Lines 把 rest 保留到下一块，与 TCP 帧解析是同一套思路。

「进阶：接真实文件并测内存」要验证的是：把源换成 100MB 日志的 createReadStream，采样 rss 峰值，验证与文件大小无关。动手时把 「用 readline 或 Lines」、「定时采样 memoryUsage」 作为观察点。内存曲线平稳，才是背压真正生效的证据。

脏行按策略记录到单独通道并继续，不让一条坏数据毁掉整批；所有状态都在 _flush 里收尾，保证同一输入得到同一输出。任何一段 collect 成数组，内存有界这个性质立刻失效。

动手验证时，「进阶：接真实文件并测内存」对应的是：把源换成 100MB 日志的 createReadStream，采样 rss 峰值，验证与文件大小无关。

<StepBox title='可背压的日志 ETL 管道 · 排查顺序' :steps='[{"title":"排查：脏行直接抛错终止整批","body":"根因：一条坏数据毁掉全量结果。修正：分流到 dirty 计数并继续。"},{"title":"排查：聚合器攒所有行","body":"根因：内存随输入增长。修正：只保留累加状态。"},{"title":"排查：忘记 _flush","body":"根因：最后一行丢失。修正：收尾输出残留。"}]' startLabel='从第一步开始' />

<CheckList id='L044' title='第 044 讲 · 落地自检' :items='["验证「脏行直接抛错终止整批」不会复现：分流到 dirty 计数并继续","验证「聚合器攒所有行」不会复现：只保留累加状态","完成练习「基础：加脏行分流」"]' />

<Exercise title='基础：加脏行分流' task='让不合法行计入 dirty 并写入单独的 stderr/warn 通道，主流程继续。' :hints='["注意 callback 必须调用","不要 push 到主流"]' solution='if (bad) { stats.dirty++; return cb() }' explain='错误分支里最容易漏 cb，一漏整条流就挂住。' />

<Exercise title='进阶：接真实文件并测内存' task='把源换成 100MB 日志的 createReadStream，采样 rss 峰值，验证与文件大小无关。' :hints='["用 readline 或 Lines","定时采样 memoryUsage"]' solution='setInterval(() =&gt; console.log(process.memoryUsage().rss), 1000).unref()' explain='内存曲线平稳，才是背压真正生效的证据。' />

<Predict no='044-1' q='示例中跨 chunk 的 &#39;ERROR user=2 cost=30...&#39; 会被？' :options='["丢掉前半","算两条","合并成一条完整记录","报错"]' answer='2' output='合并成一条完整记录' explain='Lines 把 rest 保留到下一块，与 TCP 帧解析是同一套思路。' />

<FillBlank no='044-2' tpl='_flush(cb) { if (this.rest) this.___(this.rest); cb() }' :answers='["push"]' hint='收尾时输出最后一条无分隔符的记录。' explain='漏掉 _flush 是流式解析里最隐蔽的数据丢失来源。' />

<Quiz no='044-3' q='pipeline 相比手写 pipe 链的关键收益是？' :options='["更快","自动重试","自动压缩","统一错误传播与销毁整条链路"]' answer='3' explain='任一环节出错会拒绝 Promise 并销毁其它段，避免句柄泄漏。' />

<Quiz no='044-4' q='聚合器内存有界的关键是？' :options='["只保留累加状态，不保存原始记录","加大 highWaterMark","用 gzip","分批处理"]' answer='0' explain='状态大小与输入总量无关，内存才有界。' />


## 有界与可复现来自四个正交问题被分开

有界与可复现来自「任何一层都不做全量聚合」：统计用累加器、转换逐块输出、写出按 drain 等待。一旦某层 collect 成数组，峰值内存就与输入总量成正比，前面的流式设计全部作废。

L4 收束。接下来进入底层：V8 编译流水线、隐藏类、GC 与堆快照。

收束时把这一讲与第 36–39 讲连起来：类型契约、背压、Transform、恒定内存四个知识点第一次汇成一条可交付的管道，也是 L4 的出口验收。

<KnowledgeCard title='第 044 讲 · 一页纸速记' :points='["ETL 管道 = 成帧 → 过滤脱敏 → 聚合 → 压缩写出","pipeline 统一错误与销毁，脏行分流而不是终止","聚合只留状态，内存与输入总量无关","_flush 收尾保证最后一条记录不丢"]' :pitfalls='["脏行直接抛错终止整批","聚合器攒所有行","忘记 _flush"]' summary='L4 收束。接下来进入底层：V8 编译流水线、隐藏类、GC 与堆快照。' />


<CheckList id='LESSON-044' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「ETL 管道 = 成帧 → 过滤脱敏 → 聚合 → 压缩写出」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/044-capstone.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：加脏行分流」：让不合法行计入 dirty 并写入单独的 stderr/warn 通道，主流程继续。","遇到「脏行直接抛错终止整批」时，能说出原因并给出修正：分流到 dirty 计数并继续"]' />

---

配套示例：`examples/lessons/044-capstone.mjs`，运行 `node examples/lessons/044-capstone.mjs` 即可复现本讲主示例。

[上一讲](/stream/compression) · [返回课程总目录](/guide/curriculum) · [下一讲](/core/v8-pipeline)
