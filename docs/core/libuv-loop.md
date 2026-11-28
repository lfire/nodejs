---
title: 第 050 讲 libuv 源码视角：句柄、请求与循环
description: 能把 Node 的异步 API 映射到 uv_handle 与 uv_req；V8、内存与 libuv 底层 · 高阶 · 约 60 分钟
---

# 第 050 讲 · libuv 源码视角：句柄、请求与循环

Node 标准库之下是 libuv：它用 uv_handle_t 表示长期存在的资源、uv_req_t 表示一次异步请求，uv_run 驱动整个循环。理解这两个结构，就能解释「为什么进程不退出」「为什么某个回调没触发」「为什么文件 IO 要线程池」。

<StageHeader stage='V8、内存与 libuv 底层' level='高阶' time='60 分钟' goal='能把 Node 的异步 API 映射到 uv_handle 与 uv_req' prereq='第 029 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/050-libuv-loop.mjs`，在仓库根目录执行 `node examples/lessons/050-libuv-loop.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 60 分钟，建议 18 分钟读讲义、30 分钟跑与改示例、12 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## Node 的六阶段来自 uv_run

一个已建立但空闲的 TCP 连接为什么能阻止进程退出，而一个已完成的 `fs.readFile` 不能？为什么 close 一个句柄时还要等 close 回调？

uv_run 的一轮依次更新时间、跑到期定时器、处理 pending 与 idle/prepare、进入 uv__io_poll 等待 IO 就绪、执行 check（对应 setImmediate）、最后处理 closing handles。Node 的六阶段概念就是这段代码的映射。

**uv_run 的循环体**

每轮更新时间、执行到期定时器、处理 pending 与 idle/prepare、进入 poll 等待 IO、执行 check、处理 close 回调。close 不是立即释放：先把句柄标记为 closing，等所有在途请求结束后才在 close callbacks 阶段真正回收。

Node 的「异步资源」概念直接映射 libuv 的这两个结构，async_hooks 追踪的也是它们的创建与销毁。close 之所以异步，是因为一个句柄上可能还挂着未完成的写请求；马上释放内存会让这些请求访问已回收对象。

**句柄与请求**

| 结构 | 生命周期 | 例子 |
| --- | --- | --- |
| uv_handle_t | 长期，可 ref/unref | TCP 句柄、定时器、信号 |
| uv_req_t | 一次操作，完成即销毁 | uv_fs_t、uv_write_t、uv_connect_t |
| close 回调 | 在途请求结束后触发 | `socket.close` / `handle.close` |


## uv_handle_t 与 uv_req_t 的生命周期

「句柄与请求」按「结构」划分：uv_handle_t 对应 长期，可 ref/unref；uv_req_t 对应 一次操作，完成即销毁；close 回调 对应 在途请求结束后触发。最后一列「例子」依次是 TCP 句柄、定时器、信号；uv_fs_t、uv_write_t、uv_connect_t；`socket.close` / `handle.close`。

uv_handle_t 表示长期资源（TCP 句柄、定时器、信号、async、fs_event），有 ref 计数；uv_req_t 表示一次操作（uv_fs_t、uv_write_t、uv_connect_t），完成后即销毁。只有引用中的活跃句柄参与进程退出判定。

填空处要补的是 `getActiveResourcesInfo`。查看当前进程里活跃异步资源的类型。它是排查「进程为什么不退出」最直接的入口，虽然不暴露全部内部句柄。

「uv_handle_t 与 uv_req_t 的区别是？」的正确答案是「句柄长期存在，请求代表一次操作」：引用计数与退出判定主要看被引用的活跃句柄。


## 长期资源与一次操作

**句柄与请求**

句柄代表长期资源（监听套接字、定时器、TTY、信号、异步 DNS），有引用计数；请求代表一次短操作（读写、连接、fs 任务），完成后即销毁。libuv 循环每轮统计「活跃且被引用的句柄与请求」，为零才退出。

「把请求当句柄长期持有」的根因：请求完成后即失效。需要长期资源就显式创建句柄。

「以为 `close()` 立即释放资源」的根因：close 回调才代表真正回收。把收尾逻辑放进 close 回调。

本讲的核心结论：libuv 用 uv_handle_t 表示长期资源、uv_req_t 表示一次操作；进程退出判据是「没有引用中的活跃句柄与请求」；close 回调才代表真正回收，用于收尾；unref 让句柄不参与退出判定，但资源仍然存在。


