---
title: 第 131 讲 实战六：Koa / Egg / Nest 三框架重构对照
description: 能在保持接口不变的前提下完成框架迁移；工程实战贯穿线 · 高阶 · 约 70 分钟
---

# 第 131 讲 · 实战六：Koa / Egg / Nest 三框架重构对照

同一套业务、同一份契约测试，分别用 Koa、Egg 与 Nest 实现一遍。目的不是选出口味冠军，而是把中间件模型、约定式目录与依赖注入的差异落到可比较的代码与指标上。

<StageHeader stage='工程实战贯穿线' level='高阶' time='70 分钟' goal='能在保持接口不变的前提下完成框架迁移' prereq='第 077 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/131-framework-migration.mjs`，在仓库根目录执行 `node examples/lessons/131-framework-migration.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **贯穿项目落点**：这一讲是七个里程碑之一，示例是同一套系统的一次快照，不是独立小脚本。按[L14 阶段导览](/projects/)的目录约定把它搬进自己的仓库，再用同一组契约测试证明行为没变。
- **时间怎么分配**：这一讲标注约 70 分钟，建议 21 分钟读讲义、35 分钟跑与改示例、14 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。
- **进阶练习**：本讲有练习会用到 artillery、koa、nest 等外部服务或框架；主示例仍然零依赖可跑。没有环境时先跳过进阶练习，按讲义思路用内置模块做等价推演，不必为了这一讲去搭一套集群。


## 第六个里程碑：同一业务三种适配层

第六个里程碑：同一业务、同一份契约测试，分别用 Koa、Egg 与 Nest 实现一遍，目的是把控制流、约定式目录与依赖注入的差异落到可比较的代码与指标上。

三框架迁移的对照维度：控制流（Express 链式 / Koa 洋葱 / Nest DI）、目录约定（Egg）、类型与契约（Nest + TypeScript）、可测试性（DI 替换实现）。同一业务分别实现一遍，比读五份文档更能看清取舍。

三次迁移能复用同一套 service，正说明第 062 讲的分层在起作用：HTTP 适配层是可替换的，业务规则不是。选型应基于改动面、可测试性与团队约定，框架间的性能差通常被数据库与网络掩盖。

**对照维度**

| 框架 | 控制流 | 最适合的团队 |
| --- | --- | --- |
| Koa | 洋葱 await next | 需要自定横切逻辑 |
| Egg | 约定目录 + 插件 | 多人协作、追求一致性 |
| Nest | Module + DI | 大型项目、强测试诉求 |
| Fastify | schema 生命周期 | 高吞吐 JSON API |

<CheckList id='L131' title='第 131 讲 · 落地自检' :items='["验证「迁移时顺手改业务规则」不会复现：service 层零改动","验证「用单次 benchmark 决定框架」不会复现：按改动面与可维护性评估","完成练习「基础：做迁移记录表」"]' />


## service 零改动，只换 HTTP 层

迁移时 service 与 repository 零改动，只替换 HTTP 适配层；每次跑同一组黑盒契约测试。记录改动文件数、代码量与新增依赖，作为「框架侵入度」的量化指标。

「三次迁移能保持 service 零改动，主要得益于？」的正确答案是「依赖方向设计：业务层不依赖 HTTP 适配层」：分层让可替换的部分集中在适配层。

「迁移时顺手改业务规则」的根因：无法区分是框架问题还是逻辑问题。service 层零改动。

动手验证时，「基础：做迁移记录表」对应的是：列出三种实现各自改动的文件、行数与新增依赖，写出结论。


## 保持契约不变

保持契约不变，是三次框架迁移唯一可靠的验收依据。同一份黑盒测试分别打到 Koa、Egg、Nest 三个实现上，断言状态码、响应体与错误分支；断言一个字都不改，三次全绿才算迁移成功。若为了跑通而修改断言，说明外部行为已经变了，那就不是重构而是改写。同时记录每次改动的文件数与新增依赖，作为框架侵入度的量化指标：service 层零改动，才证明第一次分层真的把 HTTP 适配层隔离了出来。

「对照维度」按「框架」划分：Koa 对应 洋葱 await next；Egg 对应 约定目录 + 插件；Nest 对应 Module + DI。后面几项同样落在这套划分里：Fastify 对应 schema 生命周期。最后一列「最适合的团队」依次是 需要自定横切逻辑；多人协作、追求一致性；大型项目、强测试诉求；高吞吐 JSON API。

填空处要补的是 `providers`。Nest 模块里注册可注入的实现。容器据此解析依赖，测试时可直接替换成内存实现。

关于「示例中 `metrics.serviceFilesChanged` 是？」，先自己给出判断再往下看：业务层完全复用，只替换了三个 HTTP 适配层。

