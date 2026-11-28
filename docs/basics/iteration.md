---
title: 第 011 讲 迭代协议、生成器与惰性求值
description: 能实现自定义可迭代对象与惰性数据管道；JavaScript 语言地基 · 基础 · 约 45 分钟
---

# 第 011 讲 · 迭代协议、生成器与惰性求值

地基页见过的 for...of、数组展开与解构，再加上生成器，背后是同一个协议：对象只要提供 `Symbol.iterator` 并返回一个迭代器，就能被所有消费端统一处理。这一讲把迭代协议与生成器的惰性语义讲透，因为流、异步迭代与分页处理都建立在这层抽象上。

<StageHeader stage='JavaScript 语言地基' level='基础' time='45 分钟' goal='能实现自定义可迭代对象与惰性数据管道' prereq='第 007 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/011-iteration.mjs`，在仓库根目录执行 `node examples/lessons/011-iteration.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **陌生名词**：这一讲会先遇到 背压、协程；它们会在 L4、L5 展开，这里按字面理解即可，不必停下来查资料。
- **怎么练**：先跑通示例，按代码里 `console.log` 的先后顺序对照输出框；再按讲义里的小练习只改一处（数值、路径或开关），看是哪一行输出跟着变。
- **时间怎么分配**：这一讲标注约 45 分钟，建议 14 分钟读讲义、22 分钟跑与改示例、9 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## for...of 背后只认识一个 next()

地基页见过的 for...of、数组展开与解构看起来各不相关，背后却共用一份协议：对象只要提供 `Symbol.iterator` 并返回一个带 `next()` 的迭代器，就能被所有消费端统一处理。生成器同时实现两者，还在 yield 处保留整个执行上下文。先建立「按需拉取」的直觉，后面读流与异步迭代会顺很多。

一个百万行的日志文件不可能先读进数组再遍历。你需要的不是更快的循环，而是「要一行给一行」的拉取模型——这正是迭代器与生成器提供的东西。

「三种抽象」按「概念」划分：可迭代对象 对应 `Symbol.iterator()`；迭代器 对应 `next()` -&gt; { value, done }；生成器 对应 上面两者 + return/throw。最后一列「谁在消费」依次是 for...of、展开、解构、`Array.from`；循环内部、流的读取端；惰性管道、状态机、协程式写法。

迭代协议只要求两件事：对象有 `Symbol.iterator` 并返回一个迭代器，迭代器有 `next()` 返回 { value, done }。生成器同时实现两者，还额外支持 `return()` 与 `throw()`。for...of 在 break、throw 或 return 提前退出时会调用 `return()`，这给了 finally 释放资源的机会。

迭代协议把「数据从哪来」与「怎么处理」解耦：消费端只认识 `next()`，生产端可以是数组、文件行、网络帧或无限序列。Node 的 Readable 在异步版本里沿用了同样的拉取思路，区别只是 `next()` 返回 Promise，即 async iterator。

填空处要补的是 `yield`。在函数体内产出一个值并暂停执行。yield 会保留局部变量与执行位置，下一次 `next()` 从原处继续，这正是惰性语义的来源。

**手写可迭代对象与惰性管道**

```js
const range = {
  *[Symbol.iterator]() {
    for (let i = 1; i <= 5; i++) yield i
  },
}
console.log([...range], Math.max(...range))

function* take(iterable, n) {
  let i = 0
  for (const v of iterable) {
    if (i++ >= n) return
    yield v
  }
}
function* map(iterable, fn) {
  for (const v of iterable) yield fn(v)
}
const pipeline = take(map(range, x => x * x), 3)
console.log([...pipeline])

function* withCleanup() {
  try { yield 1; yield 2 } finally { console.log('finally: 释放资源') }
}
for (const v of withCleanup()) { if (v === 1) break }
```