## close 回调为什么单列一阶段

「close 回调为什么是异步的？」的正确答案是「要等句柄上的在途请求全部结束」：提前释放会让未完成请求访问已回收资源。

close 单列一个阶段是因为句柄上可能还有在途请求：先标记为 closing，等请求结束后才在 close callbacks 阶段真正回收。马上释放内存会让未完成请求访问已回收对象，这正是 close 回调是异步的原因。

poll 的超时由最近定时器与是否有 check/idle 任务决定；close 回调单列一阶段是因为要等句柄上的在途请求全部完成。理解这些就能解释「服务空闲时 CPU 为零却仍活着」。

验证句柄类型：用 `getActiveResourcesInfo()` 观察 server、timer、fs watcher 对应的资源名，再逐个 close 看活跃列表如何缩短。

动手验证时，「基础：让进程退出」对应的是：写一个含监听套接字与定时器却不退出的脚本，逐步 unref/close 直到能自然退出。


## socket 用就绪通知，文件用线程池

每轮先更新时间、跑到期定时器、处理 pending 与 idle/prepare、进 uv__io_poll 等待 IO、执行 check、最后处理 closing handles。网络 socket 用 epoll/kqueue/IOCP 就绪通知，文件等无法高效轮询的操作封装成 uv_fs_t 提交线程池。

socket 走内核就绪通知（epoll/kqueue/IOCP），文件、DNS、部分 crypto 与 zlib 封装成请求提交线程池，完成后把结果放回循环由主线程回调消费。这条分工解释了「网络 IO 与文件 IO 为何成本模型不同」。

「忘记 unref 守护定时器」的根因：进程永不退出。unref 或退出流程里 clear。

把线程池与就绪探针连起来：探活路径不依赖线程池 API，避免共享排队把健康检查拖垮。

动手验证时，「进阶：观察 close 时机」对应的是：给一个有在途写请求的 socket 调 close，在 close 回调里打印时间戳，说明为什么不是同步完成。

**用进程 API 观察活跃句柄**

```js
import { getActiveResourcesInfo } from 'node:process'
import { createServer } from 'node:net'

console.log('启动时的活跃资源:', getActiveResourcesInfo())

const server = createServer(() => {})
await new Promise(r => server.listen(0, '127.0.0.1', r))
console.log('监听后:', getActiveResourcesInfo().join(',') || '(内部句柄不全部暴露)')

const timer = setInterval(() => {}, 1000)
console.log('加定时器后:', getActiveResourcesInfo().includes('Timeout'))

timer.unref()
server.close(() => console.log('server 已关闭'))
console.log('unref + close 之后进程可以自然退出')
```

<OutputBox title='用进程 API 观察活跃句柄 · 运行结果' output='启动时的活跃资源: &lt;…&gt;\n监听后: &lt;…&gt;\n加定时器后: true\nunref + close 之后进程可以自然退出\nserver 已关闭' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## poll 超时由谁决定

「基础：让进程退出」要验证的是：写一个含监听套接字与定时器却不退出的脚本，逐步 unref/close 直到能自然退出。动手时把 「每次改一处观察」、「记录 getActiveResourcesInfo」 作为观察点。把「活跃句柄」与「代码是否执行完」分开看，是这一讲的核心。

把 uv_run 与前面输出顺序题连起来：poll 超时、check 阶段、close 回调的位置都能在源码里找到对应函数。


## 把 readFile 的调用链一路画到底

把源码视角落到验证：选 `node:fs`，沿 lib/fs.js → `internalBinding('fs')` → src/node_file.cc → uv_fs_read 画一条调用链；再用 `getActiveResourcesInfo()` 观察句柄类型。前者说明分层，后者说明生命周期。

关于「一个已 unref 的定时器会阻止进程退出吗？」，先自己给出判断再往下看：unref 把它从活跃引用计数里摘掉，但进程存活期间它仍会触发。

「进阶：观察 close 时机」要验证的是：给一个有在途写请求的 socket 调 close，在 close 回调里打印时间戳，说明为什么不是同步完成。动手时把 「写入大块数据制造在途请求」、「对比 close 调用与回调」 作为观察点。close 回调发生在所有在途请求结束之后。