动手验证时，「进阶：压测对照」对应的是：用同一压测脚本跑三种实现，对比吞吐与 P99，并解释差异是否足以影响选型。


### Egg 按约定目录，Nest 用 DI

**横向对照**

Koa 用 await `next()` 把计时与错误收口到一层；Egg 按约定目录加载 controller/service，团队结构一致但定制要走扩展点；Nest 用 Module + Provider 让替换 repository 变简单。性能差异通常小于 IO 与数据结构带来的差异，不应作为首要选型依据。

性能差异通常小于 IO 与数据结构带来的差异，不应作为首要选型依据。按改动面、可测试性与团队约定决策，别用单次跑分。


## 契约测试三次全绿才算迁移成功

「不跑契约测试就宣布迁移成功」的根因：隐藏行为差异。同一组测试三次全绿。

迁移常见坑：中间件顺序、错误传播路径、请求体解析时机、异步 handler 的拒绝处理。逐项对照契约测试，能快速定位是「框架行为不同」还是「适配层漏了一层」。

把迁移常见坑列清：中间件顺序、错误传播路径、请求体解析时机、异步 handler 拒绝处理。

把迁移和第 128 讲连起来：三次重构都建立在第一次分层之上。若第一次没有把业务规则抽出来，后续每次换框架都要重写业务，契约测试也就失去意义。

**三种适配层的结构对照**

```js
const shapes = {
  koa: [
    'app.use(async (ctx, next) => { /* 计时 */ await next() })',
    'router.get(\'/videos\', async ctx => { ctx.body = await service.list() })',
    '最外层 try/catch 统一处理 await 链错误',
  ],
  egg: [
    'app/router.js -> controller/videos.js',
    'app/service/videos.js -> 业务逻辑（约定目录）',
    'config/plugin.js -> 插件与配置开关',
  ],
  nest: [
    '@Module({ controllers: [VideosController], providers: [VideosService] })',
    '@Get(\'/videos\') list() { return this.service.list() }',
    'constructor(private readonly service: VideosService) {}',
  ],
}
for (const [name, lines] of Object.entries(shapes)) {
  console.log(`[${name}]`)
  for (const l of lines) console.log(' ', l)
}
const metrics = { contractTests: 24, serviceFilesChanged: 0, adaptersChanged: 3 }
console.log('\n迁移指标:', JSON.stringify(metrics))
console.log('结论依据: 改动面 / 可测试性 / 团队约定，而不是单次 benchmark')
```

<OutputBox title='三种适配层的结构对照 · 运行结果' output='[koa]\n  app.use(async (ctx, next) =&gt; { /* 计时 */ await next() })\n  router.get(&#39;/videos&#39;, async ctx =&gt; { ctx.body = await service.list() })\n  最外层 try/catch 统一处理 await 链错误\n[egg]\n  app/router.js -&gt; controller/videos.js\n  app/service/videos.js -&gt; 业务逻辑（约定目录）\n  config/plugin.js -&gt; 插件与配置开关\n[nest]\n  @Module({ controllers: [VideosController], providers: [VideosService] })\n  @Get(&#39;/videos&#39;) list() { return this.service.list() }\n  constructor(private readonly service: VideosService) {}\n\n迁移指标: {&quot;contractTests&quot;:24,&quot;serviceFilesChanged&quot;:0,&quot;adaptersChanged&quot;:3}\n结论依据: 改动面 / 可测试性 / 团队约定，而不是单次 benchmark' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 性能跑分不该是首要选型依据

迁移时哪些代码能原样复用？洋葱模型对错误处理有什么影响？依赖注入让测试变简单了多少？三种实现的性能差异值得作为选型依据吗？

性能差异通常小于 IO 与数据结构带来的差异：连接模型、序列化方式、校验位置才是大头。把单次跑分当选型依据，容易在真实负载下得出相反结论。

「用单次 benchmark 决定框架」的根因：忽略真实瓶颈与团队成本。按改动面与可维护性评估。

关于「保持契约不变」：把 service 与 repository 层完全保留，只替换 HTTP 适配层；每次迁移跑同一组黑盒契约测试。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 迁移时顺手改业务规则 | 无法区分是框架问题还是逻辑问题 | service 层零改动 |
| 用单次 benchmark 决定框架 | 忽略真实瓶颈与团队成本 | 按改动面与可维护性评估 |
| 不跑契约测试就宣布迁移成功 | 隐藏行为差异 | 同一组测试三次全绿 |


## 记录改动面并做压测对照

「基础：做迁移记录表」要验证的是：列出三种实现各自改动的文件、行数与新增依赖，写出结论。动手时把 「只统计适配层」、「记录测试耗时」 作为观察点。量化改动面，比主观「哪个更好写」可靠。

