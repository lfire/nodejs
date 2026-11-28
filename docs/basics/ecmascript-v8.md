---
title: 第 006 讲 ECMAScript、宿主环境与 V8 的分工
description: 能区分语言标准、宿主 API 与引擎职责；JavaScript 语言地基 · 基础 · 约 40 分钟
---

# 第 006 讲 · ECMAScript、宿主环境与 V8 的分工

写 Node 时你会同时碰到三套东西：ECMAScript 规定的语法与内置对象、宿主环境注入的 API、以及 V8 内部的编译与优化策略。这一讲把三者拆开，因为后面很多「为什么这样写更快」「为什么这个 API 在浏览器里没有」都要靠这条分界线回答。

<StageHeader stage='JavaScript 语言地基' level='基础' time='40 分钟' goal='能区分语言标准、宿主 API 与引擎职责' prereq='第 003 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/006-ecmascript-v8.mjs`，在仓库根目录执行 `node examples/lessons/006-ecmascript-v8.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **陌生名词**：这一讲会先遇到 GC、火焰图、AST、字节码；它们会在 L5、L11 展开，这里按字面理解即可，不必停下来查资料。
- **怎么练**：先跑通示例，按代码里 `console.log` 的先后顺序对照输出框；再按讲义里的小练习只改一处（数值、路径或开关），看是哪一行输出跟着变。
- **时间怎么分配**：这一讲标注约 40 分钟，建议 12 分钟读讲义、20 分钟跑与改示例、8 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 同一行 const x = 1 分属三层

第 001 讲已经用一句话把「语言 / 引擎 / 运行时」分开过，这一讲不是重讲一遍，而是把那条分界线用起来：看到任意一个 API，要能判断它来自 ECMAScript 规范、Node 宿主注入，还是引擎实现细节。判断方法是「换一个运行时，它还在不在」——Promise 在浏览器和 Node 里都在，属于规范；`node:fs` 只在 Node 里，属于宿主；Ignition 与 TurboFan 换了引擎就没了，属于实现。能这样归类，后面看到「为什么这个 API 在浏览器里没有」「为什么这样写更快」就不用再猜。

同样一行 const x = 1，在规范里是词法声明，在 V8 里可能被优化成常量，在 Node 里还牵涉模块作用域。规范只约束可观察行为，不规定实现方式，于是 V8 可以自由做隐藏类、内联缓存和推测优化；宿主则负责注入规范之外的能力。把这三层的职责分开，是理解后面所有性能与兼容性问题的前提。

同样一行 const x = 1，在规范里是词法声明，在 V8 里可能被优化成常量，在 Node 里还牵涉模块作用域。混着谈会让人以为「JS 就是解释器逐行读」，从而误解闭包、提升与性能。

「同一个能力的两处来源」不是两种可以互换的写法：规范定义这一侧，任何符合 ECMAScript 的引擎都必须提供；宿主提供这一侧，只有 Node 提供，浏览器里没有这个模块。

「三层职责对照」按「层」划分：ECMAScript 对应 语法、类型、内置对象、执行语义；宿主（Node / 浏览器） 对应 可被 JS 调用的宿主能力；引擎（V8） 对应 编译、执行、内存与优化策略。最后一列「典型例子」依次是 Promise、Proxy、迭代协议；`node:fs`、process、DOM、fetch；Ignition、TurboFan、GC、隐藏类。

示例用 typeof 分别检查语言内置（Object、Promise）、Node 注入（process、Buffer、setImmediate）以及浏览器才有的 document，再确认 Inspector 是否可用。这几行把三层边界变成可观察的结果，比记名词更直观。

ECMAScript 由 TC39 制定，只规定语法、内置对象与可观察行为；宿主负责提供超出语言本身的能力。浏览器给 DOM、window 与 fetch，Node 给 process、Buffer、node: 模块。规范允许不同实现采用不同优化路径，只要观察结果一致——这是 V8 能做隐藏类、内联缓存与推测优化的前提。

规范只约束「可观察行为」，不约束实现。这让 V8 可以做隐藏类、内联缓存、逃逸分析等激进优化，只要观测结果不变。副作用是：那些依赖对象形状稳定的优化，可能因为你中途 delete 属性或改变类型而失效——这是 L5 会展开的性能主线。

**区分语言内置与宿主注入**

```js
import inspector from 'node:inspector'

console.log('语言内置:', typeof Object, typeof Promise, typeof Array.from)
console.log('Node 注入:', typeof process, typeof Buffer, typeof setImmediate)
console.log('浏览器没有 node: 前缀模块:', typeof globalThis.document)

const src = 'function add(a, b) { return a + b }'
console.log('这段源码由 V8 解析并编译，长度', src.length)
console.log('Inspector 可用，可做 CPU/堆采样:', typeof inspector.Session === 'function')
```

