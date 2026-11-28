---
title: 第 124 讲 Bun / Deno / Node 的取舍与迁移
description: 能按兼容性、生态与运维成本做运行时选型；源码、性能与资深进阶 · 高阶 · 约 50 分钟
---

# 第 124 讲 · Bun / Deno / Node 的取舍与迁移

Bun 与 Deno 提供了不同的默认能力集：内置打包/测试、Web 标准优先、权限模型。这一讲不做阵营站队，而是给出「什么情况下值得迁移、什么情况下留在 Node」的判断框架。

<StageHeader stage='源码、性能与资深进阶' level='高阶' time='50 分钟' goal='能按兼容性、生态与运维成本做运行时选型' prereq='第 019 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/124-runtimes.mjs`，在仓库根目录执行 `node examples/lessons/124-runtimes.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 三者差异在宿主默认给了什么

Bun、Deno 与 Node 都执行 JS，差异在宿主默认给了什么：内置工具、权限模型、模块解析与包管理，而不是语言本身。

为什么同一个包在 Bun 里能装但在 Node 里报错（或反过来）？Deno 的权限模型解决什么问题？迁移时最容易被忽略的是什么？

运行时差异不在语言，而在「宿主默认给了什么」。越是依赖 node: 专有 API、原生插件与既有 APM 探针的项目，迁移成本越高；越是纯 Web 标准、无状态、可快速回滚的边缘服务，越适合先试。

三者差异在宿主默认能力集：Bun 兼容 Node 并内置打包/测试、启动快；Deno 坚持 Web 标准与显式权限（文件/网络需授权）；Node 的优势是生态覆盖、长期 LTS 与成熟的生产运维体系。语言本身仍是 ECMAScript。

「运行时对照」按「维度」列出 4 项；「Node」一列依次是 最广、无显式、逐步补齐，对应的「维度」是 生态覆盖、权限模型、内置工具。

**运行时能力探测**

```js
// node:test 不能靠 process.versions 猜，动态 import + try/catch 才是真探测
// 静态 import 在不支持该模块的运行时里会直接让整个文件加载失败
let nodeTest = false
try { await import('node:test'); nodeTest = true } catch {}
const caps = {
  node: typeof process !== 'undefined' && !!process.versions?.node,
  bun: typeof process !== 'undefined' && !!process.versions?.bun,
  deno: typeof globalThis.Deno !== 'undefined',
  fetch: typeof globalThis.fetch === 'function',
  webStreams: typeof globalThis.ReadableStream === 'function',
  nodeTest,
}
console.log('能力矩阵:', JSON.stringify(caps, null, 2))
console.log('迁移核对清单:')
for (const x of ['node: 内置模块覆盖', '原生插件 / N-API', '流与 TLS 行为', '测试与覆盖率',
                 'APM 探针与日志 SDK', '定时与信号处理', '回滚方案']) console.log(' -', x)
```

<OutputBox title='运行时能力探测 · 运行结果' output='能力矩阵: {\n  &quot;node&quot;: true,\n  &quot;bun&quot;: false,\n  &quot;deno&quot;: false,\n  &quot;fetch&quot;: true,\n  &quot;webStreams&quot;: true,\n  &quot;nodeTest&quot;: true\n}\n迁移核对清单:\n - node: 内置模块覆盖\n - 原生插件 / N-API\n - 流与 TLS 行为\n - 测试与覆盖率\n - APM 探针与日志 SDK\n - 定时与信号处理\n - 回滚方案' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**运行时对照**

| 维度 | Node | Bun | Deno |
| --- | --- | --- | --- |
| 生态覆盖 | 最广 | 高兼容 | 需适配 |
| 权限模型 | 无显式 | 无显式 | 显式授权 |
| 内置工具 | 逐步补齐 | 打包/测试内置 | 内置较全 |
| 生产运维 | 最成熟 | 较新 | 较新 |


### 差异来源


