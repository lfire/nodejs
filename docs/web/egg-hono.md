---
title: 第 078 讲 Egg 约定式与 Hono 边缘运行时
description: 能对照约定式框架与边缘运行时的取舍；Web 服务与主流框架 · 进阶 · 约 45 分钟
---

# 第 078 讲 · Egg 约定式与 Hono 边缘运行时

Egg 用约定式目录与插件机制降低团队协作成本，Hono 则面向边缘运行时与 Web 标准 API。把它们放在一起看，能更清楚地回答「框架到底在替谁做取舍」。

<StageHeader stage='Web 服务与主流框架' level='进阶' time='45 分钟' goal='能对照约定式框架与边缘运行时的取舍' prereq='第 074 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/078-egg-hono.mjs`，在仓库根目录执行 `node examples/lessons/078-egg-hono.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **框架怎么学**：这一阶段的示例都用 Node 内置模块**还原框架的核心机制**，不需要安装 Express / Koa / Fastify / Nest / Egg / Hono；目的是先看清框架替你承担了哪一段。真要在项目里用，按练习里的等价写法迁移即可。
- **时间怎么分配**：这一讲标注约 45 分钟，建议 14 分钟读讲义、22 分钟跑与改示例、9 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 框架差异往往来自目标运行时

框架差异往往来自目标运行时：Egg 假定有完整 Node 进程与文件系统，才能做约定式加载；Hono 假定只有 Web 标准 API，才能一份代码跨边缘平台。

为什么 Egg 不需要你写一堆 `app.use`？为什么 Hono 能在 Cloudflare Workers 上跑，而 Express 不能直接用？约定与灵活之间的代价是什么？

「运行时能力对照」按「能力」列出 4 项；「Node.js」一列依次是 fs / child_process / process、IncomingMessage / ServerResponse、`node:stream`，对应的「能力」是 文件与进程、HTTP 接口、流。

**对比 Node API 与 Web 标准 API**

```js
// Egg 约定：目录即结构（示意）
const eggLayout = [
  'app/router.js -> 声明 URL 到 controller 的映射',
  'app/controller/user.js -> 处理请求与响应',
  'app/service/user.js -> 业务逻辑，可被复用',
  'config/config.default.js -> 配置与插件开关',
]
console.log('Egg 约定式目录:')
for (const line of eggLayout) console.log(' -', line)

// Hono 风格：基于 Web 标准的 Request/Response
const handler = async (request) => {
  const url = new URL(request.url)
  const name = url.searchParams.get('name') ?? 'world'
  return new Response(JSON.stringify({ message: 'hi ' + name }), {
    status: 200, headers: { 'content-type': 'application/json' },
  })
}
const res = await handler(new Request('http://x/hello?name=Node'))
console.log('Web 标准响应:', res.status, await res.text())
console.log('Node 专有 API（fs/net/process）在边缘运行时不可用')
```

<OutputBox title='对比 Node API 与 Web 标准 API · 运行结果' output='Egg 约定式目录:\n - app/router.js -&gt; 声明 URL 到 controller 的映射\n - app/controller/user.js -&gt; 处理请求与响应\n - app/service/user.js -&gt; 业务逻辑，可被复用\n - config/config.default.js -&gt; 配置与插件开关\nWeb 标准响应: 200 {&quot;message&quot;:&quot;hi Node&quot;}\nNode 专有 API（fs/net/process）在边缘运行时不可用' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**运行时能力对照**

| 能力 | Node.js | 边缘运行时 |
| --- | --- | --- |
| 文件与进程 | fs / child_process / process | 不可用 |
| HTTP 接口 | IncomingMessage / ServerResponse | Request / Response |
| 流 | `node:stream` | Web Streams |
| 包生态 | npm 全量 | 受运行时限制 |


### 目录即结构，定制走扩展点

Egg 按目录加载 router/controller/service/config，内置对象随生命周期注入，收益是团队结构一致，代价是定制要走扩展点。边缘运行时里 `node:fs`、process 等专有能力不可用，Request/Response 与 Web Streams 才是标准。

