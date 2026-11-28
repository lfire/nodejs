---
title: 第 055 讲 cluster 主从模型、端口共享与 sticky session
description: 能解释主进程如何把句柄分发给工作进程；多进程、线程与并发 · 高阶 · 约 55 分钟
---

# 第 055 讲 · cluster 主从模型、端口共享与 sticky session

cluster 让多个进程共享同一个监听端口：主进程持有监听句柄，通过 IPC 把连接分发给工作进程。理解这套机制，才能解释 sticky session、惊群与重启时的连接抖动。

<StageHeader stage='多进程、线程与并发' level='高阶' time='55 分钟' goal='能解释主进程如何把句柄分发给工作进程' prereq='第 054 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/055-cluster.mjs`，在仓库根目录执行 `node examples/lessons/055-cluster.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 多个 worker 为什么能听同一个端口

为什么多个 worker 能 listen 同一个端口而不报 EADDRINUSE？为什么 WebSocket/会话有时需要在主进程做粘性分发？为什么 worker 崩溃后已建立的连接会断？

cluster 的端口共享不是多个进程各自 bind，而是主进程创建监听套接字，worker 的 listen 请求被转成「向主进程要句柄」。新连接到达后主进程按轮询（或 SCHED_RR）把句柄发给某个 worker，由它处理后续数据。

分发策略带来的直接后果是会话不亲和：同一客户端的多次请求可能落到不同 worker，依赖本地内存会话的方案会失效。粘性分发能救旧系统，却会造成热点实例与扩缩容不均；正确做法是把会话外置到 Redis 或数据库。

填空处要补的是 `isPrimary`。判断当前进程是否为主进程。主进程负责 fork 与监控，worker 负责实际请求处理。

**观察 cluster 主从与句柄分发**

```js
import cluster from 'node:cluster'
import { availableParallelism } from 'node:os'
import http from 'node:http'

if (cluster.isPrimary) {
  console.log('主进程 pid:', process.pid, 'CPU 数:', availableParallelism())
  const workers = []
  for (let i = 0; i < 2; i++) workers.push(cluster.fork({ WORKER_ID: String(i) }))
  let ready = 0
  for (const w of workers) w.on('listening', () => {
    if (++ready === workers.length) {
      console.log('全部 worker 就绪，共享同一监听端口')
      for (const w2 of workers) w2.send('shutdown')
    }
  })
  cluster.on('exit', (w, code) => console.log('worker 退出:', w.process.pid, code))
} else {
  const id = process.env.WORKER_ID
  const server = http.createServer((_req, res) => res.end('from ' + id))
  server.listen(0, '127.0.0.1', () => process.send?.('listening'))
  process.on('message', m => { if (m === 'shutdown') { server.close(); process.exit(0) } })
}
```

<OutputBox title='观察 cluster 主从与句柄分发 · 运行结果' output='主进程 pid: &lt;pid&gt; CPU 数: &lt;核数&gt;\n全部 worker 就绪，共享同一监听端口\nworker 退出: &lt;pid&gt; 0\nworker 退出: &lt;pid&gt; 0' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 主进程持有监听句柄并分发连接

cluster 让多个进程共享同一监听端口。理解主进程持有句柄并分发连接之后，sticky session 与重启抖动就不再神秘。

worker 崩溃只影响它持有的连接，主进程可以重新 fork，但必须限频（滑动窗口记录重启次数），否则崩溃循环会打满 CPU 与日志。重新 fork 还要考虑正在滚动发布的状态。

本讲的核心结论：cluster = 主进程持有监听句柄 + 多 worker 分摊连接；进程间不共享内存，会话与缓存要外置；轮询分发可能破坏本地会话，需粘性分发或外部存储；worker 断开会影响其连接，滚动重启要配合优雅退出。

动手验证时，「基础：打印分发结果」对应的是：起 2 个 worker，连发 10 个请求并统计各自处理数量，说明分发策略。

**cluster 要点**

| 机制 | 行为 | 影响 |
| --- | --- | --- |
| 句柄分发 | 主进程持有监听 socket | worker 不真正 bind 端口 |
| 轮询策略 | SCHED_RR 或按 OS 分发 | 本地会话可能错乱 |
| IPC | send/message 通道 | 可用于就绪与关闭信号 |
| worker 崩溃 | 主进程可重新 fork | 该进程上的连接会断 |


