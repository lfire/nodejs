---
title: 第 042 讲 原生 http / http2 与分块传输
description: 能不依赖框架处理分块请求与流式响应；Stream、Buffer 与网络 IO · 进阶 · 约 55 分钟
---

# 第 042 讲 · 原生 http / http2 与分块传输

框架把 HTTP 封装得很舒服，但线上问题常常要回到协议本身：请求体什么时候算读完、分块传输怎么标结束、SSE 为什么不能 end。这一讲用原生 http 把请求与响应的一生走一遍。

<StageHeader stage='Stream、Buffer 与网络 IO' level='进阶' time='55 分钟' goal='能不依赖框架处理分块请求与流式响应' prereq='第 040 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/042-http-core.mjs`，在仓库根目录执行 `node examples/lessons/042-http-core.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 框架之下是 req 与 res 两条流

框架之下是两条流：req 是可读流，res 是可写流。先不借助框架把路由、请求体和响应亲手做一遍，后面看 Express 时才能准确说出它替你承担了哪一段。

「请求/响应关键对象」按「对象」划分：req 对应 IncomingMessage / Readable；res 对应 ServerResponse / Writable；Content-Length 对应 响应头。后面几项同样落在这套划分里：chunked 对应 传输编码；SSE 对应 text/event-stream。最后一列「要点」依次是 headers 先到，body 流式读；writeHead → write → end；已知长度时用它；长度未知时的流式响应。

HTTP/1.1 用 Content-Length 或 chunked 让接收方知道消息边界；Node 在没设置长度且多次 write 时自动选 chunked。HTTP/2 改为基于帧的多路复用，不再需要 chunked，但应用层看到的 req/res 仍是流，这一点保持不变。

Content-Length 与 Transfer-Encoding: chunked 是 HTTP/1.1 让接收方判断消息边界的两种方式：长度已知用前者，长度未知且多次 write 时 Node 自动选 chunked，以结束块标记完成。HTTP/2 改为基于帧的多路复用，不再需要 chunked，但应用层看到的 req/res 仍是流。

**原生服务器处理流式请求与分块响应**