关于「句柄与请求」：句柄代表长期资源（监听套接字、定时器、TTY、信号、异步 DNS），有引用计数；请求代表一次短操作（读写、连接、fs 任务），完成后即销毁。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 以为 `close()` 立即释放资源 | close 回调才代表真正回收 | 把收尾逻辑放进 close 回调 |
| 忘记 unref 守护定时器 | 进程永不退出 | unref 或退出流程里 clear |
| 把请求当句柄长期持有 | 请求完成后即失效 | 需要长期资源就显式创建句柄 |

<Exercise title='基础：让进程退出' task='写一个含监听套接字与定时器却不退出的脚本，逐步 unref/close 直到能自然退出。' :hints='["每次改一处观察","记录 getActiveResourcesInfo"]' solution='server.close(); timer.unref()' explain='把「活跃句柄」与「代码是否执行完」分开看，是这一讲的核心。' />

<Exercise title='进阶：观察 close 时机' task='给一个有在途写请求的 socket 调 close，在 close 回调里打印时间戳，说明为什么不是同步完成。' :hints='["写入大块数据制造在途请求","对比 close 调用与回调"]' solution='socket.write(Buffer.alloc(1e6))\nsocket.end(() =&gt; console.log(&#39;end&#39;))\nsocket.on(&#39;close&#39;, () =&gt; console.log(&#39;closed&#39;))' explain='close 回调发生在所有在途请求结束之后。' />

<Predict no='050-1' q='一个已 unref 的定时器会阻止进程退出吗？' :options='["不会","会","只在 Windows 会","取决于间隔"]' answer='0' output='不会' explain='unref 把它从活跃引用计数里摘掉，但进程存活期间它仍会触发。' />

<FillBlank no='050-2' tpl='import { ___ } from &#39;node:process&#39;\nconsole.log(getActiveResourcesInfo())' :answers='["getActiveResourcesInfo"]' hint='查看当前进程里活跃异步资源的类型。' explain='它是排查「进程为什么不退出」最直接的入口，虽然不暴露全部内部句柄。' />

<Quiz no='050-3' q='uv_handle_t 与 uv_req_t 的区别是？' :options='["都在堆外","句柄长期存在，请求代表一次操作","没有区别","请求只用于网络"]' answer='1' explain='引用计数与退出判定主要看被引用的活跃句柄。' />

<Quiz no='050-4' q='close 回调为什么是异步的？' :options='["为了排队好看","Node 故意延迟","要等句柄上的在途请求全部结束","取决于 GC"]' answer='2' explain='提前释放会让未完成请求访问已回收资源。' />


## 所有前面讲过的现象都能在源码里定位

Node 的事件循环六阶段不是抽象概念，而是 libuv 的 uv_run 里一段一段真实的函数。把两者对上，前面的现象都能在源码里找到落点。

句柄与循环对上之后，下一讲把 N-API 与 WASM 插件的边界补齐，L5 就收束了。

收束时把这一讲与第 119 讲源码结构、第 16 讲分层连起来：源码是分层图的证据，分层图是读源码的地图。

<KnowledgeCard title='第 050 讲 · 一页纸速记' :points='["libuv 用 uv_handle_t 表示长期资源、uv_req_t 表示一次操作","进程退出判据是「没有引用中的活跃句柄与请求」","close 回调才代表真正回收，用于收尾","unref 让句柄不参与退出判定，但资源仍然存在"]' :pitfalls='["以为 close() 立即释放资源","忘记 unref 守护定时器","把请求当句柄长期持有"]' summary='句柄与循环对上之后，下一讲把 N-API 与 WASM 插件的边界补齐，L5 就收束了。' />


<CheckList id='LESSON-050' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「libuv 用 uv_handle_t 表示长期资源、uv_req_t 表示一次操作」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/050-libuv-loop.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：让进程退出」：写一个含监听套接字与定时器却不退出的脚本，逐步 unref/close 直到能自然退出。","遇到「以为 close() 立即释放资源」时，能说出原因并给出修正：把收尾逻辑放进 close 回调"]' />

---

配套示例：`examples/lessons/050-libuv-loop.mjs`，运行 `node examples/lessons/050-libuv-loop.mjs` 即可复现本讲主示例。

[上一讲](/core/heap-snapshot) · [返回课程总目录](/guide/curriculum) · [下一讲](/core/handles)
