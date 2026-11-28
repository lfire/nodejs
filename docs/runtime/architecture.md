---
title: 第 016 讲 Node.js 架构总览：V8 / libuv / 标准库
description: 能画出 Node 各层职责并指出阻塞发生在哪一层；运行时、模块与包 · 基础 · 约 40 分钟
---

# 第 016 讲 · Node.js 架构总览：V8 / libuv / 标准库

把 Node 拆成几层之后，很多性能与稳定性问题会自动归类：JS 层的循环卡住主线程，libuv 层的线程池打满会拖慢文件与 DNS，内核层的连接队列溢出则表现为连接超时。这一讲建立这张分层图，并给出判断「阻塞发生在哪一层」的方法。

<StageHeader stage='运行时、模块与包' level='基础' time='40 分钟' goal='能画出 Node 各层职责并指出阻塞发生在哪一层' prereq='第 003 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/016-architecture.mjs`，在仓库根目录执行 `node examples/lessons/016-architecture.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **陌生名词**：这一讲会先遇到 libuv、事件循环、P99、monitorEventLoopDelay；它们会在 L3、L11 展开，这里按字面理解即可，不必停下来查资料。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 40 分钟，建议 12 分钟读讲义、20 分钟跑与改示例、8 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 把服务拆成四层之后，阻塞能归类了

把 Node 拆成几层之后，很多性能问题会自动归类。V8 执行 JS 与管理堆，Node 标准库把 JS API 绑定到 C++ 层，libuv 提供事件循环、线程池与跨平台 IO，内核负责真实的 socket 与文件。业务代码在最上层，任何耗时都会沿这条链向下传导。

为什么一个正则能把服务卡住，而一次 readFile 不会？为什么 `crypto.pbkdf2` 调多了响应变慢？如果只说「Node 是单线程」，这两个现象会互相矛盾。

事件循环的每个阶段都只做「取出就绪回调并交给 JS 主线程执行」。所以系统吞吐的瓶颈常常不是 IO 带宽，而是主线程被长任务占据后，回调无法及时被取出。monitorEventLoopDelay 测的正是这段间隔，它比 CPU 使用率更能反映服务的响应能力。

「两类耗时，两种解法」不是两种可以互换的写法：CPU 密集这一侧，占主线程，必须拆到 worker_threads / 子进程，或改算法；IO 密集这一侧，等待外包给内核与线程池，主线程可继续处理其它请求。

**典型 API 落在哪一层**

| 操作 | 承担者 | 会卡主线程吗 |
| --- | --- | --- |
| JS 大循环 / 正则回溯 | V8 主线程 | 会 |
| HTTP 请求等待响应 | 内核 + libuv 轮询 | 不会 |
| `fs.readFile` | libuv 线程池 | 不会（任务本身） |
| `crypto.pbkdf2` | libuv 线程池 | 不会，但会排队 |
| `JSON.parse` 超大字符串 | V8 主线程 | 会 |


## V8、标准库、libuv、内核各管什么

<ConceptDiagram type='layers3' title='Node 架构的四层职责' labels='你的 JS 代码::业务语义|Node 标准库::http / fs / net|V8 引擎::编译并执行 JS|libuv 与内核::事件循环、线程池、IO' caption='阻塞先按层归类：JS 计算卡在 V8 主线程，文件与 DNS 等待落在线程池，网络就绪由内核通知；层次不清就会把三种「慢」混为一谈。' />

Node 的分层可以按职责画成四层：V8 负责解析编译与堆，标准库用 JS 封装并internalBinding 连到 C++，libuv 提供事件循环、线程池与跨平台 IO，内核完成真实 socket 与文件操作。业务代码在最上层，任何耗时都会沿这条链向下传导。

JS 同步执行占用主线程；网络 IO 大多由内核就绪通知驱动，不占线程池；文件 IO、DNS lookup、部分 crypto 与 zlib 会提交到默认 4 线程的 libuv 池。CPU 密集任务既不在内核也不在线程池，只能靠 worker_threads 或进程卸载。monitorEventLoopDelay 测的是回调被推迟多久，比 CPU 使用率更贴近服务响应能力。

