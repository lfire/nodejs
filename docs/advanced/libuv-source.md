---
title: 第 120 讲 libuv 事件循环源码与线程池调度
description: 能读懂 uv_run 各阶段与线程池提交路径；源码、性能与资深进阶 · 资深 · 约 60 分钟
---

# 第 120 讲 · libuv 事件循环源码与线程池调度

libuv 是 Node「非阻塞」四个字的实际承担者。这一讲读 uv_run 的阶段划分、句柄/请求的调度关系与线程池提交路径，把前面事件循环六阶段与线程池两讲对齐到源码层面。

<StageHeader stage='源码、性能与资深进阶' level='资深' time='60 分钟' goal='能读懂 uv_run 各阶段与线程池提交路径' prereq='第 050 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/120-libuv-source.mjs`，在仓库根目录执行 `node examples/lessons/120-libuv-source.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 60 分钟，建议 18 分钟读讲义、30 分钟跑与改示例、12 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## uv_run 的一轮到底做了什么

uv_run 一次迭代到底做了哪些事？为什么文件 IO 要提交到线程池而 socket 不用？为什么 close 回调要单独一个阶段？

uv_run 每轮依次更新时间、跑到期定时器、处理 pending 与 idle/prepare、进入 uv__io_poll 等待 IO、执行 check、处理 closing handles。Node 的六阶段概念就是这段 C 代码的映射，不是抽象模型。

socket 走就绪通知，文件与 DNS 封装成请求提交线程池，完成后把结果放回循环由主线程消费 JS 回调。这条分工解释了「为什么网络 IO 与文件 IO 的成本模型不同」，也解释了池满为何表现成整体变慢。

**源码对照**

| Node 概念 | libuv 结构 | 说明 |
| --- | --- | --- |
| 事件循环阶段 | uv_run 各阶段函数 | 与第 026 讲一一对应 |
| 监听套接字 | uv_tcp_t | 引用中的活跃句柄 |
| 一次读文件 | uv_fs_t | 提交线程池 |
| close 回调 | closing_handles | 在途请求结束后执行 |


## 六个阶段函数与 Node 概念一一对应

「源码对照」按「Node 概念」划分：事件循环阶段 对应 uv_run 各阶段函数；监听套接字 对应 uv_tcp_t；一次读文件 对应 uv_fs_t。后面几项同样落在这套划分里：close 回调 对应 closing_handles。最后一列「说明」依次是 与第 026 讲一一对应；引用中的活跃句柄；提交线程池；在途请求结束后执行。


每轮先更新时间、跑到期定时器、处理 pending 回调、idle/prepare、进入 uv__io_poll 等待 IO 就绪、执行 check（对应 setImmediate）、最后处理 closing handles。poll 的超时时间由最近的定时器与是否有 idle/check 任务共同决定。

close 单列阶段是因为句柄上可能还有在途请求：先标记 closing，等请求结束后才真正回收。马上释放内存会让未完成请求访问已回收对象，这正是 close 回调异步的原因。

本讲的核心结论：uv_run 六阶段与 Node 事件循环一一对应；socket 走内核就绪通知，文件/DNS 走线程池；uv_handle_t 长期、uv_req_t 单次，close 单列阶段；poll 超时由最近定时器与是否有 check/idle 任务决定。

动手验证时，「基础：画 uv_run 流程图」对应的是：按六个阶段画出 uv_run 一轮，并标出 poll 超时由哪些因素决定。


## uv_run 的阶段

libuv 是 Node「非阻塞」四个字的实际承担者。把 uv_run 的阶段与前面事件循环六阶段对齐，性能排查就有了源码落点。

「uv_run 里唯一可能阻塞等待新事件的是？」的正确答案是「poll 阶段」：队列为空且没有迫切换阶段的任务时，会在 poll 等待。

「忽略 closing handles 阶段」的根因：无法解释 close 回调的时机。把它纳入循环图。

「把 libuv 当成线程池」的根因：它主要是事件循环，线程池只是补位。区分 uv__io_poll 与 threadpool。

动手验证时，「进阶：跟踪一次 readFile」对应的是：从 `fs.readFile` 的 JS 封装一路写到 uv_fs_t 提交与回调回主线程，标出每一步所在层。


## 句柄、请求与线程池


uv_handle_t 表示长期资源，uv_req_t 表示一次操作；网络 IO 用各平台的就绪通知机制（epoll/kqueue/IOCP），文件 IO 等无法高效轮询的操作封装成 uv_fs_t 提交到线程池，完成后把结果放回循环，由 JS 回调消费。

