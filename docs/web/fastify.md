---
title: 第 076 讲 Fastify：schema、钩子与序列化性能
description: 能用 JSON Schema 同时完成校验与快速序列化；Web 服务与主流框架 · 进阶 · 约 50 分钟
---

# 第 076 讲 · Fastify：schema、钩子与序列化性能

Fastify 把 JSON Schema 放在核心位置：同一份 schema 既做入参校验，又用于快速序列化响应。理解「校验即文档、序列化可预编译」，就能明白它为什么在高吞吐 JSON API 上表现好。

<StageHeader stage='Web 服务与主流框架' level='进阶' time='50 分钟' goal='能用 JSON Schema 同时完成校验与快速序列化' prereq='第 074 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/076-fastify.mjs`，在仓库根目录执行 `node examples/lessons/076-fastify.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **框架怎么学**：这一阶段的示例都用 Node 内置模块**还原框架的核心机制**，不需要安装 Express / Koa / Fastify / Nest / Egg / Hono；目的是先看清框架替你承担了哪一段。真要在项目里用，按练习里的等价写法迁移即可。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## schema 先写，handler 后写

为什么 Fastify 要你先写 schema 再写 handler？为什么响应序列化能比 `JSON.stringify` 更快？钩子和 Express 中间件有什么不同？

Fastify 把 JSON Schema 放在核心位置：同一份契约既做入参校验，又用于预编译响应序列化器。契约先行，本质是把不确定性挡在热路径之外。

「生命周期钩子」按「阶段」划分：onRequest 对应 最早；preValidation 对应 校验前；preHandler 对应 handler 前。后面几项同样落在这套划分里：onSend 对应 发送前；onResponse 对应 发送后。最后一列「典型用途」依次是 traceId、限流；归一化输入；鉴权；改写响应体。

填空处要补的是 `schema`。把请求与响应契约挂到路由上。它同时驱动入参校验、文档生成与响应序列化。

不写 response schema 就退回通用 `JSON.stringify`，性能优势打折；写得太宽（additionalProperties: true）也拿不到收益。为核心接口补精确 schema，是这一层最实际的优化动作。

**用 schema 表达一次校验与序列化**

```js
import { readFileSync } from 'node:fs'

// 演示 schema 的双重作用：校验入参 + 约束响应形状
const schema = {
  body: {
    type: 'object',
    required: ['name'],
    additionalProperties: false,
    properties: { name: { type: 'string', minLength: 1 }, age: { type: 'integer', minimum: 0 } },
  },
  response: {
    200: {
      type: 'object',
      properties: { id: { type: 'integer' }, name: { type: 'string' } },
    },
  },
}
function validate(body) {
  const errors = []
  if (!body || typeof body.name !== 'string' || !body.name.length) errors.push('name 必填')
  if (body?.age !== undefined && !Number.isInteger(body.age)) errors.push('age 必须是整数')
  return errors
}
console.log('合法:', validate({ name: 'Ada', age: 36 }))
console.log('非法:', validate({ name: '', age: 'x' }))
console.log('schema 关键字:', Object.keys(schema).join(', '))
console.log('Fastify 会按 response schema 预编译序列化器，省去通用遍历')
console.log('配置文件可读:', typeof readFileSync === 'function')
```

<OutputBox title='用 schema 表达一次校验与序列化 · 运行结果' output='合法: []\n非法: [ &#39;name 必填&#39;, &#39;age 必须是整数&#39; ]\nschema 关键字: body, response\nFastify 会按 response schema 预编译序列化器，省去通用遍历\n配置文件可读: true' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**生命周期钩子**

| 阶段 | 时机 | 典型用途 |
| --- | --- | --- |
| onRequest | 最早 | traceId、限流 |
| preValidation | 校验前 | 归一化输入 |
| preHandler | handler 前 | 鉴权 |
| onSend | 发送前 | 改写响应体 |
| onResponse | 发送后 | 日志与指标 |


### fast-json-stringify 跳过通用遍历

**Schema 驱动**

