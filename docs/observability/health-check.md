---
title: 第 107 讲 健康检查、就绪探针与优雅摘流
description: 能区分存活与就绪并正确摘流量；可观测与线上排查 · 进阶 · 约 45 分钟
---

# 第 107 讲 · 健康检查、就绪探针与优雅摘流

健康检查最常见的错误，是把「进程还活着」当成「可以接流量」。这一讲把存活探针、就绪探针与优雅摘流分开，并说明它们和负载均衡、发布流程怎么配合。

<StageHeader stage='可观测与线上排查' level='进阶' time='45 分钟' goal='能区分存活与就绪并正确摘流量' prereq='第 060 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/107-health-check.mjs`，在仓库根目录执行 `node examples/lessons/107-health-check.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 45 分钟，建议 14 分钟读讲义、22 分钟跑与改示例、9 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 进程在跑不等于可以接流量

进程在跑但数据库连接池满了，该不该继续接流量？/health 里应该做哪些检查、不该做哪些？探针间隔和超时怎么设？

健康检查最常见的错误，是把「进程还活着」当成「可以接流量」。连接池满了、下游不可用、正在发布，都不该继续接新请求。

**两种探针**

liveness 只回答「进程是否卡死」，检查要极轻、不依赖下游，失败由平台重启；readiness 回答「能否处理请求」，可以检查关键依赖、连接池、缓存与配置版本，失败时从负载均衡摘除但不重启。混用会导致下游抖动引发大规模重启。

填空处要补的是 `draining`。发布流程里主动置位的标志。它让实例在开始排空之前先停止接收新流量。

**把存活与就绪分开**

```js
let dbReady = true, inFlight = 0, draining = false

function liveness() {
  return { status: 200, body: { alive: true } }   // 只看进程本身
}
function readiness() {
  if (draining) return { status: 503, body: { ready: false, reason: 'draining' } }
  if (!dbReady) return { status: 503, body: { ready: false, reason: 'db-unavailable' } }
  if (inFlight > 1000) return { status: 503, body: { ready: false, reason: 'overloaded' } }
  return { status: 200, body: { ready: true, inFlight } }
}
console.log('正常:', JSON.stringify(readiness()))
dbReady = false
console.log('数据库故障:', JSON.stringify(readiness()), '存活仍为:', liveness().status)
dbReady = true; draining = true
console.log('发布摘流:', JSON.stringify(readiness()))
console.log('顺序: readiness=false -> 等上游摘流 -> SIGTERM -> 排空在途连接')
```

<OutputBox title='把存活与就绪分开 · 运行结果' output='正常: {&quot;status&quot;:200,&quot;body&quot;:{&quot;ready&quot;:true,&quot;inFlight&quot;:0}}\n数据库故障: {&quot;status&quot;:503,&quot;body&quot;:{&quot;ready&quot;:false,&quot;reason&quot;:&quot;db-unavailable&quot;}} 存活仍为: 200\n发布摘流: {&quot;status&quot;:503,&quot;body&quot;:{&quot;ready&quot;:false,&quot;reason&quot;:&quot;draining&quot;}}\n顺序: readiness=false -&gt; 等上游摘流 -&gt; SIGTERM -&gt; 排空在途连接' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## liveness 与 readiness 的职责分离

「探针对照」按「探针」划分：liveness 对应 进程是否卡死、事件循环是否响应；readiness 对应 依赖、连接池、是否 draining；startup 对应 启动阶段是否完成初始化。最后一列「失败动作」依次是 重启容器；从负载均衡摘除；暂不接流、延长等待。

「基础：加探针缓存与超时」要验证的是：给 readiness 里的依赖检查加 2 秒 TTL 缓存和 200ms 超时，避免探针打爆依赖。动手时把 「缓存失败结果也要生效」、「超时视为未就绪」 作为观察点。探针 QPS 随副本数线性增长，必须轻量。

**探针对照**

| 探针 | 检查 | 失败动作 |
| --- | --- | --- |
| liveness | 进程是否卡死、事件循环是否响应 | 重启容器 |
| readiness | 依赖、连接池、是否 draining | 从负载均衡摘除 |
| startup | 启动阶段是否完成初始化 | 暂不接流、延长等待 |


## 下游抖动不该触发全量重启