<LineByLine title='逐行拆解 · 区分语言内置与宿主注入' code='import inspector from &#39;node:inspector&#39;\n\nconsole.log(&#39;语言内置:&#39;, typeof Object, typeof Promise, typeof Array.from)\nconsole.log(&#39;Node 注入:&#39;, typeof process, typeof Buffer, typeof setImmediate)\nconsole.log(&#39;浏览器没有 node: 前缀模块:&#39;, typeof globalThis.document)\n\nconst src = &#39;function add(a, b) { return a + b }&#39;\nconsole.log(&#39;这段源码由 V8 解析并编译，长度&#39;, src.length)\nconsole.log(&#39;Inspector 可用，可做 CPU/堆采样:&#39;, typeof inspector.Session === &#39;function&#39;)' :notes='["从 node:inspector 取到后面要用的能力；这是宿主提供的模块，不是语言内置。","空行，把前后两段逻辑分开。","把 &#39;语言内置:&#39;, typeof Object, type 打印到终端，用来核对这一步是否符合预期。","把 &#39;Node 注入:&#39;, typeof process, 打印到终端，用来核对这一步是否符合预期。","把 &#39;浏览器没有 node: 前缀模块:&#39;, typeof 打印到终端，用来核对这一步是否符合预期。","空行，把前后两段逻辑分开。","声明 src，保存后面步骤要用的值。","把 &#39;这段源码由 V8 解析并编译，长度&#39;, src.len 打印到终端，用来核对这一步是否符合预期。","把 &#39;Inspector 可用，可做 CPU/堆采样:&#39;, 打印到终端，用来核对这一步是否符合预期。"]' />

<OutputBox title='区分语言内置与宿主注入 · 运行结果' output='语言内置: function function function\nNode 注入: object function function\n浏览器没有 node: 前缀模块: undefined\n这段源码由 V8 解析并编译，长度 36\nInspector 可用，可做 CPU/堆采样: true' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


### ECMAScript 约束可观察行为

**规范、宿主与引擎**

ECMAScript 只规定语言行为；WHATWG / Node 各自提供宿主 API（浏览器给 DOM，Node 给 fs/http）；V8 负责把源码变成可执行代码并管理堆。规范允许实现有不同的优化路径，只要可观察行为一致。

**三层职责对照**

| 层 | 定义什么 | 典型例子 |
| --- | --- | --- |
| ECMAScript | 语法、类型、内置对象、执行语义 | Promise、Proxy、迭代协议 |
| 宿主（Node / 浏览器） | 可被 JS 调用的宿主能力 | `node:fs`、process、DOM、fetch |
| 引擎（V8） | 编译、执行、内存与优化策略 | Ignition、TurboFan、GC、隐藏类 |


### 从源码到字节码


V8 先解析成 AST，Ignition 生成字节码并收集反馈，热点函数再由 TurboFan 优化为机器码；若类型反馈失效会去优化回退。所以 JS 不是「逐行解释」，也不是传统意义上的静态编译。

<CodeTabs title='同一个能力的两处来源' :tabs='[{"label":"规范定义","code":"Promise.resolve(1).then(console.log)","note":"任何符合 ECMAScript 的引擎都必须提供。"},{"label":"宿主提供","code":"import fs from &#39;node:fs&#39;\nawait fs.promises.readFile(&#39;a.txt&#39;, &#39;utf8&#39;)","note":"只有 Node 提供，浏览器里没有这个模块。"}]' />


## AST、Ignition 字节码与 TurboFan

V8 先把源码解析成 AST，Ignition 生成字节码并收集类型反馈，热点函数再由 TurboFan 依据反馈编译成机器码。若后来的输入违反假设，比如参数从数字变成字符串，就会去优化回字节码重新收集。JS 既不是逐行解释，也不是传统静态编译，而是持续维护一组关于输入相似性的假设。

V8 的流水线可以再细：Parser 生成 AST，Ignition 生成字节码并收集类型反馈，Sparkplug 做一层快速非优化机器码，TurboFan 再对真正热点做推测优化。反馈向量记录调用点见过的类型与对象形状；假设被打破就 deopt 回字节码。所谓「JS 变快」是这条链持续工作的结果，不是解释执行变快。

填空处要补的是 `Ignition`。这是 V8 的解释器/字节码生成组件。Ignition 同时收集类型反馈，供 TurboFan 做推测优化；反馈不成立就 deopt 回字节码。

