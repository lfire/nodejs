---
title: 第 048 讲 内存泄漏的常见形态与定位路径
description: 能列举闭包、缓存、监听器与句柄四类泄漏；V8、内存与 libuv 底层 · 高阶 · 约 55 分钟
---

# 第 048 讲 · 内存泄漏的常见形态与定位路径

内存泄漏的本质只有一句话：本该释放的对象仍然可达。难点在于「谁在引用它」。这一讲把服务端里最常见的四类泄漏——全局缓存、监听器、闭包捕获、未清理句柄——变成可复现的案例与可执行的排查顺序。

<StageHeader stage='V8、内存与 libuv 底层' level='高阶' time='55 分钟' goal='能列举闭包、缓存、监听器与句柄四类泄漏' prereq='第 047 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/048-memory-leak.mjs`，在仓库根目录执行 `node examples/lessons/048-memory-leak.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 泄漏只是「本该释放的仍然可达」

内存泄漏的本质只有一句：本该释放的对象仍然可达。难点在于找到「谁在引用它」，而不是反复调内存参数。

为什么服务跑三天后内存翻倍，重启就好？为什么加了缓存之后曲线一路上扬？为什么下线一个模块后监听器还在？

泄漏的定义是可达性而非「忘了释放」：GC 从全局对象、当前栈、活跃句柄、JS 句柄这些根出发标记，只要有一条引用链连到目标对象，它就不会被回收。排查就是在堆快照里找这条 retaining path。

V8 的 GC 从根集合（全局对象、当前栈、活跃句柄、JS 句柄）出发做可达性标记。所谓泄漏不是「忘了 free」，而是有一条你没注意到的引用链把对象连回了根。MaxListenersExceededWarning 就是 Node 对「监听器可能泄漏」给出的早期提示。

**复现四种泄漏并验证引用链**

```js
import { EventEmitter } from 'node:events'

const caches = new Map()          // ① 无上限缓存
const emitter = new EventEmitter() // ② 监听器堆积
const handles = []                 // ③ 未清理句柄

function attach(big) {
  caches.set(Math.random(), big)
  emitter.on('tick', () => big.length)   // ③ 闭包捕获 big
  handles.push(setInterval(() => {}, 1000))
}
for (let i = 0; i < 20; i++) attach(new Array(1e4).fill(i))

console.log('缓存条目:', caches.size)
console.log('tick 监听器数:', emitter.listenerCount('tick'))
console.log('定时器数:', handles.length)
console.log('预警阈值:', emitter.getMaxListeners())

// 修复：移除监听、清缓存、清定时器
emitter.removeAllListeners('tick')
for (const t of handles) clearInterval(t)
caches.clear()
console.log('清理后:', caches.size, emitter.listenerCount('tick'), handles.length)
```

<OutputBox title='复现四种泄漏并验证引用链 · 运行结果' output='缓存条目: 20\ntick 监听器数: 20\n定时器数: 20\n预警阈值: 10\n清理后: 0 0 0' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 服务端四类高发形态

服务端四类高发形态各有不同的根：无上限 Map/数组缓存挂在模块顶层；监听器数组挂在 EventEmitter；闭包通过词法环境捕获大对象；定时器、socket、watcher 是 libuv 活跃句柄。四类对应的修复动作完全不同。

V8 从根集合（全局对象、当前栈、活跃句柄、JS 句柄）出发标记可达对象。服务端四类高发形态是无上限缓存、监听器堆积、闭包捕获大对象、未清理的定时器与句柄，它们都能从根连回目标对象。

填空处要补的是 `removeAllListeners`。断开 emitter 到回调闭包的引用。生产里更推荐 removeListener 精确解绑，或 { signal } 让 AbortController 自动清理。

「进阶：用 signal 自动解绑」要验证的是：用 addEventListener/events.on 的 signal 选项注册监听，验证 abort 后监听器数为 0。动手时把 「Node 20 支持 signal 选项」、「对比手动解绑」 作为观察点。把解绑绑定到生命周期，比靠人记得 removeListener 可靠得多。

**四类泄漏**

| 形态 | 引用链起点 | 修复 |
| --- | --- | --- |
| 无上限缓存 | 模块顶层 Map | 加 LRU/TTL/容量上限 |
| 监听器堆积 | `EventEmitter._events` | removeListener 或 AbortSignal 自动解绑 |
| 闭包捕获 | 监听器/定时器 → 环境 → 大对象 | 只捕获必要字段 |
| 未清理句柄 | libuv 活跃句柄 | close/unref/finally |


## 全局缓存与监听器数组

「四类泄漏」按「形态」划分：无上限缓存 对应 模块顶层 Map；监听器堆积 对应 `EventEmitter._events`；闭包捕获 对应 监听器/定时器 → 环境 → 大对象。后面几项同样落在这套划分里：未清理句柄 对应 libuv 活跃句柄。最后一列「修复」依次是 加 LRU/TTL/容量上限；removeListener 或 AbortSignal 自动解绑；只捕获必要字段；close/unref/finally。

