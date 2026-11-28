---
title: 第 072 讲 原生 http 服务器：请求、路由与响应
description: 能不用框架实现路由分发与多种响应类型；Web 服务与主流框架 · 基础 · 约 50 分钟
---

# 第 072 讲 · 原生 http 服务器：请求、路由与响应

不借助框架，先亲手把路由、方法分发、响应类型与错误处理写一遍。这样后面看 Express/Koa/Fastify 时，你能准确说出「框架替我承担了哪一段」，而不是只会照抄中间件。

<StageHeader stage='Web 服务与主流框架' level='基础' time='50 分钟' goal='能不用框架实现路由分发与多种响应类型' prereq='第 042 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/072-http-server.mjs`，在仓库根目录执行 `node examples/lessons/072-http-server.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 不借助框架先把路由写一遍

不借助框架先把路由、请求体、静态资源与错误处理写一遍，目的是建立一条清晰的对照基线，后面每次重构都能说清框架替换了哪一段。

同一个 URL 用 GET 和 POST 访问要怎么分开处理？404 与 405 有什么区别？为什么响应头要在 writeHead 之前决定？

路由表用 Map&lt;`${method} ${path}`, handler&gt; 比一串 if 容易扩展；路径解析用 new `URL(req.url, base)`.pathname 而不是字符串 split，能正确处理查询串与编码。404 与 405 语义不同，后者要带 Allow 头。

**原生路由、方法与错误边界**

