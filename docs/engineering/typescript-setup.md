---
title: 第 063 讲 TypeScript 接入：配置、编译与运行
description: 能在 ESM / CJS 项目里正确配置编译与类型检查；工程化、TypeScript 与测试 · 基础 · 约 50 分钟
---

# 第 063 讲 · TypeScript 接入：配置、编译与运行

TypeScript 接入 Node 的难点不是语法，而是配置：模块系统、模块解析策略、编译目标、声明文件与运行时执行方式必须互相匹配。这一讲给出一套能同时跑通类型检查、构建与调试的配置矩阵。

<StageHeader stage='工程化、TypeScript 与测试' level='基础' time='50 分钟' goal='能在 ESM / CJS 项目里正确配置编译与类型检查' prereq='第 019 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/063-typescript-setup.mjs`，在仓库根目录执行 `node examples/lessons/063-typescript-setup.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。
- **进阶练习**：本讲有练习会用到 tsc 等外部服务或框架；主示例仍然零依赖可跑。没有环境时先跳过进阶练习，按讲义思路用内置模块做等价推演，不必为了这一讲去搭一套集群。


## TypeScript 不改 Node 的模块规则

TypeScript 接入 Node 的难点不是语法，而是配置矩阵：模块系统、解析策略、编译目标与运行时执行方式必须互相匹配。

为什么 tsconfig 里 module 写 ESNext 但运行时报 require 未定义？为什么 node: 前缀的类型提示找不到？为什么改了 .ts 但运行还是旧代码？

TypeScript 只做静态检查与转译，不改变 Node 的模块解析规则。module: NodeNext 的意义正是让编译器的解析行为与 Node 运行时保持一致：它读取最近的 `package.json` 的 type 字段来决定输出 ESM 还是 CJS，并对 import 路径的扩展名提出要求。

**读取并核对一份 tsconfig**

```js
import { readFileSync, existsSync } from 'node:fs'

const demo = {
  compilerOptions: {
    target: 'ES2022',
    module: 'NodeNext',
    moduleResolution: 'NodeNext',
    outDir: 'dist',
    rootDir: 'src',
    strict: true,
    noEmitOnError: true,
    esModuleInterop: true,
    skipLibCheck: true,
    types: ['node'],
  },
  include: ['src/**/*.ts'],
  exclude: ['node_modules', 'dist'],
}
console.log('module / resolution:', demo.compilerOptions.module, demo.compilerOptions.moduleResolution)
console.log('输出目录:', demo.compilerOptions.outDir, '严格模式:', demo.compilerOptions.strict)
console.log('内置类型包:', demo.compilerOptions.types.join(','))
console.log('package.json 里 type:', existsSync(new URL('../../package.json', import.meta.url)) ? 'module' : '(无)')
console.log('运行方式：tsc && node dist/index.js，或 tsx / node --experimental-strip-types')
```

<OutputBox title='读取并核对一份 tsconfig · 运行结果' output='module / resolution: NodeNext NodeNext\n输出目录: dist 严格模式: true\n内置类型包: node\npackage.json 里 type: module\n运行方式：tsc &amp;&amp; node dist/index.js，或 tsx / node --experimental-strip-types' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 四组关键配置互相牵制

四组配置互相牵制：target 决定生成语法级别；module/moduleResolution 决定模块制式与解析算法；outDir/rootDir 决定产物结构；strict 与 noEmit 决定检查强度与是否产出文件。ESM 项目通常用 NodeNext 成对设置 module 与 moduleResolution。

填空处要补的是 `moduleResolution`。与 module 成对出现的解析策略。两者不一致是「类型检查过了但运行时找不到模块」的常见根因。

「ESM 项目里 module/moduleResolution 推荐？」的正确答案是「NodeNext / NodeNext」：NodeNext 让编译器遵循 Node 自己的解析规则与 `package.json` type。

动手验证时，「基础：跑通三步」对应的是：建一个最小 TS 项目，分别执行 tsc --noEmit、tsc、node dist/index.js 并说明各步作用。

**配置与症状**

| 配置项 | 写错会出现 | 建议 |
| --- | --- | --- |
| module / moduleResolution | require 未定义 / 找不到模块 | ESM 用 NodeNext 成对设置 |
| target | 语法被降级或运行时不支持 | 按 Node LTS 选 ES2022+ |
| types | 缺 node: 提示或全局被污染 | 显式写 ['node'] |
| outDir / rootDir | 产物路径错位 | 保持 src → dist 映射 |


## module 与 moduleResolution 要成对

