---
title: 第 121 讲 V8 Isolate、嵌入与内存上限
description: 能解释 isolate、context 与堆限制的关系；源码、性能与资深进阶 · 资深 · 约 55 分钟
---

# 第 121 讲 · V8 Isolate、嵌入与内存上限

一个 Node 进程通常只有一个 V8 Isolate，而 worker_threads 会各建一个。理解 Isolate、Context 与堆限制的关系，才能解释内存上限、跨线程隔离与嵌入场景里的边界。

<StageHeader stage='源码、性能与资深进阶' level='资深' time='55 分钟' goal='能解释 isolate、context 与堆限制的关系' prereq='第 047 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/121-v8-embed.mjs`，在仓库根目录执行 `node examples/lessons/121-v8-embed.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 一个进程通常只有一个 Isolate

Isolate 拥有独立的堆、GC、编译缓存与执行状态；Context 是 Isolate 内的一个全局环境（一套全局对象与内置对象）。同一 Isolate 可以有多个 Context，Node 主流程通常只用一个；worker_threads 则各建一个 Isolate。

「隔离层级」按「概念」划分：进程 对应 完整地址空间；Isolate 对应 堆、GC、编译缓存；Context 对应 全局对象与内置对象。后面几项同样落在这套划分里：Agent 对应 事件循环与微任务队列。最后一列「能否共享」依次是 需 IPC；需克隆或 SAB；同一 Isolate 内可切换；规范级概念。

填空处要补的是 `Heap`。读取 V8 堆统计信息。它与 `process.memoryUsage()`.rss 互补：一个看 V8 堆，一个看进程常驻内存。

跨 Isolate 不能直接引用对象：postMessage 走结构化克隆，transferList 转移 ArrayBuffer 所有权，SharedArrayBuffer 才真正共享。这就是 worker 之间必须显式通信的原因，不是 API 设计偷懒。

**读取 Isolate 相关指标**

```js
import { getHeapStatistics, getHeapSpaceStatistics } from 'node:v8'
import { availableParallelism } from 'node:os'
import { isMainThread } from 'node:worker_threads'

const h = getHeapStatistics()
console.log('是否主线程:', isMainThread, '可用并行度:', availableParallelism())
console.log('堆上限 MB:', +(h.heap_size_limit / 1e6).toFixed(0))
console.log('已用 / 总堆 MB:', +(h.used_heap_size / 1e6).toFixed(1), '/', +(h.total_heap_size / 1e6).toFixed(1))
console.log('堆外内存不计入该上限：Buffer、ArrayBuffer 外部存储、原生插件')
for (const s of getHeapSpaceStatistics().slice(0, 3))
  console.log(' 空间:', s.space_name, +(s.space_used_size / 1e6).toFixed(1), 'MB')
console.log('worker_threads 各建一个 Isolate，因此不能共享普通对象引用')
```

<OutputBox title='读取 Isolate 相关指标 · 运行结果' output='是否主线程: true 可用并行度: &lt;核数&gt;\n堆上限 MB: &lt;数值&gt;\n已用 / 总堆 MB: ...\n堆外内存不计入该上限：Buffer、ArrayBuffer 外部存储、原生插件\n 空间: new_space ... / old_space ... / code_space ...\nworker_threads 各建一个 Isolate，因此不能共享普通对象引用' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**隔离层级**

| 概念 | 拥有什么 | 能否共享 |
| --- | --- | --- |
| 进程 | 完整地址空间 | 需 IPC |
| Isolate | 堆、GC、编译缓存 | 需克隆或 SAB |
| Context | 全局对象与内置对象 | 同一 Isolate 内可切换 |
| Agent | 事件循环与微任务队列 | 规范级概念 |


### 同一 Isolate 可有多个 Context

**Isolate 与 Context**

Isolate 是相互隔离的 V8 实例，拥有独立的堆、GC 与编译缓存；Context 是 Isolate 内的一个全局环境（一套全局对象与内置对象）。同一 Isolate 可以有多个 Context，但 Node 进程基本只用一个主 Context。


### 跨 Isolate 不能直接引用对象

