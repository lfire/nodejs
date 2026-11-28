---
title: 第 073 讲 请求体解析、上传与内容协商
description: 能安全解析 JSON、表单与 multipart 请求体；Web 服务与主流框架 · 基础 · 约 50 分钟
---

# 第 073 讲 · 请求体解析、上传与内容协商

请求体是外部不可信数据进入系统的第一道口子：JSON、表单、multipart 各有不同解析方式，而体积、类型与字段校验决定服务会不会被轻易打爆。这一讲不依赖 body-parser 把边界守住。

<StageHeader stage='Web 服务与主流框架' level='基础' time='50 分钟' goal='能安全解析 JSON、表单与 multipart 请求体' prereq='第 072 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/073-body-parse.mjs`，在仓库根目录执行 `node examples/lessons/073-body-parse.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 请求体是不可信数据进入系统的第一道口子

为什么 Content-Type 不能直接相信？为什么 multipart 不能整体读进字符串？为什么必须同时检查 Content-Length 与实际累计字节？

请求体解析的安全边界由三件事组成：体积（防止资源耗尽）、类型（防止误解析）、结构（防止非法字段进入业务）。Content-Length 只是客户端声明，服务端必须以实际读到的字节数为准，否则一个说 10 字节实际发 1GB 的请求就能绕过检查。

填空处要补的是 `destroy`。超限后立即停止读取请求流。只回 413 但不停止读取，连接仍会继续消耗带宽与内存。

**带体积上限的请求体解析**

