---
title: 测试体系深潜
description: Mocha/FIRST、node:test、Artillery 压测、契约测试与覆盖率有效性
---

# 测试体系深潜

测试的价值不在覆盖率数字，而在于它能否在改动之后给出可信的失败信号。这里把用例组织、替身隔离、压测基线与有效性评估放在一起看。

<Callout type='idea' title='专题与主线的关系' text='本专题把主线里 5 讲的相关知识收束到一处，便于按问题查；每节都给出回到主线的链接，不会脱节。' />

## 对应的主线讲次

| 讲次 | 主题 | 难度 | 在这里补什么 |
| --- | --- | --- | --- |
| 066 | [node:test 与单元测试的组织方式](/engineering/node-test) | 基础 | 测试框架本质上是「收集用例 → 逐个隔离执行 → 汇总 TAP 结果」。异步用例必须把 Promise 交回框架，否则断… |
| 067 | [测试替身：时间、网络、随机与模块替换](/engineering/mock) | 进阶 | 测试的可重复性来自「控制输入」。依赖注入把不确定性收敛到函数参数上，比事后打补丁更稳定，也更贴合分层设计：领域层不碰… |
| 068 | [覆盖率、变异测试与测试有效性](/engineering/coverage) | 进阶 | 覆盖率是「测试到达了哪里」，变异得分是「测试能否发现变化」。前者是必要条件不是充分条件。把预算投在核心领域逻辑的边界值… |
| 069 | [基准测试、性能回归与 Artillery 压测](/engineering/benchmark) | 进阶 | V8 会做常量折叠、死代码消除与内联，因此基准必须使用结果并预热到稳定态。宏压测则受事件循环延迟、连接池与 GC 影响… |
| 071 | [阶段综合：把脚本重构成可发布的包](/engineering/capstone) | 高阶 | 重构的目标不是文件变多，而是「变化被隔离」：改数据库不影响业务规则，改输出格式不影响领域层，改配置不影响测试。判断分层是… |

## 关键要点深潜

### 1. node:test 与单元测试的组织方式

测试框架本质上是「收集用例 → 逐个隔离执行 → 汇总 TAP 结果」。异步用例必须把 Promise 交回框架，否则断言发生在用例结束后，失败被吞掉或误报成功——这是 Node 测试里最隐蔽的错误之一。

这一点的完整推导、可运行示例与边界条件见[第 066 讲](/engineering/node-test)。

### 2. 时间、网络、随机与模块替换

测试的可重复性来自「控制输入」。依赖注入把不确定性收敛到函数参数上，比事后打补丁更稳定，也更贴合分层设计：领域层不碰 IO，本来就不需要 mock 数据库。

这一点的完整推导、可运行示例与边界条件见[第 067 讲](/engineering/mock)。

### 3. 覆盖率、变异测试与测试有效性

覆盖率是「测试到达了哪里」，变异得分是「测试能否发现变化」。前者是必要条件不是充分条件。把预算投在核心领域逻辑的边界值与错误路径上，通常比把配置文件的覆盖率从 85% 推到 100% 更有收益。

这一点的完整推导、可运行示例与边界条件见[第 068 讲](/engineering/coverage)。

### 4. 基准测试、性能回归与 Artillery 压测

V8 会做常量折叠、死代码消除与内联，因此基准必须使用结果并预热到稳定态。宏压测则受事件循环延迟、连接池与 GC 影响，长尾比平均值更能反映真实体验。两者回答的是不同问题，不能互相替代。

这一点的完整推导、可运行示例与边界条件见[第 069 讲](/engineering/benchmark)。

### 5. 把脚本重构成可发布的包

重构的目标不是文件变多，而是「变化被隔离」：改数据库不影响业务规则，改输出格式不影响领域层，改配置不影响测试。判断分层是否成功，只要看新增一个需求时需要动几个文件。

这一点的完整推导、可运行示例与边界条件见[第 071 讲](/engineering/capstone)。

## 一个可以直接跑的最小示例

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

<OutputBox title='运行结果' output='运行：node --test examples/lessons/066-node-test.mjs\n（node --test 会输出 4 个通过用例的 TAP 结果）' note='示例只用 Node 内置模块，完整文件见配套示例代码索引。' />

## 常见误区汇总

| 现象 | 原因 | 修正 |
| --- | --- | --- |
| 异步用例忘记 await | 用例提前通过，断言结果被忽略 | async 函数里 await 所有断言 |
| 用例依赖执行顺序 | 并行/乱序时偶发失败 | beforeEach 重建夹具 |
| 测试里真的 sleep 一秒 | 慢且受调度影响 | 用 `mock.timers` 推进虚拟时间 |
| 事后替换 ESM 导出 | 绑定已确定，通常不生效 | 提前抽象注入点或用 `mock.module` |
| 把覆盖率当质量目标 | 为凑数字写无断言用例 | 关注关键分支与变异得分 |
| 忽略错误分支覆盖 | 线上异常路径全是盲区 | 为失败路径写用例 |
| 基准结果不累加输出 | JIT 可能把整段计算优化掉 | 把结果写进 sink 并最终使用 |
| 只跑一次就下结论 | 噪声与 GC 影响大 | 多轮取中位数 |
| 一次性全部重写 | 无法逐步对照行为，容易引入回归 | 每抽一层就跑一次对照 |
| 领域层保留 `console.log` | 测试输出被污染、逻辑难复用 | 输出交给入口层 |

## 自检与检测

<CheckList id='TOPIC-testing-deep' title='测试体系深潜 · 自检' :items='["能说清本专题覆盖的攻击面 / 机制边界，而不只是记住几个工具名","能在自己的项目里复现最小示例并解释输出","能把自检项对应到具体的配置或代码位置"]' />

<Quiz no='T-testing-deep-1' q='node:test 里异步用例必须？' :options='["用回调","用 done 参数","加 timeout","返回或 await Promise"]' answer='3' explain='否则框架无法知道何时结束，断言可能落在使用例之外。' />

<ConceptDiagram type='flow4' title='测试体系深潜 · 四个关键点' labels='用例组织|替身与隔离|压测基线|有效性评估' caption='测试能给出可信的失败信号，才算真的有用' />

[返回专题导览](/topics/) · [返回课程总目录](/guide/curriculum)