**堆限制与隔离边界**

heap_size_limit 约束的是 V8 托管的堆；Buffer、原生插件与线程栈在堆外。跨 Isolate 不能直接传对象引用，只能结构化克隆或共享 SAB。嵌入 V8 的宿主（Node 本身、Electron、边缘运行时）负责注入 API 与驱动事件循环。

一个 Node 进程通常只有一个 V8 Isolate，而 worker_threads 会各建一个。理解 Isolate、Context 与堆限制的关系，才能解释跨线程隔离与内存上限。

Buffer、原生插件与线程栈在堆外，可能让 rss 远超堆上限。判断内存问题要同时看 used_heap_size 与 rss；短命对象便宜，长期存活的大对象才是优化重点。


## heap_size_limit 只约束 V8 托管堆

为什么 worker 之间不能直接共享普通对象？为什么 --max-old-space-size 只约束一部分内存？Isolate 和 Context 到底谁包含谁？

heap_size_limit 只约束 V8 托管堆；Buffer 与 ArrayBuffer 的外部存储、原生插件分配、线程栈都在堆外。rss 可能远超堆上限，OOM Killer 看的是进程总内存而不是 V8 的账本。

Isolate 拥有独立堆、GC 与编译缓存，Context 是其内的全局环境；同一 Isolate 可有多个 Context。跨 Isolate 不能直接引用对象，只能结构化克隆或显式共享 SAB。heap_size_limit 只约束 V8 托管堆。

「把 heap_size_limit 当进程总内存上限」的根因：堆外内存可能让 rss 远超它。同时监控 rss 与 cgroup 限额。

「以为 worker 能共享对象引用」的根因：跨 Isolate 不能直接引用。用克隆、转移或 SAB。

「--max-old-space-size 约束的是？」的正确答案是「V8 老生代堆上限」：堆外内存不受它约束。

关于「同一 Isolate 内可以有多个 Context 吗？」，先自己给出判断再往下看：Context 是 Isolate 内的全局环境，可创建多个；Node 主流程通常只用一个。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 把 heap_size_limit 当进程总内存上限 | 堆外内存可能让 rss 远超它 | 同时监控 rss 与 cgroup 限额 |
| 以为 worker 能共享对象引用 | 跨 Isolate 不能直接引用 | 用克隆、转移或 SAB |
| 把 Context 与 Isolate 混为一谈 | 难以理解多上下文嵌入模型 | Isolate 管堆，Context 管全局环境 |


## 对比 rss 与 used_heap_size 两条曲线

验证隔离：主线程与 worker 各创建一个同名全局，互不影响；再分配大量 Buffer 与普通对象，对比 used_heap_size 与 rss 的变化。两项分别覆盖执行隔离与内存边界。

「worker_threads 之间不能直接共享普通对象，是因为？」的正确答案是「各自有独立 Isolate 与堆」：跨 Isolate 只能传递可序列化数据或显式共享内存。

嵌入 V8 的宿主（Node、Electron、边缘运行时）负责注入 API 与驱动事件循环；Isolate 本身不知道什么是文件、网络或定时器。理解嵌入模型，就能解释为什么同一份 JS 在不同运行时里能力不同。

「基础：对比 rss 与堆」要验证的是：分配大量 Buffer 与大量普通对象，分别观察 used_heap_size 与 rss 的变化。动手时把 「分两组实验」、「记录差值」 作为观察点。差值就是堆外内存与运行时开销的直观证据。

验证内存边界：大量 Buffer 与普通对象分别分配，对比 used_heap 与 rss 的变化。

「进阶：验证跨 Isolate 隔离」要验证的是：在主线程与 worker 里各创建一个同名全局，验证互不影响，并说明 SAB 为何例外。动手时把 「各建一个 worker」、「打印两边的值」 作为观察点。SAB 是显式共享的一段线性内存，不属于普通对象引用。

