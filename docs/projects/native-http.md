---
title: 第 127 讲 实战二：原生 Node 构建 Web 服务器
description: 能用原生模块搭出路由、请求体与响应分层；工程实战贯穿线 · 进阶 · 约 60 分钟
---

# 第 127 讲 · 实战二：原生 Node 构建 Web 服务器

用刚做好的脚手架初始化项目，再用原生 http 模块实现路由、请求体、静态资源与错误处理。这一步刻意不引入框架，目的是让后面每一次重构都有清晰的对照基线。

<StageHeader stage='工程实战贯穿线' level='进阶' time='60 分钟' goal='能用原生模块搭出路由、请求体与响应分层' prereq='第 072 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/127-native-http.mjs`，在仓库根目录执行 `node examples/lessons/127-native-http.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **贯穿项目落点**：这一讲是七个里程碑之一，示例是同一套系统的一次快照，不是独立小脚本。按[L14 阶段导览](/projects/)的目录约定把它搬进自己的仓库，再用同一组契约测试证明行为没变。
- **时间怎么分配**：这一讲标注约 60 分钟，建议 18 分钟读讲义、30 分钟跑与改示例、12 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 第二个里程碑：不引入框架搭出基线

第二个里程碑：不引入框架搭出 Web 服务器，目的是建立一条可对照的行为基线，让后面每次重构都有安全网。

没有框架时，路由分发、请求体解析、静态文件与错误响应都要自己负责。把这些职责分清楚，下一讲用 Express 重构时才知道每一层被替换成了什么。

原生实现的价值在于「每一层都看得见」：路由表、请求体流、错误映射、响应头都由你控制。后面引入框架时，把这些职责逐一对照，就能准确说出框架替你承担了什么，而不是只会照抄中间件。

「基线契约」按「接口」划分：GET / 对应 200 + 元信息；GET /health 对应 200 + {ok:true}；POST /echo 对应 200 + 原请求体。后面几项同样落在这套划分里：超大 body 对应 413 且不继续读。最后一列「用途」依次是 存活基线；探针；请求体解析；体积防护。

**基线契约**

| 接口 | 期望 | 用途 |
| --- | --- | --- |
| GET / | 200 + 元信息 | 存活基线 |
| GET /health | 200 + {ok:true} | 探针 |
| POST /echo | 200 + 原请求体 | 请求体解析 |
| 超大 body | 413 且不继续读 | 体积防护 |


## server、router、body、static、handlers

五层单向依赖：server 只监听与兜底，router 维护 method+path 映射，body 处理体积与解析，static 管静态资源与缓存头，handlers 放业务函数。每层可单独测试，不依赖其它层的运行时状态。

填空处要补的是 `routes`。按方法与路径查找处理函数。显式路由表是后续框架 Router 的最小原型。

「把路由与业务写在同一个文件」的根因：后续重构无法逐层替换。按职责拆模块。

本讲的核心结论：原生实现分 server/router/body/static/handlers 五层；先写黑盒契约测试，作为三次重构的共同基线；请求体按累计字节限流，超限 destroy；异步 handler 必须 await，错误统一映射。

把错误映射连起来：AppError 带 status/code，500 只回友好信息与 traceId。


## 路由表与体积上限

**模块划分**

`server.mjs` 只负责监听与错误兜底；`router.mjs` 维护 method+path 到 handler 的映射；`body.mjs` 处理体积上限与解析；`static.mjs` 处理静态资源与缓存头；handlers/ 放业务函数。各模块单向依赖，便于单独测试。

关于「示例中 /missing 返回？」，先自己给出判断再往下看：路由表没有该 path，统一返回 not found。

统一错误映射要区分可暴露错误与内部错误：AppError 带 status/code，500 只回友好信息与 traceId；日志里记完整 cause。错误格式集中一处，前端与监控才好消费。


### 统一错误映射

**对照基线**

为所有接口写一组契约测试（状态码、响应体、错误分支），记录当前耗时与代码结构。后续三次框架重构都跑同一组测试，用「行为不变」证明重构成功。


