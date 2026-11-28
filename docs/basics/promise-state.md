---
title: 第 012 讲 Promise 状态机与 then 的调度语义
description: 能手写符合 A+ 基本语义的 then 链式调度；JavaScript 语言地基 · 基础 · 约 50 分钟
---

# 第 012 讲 · Promise 状态机与 then 的调度语义

Promise 不是「更好看的回调」，它是一台有明确状态与调度规则的机器：pending 只能单向迁移一次，then 返回新 Promise，回调永远在微任务队列里执行。把这些规则写清楚，A+ 实现、并发组合与 unhandledRejection 都不再靠背。

<StageHeader stage='JavaScript 语言地基' level='基础' time='50 分钟' goal='能手写符合 A+ 基本语义的 then 链式调度' prereq='第 011 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/012-promise-state.mjs`，在仓库根目录执行 `node examples/lessons/012-promise-state.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **陌生名词**：这一讲会先遇到 微任务、AbortSignal；它们会在 L3 展开，这里按字面理解即可，不必停下来查资料。
- **怎么练**：先跑通示例，按代码里 `console.log` 的先后顺序对照输出框；再按讲义里的小练习只改一处（数值、路径或开关），看是哪一行输出跟着变。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 把输出顺序题拆成状态机与队列

Promise 不是「更好看的回调」，而是一台有明确状态与调度规则的机器。executor 在构造时同步执行，但 then 回调永远走微任务队列；状态只能从 pending 迁移一次，之后锁定。把这两条记住，所有输出顺序题都能推出来，而不是靠背结论。

为什么 then 里的 `console.log` 比 setTimeout 先打印？为什么 `Promise.resolve()`.then(() =&gt; { throw ... }) 不会被外层 try/catch 接住？答案在状态机与微任务调度里。

Promise Resolution Procedure 是最容易被跳过的一条：resolve 收到 thenable 时必须异步展开并防重入，还要处理 thenable 自我保护与循环引用。手写实现若直接把 thenable 当值塞进去，链式组合就会失效。真实引擎还会对原生 Promise 走快速路径。

**把状态机与调度顺序跑一遍**

```js
const p = new Promise((resolve) => {
  console.log('[1] executor 同步执行')
  resolve('A')
})
console.log('[2] resolve 之后仍是同步代码')

p.then(v => { console.log('[4] then:', v); return v + 'B' })
 .then(v => console.log('[5] 链式:', v))

Promise.reject(new Error('boom'))
  .catch(e => { console.log('[6] catch:', e.message); return 'recovered' })
  .then(v => console.log('[7] 恢复:', v))

setTimeout(() => console.log('[8] 定时器'), 0)
console.log('[3] 同步栈结束')
```

<LineByLine title='逐行拆解 · 把状态机与调度顺序跑一遍' code='const p = new Promise((resolve) =&gt; {\n  console.log(&#39;[1] executor 同步执行&#39;)\n  resolve(&#39;A&#39;)\n})\nconsole.log(&#39;[2] resolve 之后仍是同步代码&#39;)\n\np.then(v =&gt; { console.log(&#39;[4] then:&#39;, v); return v + &#39;B&#39; })\n .then(v =&gt; console.log(&#39;[5] 链式:&#39;, v))\n\nPromise.reject(new Error(&#39;boom&#39;))\n  .catch(e =&gt; { console.log(&#39;[6] catch:&#39;, e.message); return &#39;recovered&#39; })\n  .then(v =&gt; console.log(&#39;[7] 恢复:&#39;, v))\n\nsetTimeout(() =&gt; console.log(&#39;[8] 定时器&#39;), 0)\nconsole.log(&#39;[3] 同步栈结束&#39;)' :notes='["声明 p，保存后面步骤要用的值。","把 &#39;[1] executor 同步执行&#39;) 打印到终端，用来核对这一步是否符合预期。","调用 resolve，完成这一行要做的动作。","闭合上一段结构。","把 &#39;[2] resolve 之后仍是同步代码&#39;) 打印到终端，用来核对这一步是否符合预期。","空行，把前后两段逻辑分开。","把 &#39;[4] then:&#39;, v); return v + 打印到终端，用来核对这一步是否符合预期。","把 &#39;[5] 链式:&#39;, v)) 打印到终端，用来核对这一步是否符合预期。","空行，把前后两段逻辑分开。","调用 Promise.reject，完成这一行要做的动作。","把 &#39;[6] catch:&#39;, e.message); re 打印到终端，用来核对这一步是否符合预期。","把 &#39;[7] 恢复:&#39;, v)) 打印到终端，用来核对这一步是否符合预期。","空行，把前后两段逻辑分开。","把 &#39;[8] 定时器&#39;), 0) 打印到终端，用来核对这一步是否符合预期。","把 &#39;[3] 同步栈结束&#39;) 打印到终端，用来核对这一步是否符合预期。"]' />

