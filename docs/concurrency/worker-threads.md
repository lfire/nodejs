---
title: 第 056 讲 worker_threads、消息传递与线程池
description: 能用 worker 池处理 CPU 密集任务；多进程、线程与并发 · 高阶 · 约 55 分钟
---

# 第 056 讲 · worker_threads、消息传递与线程池

worker_threads 让一个进程内跑多条 JS 执行线程，各有独立 Isolate 与事件循环，但共享进程资源。它适合 CPU 密集任务与需要共享内存的场景，代价是消息序列化与线程生命周期管理。

<StageHeader stage='多进程、线程与并发' level='高阶' time='55 分钟' goal='能用 worker 池处理 CPU 密集任务' prereq='第 055 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/056-worker-threads.mjs`，在仓库根目录执行 `node examples/lessons/056-worker-threads.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 每条线程有自己的 Isolate 与事件循环

worker_threads 让一个进程内跑多条 JS 执行线程，各有独立 Isolate 与事件循环。它解决「主线程不能被 CPU 占住」，不解决「多核自动加速」。

为什么 worker 里不能直接改主线程的对象？为什么传大对象会很慢？为什么线程池比「每来一个任务开一个 worker」更合理？

每条 worker 线程有自己的 V8 Isolate、事件循环与模块缓存，通过 parentPort/postMessage 通信。默认结构化克隆（拷贝），transferList 可零拷贝转移 ArrayBuffer 所有权，SharedArrayBuffer 才真正共享内存。

填空处要补的是 `Worker`。在当前进程里创建一条新的 JS 执行线程。用同一个文件配合 isMainThread 分叉，是写最小示例的常用技巧。

**用 worker 计算 CPU 密集任务**

```js
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads'

if (isMainThread) {
  const run = (n) => new Promise((resolve, reject) => {
    const w = new Worker(new URL(import.meta.url), { workerData: n })
    w.on('message', resolve)
    w.on('error', reject)
    w.on('exit', code => { if (code !== 0) reject(new Error('worker 退出 ' + code)) })
  })
  console.log('主线程仍可响应:', typeof setImmediate)
  console.log('worker 计算结果:', await run(2e7))
} else {
  let sum = 0
  for (let i = 0; i < workerData; i++) sum += Math.sqrt(i) % 2
  parentPort.postMessage(+sum.toFixed(0))
}
```

<OutputBox title='用 worker 计算 CPU 密集任务 · 运行结果' output='主线程仍可响应: function\nworker 计算结果: 约 10000000（数值随浮点累加略有差异）' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## postMessage 默认做结构化克隆

「通信方式」按「方式」列出 4 项；「成本」一列依次是 拷贝，与数据量成正比、零拷贝转移所有权、真正共享，对应的「方式」是 postMessage 结构化克隆、transferList、SharedArrayBuffer。

跨线程不能直接共享普通对象引用，默认用结构化克隆；transferList 可零拷贝转移 ArrayBuffer 所有权，SharedArrayBuffer 才真正共享。创建线程有固定成本，高频任务应复用固定大小的池。

「用 postMessage 传大 Buffer 不 transfer」的根因：结构化克隆产生大拷贝。用 transferList 或 SharedArrayBuffer。

「进阶：对比 transfer 与克隆」要验证的是：传 50MB Buffer，分别用 postMessage 与 transferList，测耗时与原线程是否还能读取。动手时把 「用 `performance.now()`」、「注意转移后原 `buffer.byteLength` 为 0」 作为观察点。转移是所有权移动，不是复制；这一点决定后续能否继续使用。

**通信方式**

| 方式 | 成本 | 适用 |
| --- | --- | --- |
| postMessage 结构化克隆 | 拷贝，与数据量成正比 | 普通对象、少量数据 |
| transferList | 零拷贝转移所有权 | 大 ArrayBuffer |
| SharedArrayBuffer | 真正共享 | 需要 Atomics 同步 |
| MessageChannel | 独立双向通道 | 复杂拓扑 |


### transferList 转移所有权

**隔离与通信**

