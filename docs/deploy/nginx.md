---
title: 第 110 讲 Nginx 反向代理、静态与缓存
description: 能配置反向代理、静态托管与缓存策略；部署、高可用与云原生 · 基础 · 约 50 分钟
---

# 第 110 讲 · Nginx 反向代理、静态与缓存

Nginx 在应用前面承担反向代理、静态托管、TLS 终止、压缩与缓冲，也悄悄改变了请求头与连接行为。这一讲把最常踩的代理配置与超时、缓冲、真实 IP 传递讲清。

<StageHeader stage='部署、高可用与云原生' level='基础' time='50 分钟' goal='能配置反向代理、静态托管与缓存策略' prereq='第 072 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/110-nginx.mjs`，在仓库根目录执行 `node examples/lessons/110-nginx.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。
- **进阶练习**：本讲有练习会用到 nginx 等外部服务或框架；主示例仍然零依赖可跑。没有环境时先跳过进阶练习，按讲义思路用内置模块做等价推演，不必为了这一讲去搭一套集群。


## 反向代理重写了连接边界

Nginx 在应用前面承担反向代理、静态托管、TLS 终止、压缩与缓冲，也悄悄改变了请求头与连接行为。

为什么应用里拿到的 client IP 全是 127.0.0.1？为什么上传大文件在 Nginx 层被 413？为什么 WebSocket 需要额外配置 Upgrade 头？

反向代理不只是转发字节，它重写了连接的边界：客户端与 Nginx 是一条连接，Nginx 与上游是另一条。原始 IP、协议、超时、缓冲都需要在这一层显式传递或配置，否则应用看到的是一个被「加工过」的请求。

client_max_body_size 决定上传上限，proxy_read_timeout/send_timeout 要与业务最长处理时间匹配，keepalive 与 proxy_http_version 1.1 决定上游连接复用。超时预算必须外层大于内层。

proxy_pass 会新建一条到上游的连接，源地址变成网关，所以要用 proxy_set_header 透传 Host、X-Real-IP、X-Forwarded-For 与 X-Forwarded-Proto；HTTPS 在网关终止时应用看到的是 http，需要靠 X-Forwarded-Proto 还原。

**一份可读的反向代理配置片段**

```js
const conf = `# /etc/nginx/conf.d/app.conf（节选）
upstream node_app {
  server 127.0.0.1:3000 max_fails=3 fail_timeout=10s;
  keepalive 32;
}
server {
  listen 443 ssl http2;
  server_name app.example.com;
  client_max_body_size 10m;

  location /static/ { root /srv/app/public; expires 7d; }

  location / {
    proxy_pass http://node_app;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_read_timeout 30s;
  }

  location /events {
    proxy_pass http://node_app;
    proxy_buffering off;      # SSE 必须关闭缓冲
    proxy_read_timeout 3600s;
  }
}`
console.log(conf.split('\n').filter(l => l.includes('proxy_') || l.includes('client_max')).join('\n'))
console.log('要点: 透传真实 IP/协议、超时与业务匹配、SSE 关闭缓冲、WS 透传 Upgrade')
```

<OutputBox title='一份可读的反向代理配置片段 · 运行结果' output='  client_max_body_size 10m;\n    proxy_pass http://node_app;\n    proxy_http_version 1.1;\n    proxy_set_header Host $host;\n    proxy_set_header X-Real-IP $remote_addr;\n    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\n    proxy_set_header X-Forwarded-Proto $scheme;\n    proxy_read_timeout 30s;\n    proxy_pass http://node_app;\n    proxy_buffering off;      # SSE 必须关闭缓冲\n    proxy_read_timeout 3600s;\n要点: 透传真实 IP/协议、超时与业务匹配、SSE 关闭缓冲、WS 透传 Upgrade' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**配置项**

| 指令 | 作用 | 漏配后果 |
| --- | --- | --- |
| proxy_set_header X-Forwarded-* | 传递原始 IP/协议 | 应用拿到网关地址、生成错误 URL |
| client_max_body_size | 限制上传体积 | 大请求在网关被 413 |
| proxy_read_timeout | 等待上游响应 | 长任务被提前断开 |
| proxy_buffering off | 流式响应实时下发 | SSE 事件被攒着不发 |


### X-Forwarded-* 必须显式透传

**反向代理与请求头**

