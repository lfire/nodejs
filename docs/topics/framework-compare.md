---
title: 五大框架对照重构
description: Express/Koa/Egg/Nest/Fastify 的中间件模型、依赖注入与同一业务的四种写法
---

# 五大框架对照重构

同一个业务用五种框架各写一遍，比读五份文档更能看清设计哲学：中间件模型、上下文封装、schema 序列化、依赖注入与约定式目录各自解决了什么。

<Callout type='idea' title='专题与主线的关系' text='本专题把主线里 6 讲的相关知识收束到一处，便于按问题查；每节都给出回到主线的链接，不会脱节。' />

## 对应的主线讲次

| 讲次 | 主题 | 难度 | 在这里补什么 |
| --- | --- | --- | --- |
| 074 | [Express：中间件链与路由分层](/web/express) | 基础 | Express 的中间件模型本质是「一个按序执行的函数数组 + 显式移交控制权」。错误处理之所以要四参数签名，是为了让框… |
| 075 | [Koa 洋葱模型与 Context 设计](/web/koa) | 进阶 | 洋葱模型能成立，是因为 `next()` 返回的是一个 Promise，代表「内层所有中间件完成」。外层 await 它，就… |
| 076 | [Fastify：schema、钩子与序列化性能](/web/fastify) | 进阶 | 通用 `JSON.stringify` 需要遍历对象、逐个判断类型；已知输出形状时，序列化器可以提前生成一段只处理固定字段… |
| 077 | [Nest：模块、依赖注入与装饰器](/web/nest) | 进阶 | DI 的本质是把「构造依赖」从调用方移到容器：调用方只声明需要什么，容器决定给哪个实现。由此带来两个收益——测试可替换实… |
| 078 | [Egg 约定式与 Hono 边缘运行时](/web/egg-hono) | 进阶 | 框架的差异往往来自目标运行时：Egg 假定有完整的 Node 进程与文件系统，才能做约定式加载与插件；Hono 假定只有… |
| 131 | [实战六：Koa / Egg / Nest 三框架重构对照](/projects/framework-migration) | 高阶 | 三次迁移能复用同一套 service，正说明第 062 讲的分层在起作用：HTTP 适配层是可替换的，业务规则不是。选型… |

## 关键要点深潜

### 1. 中间件链与路由分层

Express 的中间件模型本质是「一个按序执行的函数数组 + 显式移交控制权」。错误处理之所以要四参数签名，是为了让框架能在 `next(err)` 时区分「继续正常流程」与「跳到错误分支」。

这一点的完整推导、可运行示例与边界条件见[第 074 讲](/web/express)。

### 2. Koa 洋葱模型与 Context 设计

洋葱模型能成立，是因为 `next()` 返回的是一个 Promise，代表「内层所有中间件完成」。外层 await 它，就自然获得了响应阶段的执行位置；这也让「计时」「加头」「catch 错误」这类横切关注点可以写成一层而不是两段。

这一点的完整推导、可运行示例与边界条件见[第 075 讲](/web/koa)。

### 3. schema、钩子与序列化性能

通用 `JSON.stringify` 需要遍历对象、逐个判断类型；已知输出形状时，序列化器可以提前生成一段只处理固定字段的代码。这类优化的前提是「契约先行」——用 schema 把不确定性挡在边界外，才换来热路径上的确定性。

这一点的完整推导、可运行示例与边界条件见[第 076 讲](/web/fastify)。

### 4. 模块、依赖注入与装饰器

DI 的本质是把「构造依赖」从调用方移到容器：调用方只声明需要什么，容器决定给哪个实现。由此带来两个收益——测试可替换实现、模块可显式声明边界；代价是多了一层间接，调试时要能读懂容器的解析路径。

这一点的完整推导、可运行示例与边界条件见[第 077 讲](/web/nest)。

### 5. Egg 约定式与 Hono 边缘运行时

框架的差异往往来自目标运行时：Egg 假定有完整的 Node 进程与文件系统，才能做约定式加载与插件；Hono 假定只有 Web 标准 API，才能一份代码跨多个边缘平台。选框架前先确定运行时边界，比比较语法更重要。

这一点的完整推导、可运行示例与边界条件见[第 078 讲](/web/egg-hono)。

### 6. Koa / Egg / Nest 三框架重构对照

