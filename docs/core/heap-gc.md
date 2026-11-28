---
title: 第 047 讲 堆布局、新生代 / 老生代与 GC 触发
description: 能解释 Scavenge、Mark-Sweep 与内存上限的由来；V8、内存与 libuv 底层 · 高阶 · 约 55 分钟
---

# 第 047 讲 · 堆布局、新生代 / 老生代与 GC 触发

V8 把堆分成新生代与老生代，用两套不同的回收策略。理解这个分代模型，才能解释「为什么内存不回落」「为什么 --max-old-space-size 能推迟 OOM 却不能解决泄漏」，以及什么时候该看堆快照。

<StageHeader stage='V8、内存与 libuv 底层' level='高阶' time='55 分钟' goal='能解释 Scavenge、Mark-Sweep 与内存上限的由来' prereq='第 045 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/047-heap-gc.mjs`，在仓库根目录执行 `node examples/lessons/047-heap-gc.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 内存不回落不等于泄漏

内存不回落不等于泄漏。V8 申请到的堆不会立刻归还操作系统，rss 里还包含堆外 Buffer、代码空间与线程栈，所以单次峰值说明不了问题。

为什么一次大请求之后 rss 不下降？为什么频繁创建短命对象反而很便宜？为什么 GC 日志里既有 Scavenge 又有 Mark-Sweep？

V8 申请到的堆不会立刻归还操作系统，所以 rss 不回落不等于泄漏。判断标准是多次手动 GC（--expose-gc）之后 used_heap_size 是否持续上升；单次峰值只说明分配速率。

填空处要补的是 `expose-gc`。开启手动 GC 以便做对比实验。它只用于诊断；生产里靠引擎自动触发，手动 GC 反而会造成停顿。

**读取堆指标并触发一次 GC**

```js
import { getHeapStatistics, getHeapSpaceStatistics } from 'node:v8'

function show(label) {
  const h = getHeapStatistics()
  console.log(label, {
    usedMB: +(h.used_heap_size / 1e6).toFixed(1),
    totalMB: +(h.total_heap_size / 1e6).toFixed(1),
    limitMB: +(h.heap_size_limit / 1e6).toFixed(0),
  })
}
show('初始')
const hold = []
for (let i = 0; i < 2e5; i++) hold.push({ i, tag: 'x'.repeat(20) })
show('分配后')
hold.length = 0
if (global.gc) { global.gc(); show('GC 后') }
else console.log('GC 后: 用 node --expose-gc 运行可观察回落')

for (const s of getHeapSpaceStatistics().slice(0, 3))
  console.log('空间:', s.space_name, +(s.space_used_size / 1e6).toFixed(1), 'MB')
```

<OutputBox title='读取堆指标并触发一次 GC · 运行结果' output='初始: { usedMB: 约 5, totalMB: 约 6, limitMB: 约 500+ }\n分配后: { usedMB: 明显上升, totalMB: 上升, limitMB: 不变 }\nGC 后: usedMB 回落（需 --expose-gc）\n空间: new_space / old_space / code_space 等' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 新生代 Scavenge 与老生代标记整理

V8 堆分为新生代（Semispace，Scavenge 复制算法）与老生代（Mark-Sweep / Mark-Compact）。新生代假设绝大多数对象短命，复制只搬存活者，死对象几乎零成本；存活两轮后晋升老生代，由标记清除与整理配合增量、并发标记减少停顿。

**分代与回收算法**

新生代用 Scavenge 复制算法，把存活对象从 From 半区复制到 To 半区，成本与存活对象数量成正比；存活过两轮的对象晋升到老生代。老生代用标记-清除/整理，配合增量标记与并发标记减少停顿。

分代假说认为绝大多数对象很快死亡，所以新生代只需要复制少量存活者；老生代则针对「活得久、数量稳定」的对象做标记整理。V8 的堆上限只约束 V8 管理的部分，大量 Buffer 或原生插件分配可能让 rss 远超该上限。

「进阶：对比晋升行为」要验证的是：让一部分对象长期存活、另一部分立即释放，观察 old_space_used_size 的变化。动手时把 「用 getHeapSpaceStatistics」、「长存活数组保持引用」 作为观察点。存活过两轮 Scavenge 的对象会晋升老生代。

**分代对照**

