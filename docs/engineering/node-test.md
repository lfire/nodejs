---
title: 第 066 讲 node:test 与单元测试的组织方式
description: 能用内置测试框架写出可重复的用例；工程化、TypeScript 与测试 · 基础 · 约 50 分钟
---

# 第 066 讲 · node:test 与单元测试的组织方式

Node 20 起内置测试框架趋于稳定，不装依赖就能写单测、子测试、mock 与覆盖率。这一讲把用例组织、断言、异步测试与 hooks 讲清，让测试成为默认动作而不是额外工程。

<StageHeader stage='工程化、TypeScript 与测试' level='基础' time='50 分钟' goal='能用内置测试框架写出可重复的用例' prereq='第 062 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/066-node-test.mjs`，在仓库根目录执行 `node examples/lessons/066-node-test.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 异步用例忘记 await 会假通过

为什么测试里忘记 await 会通过？为什么用例之间共享状态会导致偶发失败？为什么 describe/it 的嵌套能表达前置与清理？

test/describe 组织用例，before/after 系列管理夹具，异步用例必须返回或 await Promise，否则断言发生在用例结束后被误判通过。断言用 `node:assert/strict`，语义明确且不会因隐式转换假通过。

断言选 `node:assert/strict`：strictEqual、deepStrictEqual、throws、rejects、match 各自语义明确，不会因隐式转换假通过。用 looseEqual 或直接比较引用，容易写出「永远为真」的用例。

**用 `node:test` 写一组可重复用例**

```js
import test, { describe, it, beforeEach } from 'node:test'
import assert from 'node:assert/strict'

function parsePort(raw) {
  const n = Number(raw)
  if (!Number.isInteger(n) || n < 1 || n > 65535) throw new RangeError('bad port')
  return n
}

describe('parsePort', () => {
  let calls
  beforeEach(() => { calls = 0 })
  it('接受合法端口', () => {
    calls++
    assert.equal(parsePort('3000'), 3000)
    assert.equal(calls, 1)
  })
  it('拒绝 0、负数与越界', () => {
    for (const bad of ['0', '-1', '70000']) assert.throws(() => parsePort(bad), RangeError)
  })
  it('拒绝非整数与空值', () => {
    for (const bad of ['3.5', '', 'abc']) assert.throws(() => parsePort(bad), RangeError)
  })
  it('异步分支也要被 await', async () => {
    await assert.rejects(async () => { throw new Error('x') }, /x/)
  })
})
console.log('运行：node --test examples/lessons/066-node-test.mjs')
```

<OutputBox title='用 node:test 写一组可重复用例 · 运行结果' output='运行：node --test examples/lessons/066-node-test.mjs\n（node --test 会输出 4 个通过用例的 TAP 结果）' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## test / describe / hooks 的组织方式

`node:test` 的用例收集、隔离执行与 TAP 输出是三层独立能力。test/it 定义用例，describe 分组，before/after/beforeEach/afterEach 管理夹具；异步用例必须返回或 await Promise，否则断言发生在用例结束后被误判通过。

「断言选择」按「断言」划分：strictEqual 对应 原始值相等；deepStrictEqual 对应 对象/数组结构；throws / rejects 对应 异常与 Promise 拒绝。后面几项同样落在这套划分里：match 对应 正则匹配字符串。最后一列「避免」依次是 用 == 的 looseEqual；只比引用；catch 里不断言；手写 includes 拼接。

填空处要补的是 `assert`。使用严格模式的断言模块。strict 版本避免隐式转换带来的假通过，是测试里的默认选择。

验证断言选择：strictEqual 与 looseEqual 对 '1' 与 1 的差别，说明为什么统一用 assert/strict。

本讲的核心结论：`node:test` 自带 test/describe/hooks，Node 20+ 无需额外依赖；异步用例必须返回或 await Promise；beforeEach 重建夹具，用例之间不共享状态；断言用 assert/strict，测试名描述行为而非实现。

**断言选择**

| 断言 | 适用 | 避免 |
| --- | --- | --- |
| strictEqual | 原始值相等 | 用 == 的 looseEqual |
| deepStrictEqual | 对象/数组结构 | 只比引用 |
| throws / rejects | 异常与 Promise 拒绝 | catch 里不断言 |
| match | 正则匹配字符串 | 手写 includes 拼接 |


