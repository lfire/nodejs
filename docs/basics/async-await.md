---
title: 第 013 讲 async / await、错误传播与并发组合
description: 能把回调链改写成正确的并发或串行异步流程；JavaScript 语言地基 · 基础 · 约 45 分钟
---

# 第 013 讲 · async / await、错误传播与并发组合

async/await 让异步代码看起来像同步代码，但「看起来」正是风险所在：一个 await 串行化一段流程，一串 await 就可能把本来可以并行的请求排队。这一讲同时解决错误传播和并发组合，让写法既好读又不牺牲吞吐。

<StageHeader stage='JavaScript 语言地基' level='基础' time='45 分钟' goal='能把回调链改写成正确的并发或串行异步流程' prereq='第 012 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/013-async-await.mjs`，在仓库根目录执行 `node examples/lessons/013-async-await.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **陌生名词**：这一讲会先遇到 事件循环、微任务、限流；它们会在 L3、L10 展开，这里按字面理解即可，不必停下来查资料。
- **怎么练**：先跑通示例，按代码里 `console.log` 的先后顺序对照输出框；再按讲义里的小练习只改一处（数值、路径或开关），看是哪一行输出跟着变。
- **时间怎么分配**：这一讲标注约 45 分钟，建议 14 分钟读讲义、22 分钟跑与改示例、9 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 两次 await 为什么把 100ms 变成 200ms

两个互不依赖的下游各要 100ms，用两次 await 就是 200ms；用 `Promise.all` 是 100ms。而在循环里无脑 await，更是把并发度直接降到 1。

async/await 让异步代码看起来像同步代码，但「看起来」正是风险：两个互不依赖的下游各要 100ms，用两次 await 就是 200ms，先发起再一起等待才是 100ms。await 让出的是当前 async 函数的执行权，不是阻塞线程，事件循环仍能处理其它回调。

并发组合的关键是把「发起」与「等待」拆成两步：const pa = `taskA()`, pb = `taskB()`; await `Promise.all`([pa, pb])。两次 await 的串行写法会把总耗时变成各任务之和。数量大时用分批或并发池，避免瞬时在途数打满连接池与文件描述符。

「组合方式选型」按「场景」划分：任务互不依赖 对应 先发起，再 `Promise.all`；数量大且下游有限流 对应 分批 / 信号量；有严格先后顺序 对应 逐个 await。后面几项同样落在这套划分里：允许部分失败 对应 allSettled。最后一列「原因」依次是 总耗时取决于最慢的一个；避免瞬时打满连接池；后一步依赖前一步结果；保留可用结果。

先把「续体」的范围划清楚：await 之后要执行的代码，被引擎包装成回调注册到 Promise 上，在微任务队列里恢复执行。后面凡是用到这个词的判断，都以此处定义为准。

**串行、并行与分批的实际耗时**

```js
const delay = (ms, v) => new Promise(r => setTimeout(() => r(v), ms))

async function serial() {
  const a = await delay(30, 'A')
  const b = await delay(30, 'B')
  return a + b
}
async function parallel() {
  const pa = delay(30, 'A')
  const pb = delay(30, 'B')
  return (await pa) + (await pb)
}
async function batched(items, limit) {
  const out = []
  for (let i = 0; i < items.length; i += limit) {
    out.push(...await Promise.all(items.slice(i, i + limit).map(delay30)))
  }
  return out
}
const delay30 = (v) => delay(30, v)
console.time('serial'); console.log(await serial()); console.timeEnd('serial')
console.time('parallel'); console.log(await parallel()); console.timeEnd('parallel')
console.log(await batched([1, 2, 3, 4, 5], 2))
```