路由上声明 body/querystring/params/response 的 JSON Schema；Fastify 在 handler 之前完成校验，并用 fast-json-stringify 按 response schema 预编译序列化器。校验失败自动返回 400，不会把非法数据带进业务。


### 生命周期与插件


Fastify 的钩子按明确阶段划分（onRequest、preValidation、preHandler、onSend、onResponse），顺序由框架定义而非注册顺序，可预测性更强。插件通过封装作用域隔离，避免全局中间件互相污染。

为核心接口补 response schema 才能拿到序列化收益；插件作用域避免全局中间件互相污染。复杂报表类查询回退原生 SQL 不是妥协。


## 生命周期阶段由框架固定

生命周期钩子阶段由框架固定：onRequest → preParsing → preValidation → preHandler → handler → preSerialization → onSend → onResponse。顺序可预测，插件通过封装作用域隔离，避免全局中间件互相污染。

校验失败在 handler 之前返回 400，非法数据不会进业务层；已知输出形状时序列化器可以提前生成只处理固定字段的代码，省去通用对象遍历。生命周期钩子阶段由框架固定，顺序可预测。

通用 `JSON.stringify` 需要遍历对象、逐个判断类型；已知输出形状时，序列化器可以提前生成一段只处理固定字段的代码。这类优化的前提是「契约先行」——用 schema 把不确定性挡在边界外，才换来热路径上的确定性。

「把钩子当中间件随意排序」的根因：阶段由框架固定，顺序不如预期。按生命周期选对应钩子。

「校验失败时 Fastify 会？」的正确答案是「在 handler 之前返回 400」：边界校验在生命周期早期完成。

把 Fastify 和前后讲连起来：它解决的是校验与序列化，不解决分层与依赖注入；复杂查询仍要回退原生 SQL，工程结构仍按第 62 讲的分层来。框架选型按能力边界，不按跑分。


## 插件作用域避免全局污染

「在 handler 里重复校验」的根因：逻辑重复且可能不一致。交给 schema，业务只处理可信数据。

schema 还能生成 OpenAPI 文档与客户端类型，把「文档与实现漂移」变成构建期问题。$ref 复用公共定义，避免每个路由复制一份字段说明。

「不写 response schema」的根因：退回通用序列化，性能优势打折。为核心接口补响应契约。

把钩子顺序连起来：onRequest → preValidation → preHandler → onSend → onResponse，阶段固定让插件可组合。

动手验证时，「基础：补全 schema」对应的是：为分页查询写 querystring schema（page/limit 有默认值与上限），并生成 OpenAPI 片段。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 不写 response schema | 退回通用序列化，性能优势打折 | 为核心接口补响应契约 |
| 把钩子当中间件随意排序 | 阶段由框架固定，顺序不如预期 | 按生命周期选对应钩子 |
| 在 handler 里重复校验 | 逻辑重复且可能不一致 | 交给 schema，业务只处理可信数据 |


## 为分页接口写 querystring schema

关于「示例中 `validate({ name: 'Ada', age: 36 })` 返回？」，先自己给出判断再往下看：两个字段都满足 schema 约束，没有校验错误。

「Fastify 的 response schema 主要带来？」的正确答案是「预编译序列化器，减少通用遍历」：形状已知才能跳过通用对象遍历。

「基础：补全 schema」要验证的是：为分页查询写 querystring schema（page/limit 有默认值与上限），并生成 OpenAPI 片段。动手时把 「coerceTypes 行为要想清楚」、「默认值放 schema」 作为观察点。契约写清后，校验、文档、客户端类型都能复用。

验证 response schema：写与不写两种配置对比序列化耗时；写得太宽也拿不到收益。

「进阶：对比序列化开销」要验证的是：对固定形状对象分别用 `JSON.stringify` 与预编译思路做基准，说明差异来源。动手时把 「预热 JIT」、「多轮取中位数」 作为观察点。预编译把通用遍历换成固定字段拼接，代价是失去灵活性。

**在本机复现这一讲**