<LineByLine title='逐行拆解 · 手写可迭代对象与惰性管道' code='const range = {\n  *[Symbol.iterator]() {\n    for (let i = 1; i &lt;= 5; i++) yield i\n  },\n}\nconsole.log([...range], Math.max(...range))\n\nfunction* take(iterable, n) {\n  let i = 0\n  for (const v of iterable) {\n    if (i++ &gt;= n) return\n    yield v\n  }\n}\nfunction* map(iterable, fn) {\n  for (const v of iterable) yield fn(v)\n}\nconst pipeline = take(map(range, x =&gt; x * x), 3)\nconsole.log([...pipeline])\n\nfunction* withCleanup() {\n  try { yield 1; yield 2 } finally { console.log(&#39;finally: 释放资源&#39;) }\n}\nfor (const v of withCleanup()) { if (v === 1) break }' :notes='["声明 range，保存后面步骤要用的值。","推进当前这一步的处理。","开始一轮循环，循环体里的代码会重复执行。","给数组或对象填上这一项数据。","闭合上一段结构。","把 [...range], Math.max(...rang 打印到终端，用来核对这一步是否符合预期。","空行，把前后两段逻辑分开。","定义 这个函数，后面调用它完成这一讲要演示的动作。","声明 i，保存后面步骤要用的值。","开始一轮循环，循环体里的代码会重复执行。","判断条件，决定是否进入这个分支。","推进当前这一步的处理。","闭合上一段结构。","闭合上一段结构。","定义 这个函数，后面调用它完成这一讲要演示的动作。","开始一轮循环，循环体里的代码会重复执行。","闭合上一段结构。","声明 pipeline，保存后面步骤要用的值。","把 [...pipeline]) 打印到终端，用来核对这一步是否符合预期。","空行，把前后两段逻辑分开。","定义 这个函数，后面调用它完成这一讲要演示的动作。","把 &#39;finally: 释放资源&#39;) } 打印到终端，用来核对这一步是否符合预期。","闭合上一段结构。","开始一轮循环，循环体里的代码会重复执行。"]' />

<OutputBox title='手写可迭代对象与惰性管道 · 运行结果' output='[ 1, 2, 3, 4, 5 ] 5\n[ 1, 4, 9 ]\nfinally: 释放资源' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**三种抽象**

| 概念 | 必须提供 | 谁在消费 |
| --- | --- | --- |
| 可迭代对象 | `Symbol.iterator()` | for...of、展开、解构、`Array.from` |
| 迭代器 | `next()` -&gt; { value, done } | 循环内部、流的读取端 |
| 生成器 | 上面两者 + return/throw | 惰性管道、状态机、协程式写法 |


### Symbol.iterator 建立契约

**可迭代、迭代器、可关闭**

可迭代对象有 `Symbol.iterator`；迭代器有 `next()` 返回 { value, done }；生成器同时实现两者，并支持 return/throw 提前收尾。for...of 会在 break 时调用 `return()`，让资源有机会释放。


### 惰性与组合


生成器只在被拉取时执行，yield 处暂停并保留整个执行上下文。多个生成器可以用 yield* 组合成管道，每一段只处理当前一个值，内存占用与数据总量无关。


## 惰性求值为什么与数据总量无关

生成器只在被拉取时执行，yield 暂停、`next()` 恢复，因此一次只持有一个值；yield* 可以把多个生成器串成管道，内存与数据总量无关。for...of 在提前 break 时会调用迭代器的 `return()`，让 finally 里的清理有机会执行。数组、Readable 流、异步迭代器都是同一模型的不同实例。

「一次性数组 vs 惰性管道」不是两种可以互换的写法：数组这一侧，峰值内存与数据总量成正比；生成器这一侧，一次只持有一行，且取够三个就停止生产。

惰性求值的收益可以用内存模型算清楚：数组管道要在每一步产生中间数组，峰值内存与输入规模成正比；生成器管道一次只持有一个值，且下游提前停止后上游自然暂停。readline、Readable 的异步迭代器、数据库游标都是同一模型在 IO 场景的延伸。

先把「惰性求值」的范围划清楚：只在消费端拉取时才计算下一个值，未消费的部分完全不产生开销。后面凡是用到这个词的判断，都以此处定义为准。

