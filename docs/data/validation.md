---
title: 第 090 讲 zod 校验、DTO 与边界防护
description: 能把校验集中在系统边界并生成类型；数据持久化与中间件 · 基础 · 约 45 分钟
---

# 第 090 讲 · zod 校验、DTO 与边界防护

把所有不可信数据挡在边界上，是安全与稳定性的共同前提。这一讲用 schema 校验把请求、环境变量、消息载荷统一处理，并说明为什么「校验一次」比到处 if 更可靠。

<StageHeader stage='数据持久化与中间件' level='基础' time='45 分钟' goal='能把校验集中在系统边界并生成类型' prereq='第 064 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/090-validation.mjs`，在仓库根目录执行 `node examples/lessons/090-validation.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 45 分钟，建议 14 分钟读讲义、22 分钟跑与改示例、9 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 静态类型在运行时已经消失

把所有不可信数据挡在边界上，是安全与稳定性的共同前提。TypeScript 在运行时已经消失，不能替代运行时校验。

为什么 TypeScript 不能替代运行时校验？为什么环境变量也要校验？为什么校验失败要返回结构化错误而不是一句 400？

zod 的 safeParse 把校验结果作为值返回（{ success, data, error }），不抛异常，便于映射成 400 与字段级错误；parse 适合内部断言。`z.infer` 从同一 schema 反推静态类型，避免校验规则与类型声明漂移。

填空处要补的是 `safeParse`。把校验结果作为值返回。它让错误分支成为正常控制流，便于映射成 400 与字段级提示。

**一次边界校验的完整流程**

```js
// 不引入依赖，用最小校验器演示 schema 思路
const rules = {
  name: v => typeof v === 'string' && v.length >= 1 && v.length <= 32,
  age: v => Number.isInteger(v) && v >= 0 && v <= 150,
  email: v => typeof v === 'string' && /^[^@]+@[^@]+\.[^@]+$/.test(v),
}
function validate(input) {
  const errors = []
  const out = {}
  for (const [key, rule] of Object.entries(rules)) {
    if (!rule(input[key])) errors.push({ path: key, message: 'invalid ' + key })
    else out[key] = input[key]
  }
  for (const key of Object.keys(input)) if (!(key in rules)) errors.push({ path: key, message: 'unexpected field' })
  return errors.length ? { ok: false, errors } : { ok: true, data: out }
}
console.log('合法:', JSON.stringify(validate({ name: 'Ada', age: 36, email: 'a@x.com' })))
console.log('非法:', JSON.stringify(validate({ name: '', age: -1, extra: 1 })))
console.log('真实项目用 zod：schema 一处定义，z.infer 推导类型，safeParse 返回字段级错误')
```

<OutputBox title='一次边界校验的完整流程 · 运行结果' output='合法: {&quot;ok&quot;:true,&quot;data&quot;:{&quot;name&quot;:&quot;Ada&quot;,&quot;age&quot;:36,&quot;email&quot;:&quot;a@x.com&quot;}}\n非法: {&quot;ok&quot;:false,&quot;errors&quot;:[{&quot;path&quot;:&quot;name&quot;,&quot;message&quot;:&quot;invalid name&quot;},{&quot;path&quot;:&quot;age&quot;,&quot;message&quot;:&quot;invalid age&quot;},{&quot;path&quot;:&quot;email&quot;,&quot;message&quot;:&quot;invalid email&quot;},{&quot;path&quot;:&quot;extra&quot;,&quot;message&quot;:&quot;unexpected field&quot;}]}\n真实项目用 zod：schema 一处定义，z.infer 推导类型，safeParse 返回字段级错误' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 四类外部输入都要在边界校验

外部输入有四类：HTTP 请求体与查询参数、消息队列载荷、环境变量与配置文件、第三方回调。它们的共同点是不受编译期类型约束，必须在系统边界显式校验。

「校验位置」按「边界」划分：HTTP 对应 body/query/params；消息队列 对应 任务载荷；配置 对应 环境变量。后面几项同样落在这套划分里：第三方回调 对应 签名 + 载荷。最后一列「失败处理」依次是 400 + 字段级错误；进死信并告警；启动即失败，不带病运行；拒绝并记录。