## 契约测试是三次重构的共同安全网

契约测试要覆盖四类行为：GET /、/health、POST /echo、超大 body 返回 413。断言状态码、响应体与错误分支；记录当前耗时作为基线。后面三次框架重构都跑同一组测试。

「这一里程碑刻意不用框架，主要为了？」的正确答案是「建立可对照的行为基线，让后续重构可验证」：基线是三次框架重构共同验收依据。

把契约测试四类行为连起来：GET /、/health、POST /echo、超大 body；断言与基线耗时一起记录。

动手验证时，「基础：补静态资源」对应的是：加 /static 路由，支持 content-type、缓存头与路径遍历防护。

**原生服务器的最小分层**

```js
import http from 'node:http'
import { writeFile } from 'node:fs/promises'

const routes = new Map()
function route(method, path, fn) { routes.set(`${method} ${path}`, fn) }
route('GET', '/health', async () => ({ status: 200, body: { ok: true } }))
route('POST', '/echo', async (ctx) => ({ status: 200, body: { received: ctx.body } }))
route('GET', '/', async () => ({ status: 200, body: { name: 'native-http', version: 1 } }))

async function readBody(req, max = 1024) {
  let size = 0
  const chunks = []
  for await (const c of req) {
    size += c.length
    if (size > max) { req.destroy(); throw Object.assign(new Error('too large'), { status: 413 }) }
    chunks.push(c)
  }
  return Buffer.concat(chunks).toString('utf8')
}
const server = http.createServer(async (req, res) => {
  try {
    const path = new URL(req.url, 'http://localhost').pathname
    const fn = routes.get(`${req.method} ${path}`)
    if (!fn) { res.writeHead(404); return res.end('not found') }
    const body = req.method === 'POST' ? await readBody(req) : ''
    const out = await fn({ path, body })
    res.writeHead(out.status, { 'content-type': 'application/json' })
    res.end(JSON.stringify(out.body))
  } catch (e) {
    res.writeHead(e.status ?? 500, { 'content-type': 'application/json' })
    res.end(JSON.stringify({ error: e.message }))
  }
})
await new Promise(r => server.listen(0, '127.0.0.1', r))
const base = `http://127.0.0.1:${server.address().port}`
for (const path of ['/', '/health', '/missing']) {
  const r = await fetch(base + path)
  console.log(path, r.status, (await r.text()).slice(0, 40))
}
server.close()
console.log('分层: server / router / body / static / handlers')
```

<OutputBox title='原生服务器的最小分层 · 运行结果' output='/ 200 {&quot;name&quot;:&quot;native-http&quot;,&quot;version&quot;:1}\n/health 200 {&quot;ok&quot;:true}\n/missing 404 not found\n分层: server / router / body / static / handlers' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 静态资源最容易引入路径遍历

静态资源是最容易引入路径遍历的一层：resolve 之后校验前缀白名单，拒绝 .. 与绝对路径，并正确设置 content-type 与 Cache-Control。把权限判断放在文件读取之前，而不是之后。

为四个接口写黑盒契约测试（状态码、响应体、错误分支），后续三次重构都跑同一组测试。静态资源最容易引入路径遍历，resolve 后要校验前缀白名单。

「基础：补静态资源」要验证的是：加 /static 路由，支持 content-type、缓存头与路径遍历防护。动手时把 「resolve 后校验前缀」、「设置 Cache-Control」 作为观察点。静态资源是最容易引入路径遍历的地方。

验证路径遍历：resolve 后校验前缀白名单，拒绝 .. 与绝对路径，确认权限判断在读取之前。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 把路由与业务写在同一个文件 | 后续重构无法逐层替换 | 按职责拆模块 |
| 不写契约测试就重构 | 无法证明行为不变 | 先固化一组黑盒测试 |
| 异步 handler 不 await | 错误逃出统一 catch | await 所有 handler |


## 写四个黑盒用例并固化基线

「不写契约测试就重构」的根因：无法证明行为不变。先固化一组黑盒测试。

「契约测试应该断言？」的正确答案是「状态码、响应体与错误分支」：黑盒行为不变，内部怎么重构都可以。

「异步 handler 不 await」的根因：错误逃出统一 catch。await 所有 handler。

「进阶：写契约测试」要验证的是：用 `node:test` 为四个接口写黑盒测试，后续重构必须全绿。动手时把 「启动临时端口」、「测试结束关闭 server」 作为观察点。把基线固化成测试，重构才有安全网。

<CheckList id='L127' title='第 127 讲 · 落地自检' :items='["验证「把路由与业务写在同一个文件」不会复现：按职责拆模块","验证「不写契约测试就重构」不会复现：先固化一组黑盒测试","完成练习「基础：补静态资源」"]' />

<Exercise title='基础：补静态资源' task='加 /static 路由，支持 content-type、缓存头与路径遍历防护。' :hints='["resolve 后校验前缀","设置 Cache-Control"]' solution='const full = path.resolve(ROOT, rel)\nif (!full.startsWith(ROOT)) throw new Error(&#39;bad path&#39;)' explain='静态资源是最容易引入路径遍历的地方。' />

<Exercise title='进阶：写契约测试' task='用 node:test 为四个接口写黑盒测试，后续重构必须全绿。' :hints='["启动临时端口","测试结束关闭 server"]' solution='const r = await fetch(base + &#39;/health&#39;)\nassert.equal(r.status, 200)' explain='把基线固化成测试，重构才有安全网。' />

<Predict no='127-1' q='示例中 /missing 返回？' :options='["200","413","500","404"]' answer='3' output='404' explain='路由表没有该 path，统一返回 not found。' />

<FillBlank no='127-2' tpl='const fn = ___.get(`${req.method} ${path}`)' :answers='["routes"]' hint='按方法与路径查找处理函数。' explain='显式路由表是后续框架 Router 的最小原型。' />

<Quiz no='127-3' q='这一里程碑刻意不用框架，主要为了？' :options='["建立可对照的行为基线，让后续重构可验证","减少依赖","提高性能","避免学习成本"]' answer='0' explain='基线是三次框架重构共同验收依据。' />

<Quiz no='127-4' q='契约测试应该断言？' :options='["内部函数实现","状态码、响应体与错误分支","目录结构","代码行数"]' answer='1' explain='黑盒行为不变，内部怎么重构都可以。' />


## 后面每次重构都跑同一组测试

第三个里程碑：用 Express 重构，并保持契约测试全绿。

把基线和第 128 讲连起来：迁移到 Express 时 service/repository 零改动，只替换 HTTP 适配层。契约测试全绿才能叫重构；若断言要跟着改，说明行为已经变了。

收束时把这一讲与第 128 讲 Express 重构连起来：基线不动，适配层才换得动。

<KnowledgeCard title='第 127 讲 · 一页纸速记' :points='["原生实现分 server/router/body/static/handlers 五层","先写黑盒契约测试，作为三次重构的共同基线","请求体按累计字节限流，超限 destroy","异步 handler 必须 await，错误统一映射"]' :pitfalls='["把路由与业务写在同一个文件","不写契约测试就重构","异步 handler 不 await"]' summary='第三个里程碑：用 Express 重构，并保持契约测试全绿。' />


<CheckList id='LESSON-127' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「原生实现分 server/router/body/static/handlers 五层」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/127-native-http.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：补静态资源」：加 /static 路由，支持 content-type、缓存头与路径遍历防护。","遇到「把路由与业务写在同一个文件」时，能说出原因并给出修正：按职责拆模块"]' />

---

配套示例：`examples/lessons/127-native-http.mjs`，运行 `node examples/lessons/127-native-http.mjs` 即可复现本讲主示例。

[上一讲](/projects/scaffold-cli) · [返回课程总目录](/guide/curriculum) · [下一讲](/projects/express-refactor)
