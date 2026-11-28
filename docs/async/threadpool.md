---
title: 第 029 讲 libuv 线程池与阻塞的分界线
description: 能判断哪些 API 会用线程池以及如何调大小；事件循环与异步编程 · 进阶 · 约 50 分钟
---

# 第 029 讲 · libuv 线程池与阻塞的分界线

网络 IO 大多靠内核就绪通知，但文件 IO、DNS 查询、部分加密与压缩运算会提交到 libuv 的默认线程池。线程池打满时，表现常常是「所有请求一起变慢」，很容易被误判成网络或数据库故障。这一讲把它变成可测量的对象。

<StageHeader stage='事件循环与异步编程' level='进阶' time='50 分钟' goal='能判断哪些 API 会用线程池以及如何调大小' prereq='第 026 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/029-threadpool.mjs`，在仓库根目录执行 `node examples/lessons/029-threadpool.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 单线程不等于单核

单线程不等于单核。网络 IO 靠内核就绪通知，而文件 IO、DNS、部分加密运算会提交到 libuv 的默认线程池；池打满时表现为「所有请求一起变慢」，很容易被误判成网络故障。

为什么 UV_THREADPOOL_SIZE 从 4 调到 8，某些接口压测结果明显变好，另一些完全不变？为什么 CPU 核数增加了却不建议无上限调大线程池？

默认 4 个工作线程，任务按提交顺序排队。线程池解决的是不让主线程被阻塞，不是增加算力：CPU 密集任务放到池里仍是排队占核。同步版本如 pbkdf2Sync 直接在主线程执行，既不占池也会卡住整条事件循环。

先把「UV_THREADPOOL_SIZE」的范围划清楚：启动时读取的环境变量，决定 libuv 用于异步阻塞型任务的工作线程数量，默认 4。后面凡是用到这个词的判断，都以此处定义为准。

**并发提交线程池任务并观察耗时**

```js
import { pbkdf2 } from 'node:crypto'
import { performance } from 'node:perf_hooks'
import { promisify } from 'node:util'

const hash = promisify(pbkdf2)
const N = 8
const t0 = performance.now()
await Promise.all(Array.from({ length: N }, (_, i) =>
  hash('pw', 'salt', 120000, 32, 'sha256').then(() => `job${i}`)))
console.log('并发任务数:', N)
console.log('总耗时(ms):', +(performance.now() - t0).toFixed(1))
console.log('线程池大小:', process.env.UV_THREADPOOL_SIZE || 4, '(默认)')
console.log('提示：分别用 UV_THREADPOOL_SIZE=1 / 4 / 8 运行对比')
```

<OutputBox title='并发提交线程池任务并观察耗时 · 运行结果' output='并发任务数: 8\n总耗时(ms): 视机器与迭代次数而定\n线程池大小: 4 (默认)\n提示：分别用 UV_THREADPOOL_SIZE=1 / 4 / 8 运行对比' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 哪些 API 会提交到线程池


fs 的大多数异步操作、`dns.lookup`、crypto.pbkdf2/scrypt/randomBytes 的部分路径、zlib 的异步方法会提交任务；而 net/http 的 socket 等待由内核与 epoll/kqueue 承担，不占线程。同步版本（*Sync）直接在主线程执行，也不占池。

「API 归属」按「操作」划分：http 请求等待 对应 内核 + libuv 轮询；`fs.promises.readFile` 对应 线程池；`crypto.pbkdf2` 对应 线程池。后面几项同样落在这套划分里：`crypto.pbkdf2Sync` 对应 JS 主线程；`dns.lookup` 对应 线程池。最后一列「是否占主线程」依次是 否；否；否；是。

libuv 线程池默认 4 条，环境变量 UV_THREADPOOL_SIZE 必须在进程启动前设置，运行中修改无效。提交到池里的典型任务包括 fs 多数异步操作、`dns.lookup`、crypto.pbkdf2/scrypt、部分 zlib 方法；每个任务完成后把结果放回事件循环，由主线程消费 JS 回调。

网络 socket 不需要线程池，是因为 epoll/kqueue/IOCP 能直接告知「哪个 fd 就绪」；而文件系统在多数平台上没有等价的高效就绪通知，只能用线程把阻塞的 read 包装成异步。这个区别决定了「IO 密集」在不同 API 上的成本模型并不相同。

**API 归属**

| 操作 | 承担者 | 是否占主线程 |
| --- | --- | --- |
| http 请求等待 | 内核 + libuv 轮询 | 否 |
| `fs.promises.readFile` | 线程池 | 否 |
| `crypto.pbkdf2` | 线程池 | 否 |
| `crypto.pbkdf2Sync` | JS 主线程 | 是 |
| `dns.lookup` | 线程池 | 否 |


## 哪些 API 会占线程池

