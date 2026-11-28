---
title: 第 019 讲 双包共存、exports 映射与条件导出
description: 能为同一个包写出可被两种模块系统正确消费的导出；运行时、模块与包 · 进阶 · 约 50 分钟
---

# 第 019 讲 · 双包共存、exports 映射与条件导出

发布一个既要被 require 又要被 import 的包，最容易踩的不是语法，而是解析规则：exports 映射一旦存在就会封死子路径，条件导出的顺序还会决定谁拿到哪份文件。这一讲把双包发布讲成一套可检查的配置。

<StageHeader stage='运行时、模块与包' level='进阶' time='50 分钟' goal='能为同一个包写出可被两种模块系统正确消费的导出' prereq='第 018 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/019-dual-package.mjs`，在仓库根目录执行 `node examples/lessons/019-dual-package.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## exports 一旦出现就是唯一边界

exports 一旦声明就是唯一入口映射，main 被取代，未列出的子路径对外返回 ERR_PACKAGE_PATH_NOT_EXPORTED。这是把「内部实现」与「公开 API」显式分开的设计，不是兼容性倒退；发布前应主动列出允许的子路径，包括常用的 ./package.json。

「条件导出顺序」按「条件」划分：node 对应 Node 环境；import 对应 ESM 导入；require 对应 CJS 加载。后面几项同样落在这套划分里：browser 对应 打包器浏览器目标；default 对应 兜底。最后一列「注意事项」依次是 与 import/require 可组合嵌套；要指向 ESM 实现；要指向 CJS 实现；避免误用 node: 内置模块。

exports 是解析器层面的契约：Node 在解析阶段就按条件挑选目标文件，不会执行代码再判断。因此「加 exports 后内部路径失效」不是回归，而是边界收紧。双包的状态分裂问题则来自两个文件各自初始化，正确做法是让两份入口都 re-export 同一份核心实现。

先把「条件导出」的范围划清楚：按运行环境（import/require/node/browser）选择不同实现文件的 exports 子字段。后面凡是用到这个词的判断，都以此处定义为准。

条件导出按对象键的书写顺序匹配：node/import/require/browser/default 中最具体的放前面，default 放最后。Node 在解析阶段就挑好目标文件，不会执行代码再判断。把 default 放最前会让其它条件永不命中，而且没有任何报错。

**检查 exports 映射的解析结果**

```js
import { createRequire } from 'node:module'
const require = createRequire(import.meta.url)

const pkg = {
  name: '@demo/dual',
  type: 'module',
  main: './dist/index.cjs',
  exports: {
    '.': {
      import: './dist/index.mjs',
      require: './dist/index.cjs',
      default: './dist/index.mjs',
    },
    './package.json': './package.json',
  },
}
console.log('import 条件:', pkg.exports['.'].import)
console.log('require 条件:', pkg.exports['.'].require)
console.log('未导出的子路径:', Object.keys(pkg.exports).includes('./internal') ? '可见' : '不可见')
console.log('package.json 子路径:', pkg.exports['./package.json'])
console.log('require 在 ESM 里的桥:', typeof require('node:path').join)
```

<OutputBox title='检查 exports 映射的解析结果 · 运行结果' output='import 条件: ./dist/index.mjs\nrequire 条件: ./dist/index.cjs\n未导出的子路径: 不可见\npackage.json 子路径: ./package.json\nrequire 在 ESM 里的桥: function' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**条件导出顺序**

| 条件 | 命中场景 | 注意事项 |
| --- | --- | --- |
| node | Node 环境 | 与 import/require 可组合嵌套 |
| import | ESM 导入 | 要指向 ESM 实现 |
| require | CJS 加载 | 要指向 CJS 实现 |
| browser | 打包器浏览器目标 | 避免误用 node: 内置模块 |
| default | 兜底 | 必须放最后 |


## 公开子路径白名单怎么划

示例构造一份 exports 对象并打印 import/require/default 三条命中结果，同时检查未导出的子路径是否可见。它不读写磁盘，用来把条件匹配规则讲清楚。

填空处要补的是 `require`。为 CommonJS 消费者指定实现文件。require 条件命中 CJS 加载路径；不要让它指向 .mjs，否则会抛 ERR_REQUIRE_ESM。

验证矩阵建议至少四项：ESM 直接 import、CJS require、打包器以 browser 条件解析、子路径白名单与拒绝行为。每项都在临时目录里用真实安装（npm pack + npm install）跑，而不是在源仓库里靠相对路径自测。

「exports 字段存在时，未列出的子路径会？」的正确答案是「对外不可见」：exports 就是包的公开边界，这是它最重要的设计意图。