三者都执行 JS，但宿主 API、模块解析、包管理、权限模型与工具链不同。Bun 强调兼容 Node 与内置工具、启动快；Deno 坚持 Web 标准与显式权限；Node 的优势是生态覆盖、长期 LTS 与成熟的生产运维体系。


### 监控 SDK 与 APM 探针最易低估

**迁移判断**

先做依赖与 node: API 兼容性盘点，再跑全量测试与集成环境；重点核对定时任务、原生插件、流与 TLS 行为、监控 SDK 与 APM 探针。没有可观测对齐与回滚方案之前，不建议把生产主链路整体切换。

迁移评估先做 node: 模块与 npm 包兼容盘点，再跑全量测试；最容易被低估的是监控 SDK 与 APM 探针。没有可观测对齐与回滚方案之前，不切换生产主链路。


## 依赖兼容盘点先于跑分

npm 包的兼容边界不止模块解析：原生插件 ABI、postinstall 脚本、node: 专有模块、process 与 Buffer 全局假设、测试框架与覆盖率工具，都要逐项盘点。计划里最容易被低估的是监控 SDK 与 APM 探针。

能力探测要动态做：用 try { await `import('node:fs')` } catch {} 判断，而不是静态 import 后在边缘运行时打包失败。把运行时相关能力隔离到适配层，业务代码只依赖抽象。

填空处要补的是 `Deno`。探测 Deno 全局对象。能力探测比假设运行时更适合写多目标兼容代码。

「用一个 hello world 基准决定迁移」的根因：忽略依赖与运维差异。做兼容性盘点与集成验证。

「没有回滚方案就整体切换」的根因：出问题时无法快速恢复。保留双运行时可切换路径。

「忽略监控 SDK」的根因：迁移后线上成为盲区。把可观测对齐列为阻塞项。

动手验证时，「基础：写兼容性盘点」对应的是：列出项目用到的所有 node: 模块与第三方包，逐项标注在目标运行时的支持情况。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 用一个 hello world 基准决定迁移 | 忽略依赖与运维差异 | 做兼容性盘点与集成验证 |
| 忽略监控 SDK | 迁移后线上成为盲区 | 把可观测对齐列为阻塞项 |
| 没有回滚方案就整体切换 | 出问题时无法快速恢复 | 保留双运行时可切换路径 |


## 写兼容性盘点与双运行时验证

Bun 强调兼容 Node 与内置打包测试、启动快；Deno 坚持 Web 标准与显式权限；Node 的优势是生态覆盖、长期 LTS 与成熟的生产运维体系。能力探测比假设运行时可靠。

双运行时验证：同一套测试在 Node 与目标运行时都跑，对比关键指标与日志格式。测试全绿只是起点，指标对齐才算可上线；没有可观测对齐和回滚方案之前，不切换生产主链路。

「Deno 的显式权限模型主要带来？」的正确答案是「默认最小权限，文件/网络访问需授权」：它把能力边界从隐式变成显式。

「迁移评估里最容易低估的是？」的正确答案是「监控/APM 探针与运维体系对齐」：线上盲区比语法差异危险得多。

「基础：写兼容性盘点」要验证的是：列出项目用到的所有 node: 模块与第三方包，逐项标注在目标运行时的支持情况。动手时把 「标出阻塞项」、「给出替代方案」 作为观察点。盘点表能直接变成迁移工作量估算。

「进阶：设计双运行时验证」要验证的是：让同一套测试在 Node 与目标运行时都跑，并对比关键指标与日志格式。动手时把 「用同一份测试文件」、「差异要记录」 作为观察点。测试全绿只是起点，指标对齐才算可上线。

验证双运行时：同一套测试在 Node 与目标运行时都跑，对比关键指标与日志格式。

**在本机复现这一讲**



