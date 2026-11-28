---
title: 内存泄漏排查实战
description: 堆快照对比、retaining path、V8 GC 日志与四类典型泄漏复现
---

# 内存泄漏排查实战

内存泄漏排查的关键不是会用工具，而是知道该在什么时间点取两次快照、对比哪一类对象、沿着哪条引用链往回追。

<Callout type='idea' title='专题与主线的关系' text='本专题把主线里 5 讲的相关知识收束到一处，便于按问题查；每节都给出回到主线的链接，不会脱节。' />

## 对应的主线讲次

| 讲次 | 主题 | 难度 | 在这里补什么 |
| --- | --- | --- | --- |
| 047 | [堆布局、新生代 / 老生代与 GC 触发](/core/heap-gc) | 高阶 | 分代假说认为绝大多数对象很快死亡，所以新生代只需要复制少量存活者；老生代则针对「活得久、数量稳定」的对象做标记整理。V8… |
| 048 | [内存泄漏的常见形态与定位路径](/core/memory-leak) | 高阶 | V8 的 GC 从根集合（全局对象、当前栈、活跃句柄、JS 句柄）出发做可达性标记。所谓泄漏不是「忘了 free」，而是… |
| 049 | [堆快照、分配时间线与对比分析](/core/heap-snapshot) | 高阶 | Inspector 协议以流式 chunk 返回快照 JSON，写入文件后由 DevTools 解析。快照本身是一次「全… |
| 053 | [阶段综合：定位并修复一处真实泄漏](/core/capstone) | 资深 | 内存问题的排查难点从来不在工具，而在「控制变量」：请求量、并发、GC 时机、缓存预热都会影响曲线。把复现脚本固化下来，修… |
| 103 | [APM、0x 火焰图与 CPU 剖析](/observability/apm-flame) | 高阶 | 采样剖析的本质是统计「程序计数器落在哪个栈帧上」。宽度代表占比，所以优化要先确认那一层是「自己消耗 CPU」还是「只是调… |

## 关键要点深潜

### 1. 堆布局、新生代 / 老生代与 GC 触发

分代假说认为绝大多数对象很快死亡，所以新生代只需要复制少量存活者；老生代则针对「活得久、数量稳定」的对象做标记整理。V8 的堆上限只约束 V8 管理的部分，大量 Buffer 或原生插件分配可能让 rss 远超该上限。

这一点的完整推导、可运行示例与边界条件见[第 047 讲](/core/heap-gc)。

### 2. 内存泄漏的常见形态与定位路径

V8 的 GC 从根集合（全局对象、当前栈、活跃句柄、JS 句柄）出发做可达性标记。所谓泄漏不是「忘了 free」，而是有一条你没注意到的引用链把对象连回了根。MaxListenersExceededWarning 就是 Node 对「监听器可能泄漏」给出的早期提示。

这一点的完整推导、可运行示例与边界条件见[第 048 讲](/core/memory-leak)。

### 3. 堆快照、分配时间线与对比分析

Inspector 协议以流式 chunk 返回快照 JSON，写入文件后由 DevTools 解析。快照本身是一次「全堆枚举」，会暂停 JS 执行且文件很大，因此只应在复现环境里按固定节拍拍两三张，而不是在线上周期性采集。

这一点的完整推导、可运行示例与边界条件见[第 049 讲](/core/heap-snapshot)。

### 4. 定位并修复一处真实泄漏

内存问题的排查难点从来不在工具，而在「控制变量」：请求量、并发、GC 时机、缓存预热都会影响曲线。把复现脚本固化下来，修复前后跑同一套流程，结论才可信；否则很容易把一次偶然 GC 当成修复成功。

这一点的完整推导、可运行示例与边界条件见[第 053 讲](/core/capstone)。

### 5. APM、0x 火焰图与 CPU 剖析

采样剖析的本质是统计「程序计数器落在哪个栈帧上」。宽度代表占比，所以优化要先确认那一层是「自己消耗 CPU」还是「只是调用了很多下层」；后者应该继续往下钻。若 CPU 根本不高，说明瓶颈不在计算，火焰图自然给不出答案。

这一点的完整推导、可运行示例与边界条件见[第 103 讲](/observability/apm-flame)。

## 一个可以直接跑的最小示例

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

<OutputBox title='运行结果' output='初始: { usedMB: 约 5, totalMB: 约 6, limitMB: 约 500+ }\n分配后: { usedMB: 明显上升, totalMB: 上升, limitMB: 不变 }\nGC 后: usedMB 回落（需 --expose-gc）\n空间: new_space / old_space / code_space 等' note='示例只用 Node 内置模块，完整文件见配套示例代码索引。' />

## 常见误区汇总

| 现象 | 原因 | 修正 |
| --- | --- | --- |
| 把 rss 不回落当成泄漏 | 堆不会立刻归还 OS，且含堆外内存 | 看 GC 后 used_heap_size 的趋势 |
| 用 --max-old-space-size 掩盖泄漏 | 只推迟 OOM | 定位 retaining path 并修引用 |
| 把缓存当临时变量用 | 模块顶层 Map 永远可达 | 加容量上限或用 WeakMap |
| 组件卸载不移除监听 | emitter 仍持有回调闭包 | 配对解绑，或用 { signal } 选项 |
| 只拍一张快照就下结论 | 无法区分正常常驻对象与新增泄漏 | 至少前后两张做对比 |
| 按 Shallow Size 排序找元凶 | 小容器可能持有巨大 Retained Size | 优先看 Retained Size 与新增数 |
| 一看到内存涨就调大 --max-old-space-size | 只推迟 OOM | 先取证再改引用 |
| 只拍一张快照 | 无法区分常驻与新增 | 至少三张做对比 |
| 按宽度直接优化最宽的库函数 | 可能只是被调用频繁 | 找宽且平的自消耗栈顶 |
| CPU 不高还一直看火焰图 | 瓶颈在 IO 或事件循环 | 改看延迟直方图与异步资源 |

## 自检与检测

<CheckList id='TOPIC-memory-leak' title='内存泄漏排查实战 · 自检' :items='["能说清本专题覆盖的攻击面 / 机制边界，而不只是记住几个工具名","能在自己的项目里复现最小示例并解释输出","能把自检项对应到具体的配置或代码位置"]' />

<Quiz no='T-memory-leak-1' q='新生代 Scavenge 的成本主要取决于？' :options='["堆总大小","CPU 核数","存活对象数量","文件数量"]' answer='2' explain='复制算法只搬存活者，死对象几乎零成本。' />

<ConceptDiagram type='flow4' title='内存泄漏排查实战 · 四个关键点' labels='建立基线|两次堆快照|retaining path|验证修复' caption='泄漏排查靠对比，不靠一次快照的绝对数值' />

[返回专题导览](/topics/) · [返回课程总目录](/guide/curriculum)