跨 chunk 的边界问题在迭代器里同样存在：生成器 yield 的是「已经对齐好的记录」，而不是原始字节块。把成帧逻辑放在生成器里、业务转换放在下游生成器里，两段都不碰全量数据，是流式处理的基本分层。yield* 负责把两段接起来并保持惰性。

「生成器相比数组管道最大的优势是？」的正确答案是「惰性求值，峰值内存与数据总量无关」：它一次只处理一个值，且下游可以提前停止上游生产。

「管道里意外全量缓冲」的根因：某一步用了 [...iterable] 或 `Array.from`。保持每一步都是 yield 转发。

把协议推广到工程：自定义分页拉取器可以实现 `Symbol.asyncIterator`，让调用方用统一的 for await 消费；测试里可以用一个生成固定序列的可迭代对象替代真实文件流。协议的价值在于消费端只认识 `next()`，生产端可以是内存、文件、网络或无限序列。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 把生成器当数组重复遍历 | 迭代器是单次消费，用完 done 恒为 true | 每次遍历重新调用 `Symbol.iterator()` |
| break 后资源没释放 | 忘记在 finally 里清理 | 把清理放进生成器的 finally，for...of 会调用 `return()` |
| 管道里意外全量缓冲 | 某一步用了 [...iterable] 或 `Array.from` | 保持每一步都是 yield 转发 |


## 用生成器写一条逐行读取管道

示例先给 range 对象加 `Symbol.iterator` 让它能被展开，再用 take(map(range, ...)) 组一条惰性管道，最后用 for...of 提前 break 触发 finally 释放资源。三处输出分别验证可迭代、惰性与关闭语义。

「for...of 在 break 时会对生成器做什么？」的正确答案是「调用迭代器的 `return()`，触发 finally」：这是生成器能做资源清理的关键机制。

「break 后资源没释放」的根因：忘记在 finally 里清理。把清理放进生成器的 finally，for...of 会调用 `return()`。

「把生成器当数组重复遍历」的根因：迭代器是单次消费，用完 done 恒为 true。每次遍历重新调用 `Symbol.iterator()`。

关于「[...take(map(range, x =&gt; x * x), 3)] 的结果是？」，先自己给出判断再往下看：take 取满三个后 return，map/range 都随之停止，平方值只计算了前三个。

「进阶：给管道加资源清理」要验证的是：写一个逐行读取的生成器，在 finally 里关闭文件句柄，验证 break 时会触发。动手时把 「用 `fs.openSync` / readline 模拟」、「重点验证 finally」 作为观察点。提前退出时 for...of 调用 `return()`，finally 保证句柄不泄漏。

「基础：实现自定义可迭代」要验证的是：给一个对象加 `Symbol.iterator`，让它能被展开与 for...of 消费。动手时把 「方法名要写成计算属性」、「别忘了 return { value, done }」 作为观察点。生成器方法同时返回迭代器，是最简洁的实现方式。

把生成器用到测试：用生成固定序列的可迭代对象替代真实文件流，单测不需要造临时文件；用 yield* 组合多个数据源，验证管道在提前 break 时能正确关闭。

动手验证时，「基础：实现自定义可迭代」对应的是：给一个对象加 `Symbol.iterator`，让它能被展开与 for...of 消费。

<Exercise title='基础：实现自定义可迭代' task='给一个对象加 Symbol.iterator，让它能被展开与 for...of 消费。' :hints='["方法名要写成计算属性","别忘了 return { value, done }"]' solution='const o = { *[Symbol.iterator]() { yield &#39;a&#39;; yield &#39;b&#39; } }\nconsole.log([...o])' explain='生成器方法同时返回迭代器，是最简洁的实现方式。' />

<Exercise title='进阶：给管道加资源清理' task='写一个逐行读取的生成器，在 finally 里关闭文件句柄，验证 break 时会触发。' :hints='["用 fs.openSync / readline 模拟","重点验证 finally"]' solution='function* lines() {\n  console.log(&#39;open&#39;)\n  try { yield &#39;a&#39;; yield &#39;b&#39; } finally { console.log(&#39;close&#39;) }\n}' explain='提前退出时 for...of 调用 return()，finally 保证句柄不泄漏。' />