先把「JIT」的范围划清楚：Just-In-Time：运行时根据收集到的类型反馈把热点字节码编译成机器码，假设失效时回退。后面凡是用到这个词的判断，都以此处定义为准。

隐藏类与内联缓存把「对象像哈希表」的直觉修正过来：属性访问先查隐藏类得到偏移，内联缓存记住最近见过的形状。构造顺序不同、中途 delete、混用类型都会生成新形状或让缓存变多态，超多态会退化成哈希查找。这也是构造时一次写全字段比事后补字段更快的原因。

「以为 JS 逐行解释所以没有编译期」的根因：V8 有解析、字节码与 JIT 优化阶段。读性能问题时用 --trace-opt / 火焰图。

「把 fetch 说成「Node 发明的 API」」的根因：fetch 来自 Web 标准，Node 18+ 才内置实现。区分标准来源与运行时实现。

「用 Node 特有全局写通用库」的根因：代码在浏览器或边缘运行时直接崩。只依赖规范能力，或按条件导出适配层。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 把 fetch 说成「Node 发明的 API」 | fetch 来自 Web 标准，Node 18+ 才内置实现 | 区分标准来源与运行时实现 |
| 以为 JS 逐行解释所以没有编译期 | V8 有解析、字节码与 JIT 优化阶段 | 读性能问题时用 --trace-opt / 火焰图 |
| 用 Node 特有全局写通用库 | 代码在浏览器或边缘运行时直接崩 | 只依赖规范能力，或按条件导出适配层 |


## 把 API 归到它该在的一层

「V8 的 TurboFan 主要做什么？」的正确答案是「把热点函数优化成机器码」：Ignition 生成字节码并收集反馈，TurboFan 负责热点优化，反馈失效时去优化。

关于「在浏览器里执行 import fs from '`node:fs`' 会怎样？」，先自己给出判断再往下看：模块解析属于宿主职责；node: 前缀是 Node 特有的内置模块命名空间。

「Promise 属于哪一层？」的正确答案是「ECMAScript 语言内置」：Promise 由规范定义，任何合规引擎都提供；Node 只是也实现了它。

跨运行时的库只依赖 ECMAScript 能力，宿主专属能力要放在适配层并做能力探测；node: 前缀模块在浏览器和多数边缘运行时里都不存在。热路径上尽量保持对象形状稳定、参数类型单一，比手写微优化有效得多。判断某个 API 属于哪一层，可以直接查 builtinModules 与全局对象的来源。

「基础：给 API 分类」要验证的是：把 Promise、fetch、process、Buffer、Proxy 分成「语言 / 宿主 / 引擎」三类，并写出判断依据。动手时把 「看它是否属于 ECMAScript 规范」、「看是否需要模块导入」 作为观察点。判断依据是「规范是否要求」，而不是「用起来像不像内置」。

「进阶：观察一次去优化」要验证的是：写一个先传数字再传字符串的热点函数，用 --trace-deopt 观察反馈失效。动手时把 「node --trace-deopt 文件名」、「保持函数被调用足够多次」 作为观察点。参数类型变化让基于反馈的优化假设失效，V8 会丢弃优化代码回到字节码。

观测优化行为可以用 --trace-opt 与 --trace-deopt；观测宿主能力用 builtinModules 与 globalThis；观测语言支持用 node -p 跑一小段语法探针。三条命令分别对应引擎、宿主与规范。

动手验证时，「基础：给 API 分类」对应的是：把 Promise、fetch、process、Buffer、Proxy 分成「语言 / 宿主 / 引擎」三类，并写出判断依据。

<Exercise title='基础：给 API 分类' task='把 Promise、fetch、process、Buffer、Proxy 分成「语言 / 宿主 / 引擎」三类，并写出判断依据。' :hints='["看它是否属于 ECMAScript 规范","看是否需要模块导入"]' solution='console.log(typeof Promise, typeof process, typeof Buffer)' explain='判断依据是「规范是否要求」，而不是「用起来像不像内置」。' />

<Exercise title='进阶：观察一次去优化' task='写一个先传数字再传字符串的热点函数，用 --trace-deopt 观察反馈失效。' :hints='["node --trace-deopt 文件名","保持函数被调用足够多次"]' solution='function f(x) { return x + 1 }\nfor (let i = 0; i &lt; 1e5; i++) f(i)\nf(&#39;a&#39;)' explain='参数类型变化让基于反馈的优化假设失效，V8 会丢弃优化代码回到字节码。' />