把 Node API 映射到 libuv 结构后，前面的所有现象都能统一解释：进程不退出是因为还有引用中的 uv_handle_t；文件 IO 变慢是线程池排队；setImmediate 在 check 阶段；close 回调单列一阶段是因为要等句柄上的请求全部完成。

「以为所有 IO 都走线程池」的根因：socket 用就绪通知。按 API 类型分别判断。

验证句柄类型：`getActiveResourcesInfo()` 列出 server/timer/watcher，逐个 close 看列表缩短。

关于「uv_run 的阶段」：每轮先更新时间、跑到期定时器、处理 pending 回调、idle/prepare、进入 uv__io_poll 等待 IO 就绪、执行 check（对应 setImmediate）、最后处理 closing handles。


## uv_tcp_t 与 uv_fs_t 的分流

uv_handle_t 表示长期资源（TCP 句柄、定时器、信号、async、fs_event），有 ref 计数；uv_req_t 表示一次操作（uv_fs_t、uv_write_t、uv_connect_t），完成后销毁。只有引用中的活跃句柄参与退出判定。

关于「uv_fs_t 完成后回调在哪个线程执行 JS？」，先自己给出判断再往下看：线程池只做阻塞操作，结果被放回事件循环由主线程消费。

把 uv_run 与前面输出顺序题连起来：poll 超时、check 位置、close 回调都能在源码里定位。

关于「句柄、请求与线程池」：uv_handle_t 表示长期资源，uv_req_t 表示一次操作；网络 IO 用各平台的就绪通知机制（epoll/kqueue/IOCP），文件 IO 等无法高效轮询的操作封装成 uv_fs_t 提交到线程池，完成后把结果放回循环，由 JS 回调消费。

**用一次 tick 解释六阶段的来源**

```js
const phases = [
  ['timers',          'uv__run_timers：执行到期的 uv_timer_t'],
  ['pending',         'uv__run_pending：处理上轮延后的 IO 回调'],
  ['idle / prepare',  'uv__run_idle / uv__run_prepare：内部钩子'],
  ['poll',            'uv__io_poll：等待就绪事件，可能阻塞'],
  ['check',           'uv__run_check：setImmediate 回调'],
  ['close',           'uv__run_closing_handles：执行 close 回调'],
]
for (const [name, desc] of phases) console.log(name.padEnd(15), desc)

const mapping = [
  ['net / http socket', 'uv_tcp_t / uv__io_poll', '不需要线程池'],
  ['fs.readFile',       'uv_fs_t -> 线程池',      '完成后回调回主线程'],
  ['dns.lookup',        'uv_getaddrinfo_t',       '线程池'],
  ['setTimeout',        'uv_timer_t',             '最小堆按到期时间'],
]
console.log('\nAPI -> libuv 结构')
for (const [api, impl, note] of mapping) console.log(` ${api.padEnd(18)} ${impl.padEnd(24)} ${note}`)
```

<OutputBox title='用一次 tick 解释六阶段的来源 · 运行结果' output='timers          uv__run_timers：执行到期的 uv_timer_t\npending         uv__run_pending：处理上轮延后的 IO 回调\nidle / prepare  uv__run_idle / uv__run_prepare：内部钩子\npoll            uv__io_poll：等待就绪事件，可能阻塞\ncheck           uv__run_check：setImmediate 回调\nclose           uv__run_closing_handles：执行 close 回调\n\nAPI -&gt; libuv 结构\n net / http socket   uv_tcp_t / uv__io_poll   不需要线程池\n fs.readFile         uv_fs_t -&gt; 线程池        完成后回调回主线程\n dns.lookup          uv_getaddrinfo_t         线程池\n setTimeout          uv_timer_t               最小堆按到期时间' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## poll 超时由最近定时器决定

每轮更新时间、跑到期定时器、处理 pending 与 idle/prepare、进 uv__io_poll 等待 IO、执行 check、最后处理 closing handles。uv_handle_t 表示长期资源，uv_req_t 表示一次操作。

socket 走内核就绪通知，文件与 DNS 走线程池；close 单列阶段是要等在途请求结束。poll 超时由最近定时器与是否有 check/idle 任务共同决定。

「基础：画 uv_run 流程图」要验证的是：按六个阶段画出 uv_run 一轮，并标出 poll 超时由哪些因素决定。动手时把 「标注最近定时器」、「标注是否有 check 任务」 作为观察点。能解释超时计算，才算读懂 poll 阶段。

把线程池与探针连起来：探活不依赖线程池 API，避免共享排队拖垮健康检查。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 把 libuv 当成线程池 | 它主要是事件循环，线程池只是补位 | 区分 uv__io_poll 与 threadpool |
| 以为所有 IO 都走线程池 | socket 用就绪通知 | 按 API 类型分别判断 |
| 忽略 closing handles 阶段 | 无法解释 close 回调的时机 | 把它纳入循环图 |