```js
import http from 'node:http'

const server = http.createServer(async (req, res) => {
  if (req.method === 'POST') {
    let size = 0
    for await (const chunk of req) size += chunk.length
    res.writeHead(200, { 'content-type': 'application/json' })
    res.end(JSON.stringify({ method: req.method, size, url: req.url }))
    return
  }
  res.writeHead(200, { 'content-type': 'text/plain; charset=utf-8' })
  res.write('第一段\n')
  res.write('第二段\n')
  res.end('结束\n')
  console.log('是否使用分块传输:', res.getHeader('transfer-encoding') || '(由 Node 自动处理)')
})

await new Promise(r => server.listen(0, '127.0.0.1', r))
const { port } = server.address()
const get = await fetch(`http://127.0.0.1:${port}/stream`)
console.log('GET:', JSON.stringify(await get.text()))
const post = await fetch(`http://127.0.0.1:${port}/upload`, { method: 'POST', body: 'hello' })
console.log('POST:', await post.json())
server.close()
```

<OutputBox title='原生服务器处理流式请求与分块响应 · 运行结果' output='是否使用分块传输: (由 Node 自动处理)\nGET: &quot;第一段\n第二段\n结束\n&quot;\nPOST: { method: &#39;POST&#39;, size: 5, url: &#39;/upload&#39; }' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## IncomingMessage 逐块到达

IncomingMessage 是 Readable，headers 在头部解析完成后立即可用，body 逐块到达。ServerResponse 是 Writable，writeHead 一旦发出就不能再改头。理解这两条流的生命周期，才能解释为什么 body 解析必须在路由之前、为什么头要在写之前定。

headers 在头部解析完成后立即可用，body 要逐块读取或用 for await 聚合。响应头必须在 writeHead 之前决定；长度未知且多次 write 时 Node 自动用 chunked 传输。HTTP/2 改用帧多路复用，但应用层看到的仍是流。

填空处要补的是 `req`。把请求体当可读流逐块消费。这是不依赖任何 body-parser 的最小实现，也最容易加体积限制。

「IncomingMessage 本质上是？」的正确答案是「Readable 流」：请求体按块到达，可以 for await 或 pipe。

关于「示例中 POST 的 size 是？」，先自己给出判断再往下看：请求体 'hello' 是 5 个字节；逐块累加得到总长度。

**请求/响应关键对象**

| 对象 | 类型 | 要点 |
| --- | --- | --- |
| req | IncomingMessage / Readable | headers 先到，body 流式读 |
| res | ServerResponse / Writable | writeHead → write → end |
| Content-Length | 响应头 | 已知长度时用它 |
| chunked | 传输编码 | 长度未知时的流式响应 |
| SSE | text/event-stream | 不 end，持续 write |


### headers 先到、body 后到

**请求侧：IncomingMessage 是 Readable**

req 是可读流，headers 在头部解析完成后立即可用，body 要逐块读取或用 for await 聚合。永远不要假定一次 data 就是完整 body；同时要限制最大体积，防止被超大上传打爆内存。


### ServerResponse 的 writeHead 边界

**响应侧：ServerResponse 是 Writable**

`res.writeHead` 设置状态与头，多次 `res.write` 分块输出，`res.end` 结束。省略 Content-Length 时 Node 会用 chunked 编码；SSE 则保持连接打开、按事件格式持续 write，直到客户端断开。

永远不要假定一次 data 就是完整 body，同时按累计字节数设上限，超限立即 destroy 请求流并返回 413。SSE 要关闭代理缓冲、保持连接打开并在 close 时清理定时器。


## Content-Length 与 chunked 的分工

Content-Length 与 Transfer-Encoding: chunked 有什么区别？为什么大响应要用 `res.write` 而不是一次性 `res.end`？为什么 HTTP/2 里不再用 chunked？

请求体限流要按累计字节，Content-Length 只是客户端声明，chunked 请求甚至没有长度头。超限立即 destroy 并返回 413；只回错误但不停止读取仍会继续消耗带宽与内存。JSON 解析失败返回 400 而不是 500，因为它属于客户端错误。

「不设 Content-Length 且多次 write，Node 会用？」的正确答案是「chunked 分块传输」：长度未知时，chunked 让接收方靠结束块判断消息边界。

「进阶：实现 SSE 推送」要验证的是：写一个 /events 端点，每秒推送一条带 id 的事件，客户端断开时清理定时器。动手时把 「content-type: text/event-stream」、「`req.on`('close') 清理」 作为观察点。连接生命周期管理是实时推送里最容易漏的部分。

动手验证时，「基础：限制上传体积」对应的是：给示例加 1KB 上限，超过时返回 413 并销毁请求流，说明为什么要 destroy。


## SSE 为什么不能 end

SSE 用 text/event-stream 保持连接打开，按 id/data/空行格式持续 write，不能 end；客户端靠 Last-Event-ID 续传。Nginx 后要关闭 proxy_buffering，否则事件被攒着不下发。close 事件里清理定时器，避免每个断开连接留下一个活跃句柄。

「把 req 当字符串直接解析」的根因：body 是流，可能分多次到达。for await 聚合或管道处理。

「SSE 里误调 `res.end`」的根因：连接关闭，客户端停止接收。保持打开，监听 close 做清理。

把 req/res 两条流和框架连起来：body 解析要在路由之前、响应头要在 write 之前、错误映射要统一。Express 只是把这些约定封装成中间件。

动手验证时，「进阶：实现 SSE 推送」对应的是：写一个 /events 端点，每秒推送一条带 id 的事件，客户端断开时清理定时器。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 把 req 当字符串直接解析 | body 是流，可能分多次到达 | for await 聚合或管道处理 |
| 上传不设体积上限 | 超大请求打爆内存 | 按 content-length 与累计字节数双重限流 |
| SSE 里误调 `res.end` | 连接关闭，客户端停止接收 | 保持打开，监听 close 做清理 |


## 给原生服务器加上体积上限

把原生实现做成对照基线：写路由表、方法分发、404/405、体积上限、统一错误映射，然后为四个接口写黑盒契约测试。后面引入 Express/Koa/Fastify 时跑同一组测试，就能准确说出框架替你承担了哪一段。

「上传不设体积上限」的根因：超大请求打爆内存。按 content-length 与累计字节数双重限流。

验证体积上限：用 chunked 请求（不带 Content-Length）发超大 body，确认服务端按累计字节 413 并 destroy，内存没有继续上涨。

「基础：限制上传体积」要验证的是：给示例加 1KB 上限，超过时返回 413 并销毁请求流，说明为什么要 destroy。动手时把 「累计字节数判断」、「及时停止读取」 作为观察点。只返回错误但不停止读取，连接仍会继续消耗带宽与内存。

**在本机复现这一讲**



```bash

