---
title: 第 018 讲 Node 中的 ESM：解析、实例化与求值
description: 能说明 ESM 与 CJS 在绑定与时机上的根本差异；运行时、模块与包 · 基础 · 约 50 分钟
---

# 第 018 讲 · Node 中的 ESM：解析、实例化与求值

ESM 把「找文件、建立绑定、执行代码」拆成三个独立阶段，因此能做静态分析、循环引用更可预测、也支持顶层 await。代价是它与 CommonJS 的互操作有明确边界，不能简单当成另一种 require 语法。

<StageHeader stage='运行时、模块与包' level='基础' time='50 分钟' goal='能说明 ESM 与 CJS 在绑定与时机上的根本差异' prereq='第 017 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/018-esm.mjs`，在仓库根目录执行 `node examples/lessons/018-esm.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **陌生名词**：这一讲会先遇到 TDZ；它们会在 L2 展开，这里按字面理解即可，不必停下来查资料。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## ESM 把加载拆成三个独立阶段

「CJS 与 ESM 对照」按「维度」列出 5 项；「CommonJS」一列依次是 运行时同步 require、值（`module.exports` 对象）、不支持，对应的「维度」是 加载时机、导出语义、顶层 await。

示例演示 await `import('node:path')` 的动态导入、`import.meta.url` 的形态，以及用 createRequire 桥接 CJS。顶层 await 能直接写，是因为整个文件在 ESM 求值阶段执行。

先把「活绑定」的范围划清楚：导入变量与导出变量指向同一个绑定，导出方后续赋值会实时反映到所有导入方。后面凡是用到这个词的判断，都以此处定义为准。

**CJS 与 ESM 对照**

| 维度 | CommonJS | ESM |
| --- | --- | --- |
| 加载时机 | 运行时同步 require | 解析/实例化/求值三阶段 |
| 导出语义 | 值（`module.exports` 对象） | 活绑定 |
| 顶层 await | 不支持 | 支持 |
| 循环引用 | 拿到未填充完的 exports | 可能触发 TDZ |
| 静态分析 | 困难 | 天然支持 |


## 解析、实例化、求值各做什么

<ConceptDiagram type='flow3' title='ESM 加载的三个独立阶段' labels='解析::建立静态 import 关系|实例化::为导出创建绑定，值未填|求值::按依赖顺序执行顶层代码' caption='循环引用时读到未初始化绑定，正是因为实例化只建绑定、求值才填值；TDZ 与顶层 await 的行为都从这三阶段推出来。' />


解析阶段只处理静态 import/export 并构建模块图；实例化阶段为每个导出创建绑定（此时还没有值，存在暂时性死区）；求值阶段按依赖顺序执行顶层代码并填值。顶层 await 让求值阶段可以等待。

ESM 的三阶段不是实现细节，而是语义来源：解析阶段建静态模块图，实例化阶段为导出创建绑定但不填值，求值阶段按深度优先执行顶层代码。顶层 await 因为求值阶段可等待而合法，循环引用里的 TDZ 因为绑定已建、值未填而出现。

「顶层 await 能用的根本原因？」的正确答案是「ESM 求值阶段允许异步等待」：CJS 同步执行模型没有可等待的求值阶段。

本讲的核心结论：ESM 三阶段：解析建图 → 实例化建绑定 → 求值填值；导出是活绑定，循环引用可能触发暂时性死区；顶层 await 合法，import 说明符必须静态可分析；ESM 里用 `import.meta.url` / createRequire 补齐 CJS 能力。

把 ESM 与打包器连起来：静态结构让 tree-shaking 与并行加载成为可能；动态 `import()` 会形成新的分块边界。理解静态/动态的差别，才能判断哪些代码会被拆包。

动手验证时，「基础：换算 __dirname」对应的是：在 .mjs 里打印当前文件所在目录，并说明为什么不能直接拼字符串。


## 解析、实例化、求值

活绑定意味着「导入的不是拷贝而是一条指向导出变量的连接」。这解释了为什么 ESM 循环引用里读 const 会进暂时性死区：绑定已建立但尚未赋值。也解释了为什么把逻辑放进函数再调用通常能避开问题——那时求值已完成。

验证 TDZ 可以写两个互相 import 的模块，一个在顶层读另一个的 const，观察报错；再改成函数内读取，确认求值完成后可用。差异就是三阶段分离的直接后果。


## 活绑定与静态性


ESM 导出的是绑定的引用而不是值快照，导出方后续赋值会被导入方看到。静态模块结构让打包器与引擎能做 tree-shaking、预解析与并行加载，但也意味着不能动态拼接 import 说明符（需要 `import()` 动态导入）。

