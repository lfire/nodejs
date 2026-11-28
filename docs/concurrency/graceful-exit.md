---
title: 第 060 讲 优雅退出：信号、连接排空与 SIGTERM
description: 能实现不停机发布所需的连接排空逻辑；多进程、线程与并发 · 高阶 · 约 55 分钟
---

# 第 060 讲 · 优雅退出：信号、连接排空与 SIGTERM

优雅退出的目标不是「进程快速结束」，而是「不再接新请求、把在途请求处理完、关闭资源、再退出」。这一讲把 SIGTERM、连接排空、健康检查摘流与强制超时串成一条标准流程。

<StageHeader stage='多进程、线程与并发' level='高阶' time='55 分钟' goal='能实现不停机发布所需的连接排空逻辑' prereq='第 059 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/060-graceful-exit.mjs`，在仓库根目录执行 `node examples/lessons/060-graceful-exit.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 优雅退出不是尽快结束进程

优雅退出不是尽快结束进程，而是不再接新请求、把在途请求处理完、关闭资源、再退出。它本质上是实例与负载均衡之间的协作。

收到 SIGTERM 后直接 `process.exit()` 会丢掉什么？`server.close()` 到底等什么？长连接与后台任务怎么处理？如果清理卡住，谁来兜底？

优雅退出四步：就绪探针置失败让上游摘流、`server.close()` 停止监听并等在途请求结束、关闭连接池/消费者/定时器/watcher、设强制超时兜底。顺序不是习惯，而是「先别接新的，再处理旧的」。

填空处要补的是 `SIGTERM`。优雅退出的标准入口信号。SIGKILL 无法被捕获，所以平台会先发 SIGTERM 并给一段宽限期。

**一次完整的优雅退出**

```js
import http from 'node:http'

let ready = true
const server = http.createServer(async (_req, res) => {
  if (!ready) { res.writeHead(503); return res.end('draining') }
  await new Promise(r => setTimeout(r, 20))   // 模拟在途请求
  res.end('ok')
})
await new Promise(r => server.listen(0, '127.0.0.1', r))

async function shutdown(signal) {
  ready = false                               // ① 摘流
  console.log('收到', signal, '就绪状态:', ready)
  const force = setTimeout(() => {
    console.log('清理超时，强制退出'); process.exit(1)
  }, 3000)
  force.unref()
  await new Promise(r => server.close(r))     // ② 等在途完成
  clearTimeout(force)                         // ③ 资源清理已完成
  console.log('连接已排空，进程自然退出')
}
process.on('SIGTERM', shutdown)
console.log('服务器已启动；示例将在 100ms 后自动发送 SIGTERM 演示退出流程')
setTimeout(() => process.kill(process.pid, 'SIGTERM'), 100)
```

<OutputBox title='一次完整的优雅退出 · 运行结果' output='服务器已启动；示例将在 100ms 后自动发送 SIGTERM 演示退出流程\n收到 SIGTERM 就绪状态: false\n连接已排空，进程自然退出' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 四步：摘流、停监听、清资源、兜底超时

<ConceptDiagram type='flow3' title='三层时间窗必须怎么对齐' labels='preStop 摘流::等上游不再转发|应用清理::排在途、清资源|平台宽限期::必须大于前两者之和' caption='三者不是各自独立的配置：preStop 留出的摘流时间与应用清理超时之和，必须小于 terminationGracePeriodSeconds，否则平台先发 SIGKILL，排空还没做完进程就没了。' />

「关闭步骤」按「步骤」划分：摘流 对应 ready=false / 探针失败；停监听 对应 `server.close()`；清资源 对应 池、定时器、消费者。后面几项同样落在这套划分里：兜底超时 对应 强制 `exit(1)`。最后一列「漏掉的后果」依次是 新请求继续打到正在关闭的实例；在途请求被截断；句柄残留或重复消费；进程永远不退出。

**四步关闭流程**

① 把就绪探针置为失败，让负载均衡停止派新流量；② `server.close()` 停止监听并等在途请求结束；③ 关闭连接池、消费者、定时器、watcher 等资源；④ 设一个强制超时，超时后带非零码退出，避免永远挂着。

「不设强制超时」的根因：某个资源卡住就永远不退出。设置 unref 的强制退出定时器。

本讲的核心结论：优雅退出四步：摘流 → stop 监听 → 清资源 → 兜底退出；`server.close` 只处理监听与在途连接，其它资源自己清；长连接要主动通知，后台任务要响应 AbortSignal；应用层超时、preStop 与平台宽限期必须匹配。

动手验证时，「基础：验证在途不丢」对应的是：在 shutdown 前发起一个 100ms 请求，发送 SIGTERM 后确认它仍正常完成。

**关闭步骤**