<Predict no='006-1' q='在浏览器里执行 import fs from &#39;node:fs&#39; 会怎样？' :options='["解析失败：没有该模块","正常拿到 fs 模块","自动降级为空对象","由 V8 提供 polyfill"]' answer='0' output='解析失败：没有该模块' explain='模块解析属于宿主职责；node: 前缀是 Node 特有的内置模块命名空间。' />

<FillBlank no='006-2' tpl='V8 先由 ___ 生成字节码，热点函数再交给 TurboFan 优化。' :answers='["Ignition"]' hint='这是 V8 的解释器/字节码生成组件。' explain='Ignition 同时收集类型反馈，供 TurboFan 做推测优化；反馈不成立就 deopt 回字节码。' />

<Quiz no='006-3' q='Promise 属于哪一层？' :options='["宿主 API","ECMAScript 语言内置","V8 私有实现","Node 标准库"]' answer='1' explain='Promise 由规范定义，任何合规引擎都提供；Node 只是也实现了它。' />

<Quiz no='006-4' q='V8 的 TurboFan 主要做什么？' :options='["解析 HTTP 报文","管理文件描述符","把热点函数优化成机器码","实现 npm 依赖解析"]' answer='2' explain='Ignition 生成字节码并收集反馈，TurboFan 负责热点优化，反馈失效时去优化。' />


## 三层分界线会反复出现在后面

验证三层边界有个很直接的办法：把 builtinModules 打出来，看看哪些是 Node 内置；再检查 globalThis 上哪些属性来自宿主；最后用 --trace-opt 观察一个函数何时被优化、何时 deopt。这三项把「规范/宿主/引擎」从名词变成可观察的事实。

宿主能力的边界在跨平台代码里最明显：`node:fs`、`node:net`、process 在浏览器里没有，Web 标准的 Request/Response/ReadableStream 在多数运行时都有。写通用库时把宿主相关能力隔离到适配层，用能力探测（typeof、动态 import 加 try/catch）而不是假设，才能一份代码多端运行。

这条分界线会在后面反复用到。接下来从最容易被误解、又最影响 Node 内存与异步行为的闭包开始。

收束时问自己：看到一个新的 API，能否立刻说出它属于哪一层、升级哪个组件会影响它、换成另一个运行时是否还存在。三问能答，三层分工才算真正建立。

本讲的核心结论：ECMAScript 定语义、宿主定 API、V8 定编译与内存策略；V8 走 AST → Ignition 字节码 → TurboFan 热点优化，反馈失效会去优化；可观察行为由规范约束，实现方式由引擎自由选择；跨运行时代码只依赖规范能力，宿主能力要做适配。

把三层职责和兼容问题连起来：语言特性（如可选链、BigInt）取决于 V8 版本，宿主 API 取决于 Node 版本与运行时，优化行为取决于引擎实现。排查「某环境能跑某环境报错」时按这三条依次查。

把三层边界写进库的设计：公共 API 只用规范能力，宿主能力放适配层并在入口做能力探测；优化相关假设写在注释里（参数类型单一、形状稳定），避免后来者无意破坏。

动手验证时，「进阶：观察一次去优化」对应的是：写一个先传数字再传字符串的热点函数，用 --trace-deopt 观察反馈失效。

<KnowledgeCard title='第 006 讲 · 一页纸速记' :points='["ECMAScript 定语义、宿主定 API、V8 定编译与内存策略","V8 走 AST → Ignition 字节码 → TurboFan 热点优化，反馈失效会去优化","可观察行为由规范约束，实现方式由引擎自由选择","跨运行时代码只依赖规范能力，宿主能力要做适配"]' :pitfalls='["把 fetch 说成「Node 发明的 API」","以为 JS 逐行解释所以没有编译期","用 Node 特有全局写通用库"]' summary='这条分界线会在后面反复用到。接下来从最容易被误解、又最影响 Node 内存与异步行为的闭包开始。' />


<CheckList id='LESSON-006' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「ECMAScript 定语义、宿主定 API、V8 定编译与内存策略」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/006-ecmascript-v8.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：给 API 分类」：把 Promise、fetch、process、Buffer、Proxy 分成「语言 / 宿主 / 引擎」三类，并写出判断依据。","遇到「把 fetch 说成「Node 发明的 API」」时，能说出原因并给出修正：区分标准来源与运行时实现"]' />

---

配套示例：`examples/lessons/006-ecmascript-v8.mjs`，运行 `node examples/lessons/006-ecmascript-v8.mjs` 即可复现本讲主示例。

[上一讲](/guide/roadmap) · [返回课程总目录](/guide/curriculum) · [下一讲](/basics/scope-closure)