每个 worker 有自己的 V8 Isolate、事件循环与模块缓存，通过 parentPort/postMessage 通信。传递的数据默认用结构化克隆（拷贝），可用 transferList 把 ArrayBuffer 所有权零拷贝转移；SharedArrayBuffer 则真正共享。


### 线程池与生命周期


创建线程有固定成本，高频任务应复用固定数量的 worker，用任务队列 + Promise 映射请求 id 与结果。要监听 error/exit，退出时 terminate 或在任务完成后自动结束，避免线程泄漏。

error 与 exit 两条事件都要兜底，否则任务 Promise 永远挂着。计算耗时必须远大于创建线程与传递数据的成本；把任务拆成可并行单元，再用同一基线测加速比。


## 创建线程有固定成本，要池化

创建线程有固定成本（新 Isolate、模块加载），高频小任务每来一个开一个 worker 反而更慢。固定大小的 worker 池用任务队列 + Promise 映射请求 id 与结果，才能摊薄创建成本。

「每个请求开一个 worker」的根因：创建与销毁开销压过收益。固定大小的 worker 池。

验证通信成本：50MB Buffer 分别用 postMessage 与 transferList，对比耗时；转移后检查原线程 byteLength 是否为 0。

把池与任务粒度连起来：创建线程有固定成本，短任务复用池才有收益；计算耗时必须远大于通信成本。

动手验证时，「基础：实现 worker 池」对应的是：把示例改成固定 4 个 worker 的池，用队列分发 20 个任务并映射结果。


## error 与 exit 必须都兜底

error 与 exit 两条事件都要兜底：worker 未捕获异常会触发 error 并以非零码退出，只监听 message 会让任务 Promise 永远 pending。退出时 terminate 或让任务自然结束，避免线程泄漏。

「不监听 error/exit」的根因：worker 崩溃后 Promise 永远 pending。两条事件都兜底并映射拒绝。

关于「worker 内部抛出未捕获异常会？」，先自己给出判断再往下看：所以每个 worker 都要挂 error 与 exit 兜底。

把 error/exit 连起来：worker 未捕获异常触发 error 并非零码退出，只监听 message 会让任务 Promise 永远 pending。

收束时把 worker 与第 57 讲共享内存、第 61 讲多进程调度器连起来：算力、同步、状态管理三层依次叠加。

动手验证时，「进阶：对比 transfer 与克隆」对应的是：传 50MB Buffer，分别用 postMessage 与 transferList，测耗时与原线程是否还能读取。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 每个请求开一个 worker | 创建与销毁开销压过收益 | 固定大小的 worker 池 |
| 用 postMessage 传大 Buffer 不 transfer | 结构化克隆产生大拷贝 | 用 transferList 或 SharedArrayBuffer |
| 不监听 error/exit | worker 崩溃后 Promise 永远 pending | 两条事件都兜底并映射拒绝 |


## 把 CPU 密集任务搬进 worker 池

worker 解决的是「主线程不能被 CPU 占住」，而不是「多核自动加速」：任务本身仍需被拆成可并行单元，且通信与序列化会吃掉一部分收益。判断标准是计算耗时远大于创建线程与传递数据的成本。

「worker_threads 之间默认如何传递数据？」的正确答案是「结构化克隆（拷贝）」：各线程 Isolate 独立，跨线程不能直接共享普通对象。

「传大 ArrayBuffer 时更合理的做法是？」的正确答案是「放进 transferList 转移所有权」：转移后原线程不再持有该缓冲区，避免大拷贝。

「基础：实现 worker 池」要验证的是：把示例改成固定 4 个 worker 的池，用队列分发 20 个任务并映射结果。动手时把 「每个任务分配 id」、「用 Map 存 resolve」 作为观察点。池化后创建成本被摊薄，才是生产可用的形态。

把 worker 和进程模型连起来：worker 适合同进程内共享 SAB 的 CPU 任务，child_process 适合隔离崩溃边界，cluster 适合端口共享。三者分别对应「算力」「隔离」「连接分发」，不是同一问题的三种写法。