「动态场景的两种写法」不是两种可以互换的写法：静态 import这一侧，说明符必须是字面量，可被静态分析与预加载；动态 import()这一侧，返回 Promise，在运行时决定加载哪个模块。

import 说明符必须是静态可分析的字面量，运行时决定加载目标要用 await `import(expr)`。`import.meta.url` 是模块自身的 file: URL，配合 fileURLToPath 与 new URL 可以替代 __dirname/__filename；直接拼字符串处理路径会在空格与百分号编码上出错。

「循环引用里顶层读 const 报 TDZ」的根因：绑定已建、值未填。延迟到函数内读取，或抽公共模块。

<CodeTabs title='动态场景的两种写法' :tabs='[{"label":"静态 import","code":"import fs from &#39;node:fs&#39;","note":"说明符必须是字面量，可被静态分析与预加载。"},{"label":"动态 import()","code":"const name = &#39;node:&#39; + mod\nconst m = await import(name)","note":"返回 Promise，在运行时决定加载哪个模块。"}]' />


## 活绑定与 CJS 值导出的差别

活绑定与值导出的差别可以用一个实验看清：导出 let n 并在函数里修改，CJS 导入方拿到的是拷贝，ESM 导入方会读到新值。这也是为什么 ESM 能被静态分析、tree-shaking 与并行加载，而 CJS 只能在运行时确定依赖。

「ESM 导出的是？」的正确答案是「活绑定」：导出方后续赋值会被导入方观察到，这是与 CJS 最重要的语义差别。

「在 ESM 里直接用 __dirname」的根因：该变量由 CJS 包装函数注入，ESM 没有。用 `import.meta.url` + fileURLToPath。

「进阶：验证活绑定」要验证的是：写两个 ESM 模块，一个导出 let 并在函数里修改，另一个导入后观察值随时间变化。动手时把 「导出 let 而非 const」、「用定时器观察」 作为观察点。导入方读到的是绑定，inc 之后会看到新值；CJS 的值导出不具备这个语义。

**观察活绑定与动态导入**

```js
import { createRequire } from 'node:module'
const require = createRequire(import.meta.url)

// 用内置模块演示 import() 的动态导入形态
const path = await import('node:path')
console.log('动态导入:', typeof path.join)

// ESM 的 import.meta.url 是模块自身的 URL
console.log('当前模块 URL:', import.meta.url.startsWith('file:'))

// 顶层 await 只在 ESM 求值阶段合法
const started = await Promise.resolve('求值完成')
console.log(started)

// createRequire 是在 ESM 里加载 CommonJS 的官方桥
console.log('桥接 CJS:', typeof require('node:os').platform)
```

<OutputBox title='观察活绑定与动态导入 · 运行结果' output='动态导入: function\n当前模块 URL: true\n求值完成\n桥接 CJS: function' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## import 说明符必须静态可分析

「用变量拼接静态 import 路径」的根因：静态解析阶段不接受表达式。改用 await `import(expr)`。

ESM 里没有 CommonJS 的五个注入参数，也没有 require。需要加载 CJS 时用 `createRequire(import.meta.url)`，需要读包内 JSON 时用 fs 显式读取并 `JSON.parse`，或用 import assertions/with 语法（取决于 Node 版本）。

import 说明符必须静态可分析，需要运行时决定就改用 await `import()`。ESM 里没有 __dirname/__filename，要用 `import.meta.url` 配合 fileURLToPath 换算；在 ESM 里加载 CJS 用 createRequire。双包发布时给 import 与 require 分别指向正确制式的实现文件。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 在 ESM 里直接用 __dirname | 该变量由 CJS 包装函数注入，ESM 没有 | 用 `import.meta.url` + fileURLToPath |
| 用变量拼接静态 import 路径 | 静态解析阶段不接受表达式 | 改用 await `import(expr)` |
| 循环引用里顶层读 const 报 TDZ | 绑定已建、值未填 | 延迟到函数内读取，或抽公共模块 |


## 在 .mjs 里换算 __dirname

填空处要补的是 `import.meta.url`。ESM 里用模块自身 URL 定位目录。`import.meta.url` 是 file: URL，配合 new `URL('.', ...)` 与 fileURLToPath 可替代 __dirname。

关于「ESM 里 `console.log`(__dirname) 会？」，先自己给出判断再往下看：__dirname/__filename 来自 CommonJS 的包装函数，ESM 里要用 `import.meta.url` 换算。

把迁移成本列清楚：包.json 里的 type、文件扩展名、exports 条件、顶层 await、__dirname 换算、测试框架兼容性、监控 SDK 的加载方式。逐项验证后再切，比先改文件再逐个修报错省事得多。

「基础：换算 __dirname」要验证的是：在 .mjs 里打印当前文件所在目录，并说明为什么不能直接拼字符串。动手时把 「用 new `URL('.', import.meta.url)`」、「处理空格与百分号编码」 作为观察点。URL 语义会处理路径分隔符与编码，比手写字符串切片可靠。

