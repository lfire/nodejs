---
title: 第 015 讲 阶段综合：手写符合 A+ 的 Promise
description: 能实现并通过一组 Promise 语义自检用例；JavaScript 语言地基 · 进阶 · 约 60 分钟
---

# 第 015 讲 · 阶段综合：手写符合 A+ 的 Promise

这一讲不引入新知识，而是把前九讲的语言语义压进一个可验证的交付物：实现符合 Promise A+ 核心语义的 MyPromise。写完之后，闭包、微任务调度、状态机、错误链会第一次以「同一段代码」的形式同时出现。

<StageHeader stage='JavaScript 语言地基' level='进阶' time='60 分钟' goal='能实现并通过一组 Promise 语义自检用例' prereq='第 012 讲；需综合本阶段全部讲次' />

**动手前先看这里**

- **示例**：`examples/lessons/015-capstone.mjs`，在仓库根目录执行 `node examples/lessons/015-capstone.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **陌生名词**：这一讲会先遇到 微任务；它们会在 L3 展开，这里按字面理解即可，不必停下来查资料。
- **怎么练**：先跑通示例，按代码里 `console.log` 的先后顺序对照输出框；再按讲义里的小练习只改一处（数值、路径或开关），看是哪一行输出跟着变。
- **时间怎么分配**：这一讲标注约 60 分钟，建议 18 分钟读讲义、30 分钟跑与改示例、12 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 验收标准不是跑通 resolve

评判标准不是「能跑通 resolve」，而是一组边界：resolve 一个 Promise 时会不会跟随、then 回调抛错会不会传给下一环、多次 resolve 会不会被忽略、回调是否异步执行。

这一讲不引入新知识，而是把语言地基压进一个可验证的交付物：手写符合 Promise A+ 核心语义的 MyPromise。评判标准不是「resolve 能跑通」，而是一组边界——多次 resolve 是否只生效一次、resolve 另一个 Promise 会不会跟随、then 回调抛错会不会传给下一环、回调是否异步。

「自检用例」按「用例」划分：多次 resolve 对应 只第一次生效；`resolve(MyPromise)` 对应 跟随内层状态与值；then 回调抛错 对应 下一环 rejected。后面几项同样落在这套划分里：同步 resolve 后 then 对应 回调仍异步；all 空数组 对应 立即 fulfilled []。最后一列「考的是什么」依次是 状态锁定；thenable 展开；错误传播；微任务调度。

then 必须返回新 Promise，并用 resolvePromise 处理回调返回值：普通值直接 resolve，thenable 递归展开，自引用要抛 TypeError。忘记 return 内层 Promise 是链断裂的根因，也是「catch 接不住错误」的常见来源。

**自检用例**

| 用例 | 期望 | 考的是什么 |
| --- | --- | --- |
| 多次 resolve | 只第一次生效 | 状态锁定 |
| `resolve(MyPromise)` | 跟随内层状态与值 | thenable 展开 |
| then 回调抛错 | 下一环 rejected | 错误传播 |
| 同步 resolve 后 then | 回调仍异步 | 微任务调度 |
| all 空数组 | 立即 fulfilled [] | 边界条件 |

<CheckList id='L015' title='第 015 讲 · 落地自检' :items='["验证「then 回调同步执行」不会复现：所有回调统一异步化","验证「链式断在第二步」不会复现：resolve(fn(...)) 要能展开 thenable","完成练习「基础：补 finally 与静态 reject」"]' />


## 先把状态机写对


类里保存 state / value / reason 与两组回调队列；resolve/reject 只在 pending 时生效。resolve 若收到 thenable，要把它展开并跟随其状态，避免嵌套 Promise 泄漏到上层。

先把「thenable」的范围划清楚：任何带 then 方法的对象；Promise 会异步展开它并跟随其最终状态。后面凡是用到这个词的判断，都以此处定义为准。

填空处要补的是 `MyPromise`。让链式调用的每一环都返回新的 Promise。返回同一个实例会让多个 then 共享状态，无法表达「每一环有自己的结果」。

「resolve 收到另一个 Promise 时应该？」的正确答案是「跟随其状态与结果」：这就是 Promise Resolution Procedure，是链式组合能成立的关键。

动手验证时，「基础：补 finally 与静态 reject」对应的是：给实现补上这两个方法，并验证 finally 不改变原结果、也不吞掉异常。


## pending 锁定与两组回调队列

实现要保存 state、value 与两组回调队列，resolve/reject 开头检查 pending 保证状态锁定。Promise Resolution Procedure 要求 resolve 收到 thenable 时异步展开并防重入；then 必须返回新 Promise，回调统一用 queueMicrotask 调度。catch、finally、静态 all 都只是基于 then 的组合。

状态机实现里最容易错的是回调队列：pending 时把 onFulfilled/onRejected 存起来，settled 后直接调度；若先 resolve 再 then，回调仍需异步。用 queueMicrotask 统一调度，能保证「同步代码先于任何回调」这条规范语义。

「reject 后仍能 resolve」的根因：状态没有锁定判断。resolve/reject 开头检查 pending。

「then 返回的对象应该是什么？」的正确答案是「一个新的 Promise」：新 Promise 让链可以继续，且每一环状态由上一环回调的返回值决定。

动手验证时，「进阶：用官方测试思路压测实现」对应的是：写 6 个断言覆盖状态锁定、异步调度、错误传播、thenable 展开、all 顺序、空数组。


## resolve 收到 thenable 要展开

A+ 规范里最容易被忽略的是 Promise Resolution Procedure：resolve 收到的值若带 then 方法，必须异步展开并防重入。真实引擎还处理了 thenable 的自我保护与循环引用，但核心不变——Promise 链是一棵由回调返回值动态决定的状态树。

「链式断在第二步」的根因：回调里没 return 内层 Promise。resolve(fn(...)) 要能展开 thenable。

「then 回调同步执行」的根因：没用 queueMicrotask / MutationObserver 调度。所有回调统一异步化。

关于「先把状态机写对」：类里保存 state / value / reason 与两组回调队列；resolve/reject 只在 pending 时生效。

**最小 A+ 实现与自检**

```js
class MyPromise {
  constructor(executor) {
    this.state = 'pending'; this.value = undefined
    this.onFulfilled = []; this.onRejected = []
    const resolve = (v) => {
      if (v instanceof MyPromise) return v.then(resolve, reject)
      if (this.state !== 'pending') return
      this.state = 'fulfilled'; this.value = v
      this.onFulfilled.forEach(fn => fn())
    }
    const reject = (r) => {
      if (this.state !== 'pending') return
      this.state = 'rejected'; this.value = r
      this.onRejected.forEach(fn => fn())
    }
    try { executor(resolve, reject) } catch (e) { reject(e) }
  }
  then(onOk, onErr) {
    const next = new MyPromise((resolve, reject) => {
      const run = (fn, fallback) => queueMicrotask(() => {
        if (typeof fn !== 'function') return fallback()
        try { resolve(fn(this.value)) } catch (e) { reject(e) }
      })
      if (this.state === 'fulfilled') run(onOk, () => resolve(this.value))
      else if (this.state === 'rejected') run(onErr, () => reject(this.value))
      else {
        this.onFulfilled.push(() => run(onOk, () => resolve(this.value)))
        this.onRejected.push(() => run(onErr, () => reject(this.value)))
      }
    })
    return next
  }
  catch(fn) { return this.then(undefined, fn) }
  static resolve(v) { return new MyPromise(r => r(v)) }
  static all(list) {
    return new MyPromise((resolve, reject) => {
      const out = []; let left = list.length
      if (!left) return resolve(out)
      list.forEach((p, i) => MyPromise.resolve(p).then(
        v => { out[i] = v; if (--left === 0) resolve(out) }, reject))
    })
  }
}