「同步与异步，占用完全不同」不是两种可以互换的写法：同步 API这一侧，直接在 JS 主线程执行，会阻塞事件循环；异步 API这一侧，提交线程池，主线程可继续处理请求，但池会排队。

填空处要补的是 `UV_THREADPOOL_SIZE`。控制异步阻塞型 API 的并行度。必须在进程启动前设置，运行中修改无效；取值要压测，不是越大越好。

「下列哪项不占 libuv 线程池？」的正确答案是「等待 HTTP 响应」：socket 就绪由内核通知，libuv 只负责轮询与回调分发。

动手验证时，「基础：做三组对比实验」对应的是：用 UV_THREADPOOL_SIZE=1/4/8 跑同一段 pbkdf2 压测，记录总耗时与事件循环延迟。


## 池大小与排队


默认 4 个线程，任务按提交顺序排队。CPU 密集型任务放到池里只是换个地方占核，并不会凭空变快；池过大反而增加上下文切换与内存。诊断方式是压测时对比 UV_THREADPOOL_SIZE，并观察事件循环延迟是否同步升高。

「把文件 IO 变慢误判为网络故障」的根因：线程池排队会拖慢所有同类任务。同时看池大小、任务数与事件循环延迟。

「把线程池当成 CPU 扩容手段」的根因：它只是排队搬运任务。CPU 密集任务用 worker/进程并控制并发。

收束时把这一讲和第 16 讲分层、第 109 讲资源边界连起来：线程池大小、ulimit、cgroup 配额都是可调的资源上限，调整前先确认瓶颈属于哪一层。

动手验证时，「进阶：识别误判」对应的是：设计一个文件 IO 打满线程池、同时有健康检查接口的场景，说明为什么健康检查会超时，以及怎么改。


## 池解决响应性，不解决算力上限

线程池解决的是响应性，不是算力上限：N 个 CPU 密集任务在 4 条线程上仍是排队执行，只是主线程不被卡住。池过大反而增加上下文切换与内存占用；CPU 密集扩展应靠 worker_threads 或多进程，把任务真正分散到多核。

「UV_THREADPOOL_SIZE 增大后，CPU 密集任务总耗时不一定下降，因为？」的正确答案是「任务仍在争抢 CPU，池只影响排队与响应性」：池解决的是主线程不被阻塞，不是凭空增加算力。

工程上还有两招：把不依赖线程池的关键路径（如就绪探针）与共享池任务隔离；给文件与 DNS 操作设并发上限，避免一次批量任务把池占满。这两点在高并发服务里比调大池更稳。

本讲的核心结论：文件/DNS/部分 crypto 与 zlib 走默认 4 线程的 libuv 池；socket 等待由内核就绪通知承担，不占线程池；池解决主线程响应性，不增加 CPU 算力；UV_THREADPOOL_SIZE 需启动前设置并按压测取值。


## 池打满常被误判成网络故障

池满的表现常被误判成网络故障：文件读写、DNS 解析、加密运算一起变慢，健康检查可能超时。诊断用 UV_THREADPOOL_SIZE=1/4/8 跑同一段压测，若总耗时随池大小明显变化且事件循环延迟同步升高，就能确认瓶颈在线程池排队。

「UV_THREADPOOL_SIZE 调得过大」的根因：上下文切换与内存上升。按实际并发与核数压测取值。

「进阶：识别误判」要验证的是：设计一个文件 IO 打满线程池、同时有健康检查接口的场景，说明为什么健康检查会超时，以及怎么改。动手时把 「健康检查不要依赖线程池 API」、「文件任务限速」 作为观察点。把关键路径从共享池里摘出来，是高可用设计里很实用的一招。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 把线程池当成 CPU 扩容手段 | 它只是排队搬运任务 | CPU 密集任务用 worker/进程并控制并发 |
| UV_THREADPOOL_SIZE 调得过大 | 上下文切换与内存上升 | 按实际并发与核数压测取值 |
| 把文件 IO 变慢误判为网络故障 | 线程池排队会拖慢所有同类任务 | 同时看池大小、任务数与事件循环延迟 |


## 用三组 UV_THREADPOOL_SIZE 做对比实验

关于「把 pbkdf2Sync 换成异步 pbkdf2 后，事件循环延迟会？」，先自己给出判断再往下看：主线程不再被占住，代价是任务在池里等待调度。

「基础：做三组对比实验」要验证的是：用 UV_THREADPOOL_SIZE=1/4/8 跑同一段 pbkdf2 压测，记录总耗时与事件循环延迟。动手时把 「每次都在新进程里设置环境变量」、「记录 CPU 核数」 作为观察点。对比结果会显示「响应性」与「总吞吐」不是同一件事。