动手验证时，「进阶：验证活绑定」对应的是：写两个 ESM 模块，一个导出 let 并在函数里修改，另一个导入后观察值随时间变化。

<Exercise title='基础：换算 __dirname' task='在 .mjs 里打印当前文件所在目录，并说明为什么不能直接拼字符串。' :hints='["用 new URL(&#39;.&#39;, import.meta.url)","处理空格与百分号编码"]' solution='const dir = fileURLToPath(new URL(&#39;.&#39;, import.meta.url))\nconsole.log(dir)' explain='URL 语义会处理路径分隔符与编码，比手写字符串切片可靠。' />

<Exercise title='进阶：验证活绑定' task='写两个 ESM 模块，一个导出 let 并在函数里修改，另一个导入后观察值随时间变化。' :hints='["导出 let 而非 const","用定时器观察"]' solution='// counter.mjs\nexport let n = 0\nexport const inc = () =&gt; ++n' explain='导入方读到的是绑定，inc 之后会看到新值；CJS 的值导出不具备这个语义。' />

<Predict no='018-1' q='ESM 里 console.log(__dirname) 会？' :options='["ReferenceError","打印目录","打印 undefined","打印 file URL"]' answer='0' output='ReferenceError' explain='__dirname/__filename 来自 CommonJS 的包装函数，ESM 里要用 import.meta.url 换算。' />

<FillBlank no='018-2' tpl='import { fileURLToPath } from &#39;node:url&#39;\nconst dir = fileURLToPath(new URL(&#39;.&#39;, ___))' :answers='["import.meta.url"]' hint='ESM 里用模块自身 URL 定位目录。' explain='import.meta.url 是 file: URL，配合 new URL(&#39;.&#39;, ...) 与 fileURLToPath 可替代 __dirname。' />

<Quiz no='018-3' q='ESM 导出的是？' :options='["值的拷贝","活绑定","JSON 字符串","模块对象的快照"]' answer='1' explain='导出方后续赋值会被导入方观察到，这是与 CJS 最重要的语义差别。' />

<Quiz no='018-4' q='顶层 await 能用的根本原因？' :options='["V8 特殊优化","Node 全局是 async","ESM 求值阶段允许异步等待","package.json 配置"]' answer='2' explain='CJS 同步执行模型没有可等待的求值阶段。' />


## 三阶段模型解释了 TDZ 与顶层 await

为什么 import 必须写在顶层？为什么 ESM 里循环引用有时报 TDZ 而不是拿到 undefined？为什么 import 的路径不能拼接变量？这些都是三阶段模型的直接后果。

两种模块制式都清楚了，下一讲解决工程里最现实的问题：一个包如何同时被两者正确消费。

收束时把这一讲和第 19 讲的双包发布连起来：exports 条件决定运行时加载哪个文件，三阶段决定 ESM 行为。发布配置与语言模型对齐，包才不会在不同消费者里表现不一致。

把活绑定和状态共享连起来：导出 let 并在运行时修改，所有导入方都会看到新值；这既是能力也是陷阱，若把它当常量用，行为会随调用时机变化。

关于「解析、实例化、求值」：解析阶段只处理静态 import/export 并构建模块图；实例化阶段为每个导出创建绑定（此时还没有值，存在暂时性死区）；求值阶段按依赖顺序执行顶层代码并填值。

<KnowledgeCard title='第 018 讲 · 一页纸速记' :points='["ESM 三阶段：解析建图 → 实例化建绑定 → 求值填值","导出是活绑定，循环引用可能触发暂时性死区","顶层 await 合法，import 说明符必须静态可分析","ESM 里用 import.meta.url / createRequire 补齐 CJS 能力"]' :pitfalls='["在 ESM 里直接用 __dirname","用变量拼接静态 import 路径","循环引用里顶层读 const 报 TDZ"]' summary='两种模块制式都清楚了，下一讲解决工程里最现实的问题：一个包如何同时被两者正确消费。' />


<CheckList id='LESSON-018' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「ESM 三阶段：解析建图 → 实例化建绑定 → 求值填值」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/018-esm.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：换算 __dirname」：在 .mjs 里打印当前文件所在目录，并说明为什么不能直接拼字符串。","遇到「在 ESM 里直接用 __dirname」时，能说出原因并给出修正：用 import.meta.url + fileURLToPath"]' />

---

配套示例：`examples/lessons/018-esm.mjs`，运行 `node examples/lessons/018-esm.mjs` 即可复现本讲主示例。

[上一讲](/runtime/commonjs) · [返回课程总目录](/guide/curriculum) · [下一讲](/runtime/dual-package)
