---
title: 参考课程对照与学习路线
description: 两门慕课课程的全部章节映射到本站讲次，并给出补遗落点与选路建议
---

# 参考课程对照与学习路线

把两门参考课程的每一章映射到本站讲次，标出哪些主题被展开、哪些被合并、哪些补了参考课没有的底层章节，并给出三条选路建议。

<Callout type='idea' title='专题与主线的关系' text='本专题把主线里 5 讲的相关知识收束到一处，便于按问题查；每节都给出回到主线的链接，不会脱节。' />

## 对应的主线讲次

| 讲次 | 主题 | 难度 | 在这里补什么 |
| --- | --- | --- | --- |
| 001 | [开篇：Node.js 是什么，为什么值得学](/guide/what-is-nodejs) | 入门 | Node 的默认模型先用一句话记住：等 IO 的时候不占着线程，JS 代码排成一队依次执行。所以「请求多、计算少」的服务… |
| 002 | [环境与版本：Node LTS、版本管理与第一行代码](/guide/setup) | 入门 | node 启动时先创建 V8 Isolate 与 Context，再把 process、Buffer、定时器等宿主对象注… |
| 003 | [从源码到执行：一次 node 命令的完整链路](/guide/execution-model) | 入门 | 进程退出不是「代码写完就结束」，而是 libuv 循环发现没有引用中的句柄与请求。监听套接字、未清理的定时器、未关闭的文… |
| 004 | [工具链全景：包管理、调试、格式化与质量门禁](/guide/toolchain) | 入门 | 工具链本质上是把「人每次都要记得做的事」变成「不记得也会发生的事」。Node 工程里 scripts 之所以重要，是因为… |
| 005 | [学习路线：十五个阶段如何递进](/guide/roadmap) | 入门 | 教程的排布依据是「认知负担」而不是「API 清单顺序」：先让学习者能对，再让能快；先单进程，再并发；先本地能跑，再线上可… |

## 关键要点深潜

### 1. Node.js 是什么，为什么值得学

Node 的默认模型先用一句话记住：等 IO 的时候不占着线程，JS 代码排成一队依次执行。所以「请求多、计算少」的服务用它很省资源，而一段又长又同步的计算会把所有请求一起拖慢。至于等待由谁接手、回调怎么排队，是 L3 事件循环那一阶段的主题；这一讲先建立直觉，不必记任何专名。

这一点的完整推导、可运行示例与边界条件见[第 001 讲](/guide/what-is-nodejs)。

### 2. Node LTS、版本管理与第一行代码

node 启动时先创建 V8 Isolate 与 Context，再把 process、Buffer、定时器等宿主对象注入全局，最后加载入口模块。所谓「版本差异」，一部分来自 V8 的 ECMAScript 支持进度，一部分来自 Node 标准库本身的增删。因此 engines 只是约定，真正可复现要靠锁文件与容器镜像。

这一点的完整推导、可运行示例与边界条件见[第 002 讲](/guide/setup)。

### 3. 一次 node 命令的完整链路

进程退出不是「代码写完就结束」，而是 libuv 循环发现没有引用中的句柄与请求。监听套接字、未清理的定时器、未关闭的文件句柄都会让它继续活着；`unref()` 则显式告诉循环「别因为我而不退出」。这也是优雅退出要逐一 close 连接、清定时器的原因。

这一点的完整推导、可运行示例与边界条件见[第 003 讲](/guide/execution-model)。

### 4. 包管理、调试、格式化与质量门禁

工具链本质上是把「人每次都要记得做的事」变成「不记得也会发生的事」。Node 工程里 scripts 之所以重要，是因为它是唯一被 npm、编辑器插件、CI 共同认识的入口；把命令散落在文档里，等于没有门禁。

这一点的完整推导、可运行示例与边界条件见[第 004 讲](/guide/toolchain)。

### 5. 十五个阶段如何递进