<LineByLine title='逐行拆解 · 串行、并行与分批的实际耗时' code='const delay = (ms, v) =&gt; new Promise(r =&gt; setTimeout(() =&gt; r(v), ms))\n\nasync function serial() {\n  const a = await delay(30, &#39;A&#39;)\n  const b = await delay(30, &#39;B&#39;)\n  return a + b\n}\nasync function parallel() {\n  const pa = delay(30, &#39;A&#39;)\n  const pb = delay(30, &#39;B&#39;)\n  return (await pa) + (await pb)\n}\nasync function batched(items, limit) {\n  const out = []\n  for (let i = 0; i &lt; items.length; i += limit) {\n    out.push(...await Promise.all(items.slice(i, i + limit).map(delay30)))\n  }\n  return out\n}\nconst delay30 = (v) =&gt; delay(30, v)\nconsole.time(&#39;serial&#39;); console.log(await serial()); console.timeEnd(&#39;serial&#39;)\nconsole.time(&#39;parallel&#39;); console.log(await parallel()); console.timeEnd(&#39;parallel&#39;)\nconsole.log(await batched([1, 2, 3, 4, 5], 2))' :notes='["定义 delay，后面调用它完成这一讲要演示的动作。","空行，把前后两段逻辑分开。","定义 serial，后面调用它完成这一讲要演示的动作。","等待 delay 完成；等待期间主线程可以去处理别的回调。","等待 delay 完成；等待期间主线程可以去处理别的回调。","把 a + b 交回调用方。","闭合上一段结构。","定义 parallel，后面调用它完成这一讲要演示的动作。","声明 pa，保存后面步骤要用的值。","声明 pb，保存后面步骤要用的值。","等待 pa 完成；等待期间主线程可以去处理别的回调。","闭合上一段结构。","定义 batched，后面调用它完成这一讲要演示的动作。","声明 out，保存后面步骤要用的值。","开始一轮循环，循环体里的代码会重复执行。","等待 Promise.all 完成；等待期间主线程可以去处理别的回调。","闭合上一段结构。","把 out 交回调用方。","闭合上一段结构。","定义 delay30，后面调用它完成这一讲要演示的动作。","等待 serial 完成；等待期间主线程可以去处理别的回调。","等待 parallel 完成；等待期间主线程可以去处理别的回调。","等待 batched 完成；等待期间主线程可以去处理别的回调。"]' />

<OutputBox title='串行、并行与分批的实际耗时 · 运行结果' output='AB\nserial: 约 60ms\nAB\nparallel: 约 30ms\n[ 1, 2, 3, 4, 5 ]' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## await 让出的是函数帧而不是线程

async 函数返回 Promise，await 把函数剩余部分包装成微任务续体注册到被等待值的 then 上。它让出的是当前函数帧，不是线程；引擎在 await 处暂停，事件循环仍可处理其它回调。理解这一点，就能同时解释「await 不会阻塞定时器」和「循环里 await 会串行」。

**await 到底等什么**

await 会把当前函数剩余部分包装成微任务续体，注册到被等待值的 then 上；遇到非 Promise 值也会包装成已 fulfilled 的 Promise。它让出的是当前 async 函数的执行权，不是阻塞线程。

async 函数返回 Promise，await 相当于把后续代码注册为续体。引擎在 await 处暂停的是函数帧而非线程，事件循环仍可处理其它回调。理解这一点就能解释「为什么 await 不会阻塞定时器」，也能解释「为什么在循环里 await 会串行」。

填空处要补的是 `all`。把多个 Promise 聚合成一个结果数组。all 在全部成功时按输入顺序返回结果；任一失败则整体快速失败。

收束时把 async 与第 26 讲的事件循环连起来：await 让出函数帧，微任务续体在阶段之间恢复执行。语法层与调度层对上，输出顺序题才不再靠背。

动手验证时，「基础：把串行改成并行」对应的是：把示例里的 serial 改成先发起再等待，并用 `console.time` 对比。


## 把「发起」与「等待」拆成两步

示例用两个 30ms 的 delay 对比串行约 60ms 与并行约 30ms，再给出按 limit 分批的 batched。关键是把「发起」与「等待」拆成两步，而不是在循环体里一上来就 await。

「循环里的两种写法」不是两种可以互换的写法：串行这一侧，易读但总耗时是单次耗时 × 数量；有限并发这一侧，分批把并发度控制在 8，既不压垮下游也不退化成串行。

引擎把 await 之后的代码包装成微任务续体，注册到被等待值的 then 上；遇到非 Promise 值也会先包装。顶层 await 之所以只在 ESM 合法，是因为 ESM 的求值阶段允许等待，而 CommonJS 的同步加载模型没有可等待的求值阶段。

顶层 await 只在 ESM 合法，因为 ESM 求值阶段允许等待；CommonJS 的同步加载模型没有这个阶段。顶层 await 还会让依赖它的模块都等待，模块图里一处慢就会拖慢整棵子树，启动路径上要谨慎使用。

<Compare title='循环里的两种写法' :panels='[{"label":"串行","code":"for (const id of ids) {\n  rows.push(await fetchRow(id))\n}","note":"易读但总耗时是单次耗时 × 数量。"},{"label":"有限并发","code":"for (let i = 0; i < ids.length; i += 8) {\n  rows.push(...await Promise.all(\n    ids.slice(i, i + 8).map(fetchRow)))\n}","note":"分批把并发度控制在 8，既不压垮下游也不退化成串行。"}]' note='两种写法在成功路径上可能等价，差别通常出现在边界与失败时。' />