三次迁移能复用同一套 service，正说明第 062 讲的分层在起作用：HTTP 适配层是可替换的，业务规则不是。选型应基于改动面、可测试性与团队约定，框架间的性能差通常被数据库与网络掩盖。

这一点的完整推导、可运行示例与边界条件见[第 131 讲](/projects/framework-migration)。

## 一个可以直接跑的最小示例

**用原生 API 模拟中间件链**

```js
import http from 'node:http'

// 用一条函数链模拟 Express 的 next 语义（不引入额外依赖）
const chain = [
  async (ctx, next) => { ctx.log.push('trace'); await next() },
  async (ctx, next) => {
    if (!ctx.body) { ctx.status = 400; ctx.result = 'missing body'; return }
    await next()
  },
  async (ctx, next) => { ctx.status = 200; ctx.result = 'ok:' + ctx.body; await next() },
]
async function run(ctx) {
  let i = 0
  const next = async () => {
    if (i >= chain.length) return
    await chain[i++](ctx, next)
  }
  await next()
  return ctx
}
console.log('正常:', JSON.stringify(await run({ log: [], body: 'a' })))
console.log('缺 body:', JSON.stringify(await run({ log: [] })))

const server = http.createServer((_req, res) => res.end('ok'))
console.log('Express 里中间件的顺序: 日志 -> 解析 -> 鉴权 -> 路由 -> 错误处理')
```

<OutputBox title='运行结果' output='正常: {&quot;log&quot;:[&quot;trace&quot;],&quot;body&quot;:&quot;a&quot;,&quot;status&quot;:200,&quot;result&quot;:&quot;ok:a&quot;}\n缺 body: {&quot;log&quot;:[&quot;trace&quot;],&quot;status&quot;:400,&quot;result&quot;:&quot;missing body&quot;}\nExpress 里中间件的顺序: 日志 -&gt; 解析 -&gt; 鉴权 -&gt; 路由 -&gt; 错误处理' note='示例只用 Node 内置模块，完整文件见配套示例代码索引。' />

## 常见误区汇总

| 现象 | 原因 | 修正 |
| --- | --- | --- |
| 中间件里忘记 next 或响应 | 请求永久挂起 | 每条分支都要有明确出口 |
| 错误中间件注册在路由之前 | 后续路由抛的错它接不到 | 放在所有路由之后 |
| 中间件里不 await `next()` | 响应阶段代码提前执行，行为错乱 | 始终 await `next()` |
| 同一个中间件调用两次 `next()` | dispatch 检测到并抛错 | 保持一次调用 |
| 不写 response schema | 退回通用序列化，性能优势打折 | 为核心接口补响应契约 |
| 把钩子当中间件随意排序 | 阶段由框架固定，顺序不如预期 | 按生命周期选对应钩子 |
| 在 Controller 里直接 new Repository | 失去可替换性，测试要连真库 | 构造函数声明依赖 |
| 模块不写 exports 却到处 import | 运行时解析失败 | 显式声明对外暴露的 Provider |
| 在边缘运行时里 import `node:fs` | 打包或运行直接失败 | 改用 Web API 或平台提供的 KV/存储 |
| 把 Egg 约定当成限制随意绕过 | 团队结构不一致，插件生态失效 | 沿框架扩展点定制 |
| 迁移时顺手改业务规则 | 无法区分是框架问题还是逻辑问题 | service 层零改动 |
| 用单次 benchmark 决定框架 | 忽略真实瓶颈与团队成本 | 按改动面与可维护性评估 |

## 自检与检测

<CheckList id='TOPIC-framework-compare' title='五大框架对照重构 · 自检' :items='["能说清本专题覆盖的攻击面 / 机制边界，而不只是记住几个工具名","能在自己的项目里复现最小示例并解释输出","能把自检项对应到具体的配置或代码位置"]' />

<Quiz no='T-framework-compare-1' q='Express 错误中间件的识别特征是？' :options='["函数名","注册在最前","用 async","四个参数 (err, req, res, next)"]' answer='3' explain='框架靠参数个数区分普通与错误中间件。' />

<ConceptDiagram type='flow4' title='五大框架对照重构 · 四个关键点' labels='中间件模型|上下文封装|schema 序列化|依赖注入与约定' caption='同一业务换几种适配层，差异集中在控制流与目录约定' />

[返回专题导览](/topics/) · [返回课程总目录](/guide/curriculum)