```bash

node examples/lessons/076-fastify.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/076-fastify.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：补全 schema' task='为分页查询写 querystring schema（page/limit 有默认值与上限），并生成 OpenAPI 片段。' :hints='["coerceTypes 行为要想清楚","默认值放 schema"]' solution='querystring: { type:&#39;object&#39;, properties: { page: { type:&#39;integer&#39;, default:1 } } }' explain='契约写清后，校验、文档、客户端类型都能复用。' />

<Exercise title='进阶：对比序列化开销' task='对固定形状对象分别用 JSON.stringify 与预编译思路做基准，说明差异来源。' :hints='["预热 JIT","多轮取中位数"]' solution='const hot = o =&gt; `{&quot;id&quot;:${o.id},&quot;name&quot;:${JSON.stringify(o.name)}}`' explain='预编译把通用遍历换成固定字段拼接，代价是失去灵活性。' />

<Predict no='076-1' q='示例中 validate({ name: &#39;Ada&#39;, age: 36 }) 返回？' :options='["错误列表","对象","空数组","抛错"]' answer='2' output='空数组' explain='两个字段都满足 schema 约束，没有校验错误。' />

<FillBlank no='076-2' tpl='fastify.post(&#39;/user&#39;, { ___ }, handler)' :answers='["schema"]' hint='把请求与响应契约挂到路由上。' explain='它同时驱动入参校验、文档生成与响应序列化。' />

<Quiz no='076-3' q='Fastify 的 response schema 主要带来？' :options='["更小体积","自动鉴权","自动缓存","预编译序列化器，减少通用遍历"]' answer='3' explain='形状已知才能跳过通用对象遍历。' />

<Quiz no='076-4' q='校验失败时 Fastify 会？' :options='["在 handler 之前返回 400","把非法数据交给 handler","抛未捕获异常","自动修复数据"]' answer='0' explain='边界校验在生命周期早期完成。' />


## 契约先行把不确定性挡在热路径之外

Fastify 把 JSON Schema 同时用于入参校验与响应序列化：校验失败在 handler 之前返回 400，已知输出形状时用 fast-json-stringify 预编译序列化器，省去通用对象遍历。契约先行把不确定性挡在热路径之外。

本讲的核心结论：Fastify 以 JSON Schema 为核心：校验、文档、序列化共用一份契约；response schema 让序列化器可预编译；生命周期钩子阶段固定，顺序由框架定义；契约先行是把不确定性挡在热路径之外的手段。

看完以性能为卖点的框架，下一讲转向以工程结构为卖点的 Nest。

收束时把这一讲与第 79 讲契约、第 90 讲运行时校验连起来：同一份 schema 同时驱动校验、序列化与文档。

把 schema 与文档连起来：$ref 复用公共定义，OpenAPI 从同一份契约生成，文档不再与实现漂移。

<KnowledgeCard title='第 076 讲 · 一页纸速记' :points='["Fastify 以 JSON Schema 为核心：校验、文档、序列化共用一份契约","response schema 让序列化器可预编译","生命周期钩子阶段固定，顺序由框架定义","契约先行是把不确定性挡在热路径之外的手段"]' :pitfalls='["不写 response schema","把钩子当中间件随意排序","在 handler 里重复校验"]' summary='看完以性能为卖点的框架，下一讲转向以工程结构为卖点的 Nest。' />


<CheckList id='LESSON-076' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「Fastify 以 JSON Schema 为核心：校验、文档、序列化共用一份契约」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/076-fastify.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：补全 schema」：为分页查询写 querystring schema（page/limit 有默认值与上限），并生成 OpenAPI 片段。","遇到「不写 response schema」时，能说出原因并给出修正：为核心接口补响应契约"]' />

---

配套示例：`examples/lessons/076-fastify.mjs`，运行 `node examples/lessons/076-fastify.mjs` 即可复现本讲主示例。

[上一讲](/web/koa) · [返回课程总目录](/guide/curriculum) · [下一讲](/web/nest)