关于「示例中 attach 循环 20 次后 `listenerCount('tick')` 是？」，先自己给出判断再往下看：每次 attach 都注册一个新监听器且没有解绑，闭包还各自捕获一个数组。

把四类根与修复动作一一对应：全局缓存 → 加上限，监听器数组 → 配 signal 解绑，闭包环境 → 缩小捕获，活跃句柄 → close。按类排除比翻快照快。

验证可达性：构造一个监听器持有大数组的场景，取快照看 retaining path；注销后再取一张，确认链断开。

动手验证时，「基础：把缓存改成 LRU」对应的是：实现一个容量上限为 100 的缓存，超出时淘汰最久未使用的条目。


## 定位路径

定位路径指的是一套固定顺序，而不是打开快照随便翻：先确认内存是持续上升还是正常预热，在间隔足够长的两个时间点各取一次堆快照；按「新增对象数量」排序，挑出保留最多的类型；再看它的 Retainers，沿引用链回到全局对象、事件发射器或模块闭包；最后才判断哪一环该断开。跳过对比直接看单次快照的绝对值，很容易把缓存预热误判成泄漏；只盯 rss 也会被 V8 不主动归还堆内存的现象误导。顺序对了，定位才是可复现的工程动作。


先确认是持续上升而非正常缓存预热；在两次不同时间点取堆快照并做对比；按「新增对象数量」排序，挑保留最多的类型；沿 retaining path 回追到全局对象、事件发射器或模块闭包，再决定改哪一处。

「MaxListenersExceededWarning 通常提示？」的正确答案是「同一事件上监听器可能堆积泄漏」：默认 10 个监听器，超过时发出警告，是很有价值的早期信号。

「只看 rss 就断定泄漏」的根因：正常预热与堆不归还也会抬高 rss。看 GC 后堆快照对比。

把警告当信号：MaxListenersExceededWarning 出现时先查注册/解绑是否成对，而不是调大阈值。

动手验证时，「进阶：用 signal 自动解绑」对应的是：用 addEventListener/events.on 的 signal 选项注册监听，验证 abort 后监听器数为 0。

给缓存加 LRU/TTL 或容量上限，监听器配对解绑或用 signal 自动清理，只捕获必要字段。MaxListenersExceededWarning 是很有价值的早期信号，看到它先查注册与解绑是否成对。


## 从 GC root 回追引用链

**四类典型形态**

无上限的 Map/数组缓存；反复 addListener 却从不 remove；闭包捕获 req/大数组并被长期持有；定时器、socket、watch、流未 close/unref。它们的共同点是存在一条从 GC root 到对象的引用链。

修复手段要落在引用链上：缓存加 LRU/TTL 或容量上限，用 WeakMap 持有不阻止回收的元数据，监听器配对解绑，闭包只捕获必要字段，句柄显式 close。把「删文件」当成修复是误解——删的是数据，不是引用。

「WeakMap 适合做缓存是因为？」的正确答案是「键不阻止被 GC 回收」：弱引用不会成为 retaining path 的一环。

关于「四类典型形态」：无上限的 Map/数组缓存；反复 addListener 却从不 remove；闭包捕获 req/大数组并被长期持有；定时器、socket、watch、流未 close/unref。


## MaxListenersExceededWarning 是早期信号

MaxListenersExceededWarning 默认阈值 10，是「可能泄漏」的早期信号而不是错误。正确反应是查注册与解绑是否成对，而不是调大阈值；用 { signal } 选项可以让 AbortController 自动解绑，比手工 removeListener 更可靠。

本讲的核心结论：泄漏 = 从 GC root 出发仍可达；定位就是找 retaining path；四类高发：无上限缓存、监听器、闭包捕获、未清理句柄；MaxListenersExceededWarning 是早期信号；修复靠有界缓存、配对解绑、缩小捕获范围与显式 close。

关于「定位路径」：先确认是持续上升而非正常缓存预热；在两次不同时间点取堆快照并做对比；按「新增对象数量」排序，挑保留最多的类型；沿 retaining path 回追到全局对象、事件发射器或模块闭包，再决定改哪一处。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 把缓存当临时变量用 | 模块顶层 Map 永远可达 | 加容量上限或用 WeakMap |
| 组件卸载不移除监听 | emitter 仍持有回调闭包 | 配对解绑，或用 { signal } 选项 |
| 只看 rss 就断定泄漏 | 正常预热与堆不归还也会抬高 rss | 看 GC 后堆快照对比 |


## 把缓存改成 LRU 并解绑监听

「组件卸载不移除监听」的根因：emitter 仍持有回调闭包。配对解绑，或用 { signal } 选项。

「把缓存当临时变量用」的根因：模块顶层 Map 永远可达。加容量上限或用 WeakMap。

「基础：把缓存改成 LRU」要验证的是：实现一个容量上限为 100 的缓存，超出时淘汰最久未使用的条目。动手时把 「用 Map 的插入顺序」、「get 时重新插入」 作为观察点。有界缓存才能避免单调增长的内存曲线。