| 区域 | 对象 | 算法 | 特点 |
| --- | --- | --- | --- |
| 新生代 | 短命对象 | Scavenge 复制 | 快，成本与存活量成正比 |
| 老生代 | 长期存活 | 标记-清除/整理 | 增量与并发降低停顿 |
| 堆外 | Buffer、ArrayBuffer | 不由 V8 GC 管 | 按引用释放 |


## 复制成本与存活量成正比

新生代用 Scavenge 复制存活对象，成本与存活量成正比；存活两轮后晋升老生代，由标记清除与整理配合增量、并发标记减少停顿。heap_size_limit 只约束 V8 托管堆，管不到堆外内存。

「分代对照」按「区域」划分：新生代 对应 短命对象；老生代 对应 长期存活；堆外 对应 Buffer、ArrayBuffer。最后一列「特点」依次是 快，成本与存活量成正比；增量与并发降低停顿；按引用释放。

「新生代 Scavenge 的成本主要取决于？」的正确答案是「存活对象数量」：复制算法只搬存活者，死对象几乎零成本。

「短命对象过度优化」的根因：新生代分配与回收都很便宜。把精力放在长期存活的大对象上。

动手验证时，「基础：画内存曲线」对应的是：每隔 100ms 采样 used_heap_size / rss，分配一批对象再释放，观察两条曲线差异。


## 为什么内存不回落


V8 申请到的堆不会立刻归还操作系统；rss 包含堆、堆外 Buffer、代码空间与线程栈。判断是否泄漏要看「多次 GC 后 used_heap_size 是否持续上升」，而不是看单次峰值。

「把 rss 不回落当成泄漏」的根因：堆不会立刻归还 OS，且含堆外内存。看 GC 后 used_heap_size 的趋势。

验证两组曲线：短命小对象回收后 used_heap 回落；大量 Buffer 让 external 上涨而 heap 几乎不动。

收束时把分代模型和第 48 讲泄漏、第 49 讲快照连起来：分代解释「为什么回收」，泄漏解释「为什么不回收」，快照负责取证。

动手验证时，「进阶：对比晋升行为」对应的是：让一部分对象长期存活、另一部分立即释放，观察 old_space_used_size 的变化。


## rss 里不只有 V8 堆

关于「大量 Buffer 分配会让 rss 超过 heap_size_limit 吗？」，先自己给出判断再往下看：heap_size_limit 只约束 V8 堆，堆外内存由系统资源与引用关系决定。

getHeapSpaceStatistics 能按空间看用量，配合 `process.memoryUsage()` 的 rss、heapUsed、external、arrayBuffers 四个字段，可以把「内存涨了」拆成堆内、堆外、代码与线程栈四类来源，避免一上来就调 GC 参数。

判断泄漏看多次 GC 之后 used_heap_size 是否持续上升，而不是 rss 是否下降。--max-old-space-size 只推迟 OOM，不解决引用链问题；大量 Buffer 可能让 rss 远超堆上限。


## heap_size_limit 管不到堆外内存

堆还包含代码空间、大对象空间、Map 空间等；heap_size_limit 只约束 V8 托管堆。Buffer、ArrayBuffer 的外部存储、原生插件分配与线程栈在堆外，因此 rss 可能远超堆上限。--max-old-space-size 只调老生代，不解决堆外增长。

「用 --max-old-space-size 掩盖泄漏」的根因：只推迟 OOM。定位 retaining path 并修引用。

把堆外内存连起来：Buffer、原生插件、线程栈都不受 heap_size_limit 约束。rss 超限时先查 external 与 arrayBuffers，而不是调 --max-old-space-size。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 把 rss 不回落当成泄漏 | 堆不会立刻归还 OS，且含堆外内存 | 看 GC 后 used_heap_size 的趋势 |
| 用 --max-old-space-size 掩盖泄漏 | 只推迟 OOM | 定位 retaining path 并修引用 |
| 短命对象过度优化 | 新生代分配与回收都很便宜 | 把精力放在长期存活的大对象上 |


## 画 used_heap_size 与 rss 两条曲线

实验建议分两组：分配大量短命小对象，观察新生代回收后 used_heap 回落；再分配大量 Buffer，观察 external 上涨而 used_heap 几乎不动。两条曲线能把「堆内/堆外」这个区别讲得非常清楚。

「判断内存泄漏更可靠的指标是？」的正确答案是「多次 GC 后 used_heap_size 的趋势」：趋势上升才说明有对象持续可达。