验证池大小：用 UV_THREADPOOL_SIZE=1/4/8 分别跑同一组 pbkdf2，记录总耗时与事件循环延迟；若两者同步变化，说明瓶颈确实在排队。

用 UV_THREADPOOL_SIZE=1/4/8 跑同一段压测，观察总耗时与事件循环延迟是否同步变化，就能确认瓶颈归属。健康检查之类关键路径不要依赖线程池 API，避免共享排队拖垮探活。CPU 密集任务改用 worker_threads 或多进程。

<Exercise title='基础：做三组对比实验' task='用 UV_THREADPOOL_SIZE=1/4/8 跑同一段 pbkdf2 压测，记录总耗时与事件循环延迟。' :hints='["每次都在新进程里设置环境变量","记录 CPU 核数"]' solution='UV_THREADPOOL_SIZE=1 node bench.mjs' explain='对比结果会显示「响应性」与「总吞吐」不是同一件事。' />

<Exercise title='进阶：识别误判' task='设计一个文件 IO 打满线程池、同时有健康检查接口的场景，说明为什么健康检查会超时，以及怎么改。' :hints='["健康检查不要依赖线程池 API","文件任务限速"]' solution='// 健康检查只读内存状态，不做同步文件读取' explain='把关键路径从共享池里摘出来，是高可用设计里很实用的一招。' />

<Predict no='029-1' q='把 pbkdf2Sync 换成异步 pbkdf2 后，事件循环延迟会？' :options='["升高","降低，但线程池可能排队","不变","变为 0"]' answer='1' output='降低，但线程池可能排队' explain='主线程不再被占住，代价是任务在池里等待调度。' />

<FillBlank no='029-2' tpl='# 调整 libuv 线程池大小\n___=8 node app.mjs' :answers='["UV_THREADPOOL_SIZE"]' hint='控制异步阻塞型 API 的并行度。' explain='必须在进程启动前设置，运行中修改无效；取值要压测，不是越大越好。' />

<Quiz no='029-3' q='下列哪项不占 libuv 线程池？' :options='["fs.readFile","dns.lookup","等待 HTTP 响应","crypto.pbkdf2"]' answer='2' explain='socket 就绪由内核通知，libuv 只负责轮询与回调分发。' />

<Quiz no='029-4' q='UV_THREADPOOL_SIZE 增大后，CPU 密集任务总耗时不一定下降，因为？' :options='["线程有上限","Node 会忽略该变量","V8 限制","任务仍在争抢 CPU，池只影响排队与响应性"]' answer='3' explain='池解决的是主线程不被阻塞，不是凭空增加算力。' />


## 把阻塞型任务挪出主线程只是第一步

线程池是「把无法用就绪通知表达的阻塞操作挪出主线程」的折中方案。它解决的是响应性，不是算力上限：N 个 CPU 密集任务在 4 个线程上仍是排队执行，只是主循环不被卡住。真正的 CPU 扩展要靠 worker_threads 或多进程。

线程池清楚了，下一讲回到 Promise 本身：thenable、组合器与未处理拒绝的细节。

把线程池和 worker 连起来：池解决「别阻塞主线程」，worker 解决「用多核算力」。把 CPU 密集任务塞进池只是换地方占核，扩容要看 CPU 核数。

把线程池和文件 IO 连起来：`fs.readFile` 的等待在线程池，但 JS 回调仍在主线程执行。若回调里做重计算，池再大也救不了主线程。

<KnowledgeCard title='第 029 讲 · 一页纸速记' :points='["文件/DNS/部分 crypto 与 zlib 走默认 4 线程的 libuv 池","socket 等待由内核就绪通知承担，不占线程池","池解决主线程响应性，不增加 CPU 算力","UV_THREADPOOL_SIZE 需启动前设置并按压测取值"]' :pitfalls='["把线程池当成 CPU 扩容手段","UV_THREADPOOL_SIZE 调得过大","把文件 IO 变慢误判为网络故障"]' summary='线程池清楚了，下一讲回到 Promise 本身：thenable、组合器与未处理拒绝的细节。' />


<CheckList id='LESSON-029' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「文件/DNS/部分 crypto 与 zlib 走默认 4 线程的 libuv 池」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/029-threadpool.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：做三组对比实验」：用 UV_THREADPOOL_SIZE=1/4/8 跑同一段 pbkdf2 压测，记录总耗时与事件循环延迟。","遇到「把线程池当成 CPU 扩容手段」时，能说出原因并给出修正：CPU 密集任务用 worker/进程并控制并发"]' />

---

配套示例：`examples/lessons/029-threadpool.mjs`，运行 `node examples/lessons/029-threadpool.mjs` 即可复现本讲主示例。

[上一讲](/async/timers) · [返回课程总目录](/guide/curriculum) · [下一讲](/async/promise-internals)
