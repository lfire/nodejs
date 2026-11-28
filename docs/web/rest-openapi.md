---
title: 第 079 讲 RESTful 设计、幂等与 OpenAPI 契约
description: 能设计出资源清晰、幂等可控并带契约的 API；Web 服务与主流框架 · 进阶 · 约 55 分钟
---

# 第 079 讲 · RESTful 设计、幂等与 OpenAPI 契约

接口设计不是给 URL 起名字，而是定义资源、状态、错误与幂等语义，并把它们写成机器可读的契约。这一讲把 RESTful 设计、幂等键与 OpenAPI 串成一套能驱动测试与文档的做法。

<StageHeader stage='Web 服务与主流框架' level='进阶' time='55 分钟' goal='能设计出资源清晰、幂等可控并带契约的 API' prereq='第 074 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/079-rest-openapi.mjs`，在仓库根目录执行 `node examples/lessons/079-rest-openapi.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 接口设计是定义资源、状态与幂等语义

接口设计不是给 URL 起名字，而是定义资源、状态、错误与幂等语义，并把它们写成机器可读的契约。

为什么 PUT 与 POST 的语义不能互换？为什么支付接口必须带幂等键？为什么手写文档总会和代码漂移？

「方法与幂等」按「方法」划分：GET 对应 读取；POST 对应 创建/触发；PUT 对应 全量替换。后面几项同样落在这套划分里：PATCH 对应 部分更新；DELETE 对应 删除。最后一列「幂等」依次是 是；否，需幂等键；是；视实现。

**幂等键去重的最小实现**

```js
const seen = new Map()

function createOrder(body, key) {
  if (key) {
    const prior = seen.get(key)
    if (prior) return { ...prior, replayed: true }
  }
  const order = { id: seen.size + 1, ...body, status: 'created' }
  if (key) seen.set(key, order)
  return { ...order, replayed: false }
}

console.log('首次:', JSON.stringify(createOrder({ sku: 'A', qty: 1 }, 'k-1')))
console.log('重试:', JSON.stringify(createOrder({ sku: 'A', qty: 1 }, 'k-1')))
console.log('不同键:', JSON.stringify(createOrder({ sku: 'A', qty: 1 }, 'k-2')))

const openapi = {
  openapi: '3.0.3',
  paths: { '/orders': { post: { requestBody: { required: true }, responses: { 201: { description: 'created' }, 409: { description: 'conflict' } } } } },
}
console.log('契约片段:', JSON.stringify(openapi.paths['/orders'].post.responses))
```

<OutputBox title='幂等键去重的最小实现 · 运行结果' output='首次: {&quot;id&quot;:1,&quot;sku&quot;:&quot;A&quot;,&quot;qty&quot;:1,&quot;status&quot;:&quot;created&quot;,&quot;replayed&quot;:false}\n重试: {&quot;id&quot;:1,&quot;sku&quot;:&quot;A&quot;,&quot;qty&quot;:1,&quot;status&quot;:&quot;created&quot;,&quot;replayed&quot;:true}\n不同键: {&quot;id&quot;:2,&quot;sku&quot;:&quot;A&quot;,&quot;qty&quot;:1,&quot;status&quot;:&quot;created&quot;,&quot;replayed&quot;:false}\n契约片段: {&quot;201&quot;:{&quot;description&quot;:&quot;created&quot;},&quot;409&quot;:{&quot;description&quot;:&quot;conflict&quot;}}' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## URL 描述资源，方法描述操作

RESTful 的四个要素是资源命名、方法语义、状态码与表象契约。URL 用复数名词描述资源，方法描述操作；GET/PUT/DELETE 幂等，POST 不幂等，PATCH 幂等性取决于实现。

URL 描述资源，HTTP 方法描述操作；GET/PUT/DELETE 天然幂等，POST 重试可能重复创建，因此用 Idempotency-Key 在服务端去重并缓存首次结果，靠唯一索引兜住并发。OpenAPI 把路径、参数、schema 与错误写成一份文件。

「用 POST 承载所有操作」的根因：语义丢失，缓存与重试都难做。按资源与方法建模。

「文档手写不进 CI」的根因：必然与实现漂移。契约驱动生成与测试。

动手验证时，「基础：给接口写 OpenAPI」对应的是：为 /orders 的创建与查询写完整契约，包含参数、请求体、成功与错误响应。

**方法与幂等**

| 方法 | 语义 | 幂等 |
| --- | --- | --- |
| GET | 读取 | 是 |
| POST | 创建/触发 | 否，需幂等键 |
| PUT | 全量替换 | 是 |
| PATCH | 部分更新 | 视实现 |
| DELETE | 删除 | 是 |


