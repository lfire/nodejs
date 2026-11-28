---
title: 第 103 讲 APM、0x 火焰图与 CPU 剖析
description: 能从火焰图定位到具体热点函数；可观测与线上排查 · 高阶 · 约 55 分钟
---

# 第 103 讲 · APM、0x 火焰图与 CPU 剖析

指标告诉你「变慢了」，火焰图告诉你「慢在哪个函数」。这一讲把 CPU 采样、火焰图读法、事件循环延迟与内存剖析串成一条从现象到热点的路径。

<StageHeader stage='可观测与线上排查' level='高阶' time='55 分钟' goal='能从火焰图定位到具体热点函数' prereq='第 045 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/103-apm-flame.mjs`，在仓库根目录执行 `node examples/lessons/103-apm-flame.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 指标说变慢，火焰图说慢在哪一行

指标告诉你「变慢了」，火焰图告诉你「慢在哪个函数」。两者回答不同问题，不能互相替代。

火焰图里宽的函数一定有问题吗？为什么自己写的函数在最上层、库函数在下面？为什么 CPU 不高但请求很慢？

0x 与 clinic 把 V8 的采样数据转成火焰图，Inspector 协议的 Profiler.start/stop 返回 .cpuprofile 可在 DevTools 直接打开。采样本身有开销，只在复现环境或短时窗口开启。

填空处要补的是 `start`。启动采样器。结束后用 stop 取回 profile，注意只在复现环境或短时窗口开启。

**用 Inspector 做一次 CPU 采样**

```js
import inspector from 'node:inspector'
import { writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const session = new inspector.Session()
session.connect()
await new Promise((res, rej) => session.post('Profiler.enable', (e) => e ? rej(e) : res()))
await new Promise((res, rej) => session.post('Profiler.start', (e) => e ? rej(e) : res()))

// 制造一个明显的 CPU 热点
let sum = 0
for (let i = 0; i < 3e6; i++) sum += Math.sqrt(i) % 2

const { profile } = await new Promise((res, rej) =>
  session.post('Profiler.stop', (e, r) => e ? rej(e) : res(r)))
const file = join(tmpdir(), 'nodejs-cpu.cpuprofile')
writeFileSync(file, JSON.stringify(profile))
console.log('采样节点数:', profile.nodes?.length ?? 0, 'sum>0:', sum > 0)
console.log('已写入:', file)
console.log('DevTools → Performance → Load profile；找宽且平的自消耗栈顶')
console.log('CPU 不高却慢时改看事件循环延迟与异步资源')
session.disconnect()
```

<OutputBox title='用 Inspector 做一次 CPU 采样 · 运行结果' output='采样节点数: 若干 sum&gt;0: true\n已写入: /var/folders/.../T/nodejs-cpu.cpuprofile\nDevTools → Performance → Load profile；找宽且平的自消耗栈顶\nCPU 不高却慢时改看事件循环延迟与异步资源' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 采样占比与调用深度

Profiler 按固定频率抓调用栈并合并相同栈，横轴宽度是采样占比而非时间顺序，纵轴是调用深度。找「宽且平」的自消耗栈顶；库函数宽往往只是被调用得多。

「工具选型」按「现象」划分：CPU 高 对应 CPU profile / 0x；CPU 低但延迟高 对应 eventLoopDelay / async_hooks；内存持续涨 对应 堆快照对比。后面几项同样落在这套划分里：偶发卡顿 对应 延迟直方图 P99。最后一列「读出什么」依次是 热点函数与调用栈；长任务、IO 等待；retaining path；长尾分布。

把 self 与 total 连起来：优化先处理 self 占比高的帧，total 最大的往往是入口函数。

动手验证时，「基础：读一份火焰图」对应的是：打开示例生成的 .cpuprofile，找出自消耗最宽的三个节点并解释它们的调用关系。

**工具选型**

| 现象 | 工具 | 读出什么 |
| --- | --- | --- |
| CPU 高 | CPU profile / 0x | 热点函数与调用栈 |
| CPU 低但延迟高 | eventLoopDelay / async_hooks | 长任务、IO 等待 |
| 内存持续涨 | 堆快照对比 | retaining path |
| 偶发卡顿 | 延迟直方图 P99 | 长尾分布 |


## 横轴宽度不是时间顺序

「火焰图横轴表示？」的正确答案是「采样占比，越宽越常出现在栈上」：它是合并后的统计视图，不是时间线。