proxy_pass 把请求转发到上游，必须用 proxy_set_header Host / X-Real-IP / X-Forwarded-For / X-Forwarded-Proto 把原始信息带过去；应用侧要只信任来自网关的转发头，否则可被伪造。HTTPS 在 Nginx 终止时，应用看到的是 http，需用 X-Forwarded-Proto 还原。


### 超时与业务最长耗时匹配

**缓冲、超时与长连接**

client_max_body_size 决定上传上限；proxy_read_timeout / send_timeout 要与业务最长处理时间匹配；proxy_buffering 对大响应与 SSE 影响很大（SSE 需关闭缓冲）。WebSocket 要显式透传 Upgrade / Connection 头并设置长超时。


## 缓冲决定 SSE 能不能实时推送

「配置项」按「指令」划分：proxy_set_header X-Forwarded-* 对应 传递原始 IP/协议；client_max_body_size 对应 限制上传体积；proxy_read_timeout 对应 等待上游响应。后面几项同样落在这套划分里：proxy_buffering off 对应 流式响应实时下发。最后一列「漏配后果」依次是 应用拿到网关地址、生成错误 URL；大请求在网关被 413；长任务被提前断开；SSE 事件被攒着不发。

填空处要补的是 `X-Forwarded-For`。把客户端 IP 链传给上游。应用侧只信任来自已知网关的该头，避免客户端伪造。

应用侧只信任来自已知网关的转发头，否则客户端可以自行伪造 X-Forwarded-For 绕过限流或审计。多层代理时要明确追加顺序，取最靠近网关的那一跳。

「SSE 开着 proxy_buffering」的根因：事件被缓冲，客户端收不到实时推送。location 里关闭缓冲。

「SSE 在 Nginx 后不推送，优先检查？」的正确答案是「proxy_buffering 是否关闭」：缓冲会把分块响应攒起来，破坏实时性。

把转发头与信任连起来：只接受来自已知网关的 X-Forwarded-*，多层代理要取最靠近网关的一跳。


## WebSocket 要透传 Upgrade

SSE 要关闭 proxy_buffering 并设较长 read_timeout；WebSocket 需透传 Upgrade 与 Connection 头。配错的表现是连接建立成功但事件不下发或很快断开。

「不透传 X-Forwarded-Proto」的根因：应用生成 http 的重定向与回调 URL。显式透传并只信任网关来源。

应用侧只信任来自已知网关的转发头。SSE 要关闭 proxy_buffering，WebSocket 要透传 Upgrade 与 Connection；四层超时预算必须外层大于内层，否则应用还在算、网关已断开。

「基础：给 WS 加 location」要验证的是：为 /ws 写一段配置，透传 Upgrade/Connection 并设长超时。动手时把 「proxy_http_version 1.1」、「map 处理 Connection」 作为观察点。WebSocket 依赖 Upgrade 握手，头丢了就退化成普通请求。

本讲的核心结论：Nginx 与上游是两条连接，原始信息必须显式透传；X-Forwarded-* 要透传且应用只信任网关来源；上传体积、超时与缓冲按业务语义配置；SSE 关闭 proxy_buffering，WebSocket 透传 Upgrade。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 不透传 X-Forwarded-Proto | 应用生成 http 的重定向与回调 URL | 显式透传并只信任网关来源 |
| SSE 开着 proxy_buffering | 事件被缓冲，客户端收不到实时推送 | location 里关闭缓冲 |
| Nginx 与应用超时不一致 | 长请求被网关先断 | 按业务最大耗时统一设置 |


## 统一四层超时预算

关于「HTTPS 在 Nginx 终止后，应用如何知道原始协议？」，先自己给出判断再往下看：上游连接是 http，协议信息由网关以请求头传递。

「Nginx 与应用超时不一致」的根因：长请求被网关先断。按业务最大耗时统一设置。

「应用里 client IP 全是网关地址，通常缺？」的正确答案是「X-Real-IP / X-Forwarded-For 透传」：代理会新建一条到上游的连接，源地址变成网关。

「进阶：统一超时预算」要验证的是：列出客户端、Nginx、应用、下游四层超时，给出一组不自相矛盾的数值。动手时把 「内层小于外层」、「留重试余量」 作为观察点。外层超时必须大于内层，否则会出现「应用还在算，网关已断开」。

验证超时预算：列出客户端/Nginx/应用/下游四层超时，确认外层大于内层。

**在本机复现这一讲**