「配置与症状」按「配置项」划分：module / moduleResolution 对应 require 未定义 / 找不到模块；target 对应 语法被降级或运行时不支持；types 对应 缺 node: 提示或全局被污染。后面几项同样落在这套划分里：outDir / rootDir 对应 产物路径错位。最后一列「建议」依次是 ESM 用 NodeNext 成对设置；按 Node LTS 选 ES2022+；显式写 ['node']；保持 src → dist 映射。

「module 与 moduleResolution 不成对」的根因：编译器解析与运行时不一致。统一用 NodeNext。

双包发布时类型声明要按条件导出：import 指向 .d.mts，require 指向 .d.cts，并在 exports 里与运行时入口一一对齐。发布前用两种模块制式各消费一次，能提前发现类型与运行时错位。

动手验证时，「进阶：处理双包类型声明」对应的是：给一个同时提供 import/require 的包写 types 条件导出，验证两种消费者的提示都正确。


## target、lib、types 各管一段

target 决定生成的 JS 级别，module/moduleResolution 决定模块制式与解析算法，NodeNext 会跟随 `package.json` 的 type 决定输出 ESM 还是 CJS。@types/node 提供内置 API 声明，lib 决定可用标准库。

「服务端项目里引入 DOM lib」的根因：全局类型误导，误用浏览器 API。lib 只声明 ES 标准库，types 限定 node。

「@types/node 提供的是？」的正确答案是「Node 内置模块的类型声明」：类型与运行时是两回事，它由 DefinitelyTyped 维护。

把 types 与 lib 连起来：纯服务端项目不该引入 DOM，types 限定全局声明避免第三方污染。

关于「四组关键配置」：target 决定生成的 JS 语法级别；module/moduleResolution 决定模块制式与解析算法（NodeNext 会跟随 `package.json` 的 type）；outDir/rootDir 管产物结构；strict 与 noEmit 决定检查强度与是否产出文件。

检查、编译、运行是三条独立命令，都要进 CI。ESM 项目里 module 与 moduleResolution 成对用 NodeNext；双包发布时类型声明也要按条件导出对齐。


## 类型从 @types/node 与库自带声明来

**类型从哪来**

Node 内置 API 的类型来自 @types/node；库自带类型时优先用自带的。lib 指定可用的标准库声明（DOM 不该出现在纯服务端项目里）。types 字段可限制自动包含的全局类型，避免第三方包污染全局。