读图时要区分 self time 与 total time：self 是该帧自身消耗，total 含它调用的下层。优化应先处理 self 占比高的帧，而不是 total 最大的入口函数。

把剖析和优化闭环连起来：先建立可重复基线、只改一个热点、用同一脚本验证结果不变且耗时改善，并同时看分位数与分配量。没有验证的剖析只是好看的图。


## 不同瓶颈不同工具

「CPU 不高还一直看火焰图」的根因：瓶颈在 IO 或事件循环。改看延迟直方图与异步资源。

验证工具选择：CPU 高用 profile，CPU 不高但 P99 高看延迟直方图；内存涨用堆快照，三者不能互换。

收束时把这一讲与第 122 讲优化闭环连起来：没有基线与验证的火焰图只是好看的图。

指标告诉你「变慢了」，火焰图告诉你「慢在哪个函数」。两者回答不同问题，不能互相替代。

CPU 高用 CPU profile，CPU 不高但 P99 高多半是 IO 等待或事件循环长任务，要看延迟直方图与异步资源；内存持续增长用堆快照。剖析只在复现环境或短时窗口开启。


## CPU 不高时瓶颈根本不在计算

采样剖析的本质是统计「程序计数器落在哪个栈帧上」。宽度代表占比，所以优化要先确认那一层是「自己消耗 CPU」还是「只是调用了很多下层」；后者应该继续往下钻。若 CPU 根本不高，说明瓶颈不在计算，火焰图自然给不出答案。

CPU profile 适合 CPU 高；CPU 不高但 P99 高时瓶颈多半是 IO 等待、锁或事件循环长任务，要看延迟直方图与异步资源。内存持续增长用堆快照，三者不能互相替代。

「CPU 使用率不高但 P99 很高，优先查？」的正确答案是「事件循环延迟与 IO 等待」：说明主线程被等待或偶发长任务拖住，而非算力不足。

动手验证时，「进阶：对比优化前后」对应的是：把 `Math.sqrt` 循环改成查表或分块，重跑采样并对比热点占比与总耗时。


## 不同瓶颈对应不同工具

不同瓶颈对应不同工具，先判断瓶颈属于哪一层，再选工具，比逐个试参数高效得多：CPU 持续打满看火焰图，找出最宽的 JS 或原生栈帧；CPU 不高但 P99 明显变差，看事件循环延迟直方图与 IO 等待，多半是调度被阻塞或下游变慢；内存随时间持续上升看两次堆快照的对比与 retaining path；偶发的请求串台或上下文丢失看 async_hooks 与 traceId 传播。拿火焰图去查内存泄漏、拿堆快照去查慢请求，只会得到一堆与问题无关的证据。把这类证据再往前推一步就是容量规划：单实例可承载 QPS ≈ 可用并发数 ÷ 平均耗时，需要实例数 ≈ 峰值 QPS × 冗余系数 ÷ 单实例能力。算之前必须先确定瓶颈层——CPU 打满要先拆计算，连接池打满加应用实例只会让等待更长。算完还要和 SLO、错误预算、机器成本一起权衡，见[高级实战手册](/senior/)。

「按宽度直接优化最宽的库函数」的根因：可能只是被调用频繁。找宽且平的自消耗栈顶。

「在线上全量开 profiler」的根因：采样本身带来开销。复现环境或短时采样。

关于「采样与读图」：Profiler 按固定频率抓调用栈，把相同栈合并；横轴宽度表示采样占比（不是时间顺序），纵轴是调用深度。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 按宽度直接优化最宽的库函数 | 可能只是被调用频繁 | 找宽且平的自消耗栈顶 |
| CPU 不高还一直看火焰图 | 瓶颈在 IO 或事件循环 | 改看延迟直方图与异步资源 |
| 在线上全量开 profiler | 采样本身带来开销 | 复现环境或短时采样 |


## 生成 cpuprofile 并对比优化前后

关于「示例中 `Profiler.stop` 回调返回？」，先自己给出判断再往下看：序列化成 .cpuprofile 后可在 Performance 面板查看。

「进阶：对比优化前后」要验证的是：把 `Math.sqrt` 循环改成查表或分块，重跑采样并对比热点占比与总耗时。动手时把 「保持输入一致」、「多轮取中位数」 作为观察点。优化结论要由同一套测量结果支撑。

「基础：读一份火焰图」要验证的是：打开示例生成的 .cpuprofile，找出自消耗最宽的三个节点并解释它们的调用关系。动手时把 「区分 self time 与 total time」、「看调用链而非单个宽度」 作为观察点。能说清「谁调用了热点」，优化才有落点。