收束时把 exports 与第 20 讲的 files 白名单连起来：一个决定「谁能 import 什么」，一个决定「包里有哪些文件」。两者都对了，发布后的消费者才拿得到正确实现。


### 未列出的路径对外不可见

**exports 是公开的边界**

`package.json` 的 exports 一旦声明，就取代 main 成为唯一入口映射，未列出的子路径对外不可见。用 "."、"./feature" 等键显式导出，既能防止内部文件被误用，也能为不同条件提供不同实现。


### 条件按书写顺序匹配

**条件导出与双包陷阱**

import / require / node / browser / default 按书写顺序匹配，最具体的条件放前面、default 兜底。若 CJS 与 ESM 各加载一份同一份状态（例如缓存），就会出现两个实例，应把共享状态放在唯一实现里，再分别做薄包装。

发布一个既要被 require 又要被 import 的包，最容易踩的不是语法而是解析规则：exports 一旦声明就取代 main 成为唯一入口映射，未列出的子路径对外不可见。先把它理解成「包的公开边界」，再谈条件导出。

把共享实现收敛到唯一核心模块，两个入口只做薄包装，是避免双包状态分裂的可靠做法。加 exports 之后记得显式导出 ./package.json 等常用子路径，否则老用户会撞上 ERR_PACKAGE_PATH_NOT_EXPORTED。发布前用两种消费者分别验证。


## 双包为什么会产生两份状态

为什么加了 exports 之后 `require('pkg/internal/file')` 突然报 ERR_PACKAGE_PATH_NOT_EXPORTED？为什么浏览器和 Node 需要不同的实现文件？为什么双包会产生「两份状态」？

「双包发布里「两份状态」的根因是？」的正确答案是「CJS 与 ESM 入口各自执行了一遍初始化」：两个入口文件是两份模块记录，各自的顶层状态互不相通。

类型声明也要按条件对齐：import 条件指向 .d.mts，require 条件指向 .d.cts，否则 TypeScript 在 NodeNext 解析下会给出错误提示。发布前用 tsc --noEmit 分别以两种模块制式消费一次包，能提前暴露类型与运行时入口不一致。

「进阶：设计双包并验证」要验证的是：写出 import/require/default 三组条件，说明如何验证两种消费者都能加载且状态只有一份。动手时把 「分别用 .mjs 与 .cjs 测试」、「检查单例计数」 作为观察点。真实工程里 CJS 入口通常用同步包装，避免顶层 await；关键是共享实现只有一份。


## 条件顺序写反会静默失效

import、require、node、browser、default 按对象键的书写顺序匹配，最具体的条件放前面、default 兜底放最后。Node 在解析阶段就按条件挑好目标文件，不会执行代码再判断。若 CJS 与 ESM 入口各自初始化了一份共享状态，运行时就会出现两个实例。

「条件顺序写反」的根因：default 放最前导致其它条件永不命中。最具体在前，default 最后。

「双包出现两份单例状态」的根因：CJS/ESM 各初始化了一次。共享状态收敛到唯一实现，入口只做包装。

关于「exports 里把 default 写在第一个条件会怎样？」，先自己给出判断再往下看：条件按对象键的书写顺序匹配，第一个满足者即返回。

把条件导出和打包器连起来：browser 条件常给打包器用，node 条件给 Node 用，import/require 分别给两种模块制式。写错顺序会让浏览器拿到 Node 版本的实现，且不报错。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 加 exports 后子路径报错 | 未列出的路径被封死 | 显式导出允许的子路径，或调整内部引用 |
| 双包出现两份单例状态 | CJS/ESM 各初始化了一次 | 共享状态收敛到唯一实现，入口只做包装 |
| 条件顺序写反 | default 放最前导致其它条件永不命中 | 最具体在前，default 最后 |

<Callout type='warn' title='当心：加 exports 后子路径报错' text='未列出的路径被封死。修正：显式导出允许的子路径，或调整内部引用。' />


## 给一个包写完整的导出映射

「加 exports 后子路径报错」的根因：未列出的路径被封死。显式导出允许的子路径，或调整内部引用。

「基础：给包写 exports」要验证的是：为一个有主入口与 util 子路径的包写 exports，同时允许读取自身 `package.json`。动手时把 「显式列出 ./util」、「加 ./package.json」 作为观察点。显式白名单让内部重构不破坏外部消费者。

动手验证时，「基础：给包写 exports」对应的是：为一个有主入口与 util 子路径的包写 exports，同时允许读取自身 `package.json`。

**在本机复现这一讲**