校验失败要给出具体路径（哪个字段、违反哪条规则），客户端才能修正；区分「格式错 400」与「语义冲突 409/422」。默认值与 coerce 要显式声明，否则 '0' → false、'' → 0 这类隐式转换会制造意外。

「失败只返回 400 无细节」的根因：调用方无法定位问题。返回字段路径与规则。

本讲的核心结论：所有外部输入都要在边界校验：HTTP、消息、环境变量、回调；schema 一处定义，运行时校验 + `z.infer` 静态类型；safeParse 返回字段级错误，映射成结构化响应；环境变量启动即校验，失败退出而不是带病运行。

**校验位置**

| 边界 | 输入 | 失败处理 |
| --- | --- | --- |
| HTTP | body/query/params | 400 + 字段级错误 |
| 消息队列 | 任务载荷 | 进死信并告警 |
| 配置 | 环境变量 | 启动即失败，不带病运行 |
| 第三方回调 | 签名 + 载荷 | 拒绝并记录 |


## HTTP、消息、环境变量、回调

**边界与 schema**

HTTP 请求体/查询参数、消息队列载荷、环境变量、第三方回调，都是外部输入。用 zod 之类定义 schema，在入口层一次性 safeParse：成功得到推导类型后的可信数据，失败返回字段级错误，业务层不再重复判断。

把四类外部输入列清：HTTP、消息载荷、环境变量、第三方回调；它们都不受编译期类型约束。

把启动校验连起来：环境变量失败即退出，避免带病运行后以无关现象暴露。

动手验证时，「基础：校验环境变量」对应的是：给服务写一份 env schema，启动时校验 PORT、DATABASE_URL 与密钥，失败即退出。


### safeParse 返回字段级错误

**错误与默认值**

校验错误要指出具体路径（哪个字段、什么规则），便于客户端修正；区分「格式错 400」与「语义冲突 409/422」。默认值、类型转换（coerce）要显式声明，避免把 '0' 静默转成 false 这类意外。

环境变量启动即校验，失败退出而不是带病运行。统一错误响应格式（code、message、fields）让前端与日志聚合稳定消费；默认值与类型转换要显式声明。


## 校验一次，业务层只收可信数据

「校验散落在各业务函数」的根因：规则不一致且容易漏。集中在边界一次校验。

「运行时校验无法被 TypeScript 替代，因为？」的正确答案是「类型在运行时消失，外部数据不受编译期约束」：外部输入只能运行时判断。

关于「示例中带 extra 字段的非法输入会返回？」，先自己给出判断再往下看：严格模式拒绝未声明字段，防止多余数据悄悄进入系统。


## 环境变量启动即校验，失败退出

「环境变量更合理的校验时机是？」的正确答案是「进程启动时，失败即退出」：带病启动会让错误在很久以后才暴露。

「给 `req.body` 断言类型代替校验」的根因：编译期骗过自己，运行时照样崩。入口处 safeParse。

「基础：校验环境变量」要验证的是：给服务写一份 env schema，启动时校验 PORT、DATABASE_URL 与密钥，失败即退出。动手时把 「PORT 用 `coerce.number`」、「密钥检查最小长度」 作为观察点。启动失败是最小代价，避免运行到一半才发现配置错。

动手验证时，「进阶：统一错误响应」对应的是：把校验错误映射成 { code, message, fields[] }，并让所有入口复用同一个格式化函数。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 给 `req.body` 断言类型代替校验 | 编译期骗过自己，运行时照样崩 | 入口处 safeParse |
| 校验散落在各业务函数 | 规则不一致且容易漏 | 集中在边界一次校验 |
| 失败只返回 400 无细节 | 调用方无法定位问题 | 返回字段路径与规则 |


## 统一错误响应格式并接 zod

环境变量在启动时校验，失败即退出：带病启动会让错误在很久以后、以完全无关的现象暴露。生产错误响应统一为 { code, message, fields }，不回堆栈与内部配置。

「进阶：统一错误响应」要验证的是：把校验错误映射成 { code, message, fields[] }，并让所有入口复用同一个格式化函数。动手时把 「字段路径保留」、「不回传内部堆栈」 作为观察点。统一格式让前端与日志聚合都能稳定消费。