## 状态码落在正确语义上

**资源与状态码**

URL 描述资源（复数名词）、HTTP 方法描述操作：GET 读、POST 创建、PUT 全量替换、PATCH 部分更新、DELETE 删除。状态码要落在正确语义上：200/201/204、400/401/403/404/409/422/429/5xx，错误体用统一结构。

状态码要落在正确语义：200/201/204、400/401/403/404/409/422/429、5xx。把参数错误回成 500 会让错误率指标失真；把鉴权失败回成 404 虽能隐藏资源存在性，但要与客户端约定一致。

幂等键由客户端在发起业务动作前生成，服务端持久化首次结果与状态，靠数据库唯一索引兜住并发；冲突时返回首次结果而不是报错。重试时复用同一个键，不能每次生成新的。

「进阶：实现持久化幂等」要验证的是：把 seen Map 换成数据库唯一索引 + 结果缓存，说明并发下如何避免竞态。动手时把 「唯一索引兜底」、「冲突时返回首次结果」 作为观察点。内存 Map 只在单进程有效，生产必须靠数据库约束。


### POST 为什么天然不幂等

**幂等与契约**

GET/PUT/DELETE 应天然幂等；POST 不幂等，重试可能重复创建，因此用 Idempotency-Key 在服务端去重并缓存首次结果。OpenAPI 把路径、参数、schema、响应与错误写成一份 YAML/JSON，用来生成文档、客户端与契约测试。

契约要覆盖错误响应，别只写成功路径；用它驱动文档、SDK 与契约测试，避免手写文档与实现漂移。数据库迁移分阶段兼容，否则代码回滚了表结构回不去。

本讲的核心结论：URL 描述资源、方法描述操作，状态码要落在正确语义上；POST 重试靠服务端持久化的 Idempotency-Key；OpenAPI 是机器可读契约，驱动文档、SDK 与契约测试；契约要覆盖错误响应，别只写成功路径。


## Idempotency-Key 需要服务端持久化

填空处要补的是 `Idempotency-Key`。让非幂等的 POST 具备可重试性。键要由客户端在发起业务动作前生成，服务端负责持久化与结果复用。

「POST 创建订单超时重试，避免重复下单靠？」的正确答案是「服务端按 Idempotency-Key 去重并缓存结果」：幂等键必须由服务端持久化，才能跨进程与重启生效。

「幂等键只在客户端生成不落库」的根因：进程重启后去重失效。服务端持久化键与首次结果。

把幂等与数据库连起来：幂等键持久化 + 唯一索引，冲突时返回首次结果而不是报错。

动手验证时，「进阶：实现持久化幂等」对应的是：把 seen Map 换成数据库唯一索引 + 结果缓存，说明并发下如何避免竞态。


## OpenAPI 让契约机器可读

幂等不是「结果相同」这么简单：它要求重复请求不产生额外副作用，并且最好返回首次结果，这样客户端超时重试才安全。契约（OpenAPI）则把「双方对接口的约定」从人脑和文档搬进机器可读文件，测试、mock、SDK 才能自动派生。

OpenAPI 把路径、参数、schema、成功与错误响应写成一份机器可读文件，用来生成文档、客户端与契约测试。错误响应也要写，否则调用方只知道成功长什么样。

「OpenAPI 的核心价值是？」的正确答案是「把接口契约变成机器可读，驱动文档/SDK/测试」：契约是单一数据源，避免文档与实现漂移。

收束时把这一讲与第 89 讲幂等键、第 114 讲兼容迁移串起来：契约、数据、发布三条线要一起演进。

关于「资源与状态码」：URL 描述资源（复数名词）、HTTP 方法描述操作：GET 读、POST 创建、PUT 全量替换、PATCH 部分更新、DELETE 删除。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 用 POST 承载所有操作 | 语义丢失，缓存与重试都难做 | 按资源与方法建模 |
| 幂等键只在客户端生成不落库 | 进程重启后去重失效 | 服务端持久化键与首次结果 |
| 文档手写不进 CI | 必然与实现漂移 | 契约驱动生成与测试 |


## 给创建接口写完整契约与去重

关于「示例中同一个幂等键第二次调用返回？」，先自己给出判断再往下看：服务端命中已记录的键，不再产生新副作用。

「基础：给接口写 OpenAPI」要验证的是：为 /orders 的创建与查询写完整契约，包含参数、请求体、成功与错误响应。动手时把 「错误响应也要写」、「用 $ref 复用 schema」 作为观察点。契约覆盖错误路径，客户端才知道怎么处理失败。

