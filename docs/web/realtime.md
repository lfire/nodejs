---
title: 第 081 讲 WebSocket / SSE / 长轮询与实时推送
description: 能为不同实时性需求选择推送方案并处理断线；Web 服务与主流框架 · 进阶 · 约 55 分钟
---

# 第 081 讲 · WebSocket / SSE / 长轮询与实时推送

实时推送有三种常见形态：WebSocket 双向全双工、SSE 单向服务端推送、长轮询兼容兜底。这一讲按「方向、协议、断线成本」给出选型，并把心跳、重连与跨实例广播这几件工程事讲透。

<StageHeader stage='Web 服务与主流框架' level='进阶' time='55 分钟' goal='能为不同实时性需求选择推送方案并处理断线' prereq='第 042 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/081-realtime.mjs`，在仓库根目录执行 `node examples/lessons/081-realtime.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 方向、协议与断线成本决定推送选型

实时推送按「方向、协议、断线成本」选型：WebSocket 双向全双工、SSE 单向自动重连、长轮询兼容兜底。不是所有实时需求都该上 WebSocket。

聊天室需要双向，用 SSE 行不行？只要进度条为什么 WebSocket 太重？多台实例部署时，连在 A 机器的用户怎么收到 B 机器产生的消息？

**用原生 HTTP 实现 SSE 推送**

```js
import http from 'node:http'

const server = http.createServer((req, res) => {
  if (req.url !== '/events') { res.writeHead(404); return res.end() }
  res.writeHead(200, {
    'content-type': 'text/event-stream',
    'cache-control': 'no-cache, no-transform',
    connection: 'keep-alive',
  })
  let i = 0
  const timer = setInterval(() => {
    res.write(`id: ${++i}\nevent: tick\ndata: ${JSON.stringify({ at: i })}\n\n`)
  }, 20)
  req.on('close', () => { clearInterval(timer); console.log('客户端断开，已清理') })
})
await new Promise(r => server.listen(0, '127.0.0.1', r))
const url = `http://127.0.0.1:${server.address().port}/events`