```js
import http from 'node:http'

const routes = new Map([
  ['GET /', (_req, res) => res.end('home')],
  ['GET /health', (_req, res) => {
    res.writeHead(200, { 'content-type': 'application/json' })
    res.end(JSON.stringify({ ok: true }))
  }],
  ['POST /echo', async (req, res) => {
    let body = ''
    for await (const c of req) body += c
    res.end(body)
  }],
])
const paths = new Set([...routes.keys()].map(k => k.split(' ')[1]))

const server = http.createServer(async (req, res) => {
  const path = new URL(req.url, 'http://localhost').pathname
  const key = `${req.method} ${path}`
  try {
    const handler = routes.get(key)
    if (handler) return await handler(req, res)
    const known = paths.has(path)
    if (known) res.setHeader('Allow', 'GET, POST')   // 头必须在 writeHead 之前设
    res.writeHead(known ? 405 : 404)
    res.end(known ? 'method not allowed' : 'not found')
  } catch (e) {
    res.writeHead(500, { 'content-type': 'text/plain' })
    res.end('internal error: ' + e.message)
  }
})
await new Promise(r => server.listen(0, '127.0.0.1', r))
const base = `http://127.0.0.1:${server.address().port}`
console.log('GET /:', await (await fetch(base + '/')).text())
console.log('GET /health:', await (await fetch(base + '/health')).text())
console.log('DELETE /:', (await fetch(base + '/', { method: 'DELETE' })).status)
server.close()
```

<OutputBox title='原生路由、方法与错误边界 · 运行结果' output='GET /: home\nGET /health: {&quot;ok&quot;:true}\nDELETE /: 405' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## method + path 的路由表

按 method + path 查路由表，路径存在但方法不支持返回 405 并带 Allow 头；`res.writeHead` 一旦发出就不能再改头。异步 handler 必须 await，否则错误逃出统一 try/catch。

「原生服务器要点」按「环节」划分：路径解析 对应 new `URL(req.url, base)`.pathname；方法分发 对应 Map&lt;`${method} ${path}`, handler&gt;；响应头 对应 writeHead 前决定。后面几项同样落在这套划分里：错误 对应 统一 try/catch + 500。最后一列「易错」依次是 直接字符串 split 忽略查询串；405 与 404 混淆；已发出后再 setHeader；异步分支漏 await。

填空处要补的是 `URL`。用标准 URL 解析请求路径。它同时处理查询串、编码与相对路径，比手写 split 可靠。

「`res.writeHead` 之后还能改响应头吗？」的正确答案是「不能，头已进入发送流程」：一旦写出响应行与头，就不能再回退。

把原生实现做成基线后，为 GET /、/health、POST /echo、超大 body 四类写黑盒契约测试。后面三次框架重构跑同一组测试，行为不变才能叫重构，否则是改写。

**原生服务器要点**

| 环节 | 做法 | 易错 |
| --- | --- | --- |
| 路径解析 | new `URL(req.url, base)`.pathname | 直接字符串 split 忽略查询串 |
| 方法分发 | Map&lt;`${method} ${path}`, handler&gt; | 405 与 404 混淆 |
| 响应头 | writeHead 前决定 | 已发出后再 setHeader |
| 错误 | 统一 try/catch + 500 | 异步分支漏 await |


### 最小路由分发


从 `req.url` 解析 pathname 与查询串，按 method + path 组合查路由表；命中则执行处理函数，未命中路径返回 404，路径存在但方法不支持返回 405 并带 Allow 头。路由表用 Map 比一串 if 更容易扩展。


### 响应头要在 writeHead 前定

**响应与错误边界**

`res.writeHead` 一旦发出就不能再改头；处理函数要包 try/catch，异步错误必须 await 后才能被捕获。统一错误响应函数负责状态码、日志与 body 格式，避免每个分支各写一套。

给所有接口写一组黑盒契约测试（状态码、响应体、错误分支），记录当前耗时与代码结构。后续三次框架重构都跑同一组测试，用「行为不变」证明重构成功。


## 异步 handler 不 await 会逃出 catch

响应头必须在 writeHead 之前决定：一旦发出响应行与头，再 setHeader 无效或报错。异步 handler 必须 await，否则抛错逃出统一 try/catch，触发未捕获异常而不是 500 响应。

「异步 handler 忘记 await」的根因：抛错逃出 try/catch，触发未捕获异常。await handler 或统一包装。

「在 writeHead 之后设头」的根因：头已发出，设置无效或报错。先准备好状态与头。

「405 返回 404」的根因：客户端无法知道允许的方法。带 Allow 头并区分状态码。

请求体按累计字节限流，Content-Length 只是声明；静态资源要 resolve 后校验前缀白名单，防止 ../ 路径遍历，并正确设置 content-type 与缓存头。

动手验证时，「基础：加查询参数与动态路由」对应的是：给 /users/:id 加一个动态路由，并解析 ?page=2，返回 JSON。


## 统一错误映射放在一处

统一错误映射要区分「可暴露给客户端的错误」与内部错误：AppError 带 status 与 code，500 只回友好信息与 traceId，不回堆栈、SQL 或环境变量。日志里才记完整 cause 链。

「进阶：统一错误映射」要验证的是：定义 `AppError(code, status)`，让 handler 抛错后由统一函数映射状态码与日志。动手时把 「区分可暴露与内部错误」、「500 不回传堆栈」 作为观察点。错误映射集中在一处，才能避免每个分支各写一套格式。

验证错误映射：分别触发 AppError 与内部异常，确认 500 不回堆栈、日志里记完整 cause 与 traceId。

动手验证时，「进阶：统一错误映射」对应的是：定义 `AppError(code, status)`，让 handler 抛错后由统一函数映射状态码与日志。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 异步 handler 忘记 await | 抛错逃出 try/catch，触发未捕获异常 | await handler 或统一包装 |
| 405 返回 404 | 客户端无法知道允许的方法 | 带 Allow 头并区分状态码 |
| 在 writeHead 之后设头 | 头已发出，设置无效或报错 | 先准备好状态与头 |


## 加动态路由与查询参数

「路径存在但方法不支持应返回？」的正确答案是「405 并带 Allow」：405 明确告诉客户端该资源支持哪些方法。

关于「示例中 DELETE / 返回？」，先自己给出判断再往下看：路径 / 存在于路由表中，但只有 GET 被注册，因此返回 405 与 Allow。

「基础：加查询参数与动态路由」要验证的是：给 /users/:id 加一个动态路由，并解析 ?page=2，返回 JSON。动手时把 「用正则或分段匹配」、「URLSearchParams 读查询」 作为观察点。动态路由是框架路由表的最小雏形。

把 405 与 Allow 头连起来：路径存在但方法不支持要带 Allow，客户端才能知道可用方法。

关于「最小路由分发」：从 `req.url` 解析 pathname 与查询串，按 method + path 组合查路由表；命中则执行处理函数，未命中路径返回 404，路径存在但方法不支持返回 405 并带 Allow 头。

**在本机复现这一讲**



```bash

