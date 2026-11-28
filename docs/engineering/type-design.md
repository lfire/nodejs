---
title: 第 064 讲 类型设计：泛型、narrowing 与声明文件
description: 能写出可推导、可收窄且带声明的公共 API；工程化、TypeScript 与测试 · 进阶 · 约 55 分钟
---

# 第 064 讲 · 类型设计：泛型、narrowing 与声明文件

类型系统的价值不在「给变量加个冒号」，而在把业务约束表达成编译期可检查的契约：输入边界、状态机、返回类型与公共 API。这一讲用泛型、narrowing 与 zod 把这件事做实。

<StageHeader stage='工程化、TypeScript 与测试' level='进阶' time='55 分钟' goal='能写出可推导、可收窄且带声明的公共 API' prereq='第 063 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/064-type-design.mjs`，在仓库根目录执行 `node examples/lessons/064-type-design.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 类型系统的价值在契约，不在冒号

类型系统的价值不在给变量加冒号，而在把业务约束表达成编译期可检查的契约：输入边界、状态机、公共 API。

为什么 any 一出现，整条调用链的类型检查都失效？为什么运行时校验和静态类型不能互相替代？为什么公共 API 要显式写返回类型？

**泛型与类型收窄**

泛型让函数保留输入与输出之间的关系（如 map、包装响应）；联合类型配合 typeof、in、判别字段与类型谓词做 narrowing，让分支里的类型精确。优先让类型可推导，避免过度标注。

填空处要补的是 `ok`。用字面量字段区分联合的两个分支。判别字段必须是有字面量类型的属性，编译器才能据此收窄。

**泛型、判别联合与 schema 推导**

```js
// 等价的 TypeScript 声明：
// type Result<T> = { ok: true; data: T } | { ok: false; error: string }
// 下面用 JSDoc 在纯 .mjs 里表达同一组泛型约束，保证示例可直接运行。

/** @template T
 *  @param {T} data
 *  @returns {{ ok: true, data: T } | { ok: false, error: string }}
 */
function wrap(data) {
  return { ok: true, data }
}

/** @template T
 *  @param {{ ok: true, data: T } | { ok: false, error: string }} r
 *  @returns {T}
 */
function unwrap(r) {
  if (!r.ok) throw new Error(r.error)   // 判别字段收窄到失败分支
  return r.data                        // 此处 T 精确
}

// 运行时边界：schema 一次定义，类型由它推导
// const User = z.object({ id: z.number().int(), name: z.string().min(1) })
// type User = z.infer<typeof User>

console.log('泛型保留输入输出关系:', JSON.stringify(wrap({ id: 1 })))
console.log('收窄后取值:', JSON.stringify(unwrap(wrap([1, 2]))))
console.log('边界校验要用运行时 schema，静态类型不能替代')
console.log('公共 API 显式写返回类型，避免推断出实现细节')
```

<OutputBox title='泛型、判别联合与 schema 推导 · 运行结果' output='泛型保留输入输出关系: {&quot;ok&quot;:true,&quot;data&quot;:{&quot;id&quot;:1}}\n收窄后取值: [1,2]\n边界校验要用运行时 schema，静态类型不能替代\n公共 API 显式写返回类型，避免推断出实现细节' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 泛型保留输入与输出的关系

「类型工具」按「工具」划分：泛型 对应 保留输入与输出的关系；判别联合 对应 让分支里的类型精确；类型谓词 对应 自定义收窄逻辑。后面几项同样落在这套划分里：`z.infer` 对应 从运行时 schema 反推类型。最后一列「注意」依次是 别为单个固定类型硬加泛型；判别字段用字面量类型；实现必须与谓词一致；校验放在系统边界。

类型谓词（x is T）是「我向编译器担保」，实现必须与谓词一致，否则比没类型更危险。narrowing 的常用手段还有 typeof、in、instanceof、可空链与 satisfies；优先让类型可推导，避免过度标注。

「判别联合中 if (!r.ok) 之后 r 的类型是？」的正确答案是「收窄为失败分支，可访问 error」：字面量判别字段让编译器精确缩小分支类型。

**类型工具**