**约定式与插件**

Egg 按目录加载 router/controller/service/config，内置对象（app/ctx/service）随生命周期注入，插件通过统一配置启用。收益是团队结构一致、上手成本低；代价是目录与命名必须遵守约定，定制要沿框架提供的扩展点走。

先确定运行时能力边界，再选框架，而不是反过来。把运行时相关能力隔离到适配层，用能力探测而不是假设，多目标构建的库才稳。


## Hono 只假设 Web 标准 API

**边缘运行时**

Hono 基于 Web 标准的 Request/Response 与 fetch 事件模型，不依赖 node: 内置模块，因此能跑在 Workers、Deno、Bun 与 Node 上。代价是文件、流、进程等 Node 能力不可用，需要按运行时适配。

填空处要补的是 `Response`。边缘运行时里的标准响应对象。它与 Node 的 ServerResponse 不是同一套接口，代码不能混用。

「在边缘运行时里 import `node:fs`」的根因：打包或运行直接失败。改用 Web API 或平台提供的 KV/存储。

「同一份代码假设所有运行时能力一致」的根因：迁移时才暴露依赖。把运行时相关能力隔离到适配层。

「把 Egg 约定当成限制随意绕过」的根因：团队结构不一致，插件生态失效。沿框架扩展点定制。

能力探测要动态做：用 try { await `import('node:fs')` } catch {} 而不是静态 import，避免在边缘运行时打包期失败。把运行时相关能力隔离到适配层，业务代码只依赖抽象。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 在边缘运行时里 import `node:fs` | 打包或运行直接失败 | 改用 Web API 或平台提供的 KV/存储 |
| 把 Egg 约定当成限制随意绕过 | 团队结构不一致，插件生态失效 | 沿框架扩展点定制 |
| 同一份代码假设所有运行时能力一致 | 迁移时才暴露依赖 | 把运行时相关能力隔离到适配层 |


## 把 Node handler 改写成 Request/Response

运行时能力差异可以按三条核对：HTTP 接口（IncomingMessage/ServerResponse 对 Request/Response）、流（`node:stream` 对 Web Streams）、包生态（npm 全量对受限）。列清楚再迁移，比跑 benchmark 更能预测成本。

「Hono 能跨运行时的主要原因是？」的正确答案是「基于 Web 标准 Request/Response，不依赖 node: 模块」：能力边界来自标准 API，而不是 Node 专有接口。

关于「示例中 handler 收到 ?name=Node 返回？」，先自己给出判断再往下看：URLSearchParams 读到 name，拼进响应 JSON。

「约定式框架的主要收益是？」的正确答案是「团队结构一致，减少重复决策」：代价是必须遵守目录与命名约定。

「基础：把 Node handler 改成 Web 标准」要验证的是：把第 072 讲的一个 GET 路由改写成 (Request) =&gt; Response，列出需要替换的 API。动手时把 「`req.url` → `Request.url`」、「`res.end` → new Response」 作为观察点。列出替换清单，是评估迁移成本的第一步。

验证能力探测：静态 `import('node:fs')` 在边缘运行时打包失败；改成动态 import + try/catch 后可通过。

「进阶：做运行时能力探测」要验证的是：写一段代码判断当前环境是否支持 `node:fs`、process 与 Web Streams，并输出可运行的能力矩阵。动手时把 「用动态 import + try/catch」、「不要静态 import 不可用模块」 作为观察点。能力探测比假设运行时更可靠，适合多目标构建的库。

<Exercise title='基础：把 Node handler 改成 Web 标准' task='把第 072 讲的一个 GET 路由改写成 (Request) =&gt; Response，列出需要替换的 API。' :hints='["req.url → Request.url","res.end → new Response"]' solution='const res = new Response(&#39;ok&#39;, { status: 200 })' explain='列出替换清单，是评估迁移成本的第一步。' />