**组合方式选型**

| 场景 | 推荐写法 | 原因 |
| --- | --- | --- |
| 任务互不依赖 | 先发起，再 `Promise.all` | 总耗时取决于最慢的一个 |
| 数量大且下游有限流 | 分批 / 信号量 | 避免瞬时打满连接池 |
| 有严格先后顺序 | 逐个 await | 后一步依赖前一步结果 |
| 允许部分失败 | allSettled | 保留可用结果 |


## 循环里的并发度不能被降到 1

「循环里逐个 await 导致超时」的根因：并发度被降到 1。分批 `Promise.all` 或并发池。

并发池的实现要点是「固定数量 worker + 原子游标」：每个 worker 循环取下一个索引，结果按下标写回预分配数组。这样既限制在途数，又保证输出顺序稳定。加上 AbortSignal 与重试预算后，就是生产任务队列的最小可用形态。

「顶层 await 可以在哪里使用？」的正确答案是「ESM 模块顶层」：ESM 求值阶段支持顶层 await，CommonJS 需要包一层 async 函数。

验证串行退化：写两个互不依赖的 100ms 任务，分别用两次 await 与先发起后 `Promise.all`，对比总耗时；再在循环里逐个 await，观察并发度降到 1。

无依赖任务先发起再 `Promise.all`；数量大且下游有限流时用分批或并发池，避免瞬时打满连接池。循环里逐个 await 会把并发度降到 1，是最常见的性能退化。try/catch 只能接住 await 链上的 rejection，未被 await 的旁路 Promise 必须显式 return 或挂 catch。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 循环里逐个 await 导致超时 | 并发度被降到 1 | 分批 `Promise.all` 或并发池 |
| 忘记 await 导致异常丢失 | 旁路 Promise 的 rejection 无人处理 | return / await 每一条分支 |
| try/catch 包不住错误 | 错误发生在未被 await 的分支或回调里 | 确保异步操作都在 await 链上 |


## 错误边界：哪条分支漏出了 try/catch

错误边界有三类容易漏：未 await 的旁路 Promise、回调式 API 里的抛错、以及 Promise 构造函数内同步 throw。async 函数的 try/catch 只能接住 await 链上的 rejection；把异步操作都显式 return 或 await，兜底才有意义。

「try/catch 包不住错误」的根因：错误发生在未被 await 的分支或回调里。确保异步操作都在 await 链上。

「忘记 await 导致异常丢失」的根因：旁路 Promise 的 rejection 无人处理。return / await 每一条分支。

把错误边界做成清单：每条异步分支是否 await/return、旁路 Promise 是否挂 catch、回调式 API 是否转成 Promise 时包了 try/catch。三项逐条过，兜底才有意义。

动手验证时，「进阶：实现带上限的并发池」对应的是：写一个 `mapLimit(items, limit, fn)`，保证同时最多 limit 个任务在跑且结果顺序不变。

<StepBox title='async / await、错误传播与并… · 排查顺序' :steps='[{"title":"排查：循环里逐个 await 导致超时","body":"根因：并发度被降到 1。修正：分批 Promise.all 或并发池。"},{"title":"排查：忘记 await 导致异常丢失","body":"根因：旁路 Promise 的 rejection 无人处理。修正：return / await 每一条分支。"},{"title":"排查：try/catch 包不住错误","body":"根因：错误发生在未被 await 的分支或回调里。修正：确保异步操作都在 await 链上。"}]' startLabel='从第一步开始' />


## 实现带上限的 mapLimit

「两个无依赖的 100ms 请求，用两次 await 的总耗时约是？」的正确答案是「200ms」：第二次请求在第一次结束后才发起；先发起再一起 await 才是 100ms。

关于「示例中 serial 与 parallel 的耗时比约为？」，先自己给出判断再往下看：串行把两段 30ms 相加；并行让两段等待重叠，只花最慢的那段时间。

「进阶：实现带上限的并发池」要验证的是：写一个 `mapLimit(items, limit, fn)`，保证同时最多 limit 个任务在跑且结果顺序不变。动手时把 「用工作函数反复取下一个索引」、「结果按下标写回」 作为观察点。每个 worker 抢下一个索引，既限制并发又保持顺序。