| 步骤 | 动作 | 漏掉的后果 |
| --- | --- | --- |
| 摘流 | ready=false / 探针失败 | 新请求继续打到正在关闭的实例 |
| 停监听 | `server.close()` | 在途请求被截断 |
| 清资源 | 池、定时器、消费者 | 句柄残留或重复消费 |
| 兜底超时 | 强制 `exit(1)` | 进程永远不退出 |


## server.close 只管监听与在途

先把就绪探针置失败让上游摘流，再 `server.close()` 停止监听并等在途结束，随后关闭连接池、消费者、定时器与 watcher，最后设强制超时兜底。`server.close` 只管监听与在途连接，不主动断开 keep-alive 空闲连接。

「`server.close()` 的回调表示？」的正确答案是「停止监听且在途连接处理完毕」：它只管监听与在途连接，其它资源要自己关。

「SIGTERM 里直接 `process.exit()`」的根因：在途请求、日志与连接全部被截断。走排空流程，最后才退出。

后台任务要响应同一个 AbortSignal，在检查点自行收尾；只靠 `server.close` 管不到它们。finally 里统一释放临时文件、流、订阅与定时器，避免「服务退出了但句柄还在」。

动手验证时，「进阶：接 K8s 生命周期」对应的是：说明 preStop 延迟、terminationGracePeriodSeconds 与应用清理超时的关系，并给出一组推荐值。


## keep-alive 与 SSE 要单独处理

**边界与验证**

`server.close()` 只停止接受新连接，不会主动断开 keep-alive 空闲连接（新版本可用 closeIdleConnections）；WebSocket/SSE 要主动通知客户端重连。后台任务要收到 AbortSignal 后自行收尾。

`server.close()` 只停止接受新连接并等在途结束，不会主动断开 keep-alive 空闲连接（新版本可用 closeIdleConnections）。WebSocket 与 SSE 要主动通知客户端重连，否则连接会一直挂着阻止退出。

「以为 `server.close()` 会断开 keep-alive」的根因：空闲连接可能让 close 回调迟迟不来。用 closeIdleConnections 或限时兜底。

把四层超时连起来：客户端 &lt; Nginx &lt; 应用 &lt; 下游，外层必须大于内层，否则应用还在算、网关已断开。

关于「四步关闭流程」：① 把就绪探针置为失败，让负载均衡停止派新流量；② `server.close()` 停止监听并等在途请求结束；③ 关闭连接池、消费者、定时器、watcher 等资源；④ 设一个强制超时，超时后带非零码退出，避免永远挂着。


## SIGTERM 与 SIGKILL 的差别

SIGTERM 可被捕获，SIGKILL 不能。平台先发 SIGTERM 并给 terminationGracePeriodSeconds 宽限期，超时才 SIGKILL；因此应用清理超时、preStop 延迟与平台宽限期必须逐层大于，否则会出现「平台先杀进程」。

关于「收到 SIGTERM 后把 ready 置 false，健康检查应返回？」，先自己给出判断再往下看：就绪探针失败是摘流的信号，与存活探针语义不同。


## 三层时间窗必须相互匹配

优雅退出是分布式协作：实例自己宣布「不再接流」，负载均衡通过健康检查或注册中心把流量摘走，中间需要一点时间窗口。因此 K8s 的 preStop / terminationGracePeriodSeconds 与应用的 SIGTERM 处理必须一起设计。

验收可以很具体：在 shutdown 前发起一个 100ms 请求，发送 SIGTERM 后确认它仍正常完成；对比直接 `process.exit()` 的结果。再列出客户端、Nginx、应用、下游四层超时并给出一组不自相矛盾的数值。

「进阶：接 K8s 生命周期」要验证的是：说明 preStop 延迟、terminationGracePeriodSeconds 与应用清理超时的关系，并给出一组推荐值。动手时把 「宽限期要大于清理超时」、「preStop 留出摘流时间」 作为观察点。三层时间窗必须相互匹配，否则会出现「平台先杀进程」。

关于「边界与验证」：`server.close()` 只停止接受新连接，不会主动断开 keep-alive 空闲连接（新版本可用 closeIdleConnections）；WebSocket/SSE 要主动通知客户端重连。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| SIGTERM 里直接 `process.exit()` | 在途请求、日志与连接全部被截断 | 走排空流程，最后才退出 |
| 以为 `server.close()` 会断开 keep-alive | 空闲连接可能让 close 回调迟迟不来 | 用 closeIdleConnections 或限时兜底 |
| 不设强制超时 | 某个资源卡住就永远不退出 | 设置 unref 的强制退出定时器 |


## 验证在途请求一条不丢

「优雅退出为什么需要强制超时？」的正确答案是「防止某个清理步骤卡住导致永不退出」：兜底超时是可用性与正确性的最后平衡。

「基础：验证在途不丢」要验证的是：在 shutdown 前发起一个 100ms 请求，发送 SIGTERM 后确认它仍正常完成。动手时把 「用 `console.time` 记录」、「对比直接 exit 的结果」 作为观察点。在途请求不丢，是优雅退出最核心的验收。

