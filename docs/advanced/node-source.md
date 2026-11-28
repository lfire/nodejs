---
title: 第 119 讲 Node 源码结构与启动流程
description: 能从入口跟到环境创建与事件循环启动；源码、性能与资深进阶 · 高阶 · 约 55 分钟
---

# 第 119 讲 · Node 源码结构与启动流程

读 Node 源码不是为了改它，而是为了把前面所有「据说」变成可验证的事实：进程怎么启动、内置模块怎么注册、事件循环在哪里进入。这一讲给出一条可跟随的阅读路径。

<StageHeader stage='源码、性能与资深进阶' level='高阶' time='55 分钟' goal='能从入口跟到环境创建与事件循环启动' prereq='第 050 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/119-node-source.mjs`，在仓库根目录执行 `node examples/lessons/119-node-source.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 读源码是为了把「据说」变成事实

读 Node 源码不是为了改它，而是把前面所有「据说」变成可验证的事实：进程怎么启动、内置模块怎么注册、事件循环在哪里进入。

执行 node `app.mjs` 之后，C++ 层先做了什么？`node:fs` 的 JS 与 C++ 边界在哪？为什么有些全局对象不需要 import？

引导脚本 lib/internal/bootstrap/node.js 负责把 process、Buffer、定时器等挂到全局，还处理内置模块注册与 internalBinding 桥接。所以文件第一行能读 process 不是语言特性，而是宿主提前注入的结果。

**观察启动阶段留下的痕迹**

```js
import { builtinModules } from 'node:module'
import { getHeapStatistics } from 'node:v8'

console.log('内置模块数:', builtinModules.length)
console.log('前 8 个:', builtinModules.slice(0, 8).join(', '))
console.log('node: 前缀模块数:', builtinModules.filter(m => m.startsWith('node:')).length)
console.log('全局注入:', ['process', 'Buffer', 'setTimeout', 'queueMicrotask'].map(k => `${k}=${typeof globalThis[k]}`).join(' '))
console.log('V8 堆已创建:', getHeapStatistics().total_heap_size > 0)
console.log('阅读路径: src/node_main.cc -> Environment -> lib/internal/bootstrap -> uv_run')
console.log('内置模块边界: lib/*.js (JS) <-> src/*.cc (C++) <-> deps/uv (libuv)')
```

<OutputBox title='观察启动阶段留下的痕迹 · 运行结果' output='内置模块数: 约 60+\n前 8 个: _http_agent, _http_client, _http_common, ...\nnode: 前缀模块数: 约 60\n全局注入: process=object Buffer=function setTimeout=function queueMicrotask=function\nV8 堆已创建: true\n阅读路径: src/node_main.cc -&gt; Environment -&gt; lib/internal/bootstrap -&gt; uv_run\n内置模块边界: lib/*.js (JS) &lt;-&gt; src/*.cc (C++) &lt;-&gt; deps/uv (libuv)' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## src、lib、deps 三层结构