填空处要补的是 `monitorEventLoopDelay`。直接测量事件循环的调度延迟。它返回直方图，`percentile(99)` 比平均值更能反映长尾卡顿。

动手验证时，「基础：给阻塞分类」对应的是：把「大正则、readFile、pbkdf2、`JSON.parse`、fetch」分别归到 V8 / 线程池 / 内核，并说明判断依据。


## JS 执行只有一条主线程

先把「长任务」的范围划清楚：在主线程上连续执行、使其它回调无法及时被取出的一段同步代码。后面凡是用到这个词的判断，都以此处定义为准。

典型 API 的归属值得逐项记：net/http 的 socket 等待走 epoll/kqueue/IOCP 就绪通知；fs 的多数异步操作、`dns.lookup`、`crypto.pbkdf2`、zlib 异步方法提交线程池；同步版本直接在主线程执行；`JSON.parse` 与正则回溯属于 V8 主线程工作。归属不同，优化手段完全不同。

关于「示例中 `busy(40)` 之后事件循环延迟 P99 会？」，先自己给出判断再往下看：忙等占住主线程 40ms，期间定时器与 IO 回调都无法被取出执行。

「把「单线程」理解成「不能并发」」的根因：IO 并发由内核与 libuv 承担。区分 JS 执行并发与 IO 并发。

动手验证时，「进阶：用 UV_THREADPOOL_SIZE 做实验」对应的是：并发跑 8 次 pbkdf2，分别在线程池 1 与 4 下测总耗时，解释差异。


## 阻塞的分界线

「下列哪项一定会阻塞事件循环？」的正确答案是「一亿次同步循环」：同步 CPU 任务占用主线程，其它三项都是异步等待或注册。

「`fs.readFile` 的等待主要由谁承担？」的正确答案是「libuv 线程池」：文件 IO 在多数平台上无法用就绪通知高效完成，因此提交给线程池。

「基础：给阻塞分类」要验证的是：把「大正则、readFile、pbkdf2、`JSON.parse`、fetch」分别归到 V8 / 线程池 / 内核，并说明判断依据。动手时把 「看是否同步执行」、「看是否提交线程池」 作为观察点。线程池大小直接影响这类 API 的排队时间，是验证归属的实验方法。

关于「四层职责」：V8 执行 JS 与管理堆；Node 标准库把 JS API 绑定到 C++ 层；libuv 提供事件循环、线程池与跨平台 IO；内核负责真实的 socket、文件与调度。


## 事件循环延迟比 CPU 使用率更诚实

事件循环延迟直方图比 CPU 使用率更贴近服务体验：CPU 30% 但 P99 高，往往是主线程被长任务占住，回调取不出来；CPU 打满但延迟平稳，可能是后台线程在做加密或压缩。monitorEventLoopDelay 的 `percentile(99)` 能直接反映调度被推迟多久。

把分层变成实验：用 UV_THREADPOOL_SIZE=1 与 8 跑同一组 pbkdf2 并发任务，对比总耗时与事件循环延迟；再插入一段同步忙等，观察 P99 是否独立抬升。两组结果能让你在真实故障里快速判断该扩线程、拆任务还是查下游。

「进阶：用 UV_THREADPOOL_SIZE 做实验」要验证的是：并发跑 8 次 pbkdf2，分别在线程池 1 与 4 下测总耗时，解释差异。动手时把 「设置环境变量再启动进程」、「用 `console.time`」 作为观察点。池大小决定并行度；CPU 核数更多时也不应无限调大，线程切换与内存同样有成本。

本讲的核心结论：Node = V8 + 标准库/C++ 绑定 + libuv + 内核；网络 IO 走就绪通知，文件/DNS/部分 crypto 走默认 4 线程池；CPU 密集任务只能靠 worker/子进程卸载，不能靠 IO 模型；事件循环延迟直方图比 CPU 使用率更贴近服务响应能力。