```bash

node examples/lessons/124-runtimes.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/124-runtimes.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：写兼容性盘点' task='列出项目用到的所有 node: 模块与第三方包，逐项标注在目标运行时的支持情况。' :hints='["标出阻塞项","给出替代方案"]' solution='node:fs, node:crypto, node:worker_threads, ...' explain='盘点表能直接变成迁移工作量估算。' />

<Exercise title='进阶：设计双运行时验证' task='让同一套测试在 Node 与目标运行时都跑，并对比关键指标与日志格式。' :hints='["用同一份测试文件","差异要记录"]' solution='node --test test/*.mjs\nbun test test/*.mjs' explain='测试全绿只是起点，指标对齐才算可上线。' />

<Predict no='124-1' q='示例中 caps.node 为 true 且 bun/deno 为 false 说明？' :options='["运行在 Bun","无法判断","当前运行在 Node.js","运行在浏览器"]' answer='2' output='当前运行在 Node.js' explain='process.versions.node 是 Node 特有的版本信息。' />

<FillBlank no='124-2' tpl='const isDeno = typeof globalThis.___ !== &#39;undefined&#39;' :answers='["Deno"]' hint='探测 Deno 全局对象。' explain='能力探测比假设运行时更适合写多目标兼容代码。' />

<Quiz no='124-3' q='Deno 的显式权限模型主要带来？' :options='["更快启动","更强类型","自动扩容","默认最小权限，文件/网络访问需授权"]' answer='3' explain='它把能力边界从隐式变成显式。' />

<Quiz no='124-4' q='迁移评估里最容易低估的是？' :options='["监控/APM 探针与运维体系对齐","语法差异","文件大小","包名"]' answer='0' explain='线上盲区比语法差异危险得多。' />


## 纯 Web 标准、无状态、可回滚的服务适合先试

关于「示例中 `caps.node` 为 true 且 bun/deno 为 false 说明？」，先自己给出判断再往下看：`process.versions.node` 是 Node 特有的版本信息。

本讲的核心结论：三者差异在宿主 API、权限模型与工具链，不在 JS 语言；Bun 兼容导向、Deno Web 标准与显式权限、Node 生态与运维最成熟；迁移先盘点依赖与 node: API，再验证可观测与回滚；纯 Web 标准、无状态、可回滚的服务适合先试。

收束时把这一讲与第 78 讲框架、第 115 讲镜像、第 110 讲代理连起来：宿主默认能力集决定上层所有选型。

把兼容盘点连起来：原生插件 ABI、postinstall、node: 专有模块、process/Buffer 全局假设都要逐项过。

把运行时选型和第 78 讲连起来：Egg/Hono 的差异同样来自目标运行时。先定能力边界再选框架或运行时，是同一条原则在不同尺度上的应用。

把能力探测与打包连起来：静态 `import('node:fs')` 在边缘运行时打包失败，动态 import + try/catch 才能跨端。

动手验证时，「进阶：设计双运行时验证」对应的是：让同一套测试在 Node 与目标运行时都跑，并对比关键指标与日志格式。

<KnowledgeCard title='第 124 讲 · 一页纸速记' :points='["三者差异在宿主 API、权限模型与工具链，不在 JS 语言","Bun 兼容导向、Deno Web 标准与显式权限、Node 生态与运维最成熟","迁移先盘点依赖与 node: API，再验证可观测与回滚","纯 Web 标准、无状态、可回滚的服务适合先试"]' :pitfalls='["用一个 hello world 基准决定迁移","忽略监控 SDK","没有回滚方案就整体切换"]' summary='L13 收束：会用一份架构设计文档表达取舍。' />


<CheckList id='LESSON-124' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「三者差异在宿主 API、权限模型与工具链，不在 JS 语言」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/124-runtimes.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：写兼容性盘点」：列出项目用到的所有 node: 模块与第三方包，逐项标注在目标运行时的支持情况。","遇到「用一个 hello world 基准决定迁移」时，能说出原因并给出修正：做兼容性盘点与集成验证"]' />

---

配套示例：`examples/lessons/124-runtimes.mjs`，运行 `node examples/lessons/124-runtimes.mjs` 即可复现本讲主示例。

[上一讲](/advanced/addon-wasm) · [返回课程总目录](/guide/curriculum) · [下一讲](/advanced/capstone)