new MyPromise(r => r(1)).then(v => v + 1).then(console.log)
new MyPromise((_, j) => j(new Error('x'))).catch(e => e.message).then(console.log)
console.log('同步结束，回调应在之后打印')
MyPromise.all([MyPromise.resolve('A'), MyPromise.resolve('B')]).then(console.log)
```

<LineByLine title='逐行拆解 · 最小 A+ 实现与自检' code='class MyPromise {\n  constructor(executor) {\n    this.state = &#39;pending&#39;; this.value = undefined\n    this.onFulfilled = []; this.onRejected = []\n    const resolve = (v) =&gt; {\n      if (v instanceof MyPromise) return v.then(resolve, reject)\n      if (this.state !== &#39;pending&#39;) return\n      this.state = &#39;fulfilled&#39;; this.value = v\n      this.onFulfilled.forEach(fn =&gt; fn())\n    }\n    const reject = (r) =&gt; {\n      if (this.state !== &#39;pending&#39;) return\n      this.state = &#39;rejected&#39;; this.value = r\n      this.onRejected.forEach(fn =&gt; fn())\n    }\n    try { executor(resolve, reject) } catch (e) { reject(e) }\n  }\n  then(onOk, onErr) {\n    const next = new MyPromise((resolve, reject) =&gt; {\n      const run = (fn, fallback) =&gt; queueMicrotask(() =&gt; {\n        if (typeof fn !== &#39;function&#39;) return fallback()\n        try { resolve(fn(this.value)) } catch (e) { reject(e) }\n      })\n      if (this.state === &#39;fulfilled&#39;) run(onOk, () =&gt; resolve(this.value))\n      else if (this.state === &#39;rejected&#39;) run(onErr, () =&gt; reject(this.value))\n      else {\n        this.onFulfilled.push(() =&gt; run(onOk, () =&gt; resolve(this.value)))\n        this.onRejected.push(() =&gt; run(onErr, () =&gt; reject(this.value)))\n      }\n    })\n    return next\n  }\n  catch(fn) { return this.then(undefined, fn) }\n  static resolve(v) { return new MyPromise(r =&gt; r(v)) }\n  static all(list) {\n    return new MyPromise((resolve, reject) =&gt; {\n      const out = []; let left = list.length\n      if (!left) return resolve(out)\n      list.forEach((p, i) =&gt; MyPromise.resolve(p).then(\n        v =&gt; { out[i] = v; if (--left === 0) resolve(out) }, reject))\n    })\n  }\n}\n\nnew MyPromise(r =&gt; r(1)).then(v =&gt; v + 1).then(console.log)\nnew MyPromise((_, j) =&gt; j(new Error(&#39;x&#39;))).catch(e =&gt; e.message).then(console.log)\nconsole.log(&#39;同步结束，回调应在之后打印&#39;)\nMyPromise.all([MyPromise.resolve(&#39;A&#39;), MyPromise.resolve(&#39;B&#39;)]).then(console.log)' :notes='["定义 MyPromise 类，下面的方法都挂在它上面。","调用 constructor，完成这一行要做的动作。","给前面声明过的变量写入新值。","给前面声明过的变量写入新值。","定义 resolve，后面调用它完成这一讲要演示的动作。","判断条件，决定是否进入这个分支。","判断条件，决定是否进入这个分支。","给前面声明过的变量写入新值。","调用 this.onFulfilled.forEach，完成这一行要做的动作。","闭合上一段结构。","定义 reject，后面调用它完成这一讲要演示的动作。","判断条件，决定是否进入这个分支。","给前面声明过的变量写入新值。","调用 this.onRejected.forEach，完成这一行要做的动作。","闭合上一段结构。","调用 executor，完成这一行要做的动作。","闭合上一段结构。","调用 then，完成这一行要做的动作。","声明 next，保存后面步骤要用的值。","定义 run，后面调用它完成这一讲要演示的动作。","判断条件，决定是否进入这个分支。","调用 resolve，完成这一行要做的动作。","闭合上一段结构。","判断条件，决定是否进入这个分支。","判断条件，决定是否进入这个分支。","推进当前这一步的处理。","调用 this.onFulfilled.push，完成这一行要做的动作。","调用 this.onRejected.push，完成这一行要做的动作。","闭合上一段结构。","闭合上一段结构。","把 next 交回调用方。","闭合上一段结构。","捕获上一段抛出的异常。","调用 resolve，完成这一行要做的动作。","调用 all，完成这一行要做的动作。","把 new MyPromise((resolve, reje 交回调用方。","声明 out，保存后面步骤要用的值。","判断条件，决定是否进入这个分支。","调用 list.forEach，完成这一行要做的动作。","判断条件，决定是否进入这个分支。","闭合上一段结构。","闭合上一段结构。","闭合上一段结构。","空行，把前后两段逻辑分开。","把 结果 打印到终端，用来核对这一步是否符合预期。","把 结果 打印到终端，用来核对这一步是否符合预期。","把 &#39;同步结束，回调应在之后打印&#39;) 打印到终端，用来核对这一步是否符合预期。","把 结果 打印到终端，用来核对这一步是否符合预期。"]' />

<OutputBox title='最小 A+ 实现与自检 · 运行结果' output='同步结束，回调应在之后打印\n2\nx\n[ &#39;A&#39;, &#39;B&#39; ]' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 再补链式调度与错误传播

**再补链式与调度**

then 返回新 Promise；用 queueMicrotask 调度回调，把回调返回值交给 resolvePromise 决定下一环状态。catch / finally / 静态 resolve / reject / all 都只是基于 then 的语法糖。

关于「示例中「同步结束」这行会最先打印吗？」，先自己给出判断再往下看：所有 then 回调都通过 queueMicrotask 调度，同步代码一定先完成。

把六个自检用例接进 CI：状态锁定、thenable 展开、错误传播、异步调度、all 顺序、空数组边界。每次改实现都跑一遍，比手写一遍后目测可靠。

「进阶：用官方测试思路压测实现」要验证的是：写 6 个断言覆盖状态锁定、异步调度、错误传播、thenable 展开、all 顺序、空数组。动手时把 「用 assert 模块」、「异步用例要 await」 作为观察点。自检用例比功能堆砌更能暴露实现漏洞。

关于「再补链式与调度」：then 返回新 Promise；用 queueMicrotask 调度回调，把回调返回值交给 resolvePromise 决定下一环状态。


## 六个边界用例逐项过一遍

手写 Promise 的验收清单应当覆盖六个边界：多次 resolve 只生效一次、resolve 另一个 Promise 会跟随、then 回调抛错传给下一环、同步 resolve 后 then 仍异步、all 保持输入顺序、all 空数组立即 fulfilled。跑通 happy path 说明不了实现是否合格。

示例给出最小实现并用四组自检验证：同步 resolve 后 then 仍异步、链式传递、catch 恢复、all 的顺序与空数组边界。建议先删掉 queueMicrotask 跑一次，观察回调同步执行会怎样破坏语义。

真实引擎还处理 thenable 的自我保护与循环引用，生产里不要自己造轮子；但写过一遍之后，看 unhandledRejection、组合器失败语义会直观得多。实现是否合格要靠边界用例验证，而不是跑通 happy path，这也是后面所有工程实践的通用纪律。

验证调度语义可以删掉 queueMicrotask：观察 then 回调变成同步执行后，「同步代码结束」的输出位置如何变化。这一步能直观说明为什么规范强制异步。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| then 回调同步执行 | 没用 queueMicrotask / MutationObserver 调度 | 所有回调统一异步化 |
| 链式断在第二步 | 回调里没 return 内层 Promise | resolve(fn(...)) 要能展开 thenable |
| reject 后仍能 resolve | 状态没有锁定判断 | resolve/reject 开头检查 pending |


## 补 finally 与静态组合器

静态组合器都基于 then：all 用计数器与预分配数组保持顺序，race 用首次 settle 抢占，allSettled 把每个结果包装成状态对象，any 收集失败原因。catch/finally 也只是 then 的语法糖——finally 的回调返回值被忽略，但抛错会覆盖原结果。

「基础：补 finally 与静态 reject」要验证的是：给实现补上这两个方法，并验证 finally 不改变原结果、也不吞掉异常。动手时把 「finally 用 then 包装」、「回调返回值不改变链值」 作为观察点。finally 的回调返回值被忽略，但抛错会覆盖原结果。

把实现和上层能力连起来：allSettled/race/any 都基于 then，catch/finally 也是语法糖。手写一遍之后，看组合器的失败语义会有「原来如此」的连贯感。

把这层实现能力和工程连起来：读过 Resolution Procedure，才明白为什么 await 一个第三方 thenable 可能永远挂住；写过调度逻辑，才明白 unhandledRejection 为什么在轮次末尾判定。实现不是为了让生产用它，而是为了让上层语义不再靠猜。

<StepBox title='手写符合 A+ 的 Promise · 排查顺序' :steps='[{"title":"排查：then 回调同步执行","body":"根因：没用 queueMicrotask / MutationObserver 调度。修正：所有回调统一异步化。"},{"title":"排查：链式断在第二步","body":"根因：回调里没 return 内层 Promise。修正：resolve(fn(...)) 要能展开 thenable。"},{"title":"排查：reject 后仍能 resolve","body":"根因：状态没有锁定判断。修正：resolve/reject 开头检查 pending。"}]' startLabel='从第一步开始' />

<Exercise title='基础：补 finally 与静态 reject' task='给实现补上这两个方法，并验证 finally 不改变原结果、也不吞掉异常。' :hints='["finally 用 then 包装","回调返回值不改变链值"]' solution='finally(fn) { return this.then(\n  v =&gt; MyPromise.resolve(fn()).then(() =&gt; v),\n  e =&gt; MyPromise.resolve(fn()).then(() =&gt; { throw e })) }' explain='finally 的回调返回值被忽略，但抛错会覆盖原结果。' />

<Exercise title='进阶：用官方测试思路压测实现' task='写 6 个断言覆盖状态锁定、异步调度、错误传播、thenable 展开、all 顺序、空数组。' :hints='["用 assert 模块","异步用例要 await"]' solution='import assert from &#39;node:assert/strict&#39;\nconst p = new MyPromise(r =&gt; { r(1); r(2) })\nassert.equal(await p, undefined) // 需要用原生 Promise 包装' explain='自检用例比功能堆砌更能暴露实现漏洞。' />

<Predict no='015-1' q='示例中「同步结束」这行会最先打印吗？' :options='["会报错","不会，then 回调先","不确定","会"]' answer='3' output='会' explain='所有 then 回调都通过 queueMicrotask 调度，同步代码一定先完成。' />

<FillBlank no='015-2' tpl='then(onOk) { return new ___(...) }' :answers='["MyPromise"]' hint='让链式调用的每一环都返回新的 Promise。' explain='返回同一个实例会让多个 then 共享状态，无法表达「每一环有自己的结果」。' />

<Quiz no='015-3' q='then 返回的对象应该是什么？' :options='["一个新的 Promise","原 Promise 本身","undefined","回调的返回值"]' answer='0' explain='新 Promise 让链可以继续，且每一环状态由上一环回调的返回值决定。' />

<Quiz no='015-4' q='resolve 收到另一个 Promise 时应该？' :options='["直接把它当普通值","跟随其状态与结果","抛 TypeError","忽略"]' answer='1' explain='这就是 Promise Resolution Procedure，是链式组合能成立的关键。' />


## 实现是否合格由边界用例说了算

本讲的核心结论：Promise 核心 = 状态锁定 + 回调异步调度 + then 返回新 Promise；resolve 必须展开 thenable，否则链式组合失效；catch/finally/all 都是基于 then 的组合；实现是否合格要靠边界用例，而不是跑通 happy path。

语言地基到这里收束。从下一讲开始进入 Node.js 本体：先看整体架构，再逐层拆模块与包。

收束时把这一讲和第 12 讲对照：一个是从使用者角度理解状态机，一个是从实现者角度验证边界。两讲合起来，Promise 的语义与实现都不再是黑盒。

<KnowledgeCard title='第 015 讲 · 一页纸速记' :points='["Promise 核心 = 状态锁定 + 回调异步调度 + then 返回新 Promise","resolve 必须展开 thenable，否则链式组合失效","catch/finally/all 都是基于 then 的组合","实现是否合格要靠边界用例，而不是跑通 happy path"]' :pitfalls='["then 回调同步执行","链式断在第二步","reject 后仍能 resolve"]' summary='语言地基到这里收束。从下一讲开始进入 Node.js 本体：先看整体架构，再逐层拆模块与包。' />


<CheckList id='LESSON-015' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「Promise 核心 = 状态锁定 + 回调异步调度 + then 返回新 Promise」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/015-capstone.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：补 finally 与静态 reject」：给实现补上这两个方法，并验证 finally 不改变原结果、也不吞掉异常。","遇到「then 回调同步执行」时，能说出原因并给出修正：所有回调统一异步化"]' />

---

配套示例：`examples/lessons/015-capstone.mjs`，运行 `node examples/lessons/015-capstone.mjs` 即可复现本讲主示例。

[上一讲](/basics/errors) · [返回课程总目录](/guide/curriculum) · [下一讲](/runtime/architecture)