关于「隔离与通信」：每个 worker 有自己的 V8 Isolate、事件循环与模块缓存，通过 parentPort/postMessage 通信。

**在本机复现这一讲**



```bash

node examples/lessons/056-worker-threads.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/056-worker-threads.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：实现 worker 池' task='把示例改成固定 4 个 worker 的池，用队列分发 20 个任务并映射结果。' :hints='["每个任务分配 id","用 Map 存 resolve"]' solution='const pending = new Map()\nw.on(&#39;message&#39;, ({ id, value }) =&gt; pending.get(id)?.(value))' explain='池化后创建成本被摊薄，才是生产可用的形态。' />

<Exercise title='进阶：对比 transfer 与克隆' task='传 50MB Buffer，分别用 postMessage 与 transferList，测耗时与原线程是否还能读取。' :hints='["用 performance.now()","注意转移后原 buffer.byteLength 为 0"]' solution='w.postMessage(buf, [buf])' explain='转移是所有权移动，不是复制；这一点决定后续能否继续使用。' />

<Predict no='056-1' q='worker 内部抛出未捕获异常会？' :options='["静默忽略","自动重启","触发主线程的 error 事件并以非零码退出","阻塞主线程"]' answer='2' output='触发主线程的 error 事件并以非零码退出' explain='所以每个 worker 都要挂 error 与 exit 兜底。' />

<FillBlank no='056-2' tpl='const w = new ___(new URL(import.meta.url), { workerData: n })' :answers='["Worker"]' hint='在当前进程里创建一条新的 JS 执行线程。' explain='用同一个文件配合 isMainThread 分叉，是写最小示例的常用技巧。' />

<Quiz no='056-3' q='worker_threads 之间默认如何传递数据？' :options='["共享同一堆","JSON 文件","直接引用","结构化克隆（拷贝）"]' answer='3' explain='各线程 Isolate 独立，跨线程不能直接共享普通对象。' />

<Quiz no='056-4' q='传大 ArrayBuffer 时更合理的做法是？' :options='["放进 transferList 转移所有权","多拷几次","改成字符串","用全局变量"]' answer='0' explain='转移后原线程不再持有该缓冲区，避免大拷贝。' />


## 计算耗时必须远大于通信成本

通信成本容易被低估：把 50MB Buffer 结构化克隆一次可能比计算本身还贵。用 transferList 转移后原线程的 `buffer.byteLength` 变为 0，这一点决定后续能否继续使用；共享内存则要用 Atomics 同步。

线程能用之后，下一讲处理共享内存带来的新难题：数据竞争与 Atomics。

本讲的核心结论：worker 各有 Isolate 与事件循环，通信靠 postMessage；结构化克隆有拷贝成本，大 Buffer 用 transferList 或 SAB；固定大小的 worker 池优于每任务一线程；error/exit 必须兜底，否则任务 Promise 会永远挂着。

<KnowledgeCard title='第 056 讲 · 一页纸速记' :points='["worker 各有 Isolate 与事件循环，通信靠 postMessage","结构化克隆有拷贝成本，大 Buffer 用 transferList 或 SAB","固定大小的 worker 池优于每任务一线程","error/exit 必须兜底，否则任务 Promise 会永远挂着"]' :pitfalls='["每个请求开一个 worker","用 postMessage 传大 Buffer 不 transfer","不监听 error/exit"]' summary='线程能用之后，下一讲处理共享内存带来的新难题：数据竞争与 Atomics。' />


<CheckList id='LESSON-056' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「worker 各有 Isolate 与事件循环，通信靠 postMessage」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/056-worker-threads.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：实现 worker 池」：把示例改成固定 4 个 worker 的池，用队列分发 20 个任务并映射结果。","遇到「每个请求开一个 worker」时，能说出原因并给出修正：固定大小的 worker 池"]' />

---

配套示例：`examples/lessons/056-worker-threads.mjs`，运行 `node examples/lessons/056-worker-threads.mjs` 即可复现本讲主示例。

[上一讲](/concurrency/cluster) · [返回课程总目录](/guide/curriculum) · [下一讲](/concurrency/shared-memory)