验证在途不丢：shutdown 前发起 100ms 请求，发 SIGTERM 后确认它仍正常完成；对比直接 exit 的结果。

<CheckList id='L060' title='第 060 讲 · 落地自检' :items='["验证「SIGTERM 里直接 process.exit()」不会复现：走排空流程，最后才退出","验证「以为 server.close() 会断开 keep-alive」不会复现：用 closeIdleConnections 或限时兜底","完成练习「基础：验证在途不丢」"]' />

<StepBox title='信号、连接排空与 SIGTERM · 排查顺序' :steps='[{"title":"排查：SIGTERM 里直接 process.exit()","body":"根因：在途请求、日志与连接全部被截断。修正：走排空流程，最后才退出。"},{"title":"排查：以为 server.close() 会断开 keep-alive","body":"根因：空闲连接可能让 close 回调迟迟不来。修正：用 closeIdleConnections 或限时兜底。"},{"title":"排查：不设强制超时","body":"根因：某个资源卡住就永远不退出。修正：设置 unref 的强制退出定时器。"}]' startLabel='从第一步开始' />

<Exercise title='基础：验证在途不丢' task='在 shutdown 前发起一个 100ms 请求，发送 SIGTERM 后确认它仍正常完成。' :hints='["用 console.time 记录","对比直接 exit 的结果"]' solution='const p = fetch(url); process.kill(process.pid, &#39;SIGTERM&#39;)\nconsole.log(await (await p).text())' explain='在途请求不丢，是优雅退出最核心的验收。' />

<Exercise title='进阶：接 K8s 生命周期' task='说明 preStop 延迟、terminationGracePeriodSeconds 与应用清理超时的关系，并给出一组推荐值。' :hints='["宽限期要大于清理超时","preStop 留出摘流时间"]' solution='terminationGracePeriodSeconds: 30\n// 应用清理超时 20s，preStop sleep 5s' explain='三层时间窗必须相互匹配，否则会出现「平台先杀进程」。' />

<Predict no='060-1' q='收到 SIGTERM 后把 ready 置 false，健康检查应返回？' :options='["200","404","503，让上游停止派流量","保持原状态"]' answer='2' output='503，让上游停止派流量' explain='就绪探针失败是摘流的信号，与存活探针语义不同。' />

<FillBlank no='060-2' tpl='process.on(&#39;___&#39;, shutdown)  // 部署平台发送的终止信号' :answers='["SIGTERM"]' hint='优雅退出的标准入口信号。' explain='SIGKILL 无法被捕获，所以平台会先发 SIGTERM 并给一段宽限期。' />

<Quiz no='060-3' q='server.close() 的回调表示？' :options='["进程即将退出","负载均衡已摘流","所有定时器已清理","停止监听且在途连接处理完毕"]' answer='3' explain='它只管监听与在途连接，其它资源要自己关。' />

<Quiz no='060-4' q='优雅退出为什么需要强制超时？' :options='["防止某个清理步骤卡住导致永不退出","为了更快","Node 要求","触发 GC"]' answer='0' explain='兜底超时是可用性与正确性的最后平衡。' />


## 退出流程是发布与容灾的共同前置

收束时把这一讲与第 107 讲探针、第 114 讲灰度、第 132 讲集群收束连起来：优雅退出是发布与容灾的共同前置。

L6 收束。到这里服务已经能被安全守护与关闭，下一阶段把它变成可交付的工程。

把 `server.close` 与 keep-alive 连起来：新版本可用 closeIdleConnections 主动断开空闲连接，否则 close 回调迟迟不来。

<KnowledgeCard title='第 060 讲 · 一页纸速记' :points='["优雅退出四步：摘流 → stop 监听 → 清资源 → 兜底退出","server.close 只处理监听与在途连接，其它资源自己清","长连接要主动通知，后台任务要响应 AbortSignal","应用层超时、preStop 与平台宽限期必须匹配"]' :pitfalls='["SIGTERM 里直接 process.exit()","以为 server.close() 会断开 keep-alive","不设强制超时"]' summary='L6 收束。到这里服务已经能被安全守护与关闭，下一阶段把它变成可交付的工程。' />


<CheckList id='LESSON-060' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「优雅退出四步：摘流 → stop 监听 → 清资源 → 兜底退出」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/060-graceful-exit.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：验证在途不丢」：在 shutdown 前发起一个 100ms 请求，发送 SIGTERM 后确认它仍正常完成。","遇到「SIGTERM 里直接 process.exit()」时，能说出原因并给出修正：走排空流程，最后才退出"]' />

---

配套示例：`examples/lessons/060-graceful-exit.mjs`，运行 `node examples/lessons/060-graceful-exit.mjs` 即可复现本讲主示例。

[上一讲](/concurrency/daemon) · [返回课程总目录](/guide/curriculum) · [下一讲](/concurrency/capstone)