<Exercise title='进阶：做运行时能力探测' task='写一段代码判断当前环境是否支持 node:fs、process 与 Web Streams，并输出可运行的能力矩阵。' :hints='["用动态 import + try/catch","不要静态 import 不可用模块"]' solution='try { await import(&#39;node:fs&#39;); hasFs = true } catch {}' explain='能力探测比假设运行时更可靠，适合多目标构建的库。' />

<Predict no='078-1' q='示例中 handler 收到 ?name=Node 返回？' :options='["hi Node","hi world","404","报错"]' answer='0' output='hi Node' explain='URLSearchParams 读到 name，拼进响应 JSON。' />

<FillBlank no='078-2' tpl='return new ___(JSON.stringify(data), { status: 200 })' :answers='["Response"]' hint='边缘运行时里的标准响应对象。' explain='它与 Node 的 ServerResponse 不是同一套接口，代码不能混用。' />

<Quiz no='078-3' q='Hono 能跨运行时的主要原因是？' :options='["性能极高","基于 Web 标准 Request/Response，不依赖 node: 模块","自带数据库","使用 CommonJS"]' answer='1' explain='能力边界来自标准 API，而不是 Node 专有接口。' />

<Quiz no='078-4' q='约定式框架的主要收益是？' :options='["灵活定制","更小的包体积","团队结构一致，减少重复决策","免测试"]' answer='2' explain='代价是必须遵守目录与命名约定。' />


## 先定运行时能力，再选框架

把能力矩阵列清：HTTP 接口、流、包生态三行对照 Node 与边缘运行时，迁移前逐项打勾。

本讲的核心结论：Egg 用约定目录与插件换团队一致性，定制要走扩展点；Hono 基于 Web 标准 API，可跨 Node/Deno/Bun/Workers；文件系统、进程与 node: 模块是边缘运行时的硬边界；先确定运行时能力，再选框架，而不是反过来。

把这一讲和第 124 讲的运行时选型连起来：Bun/Deno/Node 的差异同样在宿主默认能力集。先定运行时边界再选框架，是同一条原则在两个尺度上的应用。

框架横向对照结束，下一讲把 API 契约本身设计好：RESTful、幂等与 OpenAPI。

收束时把这一讲与第 124 讲运行时选型连起来：框架差异往往就是目标运行时差异。

把适配层连起来：运行时相关能力隔离到一处，业务代码只依赖抽象，多目标构建才稳。

动手验证时，「基础：把 Node handler 改成 Web 标准」对应的是：把第 072 讲的一个 GET 路由改写成 (Request) =&gt; Response，列出需要替换的 API。

<KnowledgeCard title='第 078 讲 · 一页纸速记' :points='["Egg 用约定目录与插件换团队一致性，定制要走扩展点","Hono 基于 Web 标准 API，可跨 Node/Deno/Bun/Workers","文件系统、进程与 node: 模块是边缘运行时的硬边界","先确定运行时能力，再选框架，而不是反过来"]' :pitfalls='["在边缘运行时里 import node:fs","把 Egg 约定当成限制随意绕过","同一份代码假设所有运行时能力一致"]' summary='框架横向对照结束，下一讲把 API 契约本身设计好：RESTful、幂等与 OpenAPI。' />


<CheckList id='LESSON-078' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「Egg 用约定目录与插件换团队一致性，定制要走扩展点」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/078-egg-hono.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：把 Node handler 改成 Web 标准」：把第 072 讲的一个 GET 路由改写成 (Request) => Response，列出需要替换的 API。","遇到「在边缘运行时里 import node:fs」时，能说出原因并给出修正：改用 Web API 或平台提供的 KV/存储"]' />

---

配套示例：`examples/lessons/078-egg-hono.mjs`，运行 `node examples/lessons/078-egg-hono.mjs` 即可复现本讲主示例。

[上一讲](/web/nest) · [返回课程总目录](/guide/curriculum) · [下一讲](/web/rest-openapi)