```bash

node examples/lessons/110-nginx.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/110-nginx.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：给 WS 加 location' task='为 /ws 写一段配置，透传 Upgrade/Connection 并设长超时。' :hints='["proxy_http_version 1.1","map 处理 Connection"]' solution='proxy_set_header Upgrade $http_upgrade;\nproxy_set_header Connection &quot;upgrade&quot;;' explain='WebSocket 依赖 Upgrade 握手，头丢了就退化成普通请求。' />

<Exercise title='进阶：统一超时预算' task='列出客户端、Nginx、应用、下游四层超时，给出一组不自相矛盾的数值。' :hints='["内层小于外层","留重试余量"]' solution='// 下游 2s、应用 6s（含 2 次重试）、Nginx 10s、客户端 15s；逐层放大' explain='外层超时必须大于内层，否则会出现「应用还在算，网关已断开」。' />

<Predict no='110-1' q='HTTPS 在 Nginx 终止后，应用如何知道原始协议？' :options='["读 X-Forwarded-Proto","看 req.socket","固定写 https","读 TLS 证书"]' answer='0' output='读 X-Forwarded-Proto' explain='上游连接是 http，协议信息由网关以请求头传递。' />

<FillBlank no='110-2' tpl='proxy_set_header ___ $proxy_add_x_forwarded_for;' :answers='["X-Forwarded-For"]' hint='把客户端 IP 链传给上游。' explain='应用侧只信任来自已知网关的该头，避免客户端伪造。' />

<Quiz no='110-3' q='应用里 client IP 全是网关地址，通常缺？' :options='["keepalive","X-Real-IP / X-Forwarded-For 透传","gzip","HTTP/2"]' answer='1' explain='代理会新建一条到上游的连接，源地址变成网关。' />

<Quiz no='110-4' q='SSE 在 Nginx 后不推送，优先检查？' :options='["client_max_body_size","CPU 核数","proxy_buffering 是否关闭","DNS"]' answer='2' explain='缓冲会把分块响应攒起来，破坏实时性。' />


## 客户端与上游是两条独立连接

客户端与上游是两条独立连接：客户端到 Nginx 一条，Nginx 到 Node 应用另一条。代理会以后者的身份重新发起请求，所以应用直接读 socket 只能拿到网关地址，原始 IP、协议、Host 都得由网关用X-Real-IP / X-Forwarded-For / X-Forwarded-Proto 显式带过来。超时、缓冲、长连接也各自独立：客户端断开不一定会终止上游请求，上游慢响应会被网关的 proxy_read_timeout 提前切断。理解了「两条连接」，才不会把应用里看到的请求当成客户端原样发来的那一个。

代理层配好了，下一讲把 TLS、证书轮换与 HTTPS 策略补齐。

把代理层和部署层连起来：四层 LB 与七层网关的职责、TLS 终止点、灰度分流规则都在这条边界上决定。先画清连接与头的走向，再写配置，比逐条试指令可靠。

把 SSE/WS 配置连起来：关 buffering 与透传 Upgrade，配错表现为连接成功但事件不下发。

收束时把这一讲与第 81 讲实时、第 111 讲 TLS 终止连起来：网关改变的不只是地址，还有协议语义。

动手验证时，「基础：给 WS 加 location」对应的是：为 /ws 写一段配置，透传 Upgrade/Connection 并设长超时。

<KnowledgeCard title='第 110 讲 · 一页纸速记' :points='["Nginx 与上游是两条连接，原始信息必须显式透传","X-Forwarded-* 要透传且应用只信任网关来源","上传体积、超时与缓冲按业务语义配置","SSE 关闭 proxy_buffering，WebSocket 透传 Upgrade"]' :pitfalls='["不透传 X-Forwarded-Proto","SSE 开着 proxy_buffering","Nginx 与应用超时不一致"]' summary='代理层配好了，下一讲把 TLS、证书轮换与 HTTPS 策略补齐。' />


<CheckList id='LESSON-110' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「Nginx 与上游是两条连接，原始信息必须显式透传」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/110-nginx.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：给 WS 加 location」：为 /ws 写一段配置，透传 Upgrade/Connection 并设长超时。","遇到「不透传 X-Forwarded-Proto」时，能说出原因并给出修正：显式透传并只信任网关来源"]' />

---

配套示例：`examples/lessons/110-nginx.mjs`，运行 `node examples/lessons/110-nginx.mjs` 即可复现本讲主示例。

[上一讲](/deploy/linux-runtime) · [返回课程总目录](/guide/curriculum) · [下一讲](/deploy/https)