```js
import http from 'node:http'

const MAX = 1024
async function readBody(req) {
  let size = 0
  const chunks = []
  for await (const chunk of req) {
    size += chunk.length
    if (size > MAX) { req.destroy(); throw Object.assign(new Error('payload too large'), { status: 413 }) }
    chunks.push(chunk)
  }
  return Buffer.concat(chunks).toString('utf8')
}
function parse(text, type) {
  if (type?.startsWith('application/json')) return JSON.parse(text)
  if (type?.startsWith('application/x-www-form-urlencoded'))
    return Object.fromEntries(new URLSearchParams(text))
  throw Object.assign(new Error('unsupported media type'), { status: 415 })
}

const server = http.createServer(async (req, res) => {
  try {
    const body = parse(await readBody(req), req.headers['content-type'])
    res.writeHead(200, { 'content-type': 'application/json' })
    res.end(JSON.stringify({ received: body }))
  } catch (e) {
    res.writeHead(e.status ?? (e instanceof SyntaxError ? 400 : 500))
    res.end(e.message)
  }
})
await new Promise(r => server.listen(0, '127.0.0.1', r))
const url = `http://127.0.0.1:${server.address().port}`
console.log('JSON:', await (await fetch(url, { method: 'POST', headers: { 'content-type': 'application/json' }, body: '{"a":1}' })).text())
console.log('表单:', await (await fetch(url, { method: 'POST', headers: { 'content-type': 'application/x-www-form-urlencoded' }, body: 'a=1&b=2' })).text())
server.close()
```

<OutputBox title='带体积上限的请求体解析 · 运行结果' output='JSON: {&quot;received&quot;:{&quot;a&quot;:1}}\n表单: {&quot;received&quot;:{&quot;a&quot;:&quot;1&quot;,&quot;b&quot;:&quot;2&quot;}}' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## JSON、表单、multipart 各走哪条路

「请求体策略」按「类型」划分：application/json 对应 `JSON.parse` + schema；x-www-form-urlencoded 对应 URLSearchParams；multipart/form-data 对应 流式解析器。后面几项同样落在这套划分里：未知类型 对应 415 拒绝。最后一列「风险」依次是 深层嵌套、超大数字；重复键、编码；整体读入会 OOM；误当文本处理。

解析错误的状态码要落在正确语义上：JSON 解析失败是 400，字段校验失败可用 400/422， Content-Type 不支持是 415，体积超限是 413。把它们都归成 500 会让监控把客户端问题算成服务故障。

「multipart 整体转字符串」的根因：二进制被破坏且内存暴涨。用流式解析器落盘。

动手验证时，「基础：补 schema 校验」对应的是：在 parse 之后加一层字段校验，拒绝缺字段、类型错误与超长字符串。

**请求体策略**

| 类型 | 解析方式 | 风险 |
| --- | --- | --- |
| application/json | `JSON.parse` + schema | 深层嵌套、超大数字 |
| x-www-form-urlencoded | URLSearchParams | 重复键、编码 |
| multipart/form-data | 流式解析器 | 整体读入会 OOM |
| 未知类型 | 415 拒绝 | 误当文本处理 |


## 未知类型直接 415

**三种常见请求体**

application/json 按 UTF-8 解析并校验结构；application/x-www-form-urlencoded 用 URLSearchParams；multipart/form-data 带二进制边界，必须流式解析（生产里用 busboy 之类库）。解析前先按 Content-Type 选择策略，未知类型直接 415。

「`JSON.parse` 失败返回 500」的根因：客户端错误被记成服务端故障。解析失败返回 400。

「基础：补 schema 校验」要验证的是：在 parse 之后加一层字段校验，拒绝缺字段、类型错误与超长字符串。动手时把 「用 zod 或手写断言」、「区分 400 与 422」 作为观察点。把校验集中在边界，业务层就能只处理可信数据。


## 边界防护


先限制总字节数（Content-Length 只是声明，累计字节才是事实），超限立即 destroy 请求流并返回 413；JSON 解析失败返回 400 而不是 500；最后用 zod 校验字段类型与取值范围，别让校验散落在业务里。

校验放在系统边界：用 zod safeParse 得到结构化错误，映射成统一响应体（code、message、fields），业务层只接收已校验数据。默认值与 coerce 要显式声明，避免把 '0' 静默转成 false。

「multipart 上传应该用？」的正确答案是「流式解析并落盘」：二进制载荷既不能当文本，也不该整体驻留内存。

超限立即 destroy 请求流并返回 413，只回错误但不停止读取仍会消耗带宽与内存。multipart 用流式解析器落盘，不能整体转字符串；字段校验集中在边界，业务层只收可信数据。

请求体是外部不可信数据进入系统的第一道口子：JSON、表单、multipart 各有解析方式，而体积、类型与字段校验决定服务会不会被轻易打爆。


## Content-Length 只是声明

按 Content-Type 选择解析策略，未知类型返回 415；JSON 解析失败是客户端错误应返回 400。Content-Length 只是客户端声明，chunked 请求甚至没有长度头，服务端必须以实际累计字节为准。

「限制上传体积时，最可靠的判据是？」的正确答案是「实际累计读到的字节数」：头部只是声明，chunked 甚至没有长度头。

把 multipart 与流连起来：二进制边界不能整体转字符串，用流式解析器落盘；类型、大小、文件名三项都要校验。

动手验证时，「进阶：测试体积上限」对应的是：发一个超过 MAX 的请求，确认服务端立即返回 413 且没有继续读取。


## 按累计字节限流并 destroy

体积防护要按累计字节：Content-Length 只是客户端声明，chunked 请求没有长度头。超限立即 destroy 请求流并返回 413；只回错误而不停止读取，连接仍会继续消耗带宽与内存。

「只信 Content-Length」的根因：声明可被伪造或省略（chunked）。按累计字节实时判断并 destroy。

验证 chunked：不带 Content-Length 发超大 body，确认 413 且 destroy，内存不继续上涨。

把状态码与监控连起来：400/413/415 归客户端，500 归服务端；混用会让错误率指标失去指向性。

关于「三种常见请求体」：application/json 按 UTF-8 解析并校验结构；application/x-www-form-urlencoded 用 URLSearchParams；multipart/form-data 带二进制边界，必须流式解析（生产里用 busboy 之类库）。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 只信 Content-Length | 声明可被伪造或省略（chunked） | 按累计字节实时判断并 destroy |
| multipart 整体转字符串 | 二进制被破坏且内存暴涨 | 用流式解析器落盘 |
| `JSON.parse` 失败返回 500 | 客户端错误被记成服务端故障 | 解析失败返回 400 |


## 用 chunked 请求验证体积上限

验证体积上限用 chunked 请求最有效：不带 Content-Length 发一个超过 MAX 的 body，确认服务端立即 413、连接被销毁、内存没有继续上涨。这个用例能同时挡住两类常见实现漏洞。

关于「JSON 格式错误时示例返回？」，先自己给出判断再往下看：SyntaxError 被映射为 400，表示客户端数据有问题。

「进阶：测试体积上限」要验证的是：发一个超过 MAX 的请求，确认服务端立即返回 413 且没有继续读取。动手时把 「用 chunked 请求测试」、「观察连接是否关闭」 作为观察点。chunked 没有 Content-Length，是验证累计字节检查的最佳用例。

关于「边界防护」：先限制总字节数（Content-Length 只是声明，累计字节才是事实），超限立即 destroy 请求流并返回 413；JSON 解析失败返回 400 而不是 500；最后用 zod 校验字段类型与取值范围，别让校验散落在业务里。

**在本机复现这一讲**



```bash