验证 safeParse：非法输入返回字段级错误，映射成 400；再对比 parse 抛异常时错误分支是否漏处理。

关于「边界与 schema」：HTTP 请求体/查询参数、消息队列载荷、环境变量、第三方回调，都是外部输入。

**在本机复现这一讲**



```bash

node examples/lessons/090-validation.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/090-validation.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：校验环境变量' task='给服务写一份 env schema，启动时校验 PORT、DATABASE_URL 与密钥，失败即退出。' :hints='["PORT 用 coerce.number","密钥检查最小长度"]' solution='const env = EnvSchema.safeParse(process.env)\nif (!env.success) { console.error(env.error); process.exit(1) }' explain='启动失败是最小代价，避免运行到一半才发现配置错。' />

<Exercise title='进阶：统一错误响应' task='把校验错误映射成 { code, message, fields[] }，并让所有入口复用同一个格式化函数。' :hints='["字段路径保留","不回传内部堆栈"]' solution='res.status(400).json(formatValidationError(parsed.error))' explain='统一格式让前端与日志聚合都能稳定消费。' />

<Predict no='090-1' q='示例中带 extra 字段的非法输入会返回？' :options='["ok: false 且包含 unexpected field","ok: true","抛异常","忽略 extra"]' answer='0' output='ok: false 且包含 unexpected field' explain='严格模式拒绝未声明字段，防止多余数据悄悄进入系统。' />

<FillBlank no='090-2' tpl='const parsed = schema.___(input)  // 不抛异常，返回结构化结果' :answers='["safeParse"]' hint='把校验结果作为值返回。' explain='它让错误分支成为正常控制流，便于映射成 400 与字段级提示。' />

<Quiz no='090-3' q='运行时校验无法被 TypeScript 替代，因为？' :options='["TS 太慢","类型在运行时消失，外部数据不受编译期约束","zod 更快","Node 不支持类型"]' answer='1' explain='外部输入只能运行时判断。' />

<Quiz no='090-4' q='环境变量更合理的校验时机是？' :options='["第一次使用时","上线后巡检","进程启动时，失败即退出","不需要"]' answer='2' explain='带病启动会让错误在很久以后才暴露。' />


## 边界把不可信转换成可信

校验的价值在于把「不可信」转换成「可信」：一旦数据通过 schema，后面的业务代码可以假设字段存在且类型正确，分支与防御性判断大幅减少。环境变量在启动时校验尤其重要——带病启动往往比启动失败更难排查。

数据阶段收束。下一阶段进入安全、稳定性与可观测，把服务真正放到线上环境里检验。

把边界校验和前面几层连起来：第 73 讲的请求体解析提供原始字符串，zod 把它变成可信 DTO；第 92 讲的信任边界从这里开始；第 64 讲的类型推导从这里取 schema。三者构成同一条入口链路。

收束时把这一讲与第 64 讲 `z.infer`、第 92 讲信任边界连起来：schema 是类型、校验与安全共用的入口。

<KnowledgeCard title='第 090 讲 · 一页纸速记' :points='["所有外部输入都要在边界校验：HTTP、消息、环境变量、回调","schema 一处定义，运行时校验 + z.infer 静态类型","safeParse 返回字段级错误，映射成结构化响应","环境变量启动即校验，失败退出而不是带病运行"]' :pitfalls='["给 req.body 断言类型代替校验","校验散落在各业务函数","失败只返回 400 无细节"]' summary='数据阶段收束。下一阶段进入安全、稳定性与可观测，把服务真正放到线上环境里检验。' />


<CheckList id='LESSON-090' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「所有外部输入都要在边界校验：HTTP、消息、环境变量、回调」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/090-validation.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：校验环境变量」：给服务写一份 env schema，启动时校验 PORT、DATABASE_URL 与密钥，失败即退出。","遇到「给 req.body 断言类型代替校验」时，能说出原因并给出修正：入口处 safeParse"]' />

---

配套示例：`examples/lessons/090-validation.mjs`，运行 `node examples/lessons/090-validation.mjs` 即可复现本讲主示例。

[上一讲](/data/idempotency) · [返回课程总目录](/guide/curriculum) · [下一讲](/data/capstone)