```bash

node examples/lessons/019-dual-package.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/019-dual-package.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：给包写 exports' task='为一个有主入口与 util 子路径的包写 exports，同时允许读取自身 package.json。' :hints='["显式列出 ./util","加 ./package.json"]' solution='{\n  &quot;exports&quot;: {\n    &quot;.&quot;: &quot;./dist/index.mjs&quot;,\n    &quot;./util&quot;: &quot;./dist/util.mjs&quot;,\n    &quot;./package.json&quot;: &quot;./package.json&quot;\n  }\n}' explain='显式白名单让内部重构不破坏外部消费者。' />

<Exercise title='进阶：设计双包并验证' task='写出 import/require/default 三组条件，说明如何验证两种消费者都能加载且状态只有一份。' :hints='["分别用 .mjs 与 .cjs 测试","检查单例计数"]' solution='// 核心：core.mjs 持有唯一状态\n// index.mjs: export * from &#39;./core.mjs&#39;\n// index.cjs: module.exports = await import(&#39;./core.mjs&#39;)（示意）' explain='真实工程里 CJS 入口通常用同步包装，避免顶层 await；关键是共享实现只有一份。' />

<Predict no='019-1' q='exports 里把 default 写在第一个条件会怎样？' :options='["无影响","只有 ESM 可用","构建报错","其它条件永远不会命中"]' answer='3' output='其它条件永远不会命中' explain='条件按对象键的书写顺序匹配，第一个满足者即返回。' />

<FillBlank no='019-2' tpl='&quot;exports&quot;: { &quot;.&quot;: { &quot;import&quot;: &quot;./i.mjs&quot;, &quot;___&quot;: &quot;./i.cjs&quot; } }' :answers='["require"]' hint='为 CommonJS 消费者指定实现文件。' explain='require 条件命中 CJS 加载路径；不要让它指向 .mjs，否则会抛 ERR_REQUIRE_ESM。' />

<Quiz no='019-3' q='exports 字段存在时，未列出的子路径会？' :options='["对外不可见","仍可访问","回退到 main","只在开发环境可见"]' answer='0' explain='exports 就是包的公开边界，这是它最重要的设计意图。' />

<Quiz no='019-4' q='双包发布里「两份状态」的根因是？' :options='["缓存键不同","CJS 与 ESM 入口各自执行了一遍初始化","Node 会复制模块","V8 有多个 Isolate"]' answer='1' explain='两个入口文件是两份模块记录，各自的顶层状态互不相通。' />


## 共享实现只有一份，入口只做薄包装

双包状态分裂是最隐蔽的坑：若 CJS 与 ESM 入口各自初始化一份缓存或计数器，同一进程里会出现两个实例。正确做法是把共享实现放在唯一核心模块，两个入口只做薄包装；CJS 入口避免顶层 await，ESM 入口不要直接指向 .cjs。

本讲的核心结论：exports 是包的公开边界，存在时未列出子路径不可访问；条件按书写顺序匹配，最具体在前、default 最后；双包状态分裂来自两份入口各自初始化；共享状态收敛到唯一核心实现，入口只做薄包装。

把双包状态分裂和缓存连起来：共享实现只有一份，两个入口都 re-export 它；若各自初始化一次，进程里会出现两个计数器。这类问题在单测里看不出来，要在同一进程里交替调用两种入口才能复现。

入口契约定了，下一讲把 `package.json` 里其它影响解析与发布的字段一次补齐。

<KnowledgeCard title='第 019 讲 · 一页纸速记' :points='["exports 是包的公开边界，存在时未列出子路径不可访问","条件按书写顺序匹配，最具体在前、default 最后","双包状态分裂来自两份入口各自初始化","共享状态收敛到唯一核心实现，入口只做薄包装"]' :pitfalls='["加 exports 后子路径报错","双包出现两份单例状态","条件顺序写反"]' summary='入口契约定了，下一讲把 package.json 里其它影响解析与发布的字段一次补齐。' />


<CheckList id='LESSON-019' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「exports 是包的公开边界，存在时未列出子路径不可访问」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/019-dual-package.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：给包写 exports」：为一个有主入口与 util 子路径的包写 exports，同时允许读取自身 package.json。","遇到「加 exports 后子路径报错」时，能说出原因并给出修正：显式导出允许的子路径，或调整内部引用"]' />

---

配套示例：`examples/lessons/019-dual-package.mjs`，运行 `node examples/lessons/019-dual-package.mjs` 即可复现本讲主示例。

[上一讲](/runtime/esm) · [返回课程总目录](/guide/curriculum) · [下一讲](/runtime/package-json)