<OutputBox title='把状态机与调度顺序跑一遍 · 运行结果' output='[1] executor 同步执行\n[2] resolve 之后仍是同步代码\n[3] 同步栈结束\n[4] then: A\n[6] catch: boom\n[5] 链式: AB\n[7] 恢复: recovered\n[8] 定时器' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**组合器的失败语义**

| 组合器 | 成功条件 | 失败/注意 |
| --- | --- | --- |
| `Promise.all` | 全部 fulfilled，结果按输入顺序 | 任一 rejected 立即失败，其余仍在跑 |
| `Promise.allSettled` | 永远 fulfilled | 返回每项 status/value/reason |
| `Promise.race` | 第一个 settled | 第一个 rejected 即失败 |
| `Promise.any` | 第一个 fulfilled | 全部失败才 AggregateError |


## pending 只能单向迁移一次

<ConceptDiagram type='hub4' title='状态锁定决定上层行为' labels='状态只迁移一次::迁移后即锁定|多次 then::拿到同一个结果|没有取消::AbortSignal 另做信号|微任务派发::同步栈清空后执行' caption='三态里最关键的不是名字，而是 settle 之后结果与原因被锁定；后续链式调用、组合器与 async/await 都只是在消费这个已锁定的结果。' />

Promise 的核心是「把一次未来结果的订阅与执行解耦」：executor 同步运行，回调异步调度；状态锁定保证订阅时机不影响结果。微任务队列在每次调用栈清空后被排空，因此链式 then 会在同一个 tick 内连续执行完，排在其后的定时器要等下一轮循环。

先把「微任务队列」的范围划清楚：调用栈清空后立即排空的高优先级回调队列，Promise 回调与 queueMicrotask 都在这里执行。后面凡是用到这个词的判断，都以此处定义为准。

unhandledRejection 的判定时机是「某轮循环结束时仍无 handler」，所以晚一拍补 catch 有时能消除告警，但这不该成为写法依赖。生产里创建 Promise 时就挂 catch，或立即把 Promise 交回 await 链；进程级兜底只做记录与优雅退出。

本讲的核心结论：Promise 三态单向迁移一次，结果锁定；executor 同步执行，then 回调走微任务队列；then 返回新 Promise，返回值/抛错决定下一环状态；组合器失败语义不同；all 不取消其余任务。

动手验证时，「基础：实现一个最小 then」对应的是：写一个 MyPromise 类，支持构造、resolve、then 链式与微任务调度（用 queueMicrotask）。


## 三态与不可变结果

Promise 只有三种状态：pending、fulfilled、rejected。关键不在名字，而在「只能迁移一次」：从 pending 走向 fulfilled 或 rejected 之后，结果值与失败原因就被锁住，后续再调用 resolve 或 reject 都不会改变它。因此同一个 Promise 可以被多个 then 订阅，每个订阅拿到的都是同一个值，而不是各自重新计算一次。所谓「不可变」说的就是这件事——状态与结果在 settle 的那一刻定稿，后面所有链式调用都只是消费它。这也解释了为什么 Promise 没有「取消」：取消要求把已经 settled 的状态再改回去，与状态机的定义冲突，只能由 AbortController 在上层另做信号。


Promise 从 pending 迁移到 fulfilled 或 rejected 后就锁定结果与原因，后续 then 直接消费已 settled 的值。resolve 传入另一个 Promise 时会「跟随」它的状态，这是链式传播的基础。

填空处要补的是 `then`。订阅结果并返回新的 Promise。then 返回的新 Promise 由回调返回值决定状态，这才让链式调用成为可能。

Promise A+ 只规定 then 的行为，Node 的实现还包含状态锁定、异步调度与 unhandledRejection 检测。executor 同步执行、回调异步调度这两条一起保证了「订阅时机不影响结果」：无论 then 在 resolve 之前还是之后注册，回调都在微任务队列里执行。

「进阶：对比 all 与 allSettled」要验证的是：构造三个任务（其中一个失败），分别用 all / allSettled 处理并说明适用场景。动手时把 「批量接口用 all + 快速失败」、「报表类用 allSettled」 作为观察点。部分结果仍有价值时用 allSettled；强依赖全部成功时用 all。


## then 返回的是新 Promise

then 返回的是新 Promise，回调的返回值决定它的状态，抛错则 rejected；resolve 收到另一个 Promise 会跟随其状态。微任务在当前同步栈清空后立刻排空，所以链式 then 会在同一个 tick 内连续跑完，排在它们后面的定时器要等下一轮循环。四种组合器的差别全在失败语义：all 快速失败、allSettled 永远等完、race 取第一个 settled、any 等第一个成功。

