---
title: 第 067 讲 测试替身：时间、网络、随机与模块替换
description: 能把外部不确定性隔离在测试边界之外；工程化、TypeScript 与测试 · 进阶 · 约 50 分钟
---

# 第 067 讲 · 测试替身：时间、网络、随机与模块替换

单元测试之所以不稳定，大多不是逻辑错，而是时间、网络、随机与全局状态在捣乱。这一讲用 `node:test` 的 mock 能力与依赖注入，把这些不确定性挡在测试边界之外。

<StageHeader stage='工程化、TypeScript 与测试' level='进阶' time='50 分钟' goal='能把外部不确定性隔离在测试边界之外' prereq='第 066 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/067-mock.mjs`，在仓库根目录执行 `node examples/lessons/067-mock.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 测试不稳定多半来自外部不确定性

单元测试之所以不稳定，大多不是逻辑错，而是时间、网络、随机与全局状态在捣乱。把它们挡在测试边界之外，用例才确定。

为什么用了 setTimeout 的测试偶尔失败？为什么真实调用一次 API 的测试在 CI 里挂？为什么 mock 一个已经 import 过的模块有时不生效？

测试的可重复性来自「控制输入」。依赖注入把不确定性收敛到函数参数上，比事后打补丁更稳定，也更贴合分层设计：领域层不碰 IO，本来就不需要 mock 数据库。

**用注入与 `mock.timers` 写稳定测试**

```js
import test, { mock } from 'node:test'
import assert from 'node:assert/strict'

// 把时钟与下游作为注入点，测试里给可控实现
function createService({ now = () => Date.now(), fetchUser = async () => ({ id: 1 }) } = {}) {
  return {
    async describe(id) {
      const user = await fetchUser(id)
      return { ...user, at: now() }
    },
  }
}

test('时间与下游都被替换，结果稳定', async () => {
  const svc = createService({ now: () => 1000, fetchUser: async id => ({ id, name: 'Ada' }) })
  assert.deepEqual(await svc.describe(7), { id: 7, name: 'Ada', at: 1000 })
})

test('mock.timers 推进虚拟时间，不用真的等待', () => {
  mock.timers.enable({ apis: ['setTimeout'] })
  let fired = false
  setTimeout(() => { fired = true }, 60_000)
  mock.timers.tick(60_000)
  assert.equal(fired, true)
  mock.timers.reset()
})
console.log('运行：node --test examples/lessons/067-mock.mjs')
```

<OutputBox title='用注入与 mock.timers 写稳定测试 · 运行结果' output='运行：node --test examples/lessons/067-mock.mjs\n（以下省略 TAP 明细；两个用例通过，第二个不需要真的等 60 秒）' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 时间、网络、随机、全局状态

「不确定性来源」按「来源」划分：时间 对应 注入 `now()` / `mock.timers`；网络 对应 注入 fetch 函数；随机 对应 注入随机源或固定种子。后面几项同样落在这套划分里：全局状态 对应 beforeEach 重建。最后一列「注意」依次是 用完 reset；不要打真实服务；断言范围而非具体值；避免顺序依赖。

外部不确定性有四类：时间（定时器与日期）、网络（HTTP 与 DNS）、随机（`Math.random` 与 id）、全局状态（模块变量与单例）。它们让用例在不同运行里表现不同，排查成本远高于逻辑错误。

`node:test` 的 `mock.method` 适合替换对象方法并记录调用次数与参数；`mock.timers` 用虚拟时间推进，让 60 秒的定时器在毫秒内跑完。两者用完必须 reset，否则会污染后续用例。

验证虚拟时间：含 60 秒 setTimeout 的用例用 `mock.timers.tick` 跑完，确认耗时接近零且 reset 后不污染后续用例。

动手验证时，「基础：注入随机源」对应的是：给一个生成订单号的函数注入随机源，写出可重复断言的测试。

**不确定性来源**

| 来源 | 替身方案 | 注意 |
| --- | --- | --- |
| 时间 | 注入 `now()` / `mock.timers` | 用完 reset |
| 网络 | 注入 fetch 函数 | 不要打真实服务 |
| 随机 | 注入随机源或固定种子 | 断言范围而非具体值 |
| 全局状态 | beforeEach 重建 | 避免顺序依赖 |


