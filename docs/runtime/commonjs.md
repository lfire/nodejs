---
title: 第 017 讲 CommonJS 加载原理、模块包装与 require 缓存
description: 能解释 require 的解析、包装、执行与缓存全过程；运行时、模块与包 · 基础 · 约 50 分钟
---

# 第 017 讲 · CommonJS 加载原理、模块包装与 require 缓存

require 看起来只是一句取模块，实际包含路径解析、扩展名补全、读取、包装、执行与缓存六步。理解这一步，循环引用、单例、热更新失效、以及「为什么改了文件没生效」都有确定答案。

<StageHeader stage='运行时、模块与包' level='基础' time='50 分钟' goal='能解释 require 的解析、包装、执行与缓存全过程' prereq='第 016 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/017-commonjs.mjs`，在仓库根目录执行 `node examples/lessons/017-commonjs.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## require 的六步比语法重要

两个模块互相 require 时，为什么有时拿到空对象？为什么同一个模块被 require 十次只执行一次？为什么 mock 一个已经加载过的模块不生效？答案都在 `Module._cache` 和包装函数里。

require 的六步是解析、补全、读取、包装、执行、缓存。解析要区分相对路径、绝对路径与裸包名；裸包沿当前目录的 node_modules 逐级向上查找。补全依次尝试精确文件、.js/.json/.node、目录的 `package.json` main 与 `index.js`。

解析时先区分相对/绝对/裸包路径，再依次尝试精确文件、.js/.json/.node 与目录入口。找到后把源码包进一个函数，注入 exports、require、module、__filename、__dirname，这就是模块作用域的来源。首次加载执行包装函数并把 `module.exports` 写进缓存，后续 require 直接返回缓存引用。

先把「`module.exports`」的范围划清楚：CommonJS 模块真正对外导出的对象，被 require 缓存并返回；exports 只是它的初始引用。后面凡是用到这个词的判断，都以此处定义为准。

**加载六步**

| 步骤 | 做什么 | 可观察点 |
| --- | --- | --- |
| 解析 | 相对/绝对路径、裸包、node_modules 逐级向上 | `require.resolve` |
| 补全 | .js / .json / .node / 目录入口 | `require.extensions` |
| 读源码 | 同步读取文件内容 | 模块加载是同步的 |
| 包装 | 套函数注入 5 个参数 | `module.wrapper` |
| 执行 | 填充 `module.exports` | 顶层代码只跑一次 |
| 缓存 | 按绝对路径写入 `require.cache` | 重复 require 命中缓存 |


## 路径解析与扩展名补全

require 看起来只是取一个模块，实际包含路径解析、扩展名补全、读取、包装、执行与缓存六步。理解这六步，循环引用、单例、热更新失效和「改了文件没生效」都有确定答案，而不是靠猜。

缓存按解析后的绝对路径保存 `module.exports`，同一模块被 require 十次只执行一次顶层代码。缓存带来单例语义，也让「改了文件没生效」成为必然：要 delete `require.cache`[id] 并重新 require，但已拿到旧引用的地方仍指向旧对象。

「给 exports 重新赋值导致导出丢失」的根因：exports = {...} 切断了与 `module.exports` 的引用。用 `module.exports` = {...}。

动手验证时，「基础：验证模块缓存」对应的是：写两个文件互相引用同一个计数模块，观察计数只初始化一次，并打印 `require.cache` 的键。


## 裸包沿 node_modules 逐级向上

「加载六步」按「步骤」划分：解析 对应 相对/绝对路径、裸包、node_modules 逐级向上；补全 对应 .js / .json / .node / 目录入口；读源码 对应 同步读取文件内容。后面几项同样落在这套划分里：包装 对应 套函数注入 5 个参数；执行 对应 填充 `module.exports`；缓存 对应 按绝对路径写入 `require.cache`。最后一列「可观察点」依次是 `require.resolve`；`require.extensions`；模块加载是同步的；`module.wrapper`。

CommonJS 的语义是「同步执行 + 值拷贝式导出」：exports 是 `module.exports` 的一个引用，导出值在赋值那一刻确定。因此它天然适合服务端启动时同步加载，但无法在编译期做静态分析，也不支持顶层 await；这两点正是 ESM 要改的地方。

「CommonJS 为什么不支持顶层 await？」的正确答案是「模块加载与执行是同步的，求值阶段不等待异步」：ESM 把求值做成可等待的阶段，才让顶层 await 成为可能。


## 包装函数注入五个参数

示例用 createRequire 观察 `require.resolve` 的结果、两次 require 得到同一引用，并打印包装函数注入的五个参数名。最后提示缓存按解析后的绝对路径保存，这是理解单例行为的关键。