node examples/lessons/042-http-core.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/042-http-core.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：限制上传体积' task='给示例加 1KB 上限，超过时返回 413 并销毁请求流，说明为什么要 destroy。' :hints='["累计字节数判断","及时停止读取"]' solution='if (size &gt; 1024) { res.writeHead(413); res.end(); req.destroy() }' explain='只返回错误但不停止读取，连接仍会继续消耗带宽与内存。' />

<Exercise title='进阶：实现 SSE 推送' task='写一个 /events 端点，每秒推送一条带 id 的事件，客户端断开时清理定时器。' :hints='["content-type: text/event-stream","req.on(&#39;close&#39;) 清理"]' solution='res.write(`id: ${i}\ndata: tick\n\n`)\nreq.on(&#39;close&#39;, () =&gt; clearInterval(timer))' explain='连接生命周期管理是实时推送里最容易漏的部分。' />

<Predict no='042-1' q='示例中 POST 的 size 是？' :options='["5","0","undefined","报错"]' answer='0' output='5' explain='请求体 &#39;hello&#39; 是 5 个字节；逐块累加得到总长度。' />

<FillBlank no='042-2' tpl='for await (const chunk of ___) size += chunk.length' :answers='["req"]' hint='把请求体当可读流逐块消费。' explain='这是不依赖任何 body-parser 的最小实现，也最容易加体积限制。' />

<Quiz no='042-3' q='IncomingMessage 本质上是？' :options='["普通对象","Readable 流","Writable 流","Buffer"]' answer='1' explain='请求体按块到达，可以 for await 或 pipe。' />

<Quiz no='042-4' q='不设 Content-Length 且多次 write，Node 会用？' :options='["直接关闭连接","gzip 压缩","chunked 分块传输","HTTP/2 帧"]' answer='2' explain='长度未知时，chunked 让接收方靠结束块判断消息边界。' />


## HTTP/2 换了帧，但流模型没变

HTTP 层走通了，下一讲处理压缩与字符集这类「看起来小、出错很隐蔽」的问题。

收束时把这一讲与第 72 讲原生服务器、第 110 讲反向代理、第 116 讲探针连起来：同一条请求在不同层被加了不同职责，但流模型始终没变。

本讲的核心结论：req 是 Readable、res 是 Writable，理解协议先看流；长度未知时 Node 自动用 chunked，HTTP/2 改用帧；上传必须设体积上限并 destroy 超限请求；SSE 保持连接打开，靠 close 事件清理资源。

把 chunked 与缓存连起来：长度未知的流式响应必须让代理正确转发分块；SSE 在 Nginx 后要关闭 buffering，否则事件被攒着不下发。

关于「请求侧：IncomingMessage 是 Readable」：req 是可读流，headers 在头部解析完成后立即可用，body 要逐块读取或用 for await 聚合。

<KnowledgeCard title='第 042 讲 · 一页纸速记' :points='["req 是 Readable、res 是 Writable，理解协议先看流","长度未知时 Node 自动用 chunked，HTTP/2 改用帧","上传必须设体积上限并 destroy 超限请求","SSE 保持连接打开，靠 close 事件清理资源"]' :pitfalls='["把 req 当字符串直接解析","上传不设体积上限","SSE 里误调 res.end"]' summary='HTTP 层走通了，下一讲处理压缩与字符集这类「看起来小、出错很隐蔽」的问题。' />


<CheckList id='LESSON-042' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「req 是 Readable、res 是 Writable，理解协议先看流」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/042-http-core.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：限制上传体积」：给示例加 1KB 上限，超过时返回 413 并销毁请求流，说明为什么要 destroy。","遇到「把 req 当字符串直接解析」时，能说出原因并给出修正：for await 聚合或管道处理"]' />

---

配套示例：`examples/lessons/042-http-core.mjs`，运行 `node examples/lessons/042-http-core.mjs` 即可复现本讲主示例。

[上一讲](/stream/udp) · [返回课程总目录](/guide/curriculum) · [下一讲](/stream/compression)
