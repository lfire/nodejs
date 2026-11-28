---
title: 第 049 讲 堆快照、分配时间线与对比分析
description: 能用两次快照的对比找出 retaining path；V8、内存与 libuv 底层 · 高阶 · 约 55 分钟
---

# 第 049 讲 · 堆快照、分配时间线与对比分析

堆快照不是「拍一张图看看谁最大」，而是「在完全相同的时间点拍两张、只比较新增对象」。这一讲把 Inspector 协议、快照对比、retaining path 读法与分配时间线串成一套可复用的排查流程。

<StageHeader stage='V8、内存与 libuv 底层' level='高阶' time='55 分钟' goal='能用两次快照的对比找出 retaining path' prereq='第 048 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/049-heap-snapshot.mjs`，在仓库根目录执行 `node examples/lessons/049-heap-snapshot.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 一张快照看不出谁是元凶

快照里 Shallow Size 与 Retained Size 有什么区别？为什么最大的对象往往不是元凶？为什么一定要在触发业务前后各拍一张？

堆快照不是「拍一张图看看谁最大」，而是「在相同节拍拍两三张、只比较新增对象」。Shallow Size 与 Retained Size 的区别决定了该看谁。

填空处要补的是 `takeHeapSnapshot`。通过 Inspector 请求一次堆快照。返回的是分块 JSON，需要把 chunk 顺序写入 .heapsnapshot 文件。

堆快照由 Inspector 协议以流式 chunk 返回，Node 里的 `v8.getHeapSnapshot()` 返回一个可读流，写入 .heapsnapshot 后可在 DevTools 的 Memory 面板加载。快照会暂停 JS 执行且文件很大，只应在复现环境或短时窗口开启。

**用内置 API 生成堆快照**

```js
import { getHeapSnapshot } from 'node:v8'
import { createWriteStream } from 'node:fs'
import { pipeline } from 'node:stream/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const file = join(tmpdir(), 'nodejs-heap-demo.heapsnapshot')
await pipeline(getHeapSnapshot(), createWriteStream(file))
console.log('已生成:', file)
console.log('提示：真实排查要拍「业务前 / 业务后 / 清理后」三张做对比')
console.log('Chrome DevTools → Memory → Load 导入 .heapsnapshot')
console.log('对比视图按 Delta / Retained Size 排序，沿 retaining path 回追')
```

<OutputBox title='用内置 API 生成堆快照 · 运行结果' output='已生成: /var/folders/.../T/nodejs-heap-demo.heapsnapshot\n提示：真实排查要拍「业务前 / 业务后 / 清理后」三张做对比\nChrome DevTools → Memory → Load 导入 .heapsnapshot\n对比视图按 Delta / Retained Size 排序，沿 retaining path 回追' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## Shallow Size 与 Retained Size 的分工

**两种尺寸与对比视图**

Shallow Size 是对象自身占用，Retained Size 是「如果回收它能连带释放多少」。泄漏元凶常常自身很小但 Retained Size 巨大（比如一个 Map）。对比两张快照时按「新增对象数 / 新增 Retained Size」排序，最能暴露问题。

「排查流程」按「步骤」划分：1 复现 对应 用固定输入反复触发可疑路径；2 基线 对应 触发前拍快照 A；3 加压 对应 触发 N 次后手动 GC 再拍 B。后面几项同样落在这套划分里：4 追链 对应 看 Retained Size 与 retaining path；5 验证 对应 修复后同流程再拍 C。最后一列「判据」依次是 曲线单调上升；稳定状态；对比视图按新增排序；找到业务可控节点。

Shallow Size 是对象自身占用，Retained Size 是回收它后能连带释放的量。泄漏元凶常常自身很小但 Retained Size 巨大（一个 Map、一个监听器数组）。按 Shallow Size 排序会错过它，按 Retained Size 或对比视图的 Delta 排序才对。

**Retaining path 的读法**

从可疑对象一路往回看谁引用了它：通常是 Array → 闭包环境 → `EventEmitter._events` → 模块顶层。定位到第一个「业务可控」的节点就可以改代码，不必一路追到 GC root。

**排查流程**

| 步骤 | 做什么 | 判据 |
| --- | --- | --- |
| 1 复现 | 用固定输入反复触发可疑路径 | 曲线单调上升 |
| 2 基线 | 触发前拍快照 A | 稳定状态 |
| 3 加压 | 触发 N 次后手动 GC 再拍 B | 对比视图按新增排序 |
| 4 追链 | 看 Retained Size 与 retaining path | 找到业务可控节点 |
| 5 验证 | 修复后同流程再拍 C | 新增对象不再累积 |