包装函数注入 exports、require、module、__filename、__dirname 五个参数，这正是模块作用域的来源。exports 只是 `module.exports` 的初始引用，写 exports = {...} 会切断引用，导致导出丢失；正确写法是 `module.exports` = {...} 或 `exports.x` = ...。

「热更新不生效」的根因：`require.cache` 仍返回旧引用。删除缓存条目并重新 require（注意旧引用仍存在）。

验证六步可以逐项观察：`require.resolve` 看解析结果，`module.wrapper` 看包装函数，`require.cache` 看缓存键，两次 require 比较引用。四项把「加载过程」变成可观察对象。

动手验证时，「进阶：复现循环引用」对应的是：构造 `a.cjs` 与 `b.cjs` 互相 require，观察各自拿到的导出，再改成函数内读取修复。

**观察 require 缓存与包装**

```js
import { createRequire } from 'node:module'
const require = createRequire(import.meta.url)

// 用内置模块观察缓存对象与解析结果
console.log('解析:', require.resolve('node:fs'))
const fs1 = require('node:fs')
const fs2 = require('node:fs')
console.log('同一引用:', fs1 === fs2)

console.log('module 包装注入了这些参数（示意）:')
console.log(['exports', 'require', 'module', '__filename', '__dirname'].join(', '))

const cacheKeys = Object.keys(require.cache).length
console.log('当前进程缓存条目数:', cacheKeys)
console.log('删除缓存可强制下次重新执行: delete require.cache[id]')
```

<OutputBox title='观察 require 缓存与包装 · 运行结果' output='解析: node:fs\n同一引用: true\nmodule 包装注入了这些参数（示意）:\nexports, require, module, __filename, __dirname\n当前进程缓存条目数: &lt;数字&gt;\n删除缓存可强制下次重新执行: delete require.cache[id]' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## module.exports 与缓存键

**执行与缓存**

模块首次加载时执行包装函数，把 `module.exports` 写入缓存；后续 require 直接返回缓存引用。循环引用时，后加载的一方拿到的是对方「尚未填充完」的 exports 对象，因此函数声明可用、赋值表达式可能还没跑。

填空处要补的是 `module`。真正被缓存与返回的是这个字段。exports 只是 `module.exports` 的快捷引用，重新赋值会断开引用。

「同一个模块被 require 多次，顶层代码执行几次？」的正确答案是「只一次」：缓存按解析后的绝对路径保存 `module.exports`，重复调用直接返回引用。

关于「exports = { a: 1 } 之后，调用方 require 会拿到什么？」，先自己给出判断再往下看：重新给 exports 赋值只改了局部变量指向，`module.exports` 仍是初始对象。

循环引用时后加载的一方拿到的是对方尚未填充完的 exports，函数声明可用、赋值表达式可能还没跑；把共享状态抽到第三个模块，或改成函数内延迟读取，都能消除顺序依赖。热更新要删缓存条目，但已有的旧引用仍然存在，不能指望全局瞬间替换。


## 循环引用拿到的是未填充完的 exports

循环引用时后加载的一方拿到的是对方尚未填充完的 exports：函数声明因提升可用，赋值表达式可能还没跑。修法是把共享状态抽到第三个模块、把读取推迟到函数内调用、或用依赖倒置让双方都不直接依赖对方。

本讲的核心结论：require = 解析 → 补全 → 读取 → 包装 → 执行 → 缓存；包装函数注入 exports/require/module/__filename/__dirname；模块按绝对路径缓存，顶层代码只执行一次；循环引用拿到的是未填充完的 exports，宜延迟读取或抽第三模块。

收束时把模块系统和工程结构连起来：第 62 讲的依赖方向决定谁 import 谁，这一讲的加载机制决定「import 之后到底发生了什么」。两者合起来，循环依赖与单例行为都能解释。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 给 exports 重新赋值导致导出丢失 | exports = {...} 切断了与 `module.exports` 的引用 | 用 `module.exports` = {...} |
| 循环引用拿到空对象 | 对方 exports 尚未填充完 | 把共享状态抽到第三模块，或改为函数内延迟读取 |
| 热更新不生效 | `require.cache` 仍返回旧引用 | 删除缓存条目并重新 require（注意旧引用仍存在） |


## 复现一次循环引用并修好它

「循环引用拿到空对象」的根因：对方 exports 尚未填充完。把共享状态抽到第三模块，或改为函数内延迟读取。

「进阶：复现循环引用」要验证的是：构造 `a.cjs` 与 `b.cjs` 互相 require，观察各自拿到的导出，再改成函数内读取修复。动手时把 「注意执行顺序」、「函数声明会提升」 作为观察点。把读取延后到函数调用时，对方模块已完成求值。