<Exercise title='基础：对比 rss 与堆' task='分配大量 Buffer 与大量普通对象，分别观察 used_heap_size 与 rss 的变化。' :hints='["分两组实验","记录差值"]' solution='const arr = Array.from({length: 1e6}, () =&gt; ({ x: 1 }))' explain='差值就是堆外内存与运行时开销的直观证据。' />

<Exercise title='进阶：验证跨 Isolate 隔离' task='在主线程与 worker 里各创建一个同名全局，验证互不影响，并说明 SAB 为何例外。' :hints='["各建一个 worker","打印两边的值"]' solution='globalThis.tag = &#39;main&#39;' explain='SAB 是显式共享的一段线性内存，不属于普通对象引用。' />

<Predict no='121-1' q='同一 Isolate 内可以有多个 Context 吗？' :options='["不可以","可以","只有浏览器可以","取决于 Node 版本"]' answer='1' output='可以' explain='Context 是 Isolate 内的全局环境，可创建多个；Node 主流程通常只用一个。' />

<FillBlank no='121-2' tpl='import { get___Statistics } from &#39;node:v8&#39;' :answers='["Heap"]' hint='读取 V8 堆统计信息。' explain='它与 process.memoryUsage().rss 互补：一个看 V8 堆，一个看进程常驻内存。' />

<Quiz no='121-3' q='worker_threads 之间不能直接共享普通对象，是因为？' :options='["内存不够","V8 禁止对象","各自有独立 Isolate 与堆","用了 JSON"]' answer='2' explain='跨 Isolate 只能传递可序列化数据或显式共享内存。' />

<Quiz no='121-4' q='--max-old-space-size 约束的是？' :options='["进程总内存","线程池大小","Buffer 总量","V8 老生代堆上限"]' answer='3' explain='堆外内存不受它约束。' />


## 隔离单位决定内存与并发模型

V8 的隔离单位决定内存与并发模型：同一 Isolate 内的对象可以互相引用，跨 Isolate 则不行。Node 的 worker_threads 之所以需要 postMessage、transferList 与 SharedArrayBuffer，正是因为它们处在不同的 Isolate 里。

「把 Context 与 Isolate 混为一谈」的根因：难以理解多上下文嵌入模型。Isolate 管堆，Context 管全局环境。

收束时把这一讲与第 56 讲 worker、第 124 讲运行时选型连起来：隔离单位决定内存与并发模型。

本讲的核心结论：Isolate 拥有独立堆与 GC，Context 是其内的全局环境；worker_threads 各建 Isolate，普通对象不能直接共享；heap_size_limit 只约束 V8 堆，堆外内存另算；嵌入宿主负责注入 API 与驱动事件循环。

把嵌入模型连起来：宿主负责注入 API 与驱动事件循环，Isolate 不知道文件与网络。

把 Isolate 与通信连起来：跨 Isolate 不能直接引用对象，postMessage 克隆、transferList 转移、SAB 共享。

<KnowledgeCard title='第 121 讲 · 一页纸速记' :points='["Isolate 拥有独立堆与 GC，Context 是其内的全局环境","worker_threads 各建 Isolate，普通对象不能直接共享","heap_size_limit 只约束 V8 堆，堆外内存另算","嵌入宿主负责注入 API 与驱动事件循环"]' :pitfalls='["把 heap_size_limit 当进程总内存上限","以为 worker 能共享对象引用","把 Context 与 Isolate 混为一谈"]' summary='隔离模型清楚了，下一讲做一次有数据支撑的热路径优化。' />


<CheckList id='LESSON-121' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「Isolate 拥有独立堆与 GC，Context 是其内的全局环境」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/121-v8-embed.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：对比 rss 与堆」：分配大量 Buffer 与大量普通对象，分别观察 used_heap_size 与 rss 的变化。","遇到「把 heap_size_limit 当进程总内存上限」时，能说出原因并给出修正：同时监控 rss 与 cgroup 限额"]' />

---

配套示例：`examples/lessons/121-v8-embed.mjs`，运行 `node examples/lessons/121-v8-embed.mjs` 即可复现本讲主示例。

[上一讲](/advanced/libuv-source) · [返回课程总目录](/guide/curriculum) · [下一讲](/advanced/optimization)