| 工具 | 解决什么 | 注意 |
| --- | --- | --- |
| 泛型 | 保留输入与输出的关系 | 别为单个固定类型硬加泛型 |
| 判别联合 | 让分支里的类型精确 | 判别字段用字面量类型 |
| 类型谓词 | 自定义收窄逻辑 | 实现必须与谓词一致 |
| `z.infer` | 从运行时 schema 反推类型 | 校验放在系统边界 |


### 判别联合让分支类型精确

泛型保留输入与输出之间的关系，判别联合配合字面量字段让分支里的类型精确。TypeScript 在编译后消失，无法校验 HTTP 请求体、环境变量或数据库返回；边界上要用 zod 之类做运行时校验并用 `z.infer` 反推类型。

泛型表达的是输入与输出之间的关系：wrap&lt;T&gt;(data: T): Result&lt;T&gt; 让调用方保留类型信息，而不是退化成 any/unknown。判别联合用一个字面量字段（ok: true/false）让编译器在分支里精确收窄。

公共 API 显式写返回类型，防止重构实现时签名被悄悄改变。给 `req.body` 断言类型只是骗过编译器，外部数据必须运行时校验；一份 schema 两边都用才不会漂移。


## 静态类型管调用，运行时 schema 管外部数据

静态类型管内部调用，运行时 schema 管外部数据：HTTP 请求、环境变量、消息载荷、数据库返回都不受编译期约束。用 zod 的 safeParse 在边界校验，再用 `z.infer` 反推类型，做到一份 schema 两边都用。

静态类型约束的是「代码之间怎么调用」，运行时校验约束的是「外部数据长什么样」，两者覆盖的是不同边界。把它们混为一谈，常见后果是给 `req.body` 断言一个类型就以为数据合法——编译通过，线上崩在字段缺失。

「TypeScript 能校验 HTTP 请求体吗？」的正确答案是「不能，类型在运行时消失，需运行时 schema」：外部数据必须运行时校验，静态类型只约束内部调用。

关于「`z.infer`&lt;typeof Schema&gt; 的作用是？」，先自己给出判断再往下看：这样 schema 是唯一数据源，类型不会与校验规则漂移。


## 公共 API 显式写返回类型

「公共函数依赖返回类型推断」的根因：重构实现时签名被悄悄改变。显式声明公共 API 的返回类型。

公共 API 显式写返回类型，防止重构实现时签名被推断悄悄改变；内部局部变量交给推导。声明文件要随实现一起发布，并在 exports 里按条件对齐。

「滥用 any 绕过报错」的根因：整条调用链失去保护。用 unknown + 收窄，或补类型定义。

「给 `req.body` 直接 as User」的根因：只是告诉编译器别检查，运行时仍可能缺字段。边界用 zod 校验再进业务层。

把泛型与 API 设计连起来：公共函数保留输入输出关系，内部局部变量交给推导；显式写返回类型防止签名漂移。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 给 `req.body` 直接 as User | 只是告诉编译器别检查，运行时仍可能缺字段 | 边界用 zod 校验再进业务层 |
| 公共函数依赖返回类型推断 | 重构实现时签名被悄悄改变 | 显式声明公共 API 的返回类型 |
| 滥用 any 绕过报错 | 整条调用链失去保护 | 用 unknown + 收窄，或补类型定义 |


## 用 zod 把校验放在边界并反推类型

**静态类型与运行时边界**

TypeScript 在编译后消失，无法校验 HTTP 请求、环境变量或数据库返回。边界上要用 zod 之类做运行时校验，并用 `z.infer` 反推类型，做到「一份 schema，两边都用」。公共 API 显式写返回类型，防止实现细节泄漏到签名里。

「进阶：设计边界校验」要验证的是：用 zod 定义请求 schema，从它推导类型，并让业务层只接收已校验的数据。动手时把 「校验失败返回 400」、「不要把 unknown 传进领域层」 作为观察点。边界把不可信数据变成可信类型，是类型系统发挥价值的前提。

「基础：写类型谓词」要验证的是：实现 `isError(x)`: x is Error 并用它收窄一个 unknown 值。动手时把 「谓词实现要真的检查」、「用 unknown 而不是 any」 作为观察点。谓词是「我向编译器担保」，实现错了比没类型更危险。