「进阶：压测对照」要验证的是：用同一压测脚本跑三种实现，对比吞吐与 P99，并解释差异是否足以影响选型。动手时把 「固定机器与数据」、「多轮取中位数」 作为观察点。若差异在噪声范围内，就该按工程因素决策。

验证侵入度：记录改动文件数、代码量、新增依赖，作为框架取舍的量化依据。

收束时把这一讲与第 128 讲分层、第 132 讲收束连起来：三次重构都建立在第一次分层之上。

关于「横向对照」：Koa 用 await `next()` 把计时与错误收口到一层；Egg 按约定目录加载 controller/service，团队结构一致但定制要走扩展点；Nest 用 Module + Provider 让替换 repository 变简单。

<StepBox title='Koa / Egg / Nest 三框架… · 排查顺序' :steps='[{"title":"排查：迁移时顺手改业务规则","body":"根因：无法区分是框架问题还是逻辑问题。修正：service 层零改动。"},{"title":"排查：用单次 benchmark 决定框架","body":"根因：忽略真实瓶颈与团队成本。修正：按改动面与可维护性评估。"},{"title":"排查：不跑契约测试就宣布迁移成功","body":"根因：隐藏行为差异。修正：同一组测试三次全绿。"}]' startLabel='从第一步开始' />

<Exercise title='基础：做迁移记录表' task='列出三种实现各自改动的文件、行数与新增依赖，写出结论。' :hints='["只统计适配层","记录测试耗时"]' solution='// koa: 4 files / egg: 6 files / nest: 7 files' explain='量化改动面，比主观「哪个更好写」可靠。' />

<Exercise title='进阶：压测对照' task='用同一压测脚本跑三种实现，对比吞吐与 P99，并解释差异是否足以影响选型。' :hints='["固定机器与数据","多轮取中位数"]' solution='artillery run same.yaml' explain='若差异在噪声范围内，就该按工程因素决策。' />

<Predict no='131-1' q='示例中 metrics.serviceFilesChanged 是？' :options='["3","24","1","0"]' answer='3' output='0' explain='业务层完全复用，只替换了三个 HTTP 适配层。' />

<FillBlank no='131-2' tpl='@Module({ controllers: [...], ___: [VideosService] })' :answers='["providers"]' hint='Nest 模块里注册可注入的实现。' explain='容器据此解析依赖，测试时可直接替换成内存实现。' />

<Quiz no='131-3' q='三次迁移能保持 service 零改动，主要得益于？' :options='["依赖方向设计：业务层不依赖 HTTP 适配层","框架兼容","代码量小","用了 TypeScript"]' answer='0' explain='分层让可替换的部分集中在适配层。' />

<Quiz no='131-4' q='框架选型更应优先看？' :options='["单次吞吐跑分","改动面、可测试性与团队约定","官网 star 数","语法简洁度"]' answer='1' explain='真实瓶颈通常在 IO 与数据结构。' />


## 改动面、可测试性与团队约定才是判据

「框架选型更应优先看？」的正确答案是「改动面、可测试性与团队约定」：真实瓶颈通常在 IO 与数据结构。

本讲的核心结论：三次迁移共用 service/repository，只替换 HTTP 适配层；契约测试三次全绿是迁移成功的唯一判据；Koa/Egg/Nest 差异在控制流、约定与 DI，而非语法；选型看改动面、可测试性与团队约定，别用单次跑分。

最后一个里程碑：把贯穿项目升级为可灰度、可观测、可容灾的集群。

把性能判断连起来：连接模型、序列化方式、校验位置往往比框架本身影响更大。

<KnowledgeCard title='第 131 讲 · 一页纸速记' :points='["三次迁移共用 service/repository，只替换 HTTP 适配层","契约测试三次全绿是迁移成功的唯一判据","Koa/Egg/Nest 差异在控制流、约定与 DI，而非语法","选型看改动面、可测试性与团队约定，别用单次跑分"]' :pitfalls='["迁移时顺手改业务规则","用单次 benchmark 决定框架","不跑契约测试就宣布迁移成功"]' summary='最后一个里程碑：把贯穿项目升级为可灰度、可观测、可容灾的集群。' />


<CheckList id='LESSON-131' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「三次迁移共用 service/repository，只替换 HTTP 适配层」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/131-framework-migration.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：做迁移记录表」：列出三种实现各自改动的文件、行数与新增依赖，写出结论。","遇到「迁移时顺手改业务规则」时，能说出原因并给出修正：service 层零改动"]' />

---

配套示例：`examples/lessons/131-framework-migration.mjs`，运行 `node examples/lessons/131-framework-migration.mjs` 即可复现本讲主示例。

[上一讲](/projects/media-platform) · [返回课程总目录](/guide/curriculum) · [下一讲](/projects/high-availability)