## 依赖注入比事后打补丁可靠

ESM 绑定在解析阶段确定，事后替换模块导出往往不生效，所以依赖注入比打补丁可靠。`mock.method` 适合替换对象方法，`mock.timers` 用虚拟时间推进，用完要 reset。

「为什么推荐依赖注入而不是全局替换？」的正确答案是「绑定在解析期确定，注入更稳定且贴合分层」：ESM 的活绑定让「事后打补丁」很难可靠工作。

要替换模块本身时用 `mock.module`（实验性）或提前设计注入点。ESM 的活绑定与静态解析让「import 之后再打补丁」很难可靠工作，这也是分层设计的另一个收益：领域层不碰 IO，本就不需要 mock 数据库。

「事后替换 ESM 导出」的根因：绑定已确定，通常不生效。提前抽象注入点或用 `mock.module`。


## ESM 绑定在解析期就定了

依赖注入把不确定性收敛到函数参数：now = () =&gt; `Date.now()`、fetchUser = async () =&gt; ...、rand = `Math.random`。测试里传可控实现，生产里传真实实现。比事后用 mock 替换模块导出可靠得多，尤其 ESM 绑定在解析期就确定了。

**mock 的时机问题**

ESM 绑定在模块解析阶段确定，事后替换模块导出往往不生效。`node:test` 的 `mock.method` 适合替换对象方法；要替换模块本身需使用 `mock.module`（实验性）或提前抽象成注入点。定时器可用 `mock.timers` 推进虚拟时间。

「进阶：spy 记录调用」要验证的是：用 `mock.method` 包住一个仓库对象的方法，断言它被调用的次数与参数。动手时把 「用 `mock.method`(obj, 'fn')」、「断言 `mock.mock.calls`」 作为观察点。spy 验证的是交互契约，适合应用层的编排测试。

把注入点与 ESM 连起来：绑定在解析期确定，事后替换导出常不生效，所以先设计参数注入。

把时钟、随机源、HTTP 客户端作为参数传进去，测试里给可控实现；mock 之后必须 reset，否则污染后续用例。领域层本就不碰 IO，也就不需要 mock 数据库。


## mock.timers 用虚拟时间替代等待

「测试里真的 sleep 一秒」的根因：慢且受调度影响。用 `mock.timers` 推进虚拟时间。

「`mock.timers.tick`(60000) 的作用是？」的正确答案是「把虚拟时间推进 60 秒并触发到期定时器」：它让涉及时间的测试瞬间完成且完全确定。

本讲的核心结论：测试不稳定的根源是时间/网络/随机/全局状态；依赖注入比事后替换模块导出可靠，尤其 ESM；`mock.timers` 用虚拟时间替代真实等待；mock 后必须 reset，避免污染后续用例。


## mock 之后必须 reset

填空处要补的是 `enable`。启用虚拟定时器。测试结束后必须 reset，否则后续用例仍处在虚拟时间环境里。

「mock 后不 reset」的根因：污染后续用例。afterEach 里统一 reset。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 测试里真的 sleep 一秒 | 慢且受调度影响 | 用 `mock.timers` 推进虚拟时间 |
| 事后替换 ESM 导出 | 绑定已确定，通常不生效 | 提前抽象注入点或用 `mock.module` |
| mock 后不 reset | 污染后续用例 | afterEach 里统一 reset |


## 注入随机源并写确定性断言

**四类替身与注入**

stub 固定返回值、spy 记录调用、fake 提供简化实现、mock 兼具断言能力。最可靠的做法是依赖注入：把时钟、随机源、HTTP 客户端作为参数传进去，测试里传可控实现，而不是替换全局。

验证隔离的实验：给生成订单号的函数注入固定随机源，写确定性断言；再把一个含 60 秒 setTimeout 的用例用 `mock.timers` 跑完并确认耗时接近零。两项分别覆盖确定性与速度。