## 把 readFile 一路写到 uv_fs_read

「网络 socket 的就绪通知主要由？」的正确答案是「epoll/kqueue/IOCP 等内核机制」：这是 IO 密集场景能撑住大量连接的原因。

把源码视角落到验证：沿 lib/fs.js → `internalBinding('fs')` → src/node_file.cc → uv_fs_read 画调用链；再用 `getActiveResourcesInfo()` 列出活跃资源类型。前者说明分层，后者说明生命周期。

「进阶：跟踪一次 readFile」要验证的是：从 `fs.readFile` 的 JS 封装一路写到 uv_fs_t 提交与回调回主线程，标出每一步所在层。动手时把 「对照 lib/fs.js 与 src/node_file.cc」、「标出线程池队列」 作为观察点。把调用链画出来，第 029 讲的结论就有了源码落点。

<Exercise title='基础：画 uv_run 流程图' task='按六个阶段画出 uv_run 一轮，并标出 poll 超时由哪些因素决定。' :hints='["标注最近定时器","标注是否有 check 任务"]' solution='// timeout = min(nextTimer, hasIdle ? 0 : Infinity)' explain='能解释超时计算，才算读懂 poll 阶段。' />

<Exercise title='进阶：跟踪一次 readFile' task='从 fs.readFile 的 JS 封装一路写到 uv_fs_t 提交与回调回主线程，标出每一步所在层。' :hints='["对照 lib/fs.js 与 src/node_file.cc","标出线程池队列"]' solution='// JS -&gt; binding -&gt; uv_fs_read -&gt; threadpool -&gt; loop' explain='把调用链画出来，第 029 讲的结论就有了源码落点。' />

<Predict no='120-1' q='uv_fs_t 完成后回调在哪个线程执行 JS？' :options='["线程池工作线程","V8 后台线程","回到主线程的 JS 回调","DNS 线程"]' answer='2' output='回到主线程的 JS 回调' explain='线程池只做阻塞操作，结果被放回事件循环由主线程消费。' />

<FillBlank no='120-2' tpl='uv___()  // libuv 事件循环的一轮入口' :answers='["run"]' hint='驱动所有阶段的主函数。' explain='它循环到没有引用中的活跃句柄与请求为止，进程才退出。' />

<Quiz no='120-3' q='网络 socket 的就绪通知主要由？' :options='["线程池","DNS","V8 微任务","epoll/kqueue/IOCP 等内核机制"]' answer='3' explain='这是 IO 密集场景能撑住大量连接的原因。' />

<Quiz no='120-4' q='uv_run 里唯一可能阻塞等待新事件的是？' :options='["poll 阶段","timers","check 阶段","close 阶段"]' answer='0' explain='队列为空且没有迫切换阶段的任务时，会在 poll 等待。' />


## 循环空了且无引用句柄，进程才退出

填空处要补的是 `run`。驱动所有阶段的主函数。它循环到没有引用中的活跃句柄与请求为止，进程才退出。

循环源码读完，下一讲把视角抬到 V8 Isolate 与嵌入模型。

收束时把这一讲与第 51 讲生命周期、第 119 讲源码结构连起来：阶段、句柄、请求三者构成完整循环模型。

<KnowledgeCard title='第 120 讲 · 一页纸速记' :points='["uv_run 六阶段与 Node 事件循环一一对应","socket 走内核就绪通知，文件/DNS 走线程池","uv_handle_t 长期、uv_req_t 单次，close 单列阶段","poll 超时由最近定时器与是否有 check/idle 任务决定"]' :pitfalls='["把 libuv 当成线程池","以为所有 IO 都走线程池","忽略 closing handles 阶段"]' summary='循环源码读完，下一讲把视角抬到 V8 Isolate 与嵌入模型。' />


<CheckList id='LESSON-120' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「uv_run 六阶段与 Node 事件循环一一对应」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/120-libuv-source.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：画 uv_run 流程图」：按六个阶段画出 uv_run 一轮，并标出 poll 超时由哪些因素决定。","遇到「把 libuv 当成线程池」时，能说出原因并给出修正：区分 uv__io_poll 与 threadpool"]' />

---

配套示例：`examples/lessons/120-libuv-source.mjs`，运行 `node examples/lessons/120-libuv-source.mjs` 即可复现本讲主示例。

[上一讲](/advanced/node-source) · [返回课程总目录](/guide/curriculum) · [下一讲](/advanced/v8-embed)