<StepBox title='内存泄漏的常见形态与定位路径 · 排查顺序' :steps='[{"title":"排查：把缓存当临时变量用","body":"根因：模块顶层 Map 永远可达。修正：加容量上限或用 WeakMap。"},{"title":"排查：组件卸载不移除监听","body":"根因：emitter 仍持有回调闭包。修正：配对解绑，或用 { signal } 选项。"},{"title":"排查：只看 rss 就断定泄漏","body":"根因：正常预热与堆不归还也会抬高 rss。修正：看 GC 后堆快照对比。"}]' startLabel='从第一步开始' />

<Exercise title='基础：把缓存改成 LRU' task='实现一个容量上限为 100 的缓存，超出时淘汰最久未使用的条目。' :hints='["用 Map 的插入顺序","get 时重新插入"]' solution='if (m.size &gt; 100) m.delete(m.keys().next().value)' explain='有界缓存才能避免单调增长的内存曲线。' />

<Exercise title='进阶：用 signal 自动解绑' task='用 addEventListener/events.on 的 signal 选项注册监听，验证 abort 后监听器数为 0。' :hints='["Node 20 支持 signal 选项","对比手动解绑"]' solution='emitter.on(&#39;tick&#39;, fn, { signal: controller.signal })\ncontroller.abort()' explain='把解绑绑定到生命周期，比靠人记得 removeListener 可靠得多。' />

<Predict no='048-1' q='示例中 attach 循环 20 次后 listenerCount(&#39;tick&#39;) 是？' :options='["0","1","20","10"]' answer='2' output='20' explain='每次 attach 都注册一个新监听器且没有解绑，闭包还各自捕获一个数组。' />

<FillBlank no='048-2' tpl='emitter.___(&#39;tick&#39;)  // 清理所有监听器' :answers='["removeAllListeners"]' hint='断开 emitter 到回调闭包的引用。' explain='生产里更推荐 removeListener 精确解绑，或 { signal } 让 AbortController 自动清理。' />

<Quiz no='048-3' q='MaxListenersExceededWarning 通常提示？' :options='["CPU 过高","端口冲突","内存上限配置错误","同一事件上监听器可能堆积泄漏"]' answer='3' explain='默认 10 个监听器，超过时发出警告，是很有价值的早期信号。' />

<Quiz no='048-4' q='WeakMap 适合做缓存是因为？' :options='["键不阻止被 GC 回收","更快","自动持久化","支持遍历"]' answer='0' explain='弱引用不会成为 retaining path 的一环。' />


## 定位就是找到 retaining path

retaining path 是从 GC Root 出发、一路指向某个仍存活对象的引用链。堆快照里的对象之所以没被回收，不是因为它「大」，而是因为存在这样一条链：全局对象 → 某个 Map → 监听器闭包 → 目标对象。排查时先按「全局 / 监听器 / 环境 / 句柄」四类定位起点，再在快照的 Retainers 视图里逐层往上展开，找到本该断开却仍被持有的那一环。能说出「谁还在引用它、为什么该引用没释放」，才算定位完成；只看对象数量增长，最多只能说明有泄漏，不能指出该改哪一行代码。

收束时把这一讲与第 51 讲句柄生命周期、第 53 讲泄漏实战连起来：三类内容合起来就是「根 → 链 → 修复」的完整排查路径。

把泄漏和前面章节连起来：ALS 的 store、AsyncLocalStorage 的异步资源、cluster 的连接句柄、流的未清理监听器，都可能成为根。排查时按「全局 / 监听器 / 环境 / 句柄」四类依次排除，比漫无目的翻快照快。

<KnowledgeCard title='第 048 讲 · 一页纸速记' :points='["泄漏 = 从 GC root 出发仍可达；定位就是找 retaining path","四类高发：无上限缓存、监听器、闭包捕获、未清理句柄","MaxListenersExceededWarning 是早期信号","修复靠有界缓存、配对解绑、缩小捕获范围与显式 close"]' :pitfalls='["把缓存当临时变量用","组件卸载不移除监听","只看 rss 就断定泄漏"]' summary='形态与路径都有之后，下一讲把堆快照工具真正用起来。' />


<CheckList id='LESSON-048' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「泄漏 = 从 GC root 出发仍可达；定位就是找 retaining path」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/048-memory-leak.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：把缓存改成 LRU」：实现一个容量上限为 100 的缓存，超出时淘汰最久未使用的条目。","遇到「把缓存当临时变量用」时，能说出原因并给出修正：加容量上限或用 WeakMap"]' />

---

配套示例：`examples/lessons/048-memory-leak.mjs`，运行 `node examples/lessons/048-memory-leak.mjs` 即可复现本讲主示例。

[上一讲](/core/heap-gc) · [返回课程总目录](/guide/curriculum) · [下一讲](/core/heap-snapshot)