「源码分层」按「目录」划分：src/ 对应 C++ 启动与绑定；lib/ 对应 JS 标准库与引导；deps/v8 对应 JS 引擎。后面几项同样落在这套划分里：deps/uv 对应 事件循环与线程池。最后一列「关注点」依次是 Environment、async_wrap；bootstrap、internal/*；编译、GC；uv_run、句柄。

源码分三层：src/ 是 C++ 实现（`node_main.cc`、`env.cc`、async_wrap 等），lib/ 是 JS 标准库与引导脚本（internal/bootstrap），deps/ 放 V8、libuv、openssl、c-ares 等依赖。启动从 `node_main.cc` 进入，创建 Isolate 与 Environment，加载内置模块，执行入口，最后 uv_run。

填空处要补的是 `builtinModules`。获取内置模块名清单。它可以用来判断某个 import 是否属于 Node 内置能力，而不需要查文档。

「把 JS 标准库当成纯 JS 实现」的根因：忽略 internalBinding 边界。同时看 lib 与 src 的配对文件。

把宿主注入连起来：globalThis 上的能力来自引导脚本，不是语言特性。

动手验证时，「基础：跟一次启动路径」对应的是：按 `node_main.cc` → Environment → bootstrap → uv_run 四步，各写一句职责说明。

**源码分层**

| 目录 | 内容 | 关注点 |
| --- | --- | --- |
| src/ | C++ 启动与绑定 | Environment、async_wrap |
| lib/ | JS 标准库与引导 | bootstrap、internal/* |
| deps/v8 | JS 引擎 | 编译、GC |
| deps/uv | 事件循环与线程池 | uv_run、句柄 |


## 启动从 node_main.cc 进入

「Node 启动时全局对象主要由谁注入？」的正确答案是「lib/internal/bootstrap 引导脚本」：process/Buffer/定时器都是宿主在引导阶段挂上去的。

「从 main 函数逐行读到底」的根因：很快迷失在初始化细节里。按「启动 → 注入 → 执行 → 循环」分段读。

动手验证时，「进阶：找一个内置模块的边界」对应的是：选 `node:fs`，找出它的 JS 封装文件与对应的 C++ 绑定，说明一次 readFile 跨了哪几层。


### 引导脚本注入宿主全局

**内置模块与绑定**

lib/internal/bootstrap 把 process、Buffer、定时器等注入全局；node: 前缀模块由 JS 层封装 + `process.binding` / internalBinding 调到底层 C++。理解这条边界，就能解释「为什么这个 API 是异步的」以及「哪些行为属于 libuv 而非 V8」。

按「启动 → 注入 → 执行 → 循环」分段读，别从 main 逐行硬啃。选 `node:fs` 找 lib/fs.js 与 src/node_file.cc 的配对文件，把一次 readFile 的跨层调用链画出来。


## 内置模块通过 internalBinding 跨边界

内置模块的边界是 JS 封装 + C++ 绑定：lib/fs.js 做参数校验与 Promise 包装，src/node_file.cc 调 uv_fs_*，deps/uv 完成线程池提交。沿一条 readFile 调用链画下来，前面所有分层概念都有了源码落点。

「lib/ 与 src/ 的分工大致是？」的正确答案是「lib 是 JS 标准库，src 是 C++ 实现与绑定」：两者通过 internalBinding 连接。

关于「示例中 Buffer 在全局里的类型是？」，先自己给出判断再往下看：Buffer 是注入全局的构造函数，同时也是 Uint8Array 的子类。

本讲的核心结论：Node 源码分 `src(C++)`、`lib(JS 标准库)`、`deps(V8/libuv)`；启动路径：建 Isolate/Environment → 引导注入全局 → 执行入口 → uv_run；内置模块通过 internalBinding 跨越 JS/C++ 边界；按分段读源码，别从 main 逐行硬啃。

关于「源码结构」：src/ 放 C++ 实现（`node.cc`、`env.cc`、async_wrap 等），lib/ 放 JS 标准库（internal/*），deps/ 放 V8、libuv、openssl 等依赖。


## 按分段读，别从 main 逐行硬啃

按「启动 → 注入 → 执行 → 循环」分段读，别从 main 逐行硬啃。先找入口函数、再找 Environment 构造、再看 bootstrap，最后看 uv_run，每一步只关心职责与交接点，细节留到需要时再钻。

「忽略 deps 目录」的根因：无法解释事件循环行为。把 libuv 与 V8 一起纳入阅读范围。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 从 main 函数逐行读到底 | 很快迷失在初始化细节里 | 按「启动 → 注入 → 执行 → 循环」分段读 |
| 把 JS 标准库当成纯 JS 实现 | 忽略 internalBinding 边界 | 同时看 lib 与 src 的配对文件 |
| 忽略 deps 目录 | 无法解释事件循环行为 | 把 libuv 与 V8 一起纳入阅读范围 |


## 跟一次 node:fs 的调用链

「进阶：找一个内置模块的边界」要验证的是：选 `node:fs`，找出它的 JS 封装文件与对应的 C++ 绑定，说明一次 readFile 跨了哪几层。动手时把 「看 lib/fs.js 与 src/node_file.cc」、「标出线程池提交点」 作为观察点。把调用链画出来，线程池那一讲就有了源码证据。

「基础：跟一次启动路径」要验证的是：按 `node_main.cc` → Environment → bootstrap → uv_run 四步，各写一句职责说明。动手时把 「对照源码目录」、「标注关键函数名」 作为观察点。能把四步连起来，就建立了源码地图。

验证 internalBinding：沿 lib/fs.js → src/node_file.cc → uv_fs_read 画调用链，对照 builtinModules 列表。

把源码和调试连起来：用 --inspect 在启动期断点，观察全局对象何时出现；再对照 builtinModules 看哪些模块在引导阶段注册。运行时现象与源码路径互证，比只读代码更容易建立整体图景。

关于「内置模块与绑定」：lib/internal/bootstrap 把 process、Buffer、定时器等注入全局；node: 前缀模块由 JS 层封装 + `process.binding` / internalBinding 调到底层 C++。

**在本机复现这一讲**



```bash

node examples/lessons/119-node-source.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/119-node-source.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：跟一次启动路径' task='按 node_main.cc → Environment → bootstrap → uv_run 四步，各写一句职责说明。' :hints='["对照源码目录","标注关键函数名"]' solution='// 例：node::Start -&gt; 创建 Isolate/Environment' explain='能把四步连起来，就建立了源码地图。' />

<Exercise title='进阶：找一个内置模块的边界' task='选 node:fs，找出它的 JS 封装文件与对应的 C++ 绑定，说明一次 readFile 跨了哪几层。' :hints='["看 lib/fs.js 与 src/node_file.cc","标出线程池提交点"]' solution='// lib/fs.js -&gt; internalBinding(&#39;fs&#39;) -&gt; src/node_file.cc -&gt; uv_fs_*' explain='把调用链画出来，线程池那一讲就有了源码证据。' />

<Predict no='119-1' q='示例中 Buffer 在全局里的类型是？' :options='["object","string","undefined","function"]' answer='3' output='function' explain='Buffer 是注入全局的构造函数，同时也是 Uint8Array 的子类。' />

<FillBlank no='119-2' tpl='import { ___ } from &#39;node:module&#39;  // 列出所有内置模块' :answers='["builtinModules"]' hint='获取内置模块名清单。' explain='它可以用来判断某个 import 是否属于 Node 内置能力，而不需要查文档。' />

<Quiz no='119-3' q='Node 启动时全局对象主要由谁注入？' :options='["lib/internal/bootstrap 引导脚本","V8 自动创建","操作系统","npm"]' answer='0' explain='process/Buffer/定时器都是宿主在引导阶段挂上去的。' />

<Quiz no='119-4' q='lib/ 与 src/ 的分工大致是？' :options='["都写 C++","lib 是 JS 标准库，src 是 C++ 实现与绑定","lib 是文档","src 是测试"]' answer='1' explain='两者通过 internalBinding 连接。' />


## 前面所有概念都能在源码里找到落点

Node 的启动过程是「先建引擎与执行环境，再注入宿主能力，最后把控制权交给 libuv」。之前讲的事件循环、句柄、微任务、模块加载，都能在源码里找到对应实现；读源码的价值是把这些概念从名词变成可定位的代码路径。

启动链路清楚了，下一讲深入 libuv 的循环与线程池调度。

收束时把这一讲与第 16 讲分层、第 50 讲 uv_run 连起来：源码是分层图的证据。

把启动分段与断点连起来：--inspect 在引导阶段设断，观察 process 何时出现。

<KnowledgeCard title='第 119 讲 · 一页纸速记' :points='["Node 源码分 src(C++)、lib(JS 标准库)、deps(V8/libuv)","启动路径：建 Isolate/Environment → 引导注入全局 → 执行入口 → uv_run","内置模块通过 internalBinding 跨越 JS/C++ 边界","按分段读源码，别从 main 逐行硬啃"]' :pitfalls='["从 main 函数逐行读到底","把 JS 标准库当成纯 JS 实现","忽略 deps 目录"]' summary='启动链路清楚了，下一讲深入 libuv 的循环与线程池调度。' />


<CheckList id='LESSON-119' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「Node 源码分 src(C++)、lib(JS 标准库)、deps(V8/libuv)」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/119-node-source.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：跟一次启动路径」：按 node_main.cc → Environment → bootstrap → uv_run 四步，各写一句职责说明。","遇到「从 main 函数逐行读到底」时，能说出原因并给出修正：按「启动 → 注入 → 执行 → 循环」分段读"]' />

---

配套示例：`examples/lessons/119-node-source.mjs`，运行 `node examples/lessons/119-node-source.mjs` 即可复现本讲主示例。

[上一讲](/deploy/capstone) · [返回课程总目录](/guide/curriculum) · [下一讲](/advanced/libuv-source)