把静态与运行时边界连起来：zod safeParse 在入口，`z.infer` 反推类型，业务层只收可信 DTO。

<Exercise title='基础：写类型谓词' task='实现 isError(x): x is Error 并用它收窄一个 unknown 值。' :hints='["谓词实现要真的检查","用 unknown 而不是 any"]' solution='function isError(x: unknown): x is Error { return x instanceof Error }' explain='谓词是「我向编译器担保」，实现错了比没类型更危险。' />

<Exercise title='进阶：设计边界校验' task='用 zod 定义请求 schema，从它推导类型，并让业务层只接收已校验的数据。' :hints='["校验失败返回 400","不要把 unknown 传进领域层"]' solution='const parsed = User.safeParse(req.body)\nif (!parsed.success) return res.status(400).json(parsed.error)' explain='边界把不可信数据变成可信类型，是类型系统发挥价值的前提。' />

<Predict no='064-1' q='z.infer&lt;typeof Schema&gt; 的作用是？' :options='["生成运行时校验器","压缩数据","从 schema 推导出静态类型","生成数据库迁移"]' answer='2' output='从 schema 推导出静态类型' explain='这样 schema 是唯一数据源，类型不会与校验规则漂移。' />

<FillBlank no='064-2' tpl='if (!r.___) throw new Error(r.error)  // 判别字段收窄' :answers='["ok"]' hint='用字面量字段区分联合的两个分支。' explain='判别字段必须是有字面量类型的属性，编译器才能据此收窄。' />

<Quiz no='064-3' q='TypeScript 能校验 HTTP 请求体吗？' :options='["能，编译期全包","开启 strict 就能","只对 JSON 能","不能，类型在运行时消失，需运行时 schema"]' answer='3' explain='外部数据必须运行时校验，静态类型只约束内部调用。' />

<Quiz no='064-4' q='判别联合中 if (!r.ok) 之后 r 的类型是？' :options='["收窄为失败分支，可访问 error","仍是联合","any","never"]' answer='0' explain='字面量判别字段让编译器精确缩小分支类型。' />


## 一份 schema 两边都用的前提是边界清晰

验证 narrowing：用判别联合 + 类型谓词分别写分支，再故意写错谓词实现，观察编译器如何被误导。

本讲的核心结论：泛型保留输入输出关系，判别联合让分支类型精确；静态类型管内部调用，运行时 schema 管外部数据；`z.infer` 让 schema 成为唯一数据源；公共 API 显式写返回类型，避免实现细节泄漏。

收束时把这一讲与第 90 讲边界校验、第 79 讲契约连起来：类型、schema、OpenAPI 是同一份契约的三种表达。

把类型设计和工程落地连起来：DTO 校验放在入口、领域类型保持纯净、基础设施层的类型不泄漏到业务；给每个公共函数写一两个编译期反例测试（@ts-expect-error），能防止类型约束在重构中被放宽。

<KnowledgeCard title='第 064 讲 · 一页纸速记' :points='["泛型保留输入输出关系，判别联合让分支类型精确","静态类型管内部调用，运行时 schema 管外部数据","z.infer 让 schema 成为唯一数据源","公共 API 显式写返回类型，避免实现细节泄漏"]' :pitfalls='["给 req.body 直接 as User","公共函数依赖返回类型推断","滥用 any 绕过报错"]' summary='类型设计好了，下一讲把规范与门禁固化到提交前。' />


<CheckList id='LESSON-064' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「泛型保留输入输出关系，判别联合让分支类型精确」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/064-type-design.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：写类型谓词」：实现 isError(x): x is Error 并用它收窄一个 unknown 值。","遇到「给 req.body 直接 as User」时，能说出原因并给出修正：边界用 zod 校验再进业务层"]' />

---

配套示例：`examples/lessons/064-type-design.mjs`，运行 `node examples/lessons/064-type-design.mjs` 即可复现本讲主示例。

[上一讲](/engineering/typescript-setup) · [返回课程总目录](/guide/curriculum) · [下一讲](/engineering/lint-format)