## 轮询策略与 SCHED_RR

「cluster 要点」按「机制」划分：句柄分发 对应 主进程持有监听 socket；轮询策略 对应 SCHED_RR 或按 OS 分发；IPC 对应 send/message 通道。后面几项同样落在这套划分里：worker 崩溃 对应 主进程可重新 fork。最后一列「影响」依次是 worker 不真正 bind 端口；本地会话可能错乱；可用于就绪与关闭信号；该进程上的连接会断。

「把会话存在 worker 内存里」的根因：轮询分发导致会话丢失。外置 Redis 或做粘性分发。

「worker 崩溃直接整体重启」的根因：所有连接同时断开。逐个替换 + 优雅退出。

「基础：打印分发结果」要验证的是：起 2 个 worker，连发 10 个请求并统计各自处理数量，说明分发策略。动手时把 「响应里带上 WORKER_ID」、「用 fetch 循环」 作为观察点。观察轮询分布，是理解句柄分发最直观的方式。

轮询分发不保证同一客户端落到同一 worker，依赖本地会话的方案会失效；把会话外置到 Redis 比做粘性分发更彻底。worker 退出只影响它持有的连接，滚动重启要配合优雅退出。


## 进程之间不共享内存

worker 的 listen 被转成向主进程要句柄，新连接由主进程按轮询或 SCHED_RR 把句柄发给某个 worker。进程之间不共享内存，会话、缓存、计数器都要外置。

进程之间不共享内存，缓存、计数器、限流状态都要外置或用 IPC 同步。把 cluster 当成「多线程共享变量」来写，是这一层最常见的设计错误。

「用 cluster 共享大缓存」的根因：进程间不共享内存。用外部存储或 SharedArrayBuffer 方案。

关于「worker 退出时，它已建立的 TCP 连接会？」，先自己给出判断再往下看：连接句柄属于该进程，优雅退出要先把在途请求处理完再关闭。

动手验证时，「进阶：实现崩溃自动补充」对应的是：主进程监听 exit 并重新 fork，同时限制重启频率避免无限崩溃循环。


## 本地会话在轮询下会失效

**会话保持与重启**

轮询分发不保证同一客户端落到同一 worker，依赖本地内存会话的方案会失效；应把会话外置到 Redis，或在主进程按 IP/ cookie 做粘性分发。worker 退出只影响它持有的连接，因此滚动重启要配合优雅退出与连接排空。

「本地内存会话在 cluster 下容易失效，因为？」的正确答案是「连接可能被分发到不同 worker」：进程间内存不共享，会话必须外置或做粘性分发。

把句柄分发与 sticky 连起来：粘性分发能救本地会话，却造成热点与扩缩容不均；外置会话才是解法。

关于「端口共享与分发」：主进程创建监听套接字，worker 的 listen 请求被转成「向主进程要句柄」。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 把会话存在 worker 内存里 | 轮询分发导致会话丢失 | 外置 Redis 或做粘性分发 |
| worker 崩溃直接整体重启 | 所有连接同时断开 | 逐个替换 + 优雅退出 |
| 用 cluster 共享大缓存 | 进程间不共享内存 | 用外部存储或 SharedArrayBuffer 方案 |


## 崩溃自动补充要限频

「cluster 里真正持有监听套接字的是？」的正确答案是「主进程」：worker 的 listen 被转成向主进程请求句柄。

「进阶：实现崩溃自动补充」要验证的是：主进程监听 exit 并重新 fork，同时限制重启频率避免无限崩溃循环。动手时把 「记录近期退出次数」、「设置冷却窗口」 作为观察点。无限重启会把日志与 CPU 打满，限频是守护逻辑的必备部分。

验证分发：起两个 worker，连发 10 个请求统计各自处理数量；再模拟一个 worker 退出，观察它持有的连接是否断开。

把限频与发布连起来：崩溃自动补充要设滑动窗口，否则滚动发布期间会与守护逻辑互相打断。