## 小容器可能持有巨大内存

「按 Shallow Size 排序找元凶」的根因：小容器可能持有巨大 Retained Size。优先看 Retained Size 与新增数。

「Retained Size 表示？」的正确答案是「回收它后可连带释放的内存」：泄漏容器往往自身很小但 Retained Size 很大。

关于「一个 Map 自身只有 1KB 但 Retained Size 200MB，说明？」，先自己给出判断再往下看：Retained Size 反映「连带可释放量」，比 Shallow Size 更能指向容器。

收束时把快照与第 103 讲火焰图、第 102 讲指标连起来：指标发现方向，火焰图找 CPU 热点，快照找内存持有者。

动手验证时，「基础：读快照字段」对应的是：用 DevTools 打开一个 .heapsnapshot，找出 Shallow/Retained Size 最大的三类构造器并解释。

沿 retaining path 追到第一个业务可控节点即可，不必一路追到 GC root。快照会暂停 JS 且文件很大，只在复现环境或短时窗口开启；线上用指标与采样。


## 对比视图按新增对象排序

Shallow Size 是对象自身占用，Retained Size 是回收它能连带释放的量；一个很小的 Map 可能有巨大的 Retained Size。Inspector 协议以流式 chunk 返回快照 JSON，对比视图按新增对象数或新增 Retained Size 排序最能暴露泄漏。

对比视图的正确用法是在完全相同的节拍拍三张：基线、触发 N 次业务并手动 GC 后、修复清理后。只比较新增对象，按构造函数分组，挑保留最多的一类，再沿 retaining path 回追到第一个业务可控节点即可，不必追到 GC root。

「为什么要在相同业务流程前后各拍一张？」的正确答案是「为了对比新增对象，排除常驻对象干扰」：对比视图是定位泄漏最有效的入口。

「只拍一张快照就下结论」的根因：无法区分正常常驻对象与新增泄漏。至少前后两张做对比。


## 沿 retaining path 追到业务可控节点

Inspector 协议以流式 chunk 返回快照 JSON，写入文件后由 DevTools 解析。快照本身是一次「全堆枚举」，会暂停 JS 执行且文件很大，因此只应在复现环境里按固定节拍拍两三张，而不是在线上周期性采集。

验证三张快照：基线、加压 N 次后、清理后按 Delta 排序，找出持续新增的构造器；再沿 retaining path 追到业务可控节点。

本讲的核心结论：堆快照靠 Inspector 协议流式产出，写 .heapsnapshot 后用 DevTools 分析；Shallow Size 是自身，Retained Size 是连带可释放量；至少前后两张做对比，按新增对象排序；沿 retaining path 找到业务可控节点即可动手修复。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 只拍一张快照就下结论 | 无法区分正常常驻对象与新增泄漏 | 至少前后两张做对比 |
| 按 Shallow Size 排序找元凶 | 小容器可能持有巨大 Retained Size | 优先看 Retained Size 与新增数 |
| 在线上周期性拍快照 | 停顿明显、文件巨大 | 用指标与采样，快照留给复现环境 |


## 前 / 后 / 清理后三张快照的排查流程

线上不要周期性拍快照：用指标（used_heap 趋势、GC 次数、external）与采样先发现异常，再在复现环境取证。把排查流程固化成「复现 → 基线 → 加压 → 对比 → 追链 → 修复 → 同流程验证」，结论才可复现。

分配时间线（allocation profile）补的是另一半信息：它记录对象是在哪个调用栈被创建的，适合定位「谁在不断分配」。堆快照回答「谁还在」，时间线回答「谁产生的」，两者在短命对象泄漏里要配合用。

「进阶：完成一次三快照排查」要验证的是：对第 048 讲的泄漏案例拍「前/后/清理后」三张，写出 retaining path 并验证修复。动手时把 「每次拍前手动 GC」、「记录新增对象数」 作为观察点。修复有效的判据是第三张快照里新增对象不再累积。

「基础：读快照字段」要验证的是：用 DevTools 打开一个 .heapsnapshot，找出 Shallow/Retained Size 最大的三类构造器并解释。动手时把 「用 Comparison 视图」、「按 Retained Size 排序」 作为观察点。能区分「自己大」与「holding 大」是读快照的第一关。

**在本机复现这一讲**