关于「示例中第二个测试会真的等待 60 秒吗？」，先自己给出判断再往下看：`mock.timers` 接管了 setTimeout，测试在毫秒内结束。

动手验证时，「进阶：spy 记录调用」对应的是：用 `mock.method` 包住一个仓库对象的方法，断言它被调用的次数与参数。

**在本机复现这一讲**



```bash

node examples/lessons/067-mock.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/067-mock.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：注入随机源' task='给一个生成订单号的函数注入随机源，写出可重复断言的测试。' :hints='["固定种子","断言格式而非具体随机值"]' solution='function makeId(rand = Math.random) { return &#39;O-&#39; + Math.floor(rand() * 1e6) }' explain='把随机变成参数，测试立刻从「碰运气」变成确定性。' />

<Exercise title='进阶：spy 记录调用' task='用 mock.method 包住一个仓库对象的方法，断言它被调用的次数与参数。' :hints='["用 mock.method(obj, &#39;fn&#39;)","断言 mock.mock.calls"]' solution='const m = mock.method(repo, &#39;save&#39;, async () =&gt; &#39;ok&#39;)' explain='spy 验证的是交互契约，适合应用层的编排测试。' />

<Predict no='067-1' q='示例中第二个测试会真的等待 60 秒吗？' :options='["会","会超时","取决于机器","不会，虚拟时间被 tick 推进"]' answer='3' output='不会，虚拟时间被 tick 推进' explain='mock.timers 接管了 setTimeout，测试在毫秒内结束。' />

<FillBlank no='067-2' tpl='mock.timers.___({ apis: [&#39;setTimeout&#39;] })' :answers='["enable"]' hint='启用虚拟定时器。' explain='测试结束后必须 reset，否则后续用例仍处在虚拟时间环境里。' />

<Quiz no='067-3' q='为什么推荐依赖注入而不是全局替换？' :options='["绑定在解析期确定，注入更稳定且贴合分层","代码更短","速度更快","Node 强制要求"]' answer='0' explain='ESM 的活绑定让「事后打补丁」很难可靠工作。' />

<Quiz no='067-4' q='mock.timers.tick(60000) 的作用是？' :options='["等待 60 秒","把虚拟时间推进 60 秒并触发到期定时器","重置时钟","暂停定时器"]' answer='1' explain='它让涉及时间的测试瞬间完成且完全确定。' />


## 控制输入，测试才从碰运气变成确定

「基础：注入随机源」要验证的是：给一个生成订单号的函数注入随机源，写出可重复断言的测试。动手时把 「固定种子」、「断言格式而非具体随机值」 作为观察点。把随机变成参数，测试立刻从「碰运气」变成确定性。

收束时把这一讲与第 66 讲隔离、第 69 讲基准连起来：确定性是可重复测试与可靠基准的共同前提。

把 spy 与契约连起来：`mock.method` 记录调用次数与参数，适合验证应用层的编排是否正确。

关于「四类替身与注入」：stub 固定返回值、spy 记录调用、fake 提供简化实现、mock 兼具断言能力。

<KnowledgeCard title='第 067 讲 · 一页纸速记' :points='["测试不稳定的根源是时间/网络/随机/全局状态","依赖注入比事后替换模块导出可靠，尤其 ESM","mock.timers 用虚拟时间替代真实等待","mock 后必须 reset，避免污染后续用例"]' :pitfalls='["测试里真的 sleep 一秒","事后替换 ESM 导出","mock 后不 reset"]' summary='测试稳定了，下一讲回答更难的问题：覆盖率数字到底说明什么。' />


<CheckList id='LESSON-067' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「测试不稳定的根源是时间/网络/随机/全局状态」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/067-mock.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：注入随机源」：给一个生成订单号的函数注入随机源，写出可重复断言的测试。","遇到「测试里真的 sleep 一秒」时，能说出原因并给出修正：用 mock.timers 推进虚拟时间"]' />

---

配套示例：`examples/lessons/067-mock.mjs`，运行 `node examples/lessons/067-mock.mjs` 即可复现本讲主示例。

[上一讲](/engineering/node-test) · [返回课程总目录](/guide/curriculum) · [下一讲](/engineering/coverage)