### beforeEach 重建独立夹具

**用例结构**

test/it 定义一个用例，describe 分组；before/after/beforeEach/afterEach 管理夹具。异步用例必须返回或 await Promise，否则框架认为已通过。断言用 `node:assert/strict`，优先选语义明确的 strictEqual、deepStrictEqual、rejects。


### 可重复与隔离


每个用例自己准备数据、自己清理；避免依赖执行顺序与真实时间/网络。测试名描述行为而不是实现细节，这样重构实现时用例不需要跟着改。

Node 20 起内置测试框架趋于稳定，不装依赖就能写单测。用例的价值在可重复，而可重复来自隔离。

每个用例自己准备数据、自己清理，不依赖执行顺序。测试名描述外部可观察行为而不是实现细节，这样重构时用例不用跟着改。


## 框架靠返回的 Promise 判断结束

测试框架本质上是「收集用例 → 逐个隔离执行 → 汇总 TAP 结果」。异步用例必须把 Promise 交回框架，否则断言发生在用例结束后，失败被吞掉或误报成功——这是 Node 测试里最隐蔽的错误之一。

框架靠返回的 Promise 判断用例结束，所以 async 函数里所有断言都要 await，包括 `assert.rejects`。漏 await 的失败可能被吞掉，或者在用例已结束后才抛出，表现成随机失败。

「`node:test` 里异步用例必须？」的正确答案是「返回或 await Promise」：否则框架无法知道何时结束，断言可能落在使用例之外。

关于「`assert.throws`(() =&gt; `parsePort('0')`, RangeError) 会？」，先自己给出判断再往下看：parsePort 对 0 抛 RangeError，断言期望该类型，因此通过。

把 TAP 输出与 CI 连起来：框架靠返回的 Promise 判断用例结束，异步用例漏 await 会随机通过或随机失败。


## 测试名描述行为而不是实现

隔离是可重复性的前提：每个用例自己准备数据、自己清理，不依赖执行顺序，也不共享外部时间/网络/随机。测试名描述外部可观察行为而不是实现细节，重构时用例不用跟着改。

「测试名写实现细节」的根因：重构就要改测试。描述外部可观察行为。

「用例依赖执行顺序」的根因：并行/乱序时偶发失败。beforeEach 重建夹具。

「异步用例忘记 await」的根因：用例提前通过，断言结果被忽略。async 函数里 await 所有断言。

动手验证时，「基础：补边界用例」对应的是：给 parsePort 增加 NaN、Infinity、空格字符串与前后端端口边界的用例。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 异步用例忘记 await | 用例提前通过，断言结果被忽略 | async 函数里 await 所有断言 |
| 用例依赖执行顺序 | 并行/乱序时偶发失败 | beforeEach 重建夹具 |
| 测试名写实现细节 | 重构就要改测试 | 描述外部可观察行为 |


## 给边界值补一组可重复用例

把测试接进工程：node --test 直接跑，--experimental-test-coverage 看覆盖，配合 pre-commit 与 CI 的 check 命令。先给核心领域逻辑写边界用例，再逐步覆盖应用层编排，比一开始追求高数字更有价值。

「基础：补边界用例」要验证的是：给 parsePort 增加 NaN、Infinity、空格字符串与前后端端口边界的用例。动手时把 「用 `assert.throws` 指定错误类型」、「覆盖 1 与 65535」 作为观察点。边界值比正常值更能暴露校验漏洞；空白字符串会被 Number 隐式转换，严格校验必须在转换前检查原始输入。

「进阶：测异步函数」要验证的是：为带重试的函数写用例，验证成功、可重试失败、不可重试失败三条路径。动手时把 「用 `assert.rejects`」、「控制重试次数避免慢」 作为观察点。异步断言必须 await，否则 TAP 结果不可信。

动手验证时，「进阶：测异步函数」对应的是：为带重试的函数写用例，验证成功、可重试失败、不可重试失败三条路径。

**在本机复现这一讲**