类型来自三条路径：库自带 .d.ts、@types/* 社区声明、项目内的 declarations。types 字段限制自动包含的全局类型，避免第三方包污染全局；lib 指定可用标准库，纯服务端项目不该引入 DOM。

关于「tsconfig 里 strict: false 意味着？」，先自己给出判断再往下看：严格模式是类型系统真正发挥作用的前提。

「进阶：处理双包类型声明」要验证的是：给一个同时提供 import/require 的包写 types 条件导出，验证两种消费者的提示都正确。动手时把 「exports 里可嵌套 types」、「准备 .d.mts 与 .d.cts」 作为观察点。类型声明与运行时入口要按同一套条件对齐。


## 检查、编译、运行是三条独立命令

检查、编译、运行是三条独立命令：tsc --noEmit 只检查，tsc 产出 dist，node dist/index.js 执行。三条都要进 CI；只跑 build 容易漏掉 noEmit 能抓到的类型问题。

本讲的核心结论：TypeScript 配置要与 Node 的模块规则对齐，ESM 用 NodeNext 成对设置；target 按 LTS 选，types 显式限定 node，别引入 DOM；检查、编译、运行是三条独立命令，都要进 CI；双包发布时类型声明也要按条件导出。

收束时把这一讲与第 64 讲类型设计、第 19 讲双包类型声明连起来：配置、契约、发布三处要对齐。

关于「类型从哪来」：Node 内置 API 的类型来自 @types/node；库自带类型时优先用自带的。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| module 与 moduleResolution 不成对 | 编译器解析与运行时不一致 | 统一用 NodeNext |
| 服务端项目里引入 DOM lib | 全局类型误导，误用浏览器 API | lib 只声明 ES 标准库，types 限定 node |
| 只靠 tsc --noEmit 不产出 dist | 线上没有可运行文件 | 检查、构建、运行三步分开且都进 CI |


## 跑通 tsc --noEmit、tsc、node dist

「只靠 tsc --noEmit 不产出 dist」的根因：线上没有可运行文件。检查、构建、运行三步分开且都进 CI。

「基础：跑通三步」要验证的是：建一个最小 TS 项目，分别执行 tsc --noEmit、tsc、node dist/index.js 并说明各步作用。动手时把 「写一条 npm run check」、「注意 ESM 扩展名」 作为观察点。检查、编译、执行职责不同，都要在 CI 里出现。

验证三条命令：tsc --noEmit、tsc、node dist/index.js 分别跑，确认检查、编译、执行职责独立。

**在本机复现这一讲**



```bash

node examples/lessons/063-typescript-setup.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/063-typescript-setup.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<CheckList id='L063' title='第 063 讲 · 落地自检' :items='["验证「module 与 moduleResolution 不成对」不会复现：统一用 NodeNext","验证「服务端项目里引入 DOM lib」不会复现：lib 只声明 ES 标准库，types 限定 node","完成练习「基础：跑通三步」"]' />

<Exercise title='基础：跑通三步' task='建一个最小 TS 项目，分别执行 tsc --noEmit、tsc、node dist/index.js 并说明各步作用。' :hints='["写一条 npm run check","注意 ESM 扩展名"]' solution='npx tsc --noEmit &amp;&amp; npx tsc &amp;&amp; node dist/index.js' explain='检查、编译、执行职责不同，都要在 CI 里出现。' />

<Exercise title='进阶：处理双包类型声明' task='给一个同时提供 import/require 的包写 types 条件导出，验证两种消费者的提示都正确。' :hints='["exports 里可嵌套 types","准备 .d.mts 与 .d.cts"]' solution='&quot;exports&quot;: { &quot;.&quot;: { &quot;import&quot;: { &quot;types&quot;: &quot;./i.d.mts&quot;, &quot;default&quot;: &quot;./i.mjs&quot; } } }' explain='类型声明与运行时入口要按同一套条件对齐。' />

<Predict no='063-1' q='tsconfig 里 strict: false 意味着？' :options='["编译更快","自动修复类型","不再产出 JS","关闭一整组严格检查，隐含 any 增多"]' answer='3' output='关闭一整组严格检查，隐含 any 增多' explain='严格模式是类型系统真正发挥作用的前提。' />

<FillBlank no='063-2' tpl='&quot;module&quot;: &quot;NodeNext&quot;,\n&quot;___&quot;: &quot;NodeNext&quot;' :answers='["moduleResolution"]' hint='与 module 成对出现的解析策略。' explain='两者不一致是「类型检查过了但运行时找不到模块」的常见根因。' />

<Quiz no='063-3' q='ESM 项目里 module/moduleResolution 推荐？' :options='["NodeNext / NodeNext","CommonJS / Node","ESNext / Classic","AMD / Node"]' answer='0' explain='NodeNext 让编译器遵循 Node 自己的解析规则与 package.json type。' />

<Quiz no='063-4' q='@types/node 提供的是？' :options='["运行时实现","Node 内置模块的类型声明","打包器","测试框架"]' answer='1' explain='类型与运行时是两回事，它由 DefinitelyTyped 维护。' />


## NodeNext 让编译器跟随运行时的解析行为

NodeNext 会读取最近的 `package.json` 的 type 来决定 .ts 输出 ESM 还是 CJS，并对相对 import 的扩展名提出要求。混用 ESM/CJS 时，编译器解析行为与 Node 运行时一致才不会「类型检查过了但运行找不到模块」。

把 moduleResolution 与运行时连起来：NodeNext 读取 `package.json` 的 type，编译器解析与 Node 一致才不会「类型过了运行找不到」。

<KnowledgeCard title='第 063 讲 · 一页纸速记' :points='["TypeScript 配置要与 Node 的模块规则对齐，ESM 用 NodeNext 成对设置","target 按 LTS 选，types 显式限定 node，别引入 DOM","检查、编译、运行是三条独立命令，都要进 CI","双包发布时类型声明也要按条件导出"]' :pitfalls='["module 与 moduleResolution 不成对","服务端项目里引入 DOM lib","只靠 tsc --noEmit 不产出 dist"]' summary='配置对了，下一讲把类型本身设计好：泛型、收窄与声明文件。' />


<CheckList id='LESSON-063' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「TypeScript 配置要与 Node 的模块规则对齐，ESM 用 NodeNext 成对设置」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/063-typescript-setup.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：跑通三步」：建一个最小 TS 项目，分别执行 tsc --noEmit、tsc、node dist/index.js 并说明各步作用。","遇到「module 与 moduleResolution 不成对」时，能说出原因并给出修正：统一用 NodeNext"]' />

---

配套示例：`examples/lessons/063-typescript-setup.mjs`，运行 `node examples/lessons/063-typescript-setup.mjs` 即可复现本讲主示例。

[上一讲](/engineering/project-layout) · [返回课程总目录](/guide/curriculum) · [下一讲](/engineering/type-design)