「基础：画内存曲线」要验证的是：每隔 100ms 采样 used_heap_size / rss，分配一批对象再释放，观察两条曲线差异。动手时把 「用 setInterval 采样」、「配合 --expose-gc」 作为观察点。rss 含堆外与未归还页，used_heap 更能反映可回收对象。

关于「分代与回收算法」：新生代用 Scavenge 复制算法，把存活对象从 From 半区复制到 To 半区，成本与存活对象数量成正比；存活过两轮的对象晋升到老生代。

<Exercise title='基础：画内存曲线' task='每隔 100ms 采样 used_heap_size / rss，分配一批对象再释放，观察两条曲线差异。' :hints='["用 setInterval 采样","配合 --expose-gc"]' solution='console.log(process.memoryUsage().rss, getHeapStatistics().used_heap_size)' explain='rss 含堆外与未归还页，used_heap 更能反映可回收对象。' />

<Exercise title='进阶：对比晋升行为' task='让一部分对象长期存活、另一部分立即释放，观察 old_space_used_size 的变化。' :hints='["用 getHeapSpaceStatistics","长存活数组保持引用"]' solution='const keep = Array.from({length: 1e5}, (_, i) =&gt; ({ i }))' explain='存活过两轮 Scavenge 的对象会晋升老生代。' />

<Predict no='047-1' q='大量 Buffer 分配会让 rss 超过 heap_size_limit 吗？' :options='["不会","会立即 OOM","只在 32 位系统","会，Buffer 在堆外"]' answer='3' output='会，Buffer 在堆外' explain='heap_size_limit 只约束 V8 堆，堆外内存由系统资源与引用关系决定。' />

<FillBlank no='047-2' tpl='node --___ app.mjs  // 允许脚本里手动调用 global.gc()' :answers='["expose-gc"]' hint='开启手动 GC 以便做对比实验。' explain='它只用于诊断；生产里靠引擎自动触发，手动 GC 反而会造成停顿。' />

<Quiz no='047-3' q='新生代 Scavenge 的成本主要取决于？' :options='["存活对象数量","堆总大小","CPU 核数","文件数量"]' answer='0' explain='复制算法只搬存活者，死对象几乎零成本。' />

<Quiz no='047-4' q='判断内存泄漏更可靠的指标是？' :options='["单次 rss 峰值","多次 GC 后 used_heap_size 的趋势","启动时间","CPU 使用率"]' answer='1' explain='趋势上升才说明有对象持续可达。' />


## 泄漏判据是 GC 后的趋势

分代模型清楚了，下一讲把最常见的四类泄漏形态与定位路径具体化。

本讲的核心结论：新生代 Scavenge 复制存活者，老生代标记-清除/整理；V8 堆不立刻归还 OS，rss 还包含堆外 Buffer；泄漏判据是多次 GC 后 used_heap_size 持续上升；--max-old-space-size 只推迟 OOM，不解决根因。

把 GC 与延迟连起来：老生代标记整理虽是增量/并发，仍可能造成短暂停顿。长尾延迟异常时对照 GC 日志与 P99，能排除一类隐蔽原因。

<KnowledgeCard title='第 047 讲 · 一页纸速记' :points='["新生代 Scavenge 复制存活者，老生代标记-清除/整理","V8 堆不立刻归还 OS，rss 还包含堆外 Buffer","泄漏判据是多次 GC 后 used_heap_size 持续上升","--max-old-space-size 只推迟 OOM，不解决根因"]' :pitfalls='["把 rss 不回落当成泄漏","用 --max-old-space-size 掩盖泄漏","短命对象过度优化"]' summary='分代模型清楚了，下一讲把最常见的四类泄漏形态与定位路径具体化。' />


<CheckList id='LESSON-047' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「新生代 Scavenge 复制存活者，老生代标记-清除/整理」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/047-heap-gc.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：画内存曲线」：每隔 100ms 采样 used_heap_size / rss，分配一批对象再释放，观察两条曲线差异。","遇到「把 rss 不回落当成泄漏」时，能说出原因并给出修正：看 GC 后 used_heap_size 的趋势"]' />

---

配套示例：`examples/lessons/047-heap-gc.mjs`，运行 `node examples/lessons/047-heap-gc.mjs` 即可复现本讲主示例。

[上一讲](/core/hidden-class) · [返回课程总目录](/guide/curriculum) · [下一讲](/core/memory-leak)