<Predict no='011-1' q='[...take(map(range, x =&gt; x * x), 3)] 的结果是？' :options='["[1,4,9,16,25]","无限循环","[1,2,3]","[1,4,9]"]' answer='3' output='[1,4,9]' explain='take 取满三个后 return，map/range 都随之停止，平方值只计算了前三个。' />

<FillBlank no='011-2' tpl='function* gen() { ___ 1; yield 2 }' :answers='["yield"]' hint='在函数体内产出一个值并暂停执行。' explain='yield 会保留局部变量与执行位置，下一次 next() 从原处继续，这正是惰性语义的来源。' />

<Quiz no='011-3' q='for...of 在 break 时会对生成器做什么？' :options='["调用迭代器的 return()，触发 finally","什么都不做","抛异常","重置迭代器"]' answer='0' explain='这是生成器能做资源清理的关键机制。' />

<Quiz no='011-4' q='生成器相比数组管道最大的优势是？' :options='["语法更短","惰性求值，峰值内存与数据总量无关","运行更快","自动并行"]' answer='1' explain='它一次只处理一个值，且下游可以提前停止上游生产。' />


## async iterator 是同一模型的异步版

常见陷阱值得单列：迭代器是单次消费的，展开过一次再遍历就得到空；在管道里误用 [...iterable] 或 `Array.from` 会瞬间把所有数据拉进内存；generator 的 `return()` 若没在 finally 里清理，提前 break 会留下句柄。异步迭代还要处理 for await 里的错误传播。

验证单次消费：把同一个生成器展开两次，观察第二次为空；再重新调用 `Symbol.iterator` 得到新迭代器，恢复遍历。这个实验能避免「迭代器怎么突然没数据了」这类困惑。

处理百万行日志时不要先读成数组再 map，那会让峰值内存与文件总量成正比。保持每一段都是 yield 转发，下游取够就停，上游自然停止生产。要注意迭代器是单次消费的，重复遍历必须重新调用 `Symbol.iterator`；在管道里误用展开或 `Array.from` 会悄悄把惰性全毁掉。

本讲的核心结论：可迭代提供 `Symbol.iterator`，迭代器提供 `next()`，生成器两者兼备；生成器惰性求值，一次只持有一个值；for...of 提前退出会调用 `return()`，finally 可用于释放资源；async iterator 是同一模型在异步 IO 上的版本。

迭代协议是后面 Stream、异步迭代与背压的语言基础。下一讲把它推到异步：Promise 状态机。

把惰性模型和流连起来：Readable 的异步迭代器就是「按需 `next()`」在 IO 上的版本，背压是「下游没拉取就别生产」。两者是同一协议在不同抽象层上的体现。

收束时把迭代协议和后面的 async iterator、Readable、分页游标串起来：消费端只认识 `next()`，生产端可以是内存、文件、网络或无限序列。协议的价值正是这层解耦。

<KnowledgeCard title='第 011 讲 · 一页纸速记' :points='["可迭代提供 Symbol.iterator，迭代器提供 next()，生成器两者兼备","生成器惰性求值，一次只持有一个值","for...of 提前退出会调用 return()，finally 可用于释放资源","async iterator 是同一模型在异步 IO 上的版本"]' :pitfalls='["把生成器当数组重复遍历","break 后资源没释放","管道里意外全量缓冲"]' summary='迭代协议是后面 Stream、异步迭代与背压的语言基础。下一讲把它推到异步：Promise 状态机。' />


<CheckList id='LESSON-011' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「可迭代提供 Symbol.iterator，迭代器提供 next()，生成器两者兼备」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/011-iteration.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：实现自定义可迭代」：给一个对象加 Symbol.iterator，让它能被展开与 for...of 消费。","遇到「把生成器当数组重复遍历」时，能说出原因并给出修正：每次遍历重新调用 Symbol.iterator()"]' />

---

配套示例：`examples/lessons/011-iteration.mjs`，运行 `node examples/lessons/011-iteration.mjs` 即可复现本讲主示例。

[上一讲](/basics/object-descriptors) · [返回课程总目录](/guide/curriculum) · [下一讲](/basics/promise-state)