node examples/lessons/072-http-server.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/072-http-server.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：加查询参数与动态路由' task='给 /users/:id 加一个动态路由，并解析 ?page=2，返回 JSON。' :hints='["用正则或分段匹配","URLSearchParams 读查询"]' solution='const id = path.split(&#39;/&#39;)[2]\nconst page = new URL(req.url, base).searchParams.get(&#39;page&#39;)' explain='动态路由是框架路由表的最小雏形。' />

<Exercise title='进阶：统一错误映射' task='定义 AppError(code, status)，让 handler 抛错后由统一函数映射状态码与日志。' :hints='["区分可暴露与内部错误","500 不回传堆栈"]' solution='catch (e) { res.writeHead(e.status ?? 500); res.end(JSON.stringify({ message: e.message })) }' explain='错误映射集中在一处，才能避免每个分支各写一套格式。' />

<Predict no='072-1' q='示例中 DELETE / 返回？' :options='["404","200","405","500"]' answer='2' output='405' explain='路径 / 存在于路由表中，但只有 GET 被注册，因此返回 405 与 Allow。' />

<FillBlank no='072-2' tpl='const path = new ___(req.url, &#39;http://localhost&#39;).pathname' :answers='["URL"]' hint='用标准 URL 解析请求路径。' explain='它同时处理查询串、编码与相对路径，比手写 split 可靠。' />

<Quiz no='072-3' q='路径存在但方法不支持应返回？' :options='["404","500","400","405 并带 Allow"]' answer='3' explain='405 明确告诉客户端该资源支持哪些方法。' />

<Quiz no='072-4' q='res.writeHead 之后还能改响应头吗？' :options='["不能，头已进入发送流程","能","只有 Content-Type 能","取决于 Node 版本"]' answer='0' explain='一旦写出响应行与头，就不能再回退。' />


## 框架只是把这条链组织成可组合结构

HTTP 服务器的核心就是「把报文映射成一次函数调用，再把返回值写回报文」。框架做的事情没有改变这个模型，只是把路由匹配、body 解析、错误与中间件组织成可组合的结构。

本讲的核心结论：原生服务器 = 路由表 + 方法分发 + 统一错误边界；405 与 404 语义不同，前者要带 Allow；响应头必须在 writeHead 前决定；异步 handler 必须 await，否则错误逃出 try/catch。

收束时把这一讲与第 42 讲原生 HTTP、第 74 讲 Express 连起来：先自己写一遍，才知道框架替换了什么。

把契约测试与重构连起来：四个接口的断言在三次框架迁移里不变，是行为不变的唯一证据。

关于「响应与错误边界」：`res.writeHead` 一旦发出就不能再改头；处理函数要包 try/catch，异步错误必须 await 后才能被捕获。

<KnowledgeCard title='第 072 讲 · 一页纸速记' :points='["原生服务器 = 路由表 + 方法分发 + 统一错误边界","405 与 404 语义不同，前者要带 Allow","响应头必须在 writeHead 前决定","异步 handler 必须 await，否则错误逃出 try/catch"]' :pitfalls='["异步 handler 忘记 await","405 返回 404","在 writeHead 之后设头"]' summary='路由能自己写了，下一讲处理最容易出安全问题的请求体。' />


<CheckList id='LESSON-072' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「原生服务器 = 路由表 + 方法分发 + 统一错误边界」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/072-http-server.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：加查询参数与动态路由」：给 /users/:id 加一个动态路由，并解析 ?page=2，返回 JSON。","遇到「异步 handler 忘记 await」时，能说出原因并给出修正：await handler 或统一包装"]' />

---

配套示例：`examples/lessons/072-http-server.mjs`，运行 `node examples/lessons/072-http-server.mjs` 即可复现本讲主示例。

[上一讲](/engineering/capstone) · [返回课程总目录](/guide/curriculum) · [下一讲](/web/body-parse)