**测量一次事件循环延迟，定位阻塞层**

```js
import { performance } from 'node:perf_hooks'
import { monitorEventLoopDelay } from 'node:perf_hooks'

const h = monitorEventLoopDelay({ resolution: 10 })
h.enable()

function busy(ms) {
  const end = performance.now() + ms
  while (performance.now() < end) { /* 占用主线程 */ }
}
// 刚 enable 时直方图还没有样本，mean 会是 NaN；先让事件循环跑几轮再取基线
await new Promise(r => setTimeout(r, 30))
console.log('基线延迟(ms):', +((h.mean / 1e6).toFixed(2)))
busy(40)
setTimeout(() => {
  console.log('忙等后 P99(ms):', +((h.percentile(99) / 1e6).toFixed(2)))
  h.disable()
}, 80)
```

<OutputBox title='测量一次事件循环延迟，定位阻塞层 · 运行结果' output='基线延迟(ms): 0.00\n忙等后 P99(ms): 约 40.00（具体数值随机器负载变化）' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 典型 API 落在哪一层

「典型 API 落在哪一层」按「操作」划分：JS 大循环 / 正则回溯 对应 V8 主线程；HTTP 请求等待响应 对应 内核 + libuv 轮询；`fs.readFile` 对应 libuv 线程池。后面几项同样落在这套划分里：`crypto.pbkdf2` 对应 libuv 线程池；`JSON.parse` 超大字符串 对应 V8 主线程。最后一列「会卡主线程吗」依次是 会；不会；不会（任务本身）；不会，但会排队。

线程池默认 4 条，UV_THREADPOOL_SIZE 必须在进程启动前设置。池打满时文件与 DNS 排队，表现像「网络变慢」；把 CPU 密集任务塞进线程池只是换个地方占核。健康检查这类关键路径不要依赖线程池 API，避免共享排队拖垮探活。

「在主线程做 JSON 序列化大对象」的根因：V8 主线程长任务。流式序列化或分块处理。

把分层和工程决策连起来：CPU 密集用 worker，IO 密集用异步，大对象 JSON 用流式解析，健康检查不依赖线程池 API。决策都来自「瓶颈在哪一层」，不是来自偏好。

关于「阻塞的分界线」：JS 同步执行占用主线程；网络 IO 大多由内核就绪通知驱动，不占线程池；文件 IO、DNS lookup、部分 crypto 与 zlib 会提交到默认 4 线程的 libuv 池。


## 用 UV_THREADPOOL_SIZE 做一次归因实验

示例用 monitorEventLoopDelay 采样基线，再忙等 40ms 观察 P99 抬升。注意 unref 与采样窗口的处理：直方图在定时器回调里读取，避免进程因监控句柄无法退出。

「线程池打满误判为网络问题」的根因：文件/DNS/crypto 排队，表现为整体变慢。测 UV_THREADPOOL_SIZE 与任务队列。

看到 P99 升高先判断是主线程被长任务占住、线程池排队还是下游等待，三者对应的解法完全不同。把 CPU 密集段搬到 worker、把大 JSON 解析改流式、控制 fs 并发，往往比调 V8 参数有效。可以用 UV_THREADPOOL_SIZE=1/4 做对比实验验证归类。

把四层和瓶颈归因连起来：JS 长任务看 CPU 火焰图，线程池排队看 UV_THREADPOOL_SIZE 对比实验，内核连接队列看 somaxconn 与 TIME_WAIT，下游等待看 P99 与在途数。用错工具会得出相反结论。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 把「单线程」理解成「不能并发」 | IO 并发由内核与 libuv 承担 | 区分 JS 执行并发与 IO 并发 |
| 线程池打满误判为网络问题 | 文件/DNS/crypto 排队，表现为整体变慢 | 测 UV_THREADPOOL_SIZE 与任务队列 |
| 在主线程做 JSON 序列化大对象 | V8 主线程长任务 | 流式序列化或分块处理 |