把下游检查放进 liveness 是常见错误：一次数据库抖动会让全集群同时重启，反而延长故障。存活探针应只看事件循环是否还能响应，比如一次极轻的内存读取。

「liveness 里查数据库」的根因：下游抖动触发全量重启。liveness 只看进程，依赖检查放 readiness。

验证超时与缓存：探针设连续失败阈值与短 TTL，避免自身成为负载、避免毛刺误判。

把探针与依赖连起来：liveness 不查下游，readiness 才查；放反会让数据库抖动触发全量重启。

动手验证时，「基础：加探针缓存与超时」对应的是：给 readiness 里的依赖检查加 2 秒 TTL 缓存和 200ms 超时，避免探针打爆依赖。


### 探针要有超时与短 TTL 缓存

**设计约束**

探针要有超时与缓存（避免每次都打数据库）、不要写日志刷屏、返回结构化状态；启动期未就绪是正常的，要配合 initialDelay/startupProbe。摘流要给上游留出传播时间，再开始优雅退出。


## 探针是控制面与应用之间的协议

探针是控制面与应用之间的协议：应用用 readiness 表达「我现在能不能干活」，平台据此调整流量。把下游检查放进 liveness，会让一次数据库抖动变成全集群重启，反而延长故障。

「readiness 每次同步打多个依赖」的根因：探针本身成为负载。加短 TTL 缓存与超时。

关于「示例中 dbReady=false 时 liveness 返回？」，先自己给出判断再往下看：存活探针不检查下游，进程仍在正常响应。

「readiness=false 立即退出进程」的根因：上游还没摘流，新请求被硬断。留出传播窗口再优雅退出。

动手验证时，「进阶：设计发布时序」对应的是：写出 readiness=false、等待 N 秒、SIGTERM、排空、退出的完整时序，并给出 N 的取值依据。


## readiness=false 后要留摘流窗口

readiness=false 之后要留出上游摘流的传播窗口（通常大于健康检查刷新间隔），再开始优雅退出；否则仍会收到新请求并被硬断。

把下游检查放进 liveness 会让一次数据库抖动变成全集群重启。readiness=false 后要留出上游摘流的传播窗口，再开始优雅退出；探针要有超时与短 TTL 缓存。

把摘流窗口连起来：readiness=false 后留出上游刷新间隔，再开始优雅退出。

收束时把这一讲与第 60 讲退出、第 116 讲 K8s 探针共享同一套语义。

关于「两种探针」：liveness 只回答「进程是否卡死」，检查要极轻、不依赖下游，失败由平台重启；readiness 回答「能否处理请求」，可以检查关键依赖、连接池、缓存与配置版本，失败时从负载均衡摘除但不重启。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| liveness 里查数据库 | 下游抖动触发全量重启 | liveness 只看进程，依赖检查放 readiness |
| readiness 每次同步打多个依赖 | 探针本身成为负载 | 加短 TTL 缓存与超时 |
| readiness=false 立即退出进程 | 上游还没摘流，新请求被硬断 | 留出传播窗口再优雅退出 |


## 发布时序与三层时间契约

「发布时正确顺序是？」的正确答案是「readiness=false → 等摘流 → 优雅退出」：上游需要时间感知状态变化。

「进阶：设计发布时序」要验证的是：写出 readiness=false、等待 N 秒、SIGTERM、排空、退出的完整时序，并给出 N 的取值依据。动手时把 「N 要大于上游刷新间隔」、「记录验证方法」 作为观察点。时序不匹配会出现「已摘流但仍收到新请求」。

把探针和第 60、116 讲连起来：应用层 shutdown、preStop 延迟与平台宽限期是一条时间契约。三层时间不匹配，滚动发布丢连接几乎必然发生。

关于「设计约束」：探针要有超时与缓存（避免每次都打数据库）、不要写日志刷屏、返回结构化状态；启动期未就绪是正常的，要配合 initialDelay/startupProbe。

<CheckList id='L107' title='第 107 讲 · 落地自检' :items='["验证「liveness 里查数据库」不会复现：liveness 只看进程，依赖检查放 readiness","验证「readiness 每次同步打多个依赖」不会复现：加短 TTL 缓存与超时","完成练习「基础：加探针缓存与超时」"]' />