const controller = new AbortController()
const resp = await fetch(url, { signal: controller.signal })
const reader = resp.body.getReader()
const decoder = new TextDecoder()
let text = ''
for (let k = 0; k < 3; k++) {
  const { value } = await reader.read()
  text += decoder.decode(value, { stream: true })
}
controller.abort()
server.close()
console.log('收到事件片段:', text.trim().split('\n').slice(0, 3).join(' | '))
console.log('SSE 自带 Last-Event-ID 续传，WebSocket 需要自己实现心跳与重连')
```

<OutputBox title='用原生 HTTP 实现 SSE 推送 · 运行结果' output='收到事件片段: id: 1 | event: tick | data: {&quot;at&quot;:1}\nSSE 自带 Last-Event-ID 续传，WebSocket 需要自己实现心跳与重连\n客户端断开，已清理' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## WebSocket、SSE、长轮询各补哪一段

「推送方案选型」按「方案」划分：WebSocket 对应 双向；SSE 对应 服务端→客户端；长轮询 对应 近似双向。后面几项同样落在这套划分里：Webhook 对应 服务端→服务端。最后一列「成本」依次是 心跳、重连、粘性/广播；单向，代理配置；延迟高、请求多；需重试与签名。

三种推送方案的差别：WebSocket 双向全双工、基于 Upgrade、需自处理心跳与重连；SSE 单向、基于普通 HTTP、自动重连并支持 Last-Event-ID 续传；长轮询兼容最好但延迟与请求数最高。只要服务端推，SSE 往往更简单。

SSE 在 Nginx 后要关闭 proxy_buffering 并设较长 read_timeout；WebSocket 要透传 Upgrade/Connection 头。协议细节配错的表现是「连接建上了但事件迟迟不来」。

关于「示例中客户端 abort 后服务端会？」，先自己给出判断再往下看：`req.on`('close') 是 SSE 释放资源的标准位置。

动手验证时，「基础：实现 Last-Event-ID 续传」对应的是：让 SSE 在重连时从上次 id 继续推送，而不是从头开始。

**推送方案选型**

| 方案 | 方向 | 适合 | 成本 |
| --- | --- | --- | --- |
| WebSocket | 双向 | 聊天、协同、游戏 | 心跳、重连、粘性/广播 |
| SSE | 服务端→客户端 | 进度、通知、日志流 | 单向，代理配置 |
| 长轮询 | 近似双向 | 兼容旧环境 | 延迟高、请求多 |
| Webhook | 服务端→服务端 | 集成回调 | 需重试与签名 |


## SSE 天然自动重连

**三种方案**

WebSocket 基于一次 HTTP Upgrade 建立长连接，双向、低延迟，但要自己处理心跳、重连与连接状态；SSE 基于普通 HTTP 与 text/event-stream，单向、自动重连、天然穿透代理，适合进度与通知；长轮询兼容最好但延迟与开销最高。

「只需服务端向浏览器推进度，更合适的是？」的正确答案是「SSE」：SSE 单向、自动重连、基于普通 HTTP，成本最低。

多实例部署时连接分散，必须靠 Redis Pub/Sub 或消息总线跨实例广播，并给消息带 id 去重。心跳发现半开连接，指数退避重连避免惊群；SSE 在 Nginx 后要关闭 proxy_buffering。

验证跨实例广播：两个进程各持有部分连接，用 Redis Pub/Sub 广播一次消息，确认两端用户都收到且不重复。


## 连接生命周期

填空处要补的是 `close`。客户端断开时触发。与 WebSocket 的 close 事件对应，都是连接生命周期的收尾点。


服务端要维护连接注册表、用心跳检测半开连接、在 close 时清理；客户端要指数退避重连并避免惊群。多实例部署时连接是分散的，必须靠 Redis Pub/Sub 或消息总线做跨实例广播，并给消息带 id 以便去重。

收束时把这一讲与第 110 讲反向代理、第 132 讲连接外置连起来：实时能力的难点在生命周期而非协议语法。

把代理配置连起来：SSE 关 buffering、WS 透传 Upgrade，配错的表现是连接成功但事件不下发。

动手验证时，「进阶：加心跳与退避重连」对应的是：给 WebSocket 客户端加指数退避重连与心跳超时检测，服务端加 pong 超时剔除。


## 连接不是永远可靠的

连接不是永远可靠：NAT 超时、代理断连、移动网络切换都会造成半开连接。服务端用 ping/pong 心跳检测，客户端指数退避重连并加抖动避免惊群；连接注册表在 close 时清理定时器。

「心跳只由客户端发」的根因：半开连接服务端无法感知。双向 ping/pong 或服务端主动探测。

「不清理 close 事件的定时器」的根因：每个断开连接都留下一个活跃句柄。close 里 clearInterval 并移除注册表。

把心跳与半开连接连起来：NAT 超时后双方都以为连接还在，ping/pong 是发现它的唯一手段。

关于「三种方案」：WebSocket 基于一次 HTTP Upgrade 建立长连接，双向、低延迟，但要自己处理心跳、重连与连接状态；SSE 基于普通 HTTP 与 text/event-stream，单向、自动重连、天然穿透代理，适合进度与通知；长轮询兼容最好但延迟与开销最高。


## 多实例部署必须跨进程广播

多实例部署时连接分散在不同进程，内存广播只能通知同实例用户，必须靠 Redis Pub/Sub 或消息总线跨实例广播，并给消息带 id 以便去重。会话亲和只能缓解，不能替代广播。

「多实例部署下实时消息需要？」的正确答案是「跨实例广播（如 Redis Pub/Sub）」：连接分散在不同进程，内存广播无法跨进程。

「多实例直接内存广播」的根因：只有同实例用户能收到。接 Redis Pub/Sub 或消息总线。

关于「连接生命周期」：服务端要维护连接注册表、用心跳检测半开连接、在 close 时清理；客户端要指数退避重连并避免惊群。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 不清理 close 事件的定时器 | 每个断开连接都留下一个活跃句柄 | close 里 clearInterval 并移除注册表 |
| 心跳只由客户端发 | 半开连接服务端无法感知 | 双向 ping/pong 或服务端主动探测 |
| 多实例直接内存广播 | 只有同实例用户能收到 | 接 Redis Pub/Sub 或消息总线 |


## 实现 Last-Event-ID 续传与心跳

WebSocket 基于一次 Upgrade 建立长连接，要自己处理心跳、重连与连接状态；SSE 基于普通 HTTP 与 text/event-stream，天然穿透代理并支持 Last-Event-ID 续传。连接注册表要维护，close 时清理定时器。

「基础：实现 Last-Event-ID 续传」要验证的是：让 SSE 在重连时从上次 id 继续推送，而不是从头开始。动手时把 「读 Last-Event-ID 请求头」、「从存储补发」 作为观察点。续传能力是 SSE 相比手写 WebSocket 的现成优势之一。

「进阶：加心跳与退避重连」要验证的是：给 WebSocket 客户端加指数退避重连与心跳超时检测，服务端加 pong 超时剔除。动手时把 「退避加抖动」、「超时未 pong 则 terminate」 作为观察点。心跳与退避一起做，才能避免重连风暴与僵尸连接。

**在本机复现这一讲**



```bash