**then 返回新 Promise 与微任务**

then 的回调返回值决定新 Promise 的状态；抛错则 rejected。回调按规范进入微任务队列，因此在当前同步栈清空后、下一个宏任务之前执行。这个调度顺序解释了绝大多数输出题。

「忘记 return 导致链断掉」的根因：then 回调没返回内层 Promise。显式 return，让链等待内层完成。

「用 try/catch 接 then 里的异常」的根因：异常发生在微任务，栈已不同。用 .catch 或 async 内 await + try/catch。

动手验证时，「进阶：对比 all 与 allSettled」对应的是：构造三个任务（其中一个失败），分别用 all / allSettled 处理并说明适用场景。

`Promise.all` 里一个任务失败并不意味着其它任务被取消，它们仍会继续跑完——需要取消必须自己透传 AbortSignal。链里忘记 return 内层 Promise 会让链断掉，错误也可能漏出 catch。生产代码里把 await 链上的每条分支都显式 return 或 await，比事后加兜底可靠。


## 微任务队列在什么时候被排空

「then 回调在什么时机执行？」的正确答案是「当前同步栈清空后的微任务队列」：规范保证异步调度，因此 Promise 不会出现「同步/异步不一致」的竞态。

关于「示例中 [3] 与 [4] 谁先打印？」，先自己给出判断再往下看：同步栈先跑完，微任务队列随后排空；then 回调虽已注册，也不会插到同步代码前面。

把输出顺序题当作检验工具：同步栈、nextTick、微任务、then 链、timers、check 混在一起时，能逐行写出打印顺序，说明状态机与队列模型都建立了。反过来，背答案而在 await 位置变化后答错，说明记的是题而不是规则。


## 四种组合器的失败语义不一样

四种组合器的失败语义差异很大：all 任一 rejected 即快速失败但其余任务继续跑；allSettled 永远等全部结束并返回 status/value/reason；race 取第一个 settled，超时后原请求仍在运行；any 忽略失败直到全部失败才抛 AggregateError。取消必须另配 AbortSignal。

「组合器的失败语义」按「组合器」划分：`Promise.all` 对应 全部 fulfilled，结果按输入顺序；`Promise.allSettled` 对应 永远 fulfilled；`Promise.race` 对应 第一个 settled。后面几项同样落在这套划分里：`Promise.any` 对应 第一个 fulfilled。最后一列「失败/注意」依次是 任一 rejected 立即失败，其余仍在跑；返回每项 status/value/reason；第一个 rejected 即失败；全部失败才 AggregateError。

「`Promise.all` 里一个失败就以为其它任务取消」的根因：其它 Promise 仍会继续执行。需要取消就配 AbortSignal。

把组合器和取消连起来：all/any/race 都不取消被放弃的任务，需要时给每个任务传同一个 AbortSignal，并在 finally 里清理。语义与生命周期要一起设计。

关于「三态与不可变结果」：Promise 从 pending 迁移到 fulfilled 或 rejected 后就锁定结果与原因，后续 then 直接消费已 settled 的值。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 用 try/catch 接 then 里的异常 | 异常发生在微任务，栈已不同 | 用 .catch 或 async 内 await + try/catch |
| `Promise.all` 里一个失败就以为其它任务取消 | 其它 Promise 仍会继续执行 | 需要取消就配 AbortSignal |
| 忘记 return 导致链断掉 | then 回调没返回内层 Promise | 显式 return，让链等待内层完成 |


## 手写最小 then 并做语义自检

示例按编号打印 executor 同步执行、resolve 之后的同步代码、then 链、catch 恢复与定时器，最后才是同步栈结束之后的微任务。建议先手写期望顺序再运行，这是建立微任务直觉最快的方式。

「`Promise.all` 中一个 Promise rejected 后，其余任务会？」的正确答案是「继续执行，只是结果不再被采用」：Promise 没有内建取消语义，这正是 AbortController 存在的原因。

「基础：实现一个最小 then」要验证的是：写一个 MyPromise 类，支持构造、resolve、then 链式与微任务调度（用 queueMicrotask）。动手时把 「状态只能迁移一次」、「用 queueMicrotask 保证异步」 作为观察点。重点是状态锁定 + 回调异步化，这两点决定所有上层行为。

验证 thenable 展开：resolve 一个带 then 方法的对象，观察它如何被异步展开；再让它永不调用 resolve，确认 await 会一直挂住。这类第三方对象必须有超时兜底。