「基础：把串行改成并行」要验证的是：把示例里的 serial 改成先发起再等待，并用 `console.time` 对比。动手时把 「注意不要在发起时就 await」、「结果顺序由 all 保证」 作为观察点。关键是把「发起」与「等待」拆成两步。

**在本机复现这一讲**



```bash

node examples/lessons/013-async-await.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/013-async-await.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：把串行改成并行' task='把示例里的 serial 改成先发起再等待，并用 console.time 对比。' :hints='["注意不要在发起时就 await","结果顺序由 all 保证"]' solution='const pa = delay(30, &#39;A&#39;), pb = delay(30, &#39;B&#39;)\nconsole.log((await pa) + (await pb))' explain='关键是把「发起」与「等待」拆成两步。' />

<Exercise title='进阶：实现带上限的并发池' task='写一个 mapLimit(items, limit, fn)，保证同时最多 limit 个任务在跑且结果顺序不变。' :hints='["用工作函数反复取下一个索引","结果按下标写回"]' solution='async function mapLimit(items, limit, fn) {\n  const out = new Array(items.length); let i = 0\n  await Promise.all(Array.from({ length: limit }, async () =&gt; {\n    while (i &lt; items.length) { const k = i++; out[k] = await fn(items[k]) }\n  }))\n  return out\n}' explain='每个 worker 抢下一个索引，既限制并发又保持顺序。' />

<Predict no='013-1' q='示例中 serial 与 parallel 的耗时比约为？' :options='["1:1","2:1","1:2","不确定"]' answer='1' output='2:1' explain='串行把两段 30ms 相加；并行让两段等待重叠，只花最慢的那段时间。' />

<FillBlank no='013-2' tpl='const [a, b] = await Promise.___([taskA(), taskB()])' :answers='["all"]' hint='把多个 Promise 聚合成一个结果数组。' explain='all 在全部成功时按输入顺序返回结果；任一失败则整体快速失败。' />

<Quiz no='013-3' q='两个无依赖的 100ms 请求，用两次 await 的总耗时约是？' :options='["100ms","取决于 CPU","200ms","0ms"]' answer='2' explain='第二次请求在第一次结束后才发起；先发起再一起 await 才是 100ms。' />

<Quiz no='013-4' q='顶层 await 可以在哪里使用？' :options='["任意 CommonJS 文件","只有浏览器","任意回调函数内","ESM 模块顶层"]' answer='3' explain='ESM 求值阶段支持顶层 await，CommonJS 需要包一层 async 函数。' />


## 并发组合与错误传播要一起设计

**并发组合与错误边界**

无依赖的任务先发起再一起 await；有上限的批量任务用分批或信号量。await 只能在 async 函数或模块顶层使用，try/catch 能接住该 await 的 rejection，但接不住未 return 的旁路 Promise。

并发与错误边界立住之后，下一讲把异常对象本身设计好：错误原因、异步栈与分类。

本讲的核心结论：await 让出的是函数执行权，不阻塞线程；把「发起」与「等待」拆开，无依赖任务并行化；大批量任务用分批或并发池控制并发度；每条异步分支都要 await/return，否则 rejection 会漏出 try/catch。

把并发度和下游容量连起来：连接池 20 就把并发池设为 20 左右，超过只是在应用里排队。分批大小要按压测校准，而不是拍一个「常见的 8」。

<KnowledgeCard title='第 013 讲 · 一页纸速记' :points='["await 让出的是函数执行权，不阻塞线程","把「发起」与「等待」拆开，无依赖任务并行化","大批量任务用分批或并发池控制并发度","每条异步分支都要 await/return，否则 rejection 会漏出 try/catch"]' :pitfalls='["循环里逐个 await 导致超时","忘记 await 导致异常丢失","try/catch 包不住错误"]' summary='并发与错误边界立住之后，下一讲把异常对象本身设计好：错误原因、异步栈与分类。' />


<CheckList id='LESSON-013' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「await 让出的是函数执行权，不阻塞线程」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/013-async-await.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：把串行改成并行」：把示例里的 serial 改成先发起再等待，并用 console.time 对比。","遇到「循环里逐个 await 导致超时」时，能说出原因并给出修正：分批 Promise.all 或并发池"]' />

---

配套示例：`examples/lessons/013-async-await.mjs`，运行 `node examples/lessons/013-async-await.mjs` 即可复现本讲主示例。

[上一讲](/basics/promise-state) · [返回课程总目录](/guide/curriculum) · [下一讲](/basics/errors)