```bash

node examples/lessons/049-heap-snapshot.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/049-heap-snapshot.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<CheckList id='L049' title='第 049 讲 · 落地自检' :items='["验证「只拍一张快照就下结论」不会复现：至少前后两张做对比","验证「按 Shallow Size 排序找元凶」不会复现：优先看 Retained Size 与新增数","完成练习「基础：读快照字段」"]' />

<StepBox title='堆快照、分配时间线与对比分析 · 排查顺序' :steps='[{"title":"排查：只拍一张快照就下结论","body":"根因：无法区分正常常驻对象与新增泄漏。修正：至少前后两张做对比。"},{"title":"排查：按 Shallow Size 排序找元凶","body":"根因：小容器可能持有巨大 Retained Size。修正：优先看 Retained Size 与新增数。"},{"title":"排查：在线上周期性拍快照","body":"根因：停顿明显、文件巨大。修正：用指标与采样，快照留给复现环境。"}]' startLabel='从第一步开始' />

<Exercise title='基础：读快照字段' task='用 DevTools 打开一个 .heapsnapshot，找出 Shallow/Retained Size 最大的三类构造器并解释。' :hints='["用 Comparison 视图","按 Retained Size 排序"]' solution='// DevTools → Memory → Load → 选择快照' explain='能区分「自己大」与「holding 大」是读快照的第一关。' />

<Exercise title='进阶：完成一次三快照排查' task='对第 048 讲的泄漏案例拍「前/后/清理后」三张，写出 retaining path 并验证修复。' :hints='["每次拍前手动 GC","记录新增对象数"]' solution='node --expose-gc repro.mjs' explain='修复有效的判据是第三张快照里新增对象不再累积。' />

<Predict no='049-1' q='一个 Map 自身只有 1KB 但 Retained Size 200MB，说明？' :options='["快照损坏","它持有大量其它对象，是重点嫌疑","内存正常","V8 统计错误"]' answer='1' output='它持有大量其它对象，是重点嫌疑' explain='Retained Size 反映「连带可释放量」，比 Shallow Size 更能指向容器。' />

<FillBlank no='049-2' tpl='session.post(&#39;HeapProfiler.___&#39;, null, cb)' :answers='["takeHeapSnapshot"]' hint='通过 Inspector 请求一次堆快照。' explain='返回的是分块 JSON，需要把 chunk 顺序写入 .heapsnapshot 文件。' />

<Quiz no='049-3' q='Retained Size 表示？' :options='["对象自身大小","快照文件大小","回收它后可连带释放的内存","GC 耗时"]' answer='2' explain='泄漏容器往往自身很小但 Retained Size 很大。' />

<Quiz no='049-4' q='为什么要在相同业务流程前后各拍一张？' :options='["没有原因","文件更小","让 GC 更充分","为了对比新增对象，排除常驻对象干扰"]' answer='3' explain='对比视图是定位泄漏最有效的入口。' />


## 快照留给复现环境，线上用指标与采样

「在线上周期性拍快照」的根因：停顿明显、文件巨大。用指标与采样，快照留给复现环境。

工具会用之后，下一讲把视角再往下压一层：libuv 里的句柄、请求与循环。

把快照和生产连起来：全堆枚举会暂停 JS 且文件巨大，线上只用指标发现异常，取证放在复现环境。

把 Shallow 与 Retained 连起来：小 Map 常有巨大 Retained Size，按 Shallow 排序会漏掉元凶。分配时间线补「谁产生的」这一半信息。

动手验证时，「进阶：完成一次三快照排查」对应的是：对第 048 讲的泄漏案例拍「前/后/清理后」三张，写出 retaining path 并验证修复。

<KnowledgeCard title='第 049 讲 · 一页纸速记' :points='["堆快照靠 Inspector 协议流式产出，写 .heapsnapshot 后用 DevTools 分析","Shallow Size 是自身，Retained Size 是连带可释放量","至少前后两张做对比，按新增对象排序","沿 retaining path 找到业务可控节点即可动手修复"]' :pitfalls='["只拍一张快照就下结论","按 Shallow Size 排序找元凶","在线上周期性拍快照"]' summary='工具会用之后，下一讲把视角再往下压一层：libuv 里的句柄、请求与循环。' />


<CheckList id='LESSON-049' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「堆快照靠 Inspector 协议流式产出，写 .heapsnapshot 后用 DevTools 分析」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/049-heap-snapshot.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：读快照字段」：用 DevTools 打开一个 .heapsnapshot，找出 Shallow/Retained Size 最大的三类构造器并解释。","遇到「只拍一张快照就下结论」时，能说出原因并给出修正：至少前后两张做对比"]' />

---

配套示例：`examples/lessons/049-heap-snapshot.mjs`，运行 `node examples/lessons/049-heap-snapshot.mjs` 即可复现本讲主示例。

[上一讲](/core/memory-leak) · [返回课程总目录](/guide/curriculum) · [下一讲](/core/libuv-loop)