<Exercise title='基础：实现一个最小 then' task='写一个 MyPromise 类，支持构造、resolve、then 链式与微任务调度（用 queueMicrotask）。' :hints='["状态只能迁移一次","用 queueMicrotask 保证异步"]' solution='class MyPromise {\n  constructor(exec) { this.state = &#39;pending&#39;; exec(v =&gt; this._resolve(v)) }\n  _resolve(v) { this.state = &#39;fulfilled&#39;; this.value = v }\n  then(fn) { return new MyPromise(res =&gt; queueMicrotask(() =&gt; res(fn(this.value)))) }\n}' explain='重点是状态锁定 + 回调异步化，这两点决定所有上层行为。' />

<Exercise title='进阶：对比 all 与 allSettled' task='构造三个任务（其中一个失败），分别用 all / allSettled 处理并说明适用场景。' :hints='["批量接口用 all + 快速失败","报表类用 allSettled"]' solution='const rs = await Promise.allSettled([ok(), bad(), ok()])\nconsole.log(rs.map(r =&gt; r.status))' explain='部分结果仍有价值时用 allSettled；强依赖全部成功时用 all。' />

<Predict no='012-1' q='示例中 [3] 与 [4] 谁先打印？' :options='["[4] 先","顺序不定","[3] 先","都不会"]' answer='2' output='[3] 先' explain='同步栈先跑完，微任务队列随后排空；then 回调虽已注册，也不会插到同步代码前面。' />

<FillBlank no='012-2' tpl='Promise.resolve(1).___(v =&gt; v + 1).then(console.log)' :answers='["then"]' hint='订阅结果并返回新的 Promise。' explain='then 返回的新 Promise 由回调返回值决定状态，这才让链式调用成为可能。' />

<Quiz no='012-3' q='then 回调在什么时机执行？' :options='["注册时同步执行","进程退出前","下一个宏任务","当前同步栈清空后的微任务队列"]' answer='3' explain='规范保证异步调度，因此 Promise 不会出现「同步/异步不一致」的竞态。' />

<Quiz no='012-4' q='Promise.all 中一个 Promise rejected 后，其余任务会？' :options='["继续执行，只是结果不再被采用","被自动取消","一起 rejected","转为 allSettled"]' answer='0' explain='Promise 没有内建取消语义，这正是 AbortController 存在的原因。' />


## 状态锁定与异步调度决定全部上层行为

把状态锁定与异步调度两层叠起来，上层语法的行为就都能推出来：async 函数返回的永远是 Promise，所以 await 只是在订阅那个已锁定的结果；then 回调进微任务队列，所以即便 Promise 已经 fulfilled，回调也要等当前同步栈清空才执行；`Promise.all` 里某个任务 rejected 之后其余任务仍会跑完，因为每个子 Promise 的状态都独立锁定，聚合器只能选择整条链的结果，不能回头撤销它们。async/await、组合器、错误边界看似三块知识，其实都是「一次迁移 + 微任务调度」这两条规则的组合。

状态机清楚了，async/await 就只是它的语法层。下一讲把错误传播与并发组合一起补齐。

把状态机和输出顺序连起来：同步栈 → nextTick → 微任务 → timers 的顺序不是实现巧合，而是规范与事件循环共同决定。能推导顺序，就说明两层都理解了。

收束时把 Promise 与第 13 讲的 async/await、第 30 讲的聚合器、第 31 讲的错误边界连成一条线：状态机是底层，语法糖与组合器在其上，错误处理贯穿始终。

<KnowledgeCard title='第 012 讲 · 一页纸速记' :points='["Promise 三态单向迁移一次，结果锁定","executor 同步执行，then 回调走微任务队列","then 返回新 Promise，返回值/抛错决定下一环状态","组合器失败语义不同；all 不取消其余任务"]' :pitfalls='["用 try/catch 接 then 里的异常","Promise.all 里一个失败就以为其它任务取消","忘记 return 导致链断掉"]' summary='状态机清楚了，async/await 就只是它的语法层。下一讲把错误传播与并发组合一起补齐。' />


<CheckList id='LESSON-012' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「Promise 三态单向迁移一次，结果锁定」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/012-promise-state.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：实现一个最小 then」：写一个 MyPromise 类，支持构造、resolve、then 链式与微任务调度（用 queueMicrotask）。","遇到「用 try/catch 接 then 里的异常」时，能说出原因并给出修正：用 .catch 或 async 内 await + try/catch"]' />

---

配套示例：`examples/lessons/012-promise-state.mjs`，运行 `node examples/lessons/012-promise-state.mjs` 即可复现本讲主示例。

[上一讲](/basics/iteration) · [返回课程总目录](/guide/curriculum) · [下一讲](/basics/async-await)