验证错误响应：为创建接口写 400/409/422 契约，确认客户端能按 code 分支。

把契约和发布连起来：数据库迁移分阶段兼容，让灰度期新旧版本共用一张表；破坏性变更升 MAJOR 并写迁移说明。代码可回滚、表结构回不去是最常见的发布事故。

关于「幂等与契约」：GET/PUT/DELETE 应天然幂等；POST 不幂等，重试可能重复创建，因此用 Idempotency-Key 在服务端去重并缓存首次结果。

**在本机复现这一讲**



```bash

node examples/lessons/079-rest-openapi.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/079-rest-openapi.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：给接口写 OpenAPI' task='为 /orders 的创建与查询写完整契约，包含参数、请求体、成功与错误响应。' :hints='["错误响应也要写","用 $ref 复用 schema"]' solution='paths:\n  /orders:\n    post:\n      responses:\n        201: ...' explain='契约覆盖错误路径，客户端才知道怎么处理失败。' />

<Exercise title='进阶：实现持久化幂等' task='把 seen Map 换成数据库唯一索引 + 结果缓存，说明并发下如何避免竞态。' :hints='["唯一索引兜底","冲突时返回首次结果"]' solution='CREATE UNIQUE INDEX ON idempotency(key)' explain='内存 Map 只在单进程有效，生产必须靠数据库约束。' />

<Predict no='079-1' q='示例中同一个幂等键第二次调用返回？' :options='["新建订单","报错","409","首次结果且 replayed=true"]' answer='3' output='首次结果且 replayed=true' explain='服务端命中已记录的键，不再产生新副作用。' />

<FillBlank no='079-2' tpl='请求头 ___: &lt;客户端生成的唯一键&gt;' :answers='["Idempotency-Key"]' hint='让非幂等的 POST 具备可重试性。' explain='键要由客户端在发起业务动作前生成，服务端负责持久化与结果复用。' />

<Quiz no='079-3' q='POST 创建订单超时重试，避免重复下单靠？' :options='["服务端按 Idempotency-Key 去重并缓存结果","缩短超时","客户端不重试","改用 GET"]' answer='0' explain='幂等键必须由服务端持久化，才能跨进程与重启生效。' />

<Quiz no='079-4' q='OpenAPI 的核心价值是？' :options='["美化文档","把接口契约变成机器可读，驱动文档/SDK/测试","压缩响应","替代鉴权"]' answer='1' explain='契约是单一数据源，避免文档与实现漂移。' />


## 契约要覆盖错误响应，别只写成功路径

契约要覆盖错误响应，别只写成功路径。一份可用的接口契约至少包含三类断言：正常响应的状态码与字段、参数校验失败的 4xx 与统一错误体、依赖故障时的 5xx 或超时行为。只测 200 的契约测试会在重构后全绿，却放过了「错误格式被改成纯文本」「404 变成 500」这类线上事故。错误体里 code、message、traceId 的字段名与类型也要写进契约，前端与监控都要按它消费。

契约设计好了，下一讲解决「谁在调用」：Session、JWT 与 OAuth2。

把版本与迁移连起来：破坏性变更升 MAJOR 并写迁移说明，灰度期新旧版本要能共用表结构。

<KnowledgeCard title='第 079 讲 · 一页纸速记' :points='["URL 描述资源、方法描述操作，状态码要落在正确语义上","POST 重试靠服务端持久化的 Idempotency-Key","OpenAPI 是机器可读契约，驱动文档、SDK 与契约测试","契约要覆盖错误响应，别只写成功路径"]' :pitfalls='["用 POST 承载所有操作","幂等键只在客户端生成不落库","文档手写不进 CI"]' summary='契约设计好了，下一讲解决「谁在调用」：Session、JWT 与 OAuth2。' />


<CheckList id='LESSON-079' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「URL 描述资源、方法描述操作，状态码要落在正确语义上」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/079-rest-openapi.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：给接口写 OpenAPI」：为 /orders 的创建与查询写完整契约，包含参数、请求体、成功与错误响应。","遇到「用 POST 承载所有操作」时，能说出原因并给出修正：按资源与方法建模"]' />

---

配套示例：`examples/lessons/079-rest-openapi.mjs`，运行 `node examples/lessons/079-rest-openapi.mjs` 即可复现本讲主示例。

[上一讲](/web/egg-hono) · [返回课程总目录](/guide/curriculum) · [下一讲](/web/auth)