<StepBox title='健康检查、就绪探针与优雅摘流 · 排查顺序' :steps='[{"title":"排查：liveness 里查数据库","body":"根因：下游抖动触发全量重启。修正：liveness 只看进程，依赖检查放 readiness。"},{"title":"排查：readiness 每次同步打多个依赖","body":"根因：探针本身成为负载。修正：加短 TTL 缓存与超时。"},{"title":"排查：readiness=false 立即退出进程","body":"根因：上游还没摘流，新请求被硬断。修正：留出传播窗口再优雅退出。"}]' startLabel='从第一步开始' />

<Exercise title='基础：加探针缓存与超时' task='给 readiness 里的依赖检查加 2 秒 TTL 缓存和 200ms 超时，避免探针打爆依赖。' :hints='["缓存失败结果也要生效","超时视为未就绪"]' solution='if (Date.now() - lastCheck &lt; 2000) return cached' explain='探针 QPS 随副本数线性增长，必须轻量。' />

<Exercise title='进阶：设计发布时序' task='写出 readiness=false、等待 N 秒、SIGTERM、排空、退出的完整时序，并给出 N 的取值依据。' :hints='["N 要大于上游刷新间隔","记录验证方法"]' solution='// 例：上游 5s 刷新一次健康检查 -&gt; N 取 10s' explain='时序不匹配会出现「已摘流但仍收到新请求」。' />

<Predict no='107-1' q='示例中 dbReady=false 时 liveness 返回？' :options='["503","超时","500","200"]' answer='3' output='200' explain='存活探针不检查下游，进程仍在正常响应。' />

<FillBlank no='107-2' tpl='if (___) return { status: 503, reason: &#39;draining&#39; }  // 主动摘流' :answers='["draining"]' hint='发布流程里主动置位的标志。' explain='它让实例在开始排空之前先停止接收新流量。' />

<Quiz no='107-3' q='数据库连接池耗尽时更合理的状态是？' :options='["readiness 失败摘流，liveness 仍通过","liveness 失败重启","两个都失败","不做处理"]' answer='0' explain='进程本身健康，只是暂时不能服务，重启无助于恢复依赖。' />

<Quiz no='107-4' q='发布时正确顺序是？' :options='["直接 SIGTERM","readiness=false → 等摘流 → 优雅退出","先重启再摘流","关闭探针"]' answer='1' explain='上游需要时间感知状态变化。' />


## 失败时摘流，而不是重启

探针要有超时与短 TTL 缓存：每次都打数据库会成为新的负载，且探针抖动会造成反复摘流。失败阈值用连续次数而不是单次，避免网络毛刺误判。

「数据库连接池耗尽时更合理的状态是？」的正确答案是「readiness 失败摘流，liveness 仍通过」：进程本身健康，只是暂时不能服务，重启无助于恢复依赖。

本讲的核心结论：liveness 只看进程，readiness 判断能否接流量；下游故障应摘流而不是重启；readiness=false 后要留传播窗口再优雅退出；探针要轻量、有超时与缓存，返回结构化状态。

<KnowledgeCard title='第 107 讲 · 一页纸速记' :points='["liveness 只看进程，readiness 判断能否接流量","下游故障应摘流而不是重启","readiness=false 后要留传播窗口再优雅退出","探针要轻量、有超时与缓存，返回结构化状态"]' :pitfalls='["liveness 里查数据库","readiness 每次同步打多个依赖","readiness=false 立即退出进程"]' summary='探针设计好了，L11 用一次完整故障复盘把工具串成方法论。' />


<CheckList id='LESSON-107' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「liveness 只看进程，readiness 判断能否接流量」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/107-health-check.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：加探针缓存与超时」：给 readiness 里的依赖检查加 2 秒 TTL 缓存和 200ms 超时，避免探针打爆依赖。","遇到「liveness 里查数据库」时，能说出原因并给出修正：liveness 只看进程，依赖检查放 readiness"]' />

---

配套示例：`examples/lessons/107-health-check.mjs`，运行 `node examples/lessons/107-health-check.mjs` 即可复现本讲主示例。

[上一讲](/observability/tracing) · [返回课程总目录](/guide/curriculum) · [下一讲](/observability/capstone)