教程的排布依据是「认知负担」而不是「API 清单顺序」：先让学习者能对，再让能快；先单进程，再并发；先本地能跑，再线上可观测。这样每引入一个新机制，都能挂到前一阶段已经建立的心智模型上，而不是凭空多记一个名词。

这一点的完整推导、可运行示例与边界条件见[第 005 讲](/guide/roadmap)。

## 一个可以直接跑的最小示例

**一次自包含的请求：看清运行时站在哪**

```js
import http from 'node:http'

const server = http.createServer((req, res) => {
  res.writeHead(200, { 'content-type': 'application/json; charset=utf-8' })
  res.end(JSON.stringify({
    url: req.url,
    method: req.method,
    runtime: process.versions.node,
    pid: process.pid,
  }))
})

server.listen(0, '127.0.0.1', async () => {
  const { port } = server.address()
  const response = await fetch(`http://127.0.0.1:${port}/hello?from=cli`)
  console.log(response.status, await response.json())
  server.close()
})
```

<OutputBox title='运行结果' output='200 {\n  url: &#39;/hello?from=cli&#39;,\n  method: &#39;GET&#39;,\n  runtime: &#39;&lt;Node 版本&gt;&#39;,\n  pid: &lt;本机进程号&gt;\n}' note='示例只用 Node 内置模块，完整文件见配套示例代码索引。' />

## 常见误区汇总

| 现象 | 原因 | 修正 |
| --- | --- | --- |
| 以为 Node 是多线程处理每个请求 | 把内核的 IO 并行误当成 JS 并行 | 记住 JS 回调串行进入主线程，只有 IO 等待被外包 |
| 在浏览器里 `require('node:fs')` 报错 | 把宿主 API 当成语言内置 | 区分 ECMAScript 内置对象与 Node 模块 |
| npm install 全局包装完，项目仍报找不到模块 | 全局包不在项目解析路径里 | 用本地 devDependencies 与 npx，不要依赖全局安装 |
| 本地能跑、CI 报错 | Node 版本或锁文件不一致 | 固定 .nvmrc / engines，CI 用 npm ci 而不是 npm install |
| 顶层 await 报语法错误 | 文件被当成 CommonJS（无 type: module 且扩展名是 .js） | 用 .mjs 或 `package.json` 里 type: module |
| 循环引用时拿到 undefined | ESM 绑定尚未求值完成 | 把共享状态抽到第三个模块，或改成函数内延迟读取 |
| 本地通过、CI 失败 | 两边命令或 Node 版本不同 | 统一 npm ci + 同一个 npm run check，固定 engines |
| 格式化与 lint 互相打架 | 两套规则都管同一处排版 | 让 linter 关闭格式类规则，格式化只由 Prettier 负责 |
| 从框架章节直接开始 | 缺运行时与异步前置，中间件、错误边界都会靠猜 | 至少补 L2 与 L3 的核心讲次 |
| 把综合讲当目录看 | 综合讲是验收点，不是索引 | 先读对应阶段的小节再来做综合项目 |

## 自检与检测

<CheckList id='TOPIC-reference-map' title='参考课程对照与学习路线 · 自检' :items='["能说清本专题覆盖的攻击面 / 机制边界，而不只是记住几个工具名","能在自己的项目里复现最小示例并解释输出","能把自检项对应到具体的配置或代码位置"]' />

<Quiz no='T-reference-map-1' q='下面哪一项最准确地描述 Node.js？' :options='["让 JS 能访问文件/网络/进程并提供事件循环的运行时","一门新的编程语言","一个只能做 Web 开发的框架","V8 引擎的另一个名字"]' answer='0' explain='语言是 ECMAScript，V8 是引擎，Node 是补上宿主能力与事件循环的运行时；Web 只是它的用途之一。' />

<ConceptDiagram type='flow4' title='参考课程对照与学习路线 · 四个关键点' labels='课程章节映射|已展开主题|补遗落点|三条选路' caption='把参考课程的结构对齐到本站的递进路线' />

[返回专题导览](/topics/) · [返回课程总目录](/guide/curriculum)