node examples/lessons/081-realtime.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/081-realtime.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：实现 Last-Event-ID 续传' task='让 SSE 在重连时从上次 id 继续推送，而不是从头开始。' :hints='["读 Last-Event-ID 请求头","从存储补发"]' solution='const last = Number(req.headers[&#39;last-event-id&#39;] || 0)' explain='续传能力是 SSE 相比手写 WebSocket 的现成优势之一。' />

<Exercise title='进阶：加心跳与退避重连' task='给 WebSocket 客户端加指数退避重连与心跳超时检测，服务端加 pong 超时剔除。' :hints='["退避加抖动","超时未 pong 则 terminate"]' solution='ws.on(&#39;pong&#39;, () =&gt; alive = true)\nif (!alive) return ws.terminate()' explain='心跳与退避一起做，才能避免重连风暴与僵尸连接。' />

<Predict no='081-1' q='示例中客户端 abort 后服务端会？' :options='["继续推送","触发 close 清理定时器","报错退出","重连"]' answer='1' output='触发 close 清理定时器' explain='req.on(&#39;close&#39;) 是 SSE 释放资源的标准位置。' />

<FillBlank no='081-2' tpl='req.on(&#39;___&#39;, () =&gt; clearInterval(timer))  // SSE 释放资源' :answers='["close"]' hint='客户端断开时触发。' explain='与 WebSocket 的 close 事件对应，都是连接生命周期的收尾点。' />

<Quiz no='081-3' q='只需服务端向浏览器推进度，更合适的是？' :options='["WebSocket","长轮询","SSE","轮询数据库"]' answer='2' explain='SSE 单向、自动重连、基于普通 HTTP，成本最低。' />

<Quiz no='081-4' q='多实例部署下实时消息需要？' :options='["粘性会话即可","HTTP/2","更大内存","跨实例广播（如 Redis Pub/Sub）"]' answer='3' explain='连接分散在不同进程，内存广播无法跨进程。' />


## 消息 id 与退避重连才是可靠性来源

实时能力的难点不在建立连接，而在「连接不是永远可靠」：NAT 超时、代理断连、移动网络切换都会造成半开连接。心跳用于发现，退避重连用于恢复，消息 id 用于去重，跨实例广播用于让状态不依赖某台机器。

本讲的核心结论：WebSocket 双向、SSE 单向自动重连、长轮询是兼容兜底；连接要注册表 + 心跳 + close 清理 + 退避重连；多实例靠 Redis Pub/Sub 等做跨实例广播；消息带 id 以便去重与断点续传。

把实时能力和可观测连起来：连接数、心跳超时数、重连频率、消息积压都要打点。断线重连风暴会在监控里先于用户反馈出现，是判断客户端实现是否健康的关键信号。

<KnowledgeCard title='第 081 讲 · 一页纸速记' :points='["WebSocket 双向、SSE 单向自动重连、长轮询是兼容兜底","连接要注册表 + 心跳 + close 清理 + 退避重连","多实例靠 Redis Pub/Sub 等做跨实例广播","消息带 id 以便去重与断点续传"]' :pitfalls='["不清理 close 事件的定时器","心跳只由客户端发","多实例直接内存广播"]' summary='实时能力补齐，L8 用一个生产级短链服务收束。' />


<CheckList id='LESSON-081' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「WebSocket 双向、SSE 单向自动重连、长轮询是兼容兜底」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/081-realtime.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：实现 Last-Event-ID 续传」：让 SSE 在重连时从上次 id 继续推送，而不是从头开始。","遇到「不清理 close 事件的定时器」时，能说出原因并给出修正：close 里 clearInterval 并移除注册表"]' />

---

配套示例：`examples/lessons/081-realtime.mjs`，运行 `node examples/lessons/081-realtime.mjs` 即可复现本讲主示例。

[上一讲](/web/auth) · [返回课程总目录](/guide/curriculum) · [下一讲](/web/capstone)