node examples/lessons/073-body-parse.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/073-body-parse.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<StepBox title='请求体解析、上传与内容协商 · 排查顺序' :steps='[{"title":"排查：只信 Content-Length","body":"根因：声明可被伪造或省略（chunked）。修正：按累计字节实时判断并 destroy。"},{"title":"排查：multipart 整体转字符串","body":"根因：二进制被破坏且内存暴涨。修正：用流式解析器落盘。"},{"title":"排查：JSON.parse 失败返回 500","body":"根因：客户端错误被记成服务端故障。修正：解析失败返回 400。"}]' startLabel='从第一步开始' />

<Exercise title='基础：补 schema 校验' task='在 parse 之后加一层字段校验，拒绝缺字段、类型错误与超长字符串。' :hints='["用 zod 或手写断言","区分 400 与 422"]' solution='if (typeof body.a !== &#39;number&#39;) throw Object.assign(new Error(&#39;bad a&#39;), { status: 400 })' explain='把校验集中在边界，业务层就能只处理可信数据。' />

<Exercise title='进阶：测试体积上限' task='发一个超过 MAX 的请求，确认服务端立即返回 413 且没有继续读取。' :hints='["用 chunked 请求测试","观察连接是否关闭"]' solution='fetch(url, { method: &#39;POST&#39;, body: &#39;x&#39;.repeat(5000) })' explain='chunked 没有 Content-Length，是验证累计字节检查的最佳用例。' />

<Predict no='073-1' q='JSON 格式错误时示例返回？' :options='["200","400","413","500"]' answer='1' output='400' explain='SyntaxError 被映射为 400，表示客户端数据有问题。' />

<FillBlank no='073-2' tpl='if (size &gt; MAX) { req.___(); throw error413 }' :answers='["destroy"]' hint='超限后立即停止读取请求流。' explain='只回 413 但不停止读取，连接仍会继续消耗带宽与内存。' />

<Quiz no='073-3' q='限制上传体积时，最可靠的判据是？' :options='["Content-Length 请求头","请求时间","实际累计读到的字节数","User-Agent"]' answer='2' explain='头部只是声明，chunked 甚至没有长度头。' />

<Quiz no='073-4' q='multipart 上传应该用？' :options='["整体 toString","URLSearchParams","JSON.parse","流式解析并落盘"]' answer='3' explain='二进制载荷既不能当文本，也不该整体驻留内存。' />


## 体积、类型、结构三道边界缺一不可

边界守住了，下一讲看第一个框架如何把这些步骤组织成中间件链。

本讲的核心结论：请求体三道边界：体积、类型、结构；以实际累计字节为准，超限 destroy 并返回 413；未知 Content-Type 返回 415，JSON 解析失败返回 400；multipart 用流式解析，校验集中在系统边界。

收束时把这一讲与第 90 讲边界校验、第 92 讲信任边界连起来：请求体是外部数据的第一道口子。

<KnowledgeCard title='第 073 讲 · 一页纸速记' :points='["请求体三道边界：体积、类型、结构","以实际累计字节为准，超限 destroy 并返回 413","未知 Content-Type 返回 415，JSON 解析失败返回 400","multipart 用流式解析，校验集中在系统边界"]' :pitfalls='["只信 Content-Length","multipart 整体转字符串","JSON.parse 失败返回 500"]' summary='边界守住了，下一讲看第一个框架如何把这些步骤组织成中间件链。' />


<CheckList id='LESSON-073' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「请求体三道边界：体积、类型、结构」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/073-body-parse.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：补 schema 校验」：在 parse 之后加一层字段校验，拒绝缺字段、类型错误与超长字符串。","遇到「只信 Content-Length」时，能说出原因并给出修正：按累计字节实时判断并 destroy"]' />

---

配套示例：`examples/lessons/073-body-parse.mjs`，运行 `node examples/lessons/073-body-parse.mjs` 即可复现本讲主示例。

[上一讲](/web/http-server) · [返回课程总目录](/guide/curriculum) · [下一讲](/web/express)