关于「不同瓶颈不同工具」：CPU 高用 CPU profile / 0x 火焰图；CPU 不高但延迟高，多半是 IO 等待、锁、事件循环被长任务占住，要看事件循环延迟直方图与异步资源；内存持续增长用堆快照；三者不能互相替代。

**在本机复现这一讲**



```bash

node examples/lessons/103-apm-flame.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/103-apm-flame.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<StepBox title='APM、0x 火焰图与 CPU 剖析 · 排查顺序' :steps='[{"title":"排查：按宽度直接优化最宽的库函数","body":"根因：可能只是被调用频繁。修正：找宽且平的自消耗栈顶。"},{"title":"排查：CPU 不高还一直看火焰图","body":"根因：瓶颈在 IO 或事件循环。修正：改看延迟直方图与异步资源。"},{"title":"排查：在线上全量开 profiler","body":"根因：采样本身带来开销。修正：复现环境或短时采样。"}]' startLabel='从第一步开始' />

<Exercise title='基础：读一份火焰图' task='打开示例生成的 .cpuprofile，找出自消耗最宽的三个节点并解释它们的调用关系。' :hints='["区分 self time 与 total time","看调用链而非单个宽度"]' solution='// DevTools → Performance → Load profile' explain='能说清「谁调用了热点」，优化才有落点。' />

<Exercise title='进阶：对比优化前后' task='把 Math.sqrt 循环改成查表或分块，重跑采样并对比热点占比与总耗时。' :hints='["保持输入一致","多轮取中位数"]' solution='// 优化前/后各存一份 cpuprofile' explain='优化结论要由同一套测量结果支撑。' />

<Predict no='103-1' q='示例中 Profiler.stop 回调返回？' :options='["立即退出","错误码","堆快照","一个可导入 DevTools 的 profile 对象"]' answer='3' output='一个可导入 DevTools 的 profile 对象' explain='序列化成 .cpuprofile 后可在 Performance 面板查看。' />

<FillBlank no='103-2' tpl='session.post(&#39;Profiler.___&#39;, cb)  // 开始 CPU 采样' :answers='["start"]' hint='启动采样器。' explain='结束后用 stop 取回 profile，注意只在复现环境或短时窗口开启。' />

<Quiz no='103-3' q='火焰图横轴表示？' :options='["采样占比，越宽越常出现在栈上","时间顺序","内存大小","线程数"]' answer='0' explain='它是合并后的统计视图，不是时间线。' />

<Quiz no='103-4' q='CPU 使用率不高但 P99 很高，优先查？' :options='["更细的火焰图","事件循环延迟与 IO 等待","磁盘容量","包版本"]' answer='1' explain='说明主线程被等待或偶发长任务拖住，而非算力不足。' />


## 剖析只在复现环境或短时窗口开启

本讲的核心结论：火焰图横轴是采样占比，纵轴是调用深度；找宽且平的自消耗栈顶，别被库函数宽度误导；CPU 不高但延迟高要改看事件循环与 IO 等待；剖析只在复现环境或短时窗口开启。

把采样开销连起来：profile 只在复现环境或短时窗口开启。

<KnowledgeCard title='第 103 讲 · 一页纸速记' :points='["火焰图横轴是采样占比，纵轴是调用深度","找宽且平的自消耗栈顶，别被库函数宽度误导","CPU 不高但延迟高要改看事件循环与 IO 等待","剖析只在复现环境或短时窗口开启"]' :pitfalls='["按宽度直接优化最宽的库函数","CPU 不高还一直看火焰图","在线上全量开 profiler"]' summary='热点会定位了，下一讲把日志集中成可检索的平台。' />


<CheckList id='LESSON-103' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「火焰图横轴是采样占比，纵轴是调用深度」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/103-apm-flame.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：读一份火焰图」：打开示例生成的 .cpuprofile，找出自消耗最宽的三个节点并解释它们的调用关系。","遇到「按宽度直接优化最宽的库函数」时，能说出原因并给出修正：找宽且平的自消耗栈顶"]' />

---

配套示例：`examples/lessons/103-apm-flame.mjs`，运行 `node examples/lessons/103-apm-flame.mjs` 即可复现本讲主示例。

[上一讲](/observability/metrics) · [返回课程总目录](/guide/curriculum) · [下一讲](/observability/elk)