关于「会话保持与重启」：轮询分发不保证同一客户端落到同一 worker，依赖本地内存会话的方案会失效；应把会话外置到 Redis，或在主进程按 IP/ cookie 做粘性分发。

<Exercise title='基础：打印分发结果' task='起 2 个 worker，连发 10 个请求并统计各自处理数量，说明分发策略。' :hints='["响应里带上 WORKER_ID","用 fetch 循环"]' solution='res.end(&#39;handled by &#39; + process.env.WORKER_ID)' explain='观察轮询分布，是理解句柄分发最直观的方式。' />

<Exercise title='进阶：实现崩溃自动补充' task='主进程监听 exit 并重新 fork，同时限制重启频率避免无限崩溃循环。' :hints='["记录近期退出次数","设置冷却窗口"]' solution='cluster.on(&#39;exit&#39;, () =&gt; { if (allow()) cluster.fork() })' explain='无限重启会把日志与 CPU 打满，限频是守护逻辑的必备部分。' />

<Predict no='055-1' q='worker 退出时，它已建立的 TCP 连接会？' :options='["自动迁移到其它 worker","永久挂起","被主进程接管","断开，需要客户端重连"]' answer='3' output='断开，需要客户端重连' explain='连接句柄属于该进程，优雅退出要先把在途请求处理完再关闭。' />

<FillBlank no='055-2' tpl='if (cluster.___) { /* 主进程分支 */ }' :answers='["isPrimary"]' hint='判断当前进程是否为主进程。' explain='主进程负责 fork 与监控，worker 负责实际请求处理。' />

<Quiz no='055-3' q='cluster 里真正持有监听套接字的是？' :options='["主进程","每个 worker 各一个","内核自动均衡","V8"]' answer='0' explain='worker 的 listen 被转成向主进程请求句柄。' />

<Quiz no='055-4' q='本地内存会话在 cluster 下容易失效，因为？' :options='["内存不够","连接可能被分发到不同 worker","端口冲突","序列化失败"]' answer='1' explain='进程间内存不共享，会话必须外置或做粘性分发。' />


## cluster 解决多核，不解决状态共享

cluster 的本质是「多进程 + 共享监听句柄」，不是端口复用魔法。它解决的是多核利用与进程级隔离，代价是进程间不共享内存：缓存、会话、计数器都要外置或显式同步。现代部署里 K8s 多副本常替代 cluster，但理解它仍是读懂进程模型的基础。

进程模型之后，下一讲看更轻量的并行：worker_threads 与线程池。

收束时把 cluster 与第 116 讲 K8s 多副本对照：现代部署更常把端口共享交给 Service，但会话亲和的问题仍在。

把 cluster 和部署层连起来：K8s 多副本在很多场景替代了 cluster，但理解句柄分发仍能解释 sticky session、连接抖动与优雅退出。现代部署更倾向「每容器单进程 + 外部负载均衡」，取舍点在运维复杂度与故障域。

<KnowledgeCard title='第 055 讲 · 一页纸速记' :points='["cluster = 主进程持有监听句柄 + 多 worker 分摊连接","进程间不共享内存，会话与缓存要外置","轮询分发可能破坏本地会话，需粘性分发或外部存储","worker 断开会影响其连接，滚动重启要配合优雅退出"]' :pitfalls='["把会话存在 worker 内存里","worker 崩溃直接整体重启","用 cluster 共享大缓存"]' summary='进程模型之后，下一讲看更轻量的并行：worker_threads 与线程池。' />


<CheckList id='LESSON-055' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「cluster = 主进程持有监听句柄 + 多 worker 分摊连接」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/055-cluster.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：打印分发结果」：起 2 个 worker，连发 10 个请求并统计各自处理数量，说明分发策略。","遇到「把会话存在 worker 内存里」时，能说出原因并给出修正：外置 Redis 或做粘性分发"]' />

---

配套示例：`examples/lessons/055-cluster.mjs`，运行 `node examples/lessons/055-cluster.mjs` 即可复现本讲主示例。

[上一讲](/concurrency/child-process) · [返回课程总目录](/guide/curriculum) · [下一讲](/concurrency/worker-threads)