「基础：验证模块缓存」要验证的是：写两个文件互相引用同一个计数模块，观察计数只初始化一次，并打印 `require.cache` 的键。动手时把 「用绝对路径作键」、「观察内存地址」 作为观察点。两次 inc 返回 1、2，说明共享同一个实例。

把缓存和单例连起来：模块顶层状态在一次加载后全局共享，适合配置与连接池，不适合请求级数据。把请求变量放在模块顶层，是并发串值的常见来源。

<Exercise title='基础：验证模块缓存' task='写两个文件互相引用同一个计数模块，观察计数只初始化一次，并打印 require.cache 的键。' :hints='["用绝对路径作键","观察内存地址"]' solution='// counter.cjs: let n = 0; module.exports = { inc: () =&gt; ++n }\nconst a = require(&#39;./counter.cjs&#39;); const b = require(&#39;./counter.cjs&#39;)\nconsole.log(a === b, a.inc(), b.inc())' explain='两次 inc 返回 1、2，说明共享同一个实例。' />

<Exercise title='进阶：复现循环引用' task='构造 a.cjs 与 b.cjs 互相 require，观察各自拿到的导出，再改成函数内读取修复。' :hints='["注意执行顺序","函数声明会提升"]' solution='// a.cjs\nexports.name = &#39;a&#39;\nconst b = require(&#39;./b.cjs&#39;)\nexports.read = () =&gt; b.name' explain='把读取延后到函数调用时，对方模块已完成求值。' />

<Predict no='017-1' q='exports = { a: 1 } 之后，调用方 require 会拿到什么？' :options='["{ a: 1 }","原来的 module.exports（通常 {}）","undefined","报错"]' answer='1' output='原来的 module.exports（通常 {}）' explain='重新给 exports 赋值只改了局部变量指向，module.exports 仍是初始对象。' />

<FillBlank no='017-2' tpl='// 导出整个对象要用 ___.exports = { a: 1 }' :answers='["module"]' hint='真正被缓存与返回的是这个字段。' explain='exports 只是 module.exports 的快捷引用，重新赋值会断开引用。' />

<Quiz no='017-3' q='同一个模块被 require 多次，顶层代码执行几次？' :options='["每次一次","取决于文件大小","只一次","两次"]' answer='2' explain='缓存按解析后的绝对路径保存 module.exports，重复调用直接返回引用。' />

<Quiz no='017-4' q='CommonJS 为什么不支持顶层 await？' :options='["V8 不支持","需要 Babel","Node 禁止","模块加载与执行是同步的，求值阶段不等待异步"]' answer='3' explain='ESM 把求值做成可等待的阶段，才让顶层 await 成为可能。' />


## 同步执行与值导出决定了 CJS 的全部限制

ESM 与 CJS 的边界在这讲就该立住：CommonJS 同步加载、值导出、运行时解析；ESM 三阶段、活绑定、静态分析。require 不能加载 ESM（会抛 ERR_REQUIRE_ESM），ESM 里要用 createRequire 才能取 CJS。混用前先确认包的 type 与 exports。

CommonJS 的同步模型讲清了，下一讲对照 ESM 的三阶段求值。

把 CJS 与 ESM 的边界列清楚：require 不能加载 ESM，ESM 用 createRequire 取 CJS。混用前先确认包的 type 与 exports，避免上线后才撞上 ERR_REQUIRE_ESM。

<KnowledgeCard title='第 017 讲 · 一页纸速记' :points='["require = 解析 → 补全 → 读取 → 包装 → 执行 → 缓存","包装函数注入 exports/require/module/__filename/__dirname","模块按绝对路径缓存，顶层代码只执行一次","循环引用拿到的是未填充完的 exports，宜延迟读取或抽第三模块"]' :pitfalls='["给 exports 重新赋值导致导出丢失","循环引用拿到空对象","热更新不生效"]' summary='CommonJS 的同步模型讲清了，下一讲对照 ESM 的三阶段求值。' />


<CheckList id='LESSON-017' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「require = 解析 → 补全 → 读取 → 包装 → 执行 → 缓存」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/017-commonjs.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：验证模块缓存」：写两个文件互相引用同一个计数模块，观察计数只初始化一次，并打印 require.cache 的键。","遇到「给 exports 重新赋值导致导出丢失」时，能说出原因并给出修正：用 module.exports = {...}"]' />

---

配套示例：`examples/lessons/017-commonjs.mjs`，运行 `node examples/lessons/017-commonjs.mjs` 即可复现本讲主示例。

[上一讲](/runtime/architecture) · [返回课程总目录](/guide/curriculum) · [下一讲](/runtime/esm)