```bash

node examples/lessons/066-node-test.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/066-node-test.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：补边界用例' task='给 parsePort 增加 NaN、Infinity、空格字符串与前后端端口边界的用例。' :hints='["用 assert.throws 指定错误类型","覆盖 1 与 65535"]' solution='assert.equal(parsePort(&#39;65535&#39;), 65535)\nassert.equal(parsePort(&#39; 3000 &#39;), 3000)  // Number 会吞掉首尾空白' explain='边界值比正常值更能暴露校验漏洞；空白字符串会被 Number 隐式转换，严格校验必须在转换前检查原始输入。' />

<Exercise title='进阶：测异步函数' task='为带重试的函数写用例，验证成功、可重试失败、不可重试失败三条路径。' :hints='["用 assert.rejects","控制重试次数避免慢"]' solution='await assert.rejects(() =&gt; retry(fn, 2), /timeout/)' explain='异步断言必须 await，否则 TAP 结果不可信。' />

<Predict no='066-1' q='assert.throws(() =&gt; parsePort(&#39;0&#39;), RangeError) 会？' :options='["通过，因为抛了 RangeError","失败，因为不该抛","报语法错","跳过"]' answer='0' output='通过，因为抛了 RangeError' explain='parsePort 对 0 抛 RangeError，断言期望该类型，因此通过。' />

<FillBlank no='066-2' tpl='import assert from &#39;node:___/strict&#39;' :answers='["assert"]' hint='使用严格模式的断言模块。' explain='strict 版本避免隐式转换带来的假通过，是测试里的默认选择。' />

<Quiz no='066-3' q='node:test 里异步用例必须？' :options='["用回调","返回或 await Promise","加 timeout","用 done 参数"]' answer='1' explain='否则框架无法知道何时结束，断言可能落在使用例之外。' />

<Quiz no='066-4' q='beforeEach 的主要作用是？' :options='["加速测试","汇总结果","为每个用例重建独立夹具","生成覆盖率"]' answer='2' explain='隔离是可重复性的前提。' />


## 隔离是可重复性的前提

可重复性不是「多跑几次结果一样」，而是「用例之间不共享任何可变状态」。beforeEach 里重建夹具、每个用例自己注册并清理监听器、临时文件用随机目录并在 afterEach 删除，这三件事保证顺序变化时结果不变。验证方法很直接：用 --test-shuffle 或随机顺序跑同一套测试，若某次失败，几乎一定是某个用例依赖了前一个用例留下的状态。并行执行会把这类隐藏依赖放大成偶发失败，所以隔离做得对不对，要在开启并发之后才算验收通过。

「beforeEach 的主要作用是？」的正确答案是「为每个用例重建独立夹具」：隔离是可重复性的前提。

收束时把这一讲与第 67 讲替身、第 68 讲覆盖率连起来：组织、隔离、有效性是测试质量的三个不同维度。

把夹具与顺序连起来：beforeEach 重建状态，用例之间不共享数据，并行执行时结果才稳定。

关于「用例结构」：test/it 定义一个用例，describe 分组；before/after/beforeEach/afterEach 管理夹具。

<KnowledgeCard title='第 066 讲 · 一页纸速记' :points='["node:test 自带 test/describe/hooks，Node 20+ 无需额外依赖","异步用例必须返回或 await Promise","beforeEach 重建夹具，用例之间不共享状态","断言用 assert/strict，测试名描述行为而非实现"]' :pitfalls='["异步用例忘记 await","用例依赖执行顺序","测试名写实现细节"]' summary='会写用例了，下一讲把外部不确定性隔离掉：测试替身。' />


<CheckList id='LESSON-066' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「node:test 自带 test/describe/hooks，Node 20+ 无需额外依赖」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/066-node-test.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：补边界用例」：给 parsePort 增加 NaN、Infinity、空格字符串与前后端端口边界的用例。","遇到「异步用例忘记 await」时，能说出原因并给出修正：async 函数里 await 所有断言"]' />

---

配套示例：`examples/lessons/066-node-test.mjs`，运行 `node examples/lessons/066-node-test.mjs` 即可复现本讲主示例。

[上一讲](/engineering/lint-format) · [返回课程总目录](/guide/curriculum) · [下一讲](/engineering/mock)