<Exercise title='基础：给阻塞分类' task='把「大正则、readFile、pbkdf2、JSON.parse、fetch」分别归到 V8 / 线程池 / 内核，并说明判断依据。' :hints='["看是否同步执行","看是否提交线程池"]' solution='// 用 UV_THREADPOOL_SIZE=1 对比 pbkdf2 并发耗时' explain='线程池大小直接影响这类 API 的排队时间，是验证归属的实验方法。' />

<Exercise title='进阶：用 UV_THREADPOOL_SIZE 做实验' task='并发跑 8 次 pbkdf2，分别在线程池 1 与 4 下测总耗时，解释差异。' :hints='["设置环境变量再启动进程","用 console.time"]' solution='UV_THREADPOOL_SIZE=1 node bench.mjs\nUV_THREADPOOL_SIZE=4 node bench.mjs' explain='池大小决定并行度；CPU 核数更多时也不应无限调大，线程切换与内存同样有成本。' />

<Predict no='016-1' q='示例中 busy(40) 之后事件循环延迟 P99 会？' :options='["不变","降到 0","升到约 40ms","变成负数"]' answer='2' output='升到约 40ms' explain='忙等占住主线程 40ms，期间定时器与 IO 回调都无法被取出执行。' />

<FillBlank no='016-2' tpl='const h = ___( { resolution: 10 })\nh.enable()' :answers='["monitorEventLoopDelay"]' hint='直接测量事件循环的调度延迟。' explain='它返回直方图，percentile(99) 比平均值更能反映长尾卡顿。' />

<Quiz no='016-3' q='fs.readFile 的等待主要由谁承担？' :options='["V8 主线程","Nginx","浏览器渲染线程","libuv 线程池"]' answer='3' explain='文件 IO 在多数平台上无法用就绪通知高效完成，因此提交给线程池。' />

<Quiz no='016-4' q='下列哪项一定会阻塞事件循环？' :options='["一亿次同步循环","fs.createReadStream 读取","await fetch()","setTimeout 回调注册"]' answer='0' explain='同步 CPU 任务占用主线程，其它三项都是异步等待或注册。' />


## 这张分层图是后面所有性能判断的坐标

验证分层可以做三组实验：忙等 40ms 看事件循环延迟、并发 pbkdf2 看线程池排队、开大量短连接看 fd 与端口范围。三组分别对应 V8、libuv、内核。

分层图立住之后，接下来两讲拆模块系统：CommonJS 怎么加载，ESM 又为什么不一样。

收束时把这一讲当成全站坐标：后面每个机制都能放回四层里的某一层。遇到新现象先定位层级，再选工具，是比逐个试参数更高效的工作方式。

<KnowledgeCard title='第 016 讲 · 一页纸速记' :points='["Node = V8 + 标准库/C++ 绑定 + libuv + 内核","网络 IO 走就绪通知，文件/DNS/部分 crypto 走默认 4 线程池","CPU 密集任务只能靠 worker/子进程卸载，不能靠 IO 模型","事件循环延迟直方图比 CPU 使用率更贴近服务响应能力"]' :pitfalls='["把「单线程」理解成「不能并发」","线程池打满误判为网络问题","在主线程做 JSON 序列化大对象"]' summary='分层图立住之后，接下来两讲拆模块系统：CommonJS 怎么加载，ESM 又为什么不一样。' />


<CheckList id='LESSON-016' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「Node = V8 + 标准库/C++ 绑定 + libuv + 内核」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/016-architecture.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：给阻塞分类」：把「大正则、readFile、pbkdf2、JSON.parse、fetch」分别归到 V8 / 线程池 / 内核，并说明判断依据。","遇到「把「单线程」理解成「不能并发」」时，能说出原因并给出修正：区分 JS 执行并发与 IO 并发"]' />

---

配套示例：`examples/lessons/016-architecture.mjs`，运行 `node examples/lessons/016-architecture.mjs` 即可复现本讲主示例。

[上一讲](/basics/capstone) · [返回课程总目录](/guide/curriculum) · [下一讲](/runtime/commonjs)
