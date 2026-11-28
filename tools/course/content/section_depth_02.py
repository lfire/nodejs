# -*- coding: utf-8 -*-
"""第 023–044 讲逐章内容纵深。"""

D = {}

D[23] = [
 "Buffer 是 Uint8Array 的子类，但内存由 Node 在 V8 堆外分配并池化：小于约 8KB 的 Buffer 从预分配的 Slab 里切分，大块直接向系统申请。因此 Buffer.alloc 与 Buffer.from 的成本不同，且 subarray 视图会让整块 Slab 保持可达——这既是性能设计，也是内存隐患。",
 "Node 内建编码的语义要分清：utf8 变长、latin1（binary）每字节对应一个码点可无损保存任意字节、base64 把 3 字节编成 4 字符适合文本协议、hex 每字节 2 字符常用于校验和。用 utf8 存任意二进制会把非法序列替换成 U+FFFD，且不可逆。",
 "utf8 一个汉字通常 3 字节，按字节截断到一半就解出替换字符。StringDecoder 的做法是把末尾不完整的多字节序列暂存，等下一块到来再拼；流式解码必须用它，而不是对每块直接 toString('utf8')。readline 的 crlfDelay 处理的是另一类跨 chunk 边界（CRLF）。",
 "subarray/slice 返回共享底层内存的视图，修改会互相影响；Buffer.from(buf) 才产生独立副本。判断是否需要副本看生命周期：要长期持有一小段、或要把数据交给异步任务，就显式复制；只在本轮解析中临时读，用视图更省一次分配。",
 "工程上还有两点：Buffer.concat 会把所有片段复制进新缓冲，大文件场景应改流式；TypedArray 的字节序（DataView 的 getUint32BE 等）在网络协议里必须显式指定，不能依赖平台默认。字符集与字节序问题都不会报错，只会静默给出错误数据。",
]
D[24] = [
 "fs 的三种形态按阻塞性区分：*Sync 直接在主线程执行，只适合启动期读小配置；回调与 Promise API 提交 libuv 线程池，适合运行时；createReadStream 走流，适合大文件。FileHandle 是 fs.promises.open 返回的显式句柄，必须用 finally close，否则进程不退出。",
 "原子写的完整顺序是写同目录临时文件、handle.sync() 刷盘、fsync 目录（严格场景）、rename 覆盖。同目录保证 rename 在同一文件系统内是原子操作；跨挂载点会退化成复制加删除，原子性消失。失败路径要 unlink 临时文件，否则目录会积累垃圾。",
 "fs.watch 依赖平台事件：macOS 用 FSEvents、Linux 用 inotify、Windows 用 ReadDirectoryChangesW，事件可能重复、合并或丢失。编辑器保存常先写临时文件再 rename，一次保存会触发多次事件。生产里用「监听 + 去抖 + 重新读取内容校验」，而不是直接信任事件流。",
 "路径处理有两个常见坑：path.join 只做拼接不校验越界，用户传入 ../ 可能逃出根目录，必须 resolve 后校验前缀；Windows 的大小写与分隔符差异要用 path 模块而不是手写字符串切片。fs.realpath 还能处理符号链接带来的路径绕过。",
 "把原子写封装成 writeJsonAtomic 时应覆盖四条：临时文件命名唯一（避免并发互相覆盖）、finally 关句柄、catch 清理临时文件、rename 成功后再返回。再写一个崩溃注入测试（在 sync 后、rename 前杀进程），验证目标文件要么旧要么新，不会出现半截 JSON。",
]
D[25] = [
 "CLI 的分层不按功能数量而按可测试性：bin/cli.mjs 解析 argv 与决定退出码，args.mjs 做纯参数解析，prompt.mjs 负责交互补缺，core.mjs 放业务逻辑。core 不引用 process，才能被 node:test 直接 import 测试，不必启动子进程。",
 "退出码是有语义的接口：0 成功、1 运行时失败、2 用法错误，写 stderr 的是诊断信息、写 stdout 的是结果，方便管道与 CI 消费。用 process.exitCode 而不是 process.exit()，让事件循环有机会排空未完成的异步写日志与连接。",
 "大文件处理必须用 createReadStream 配 readline 的 for await，内存只与单行长度相关。统计用累加器而不是把行存进数组，写报告走临时文件加 rename。任何一层 collect 成数组，都会让「能处理任意大小文件」这个承诺失效。",
 "参数设计要兼顾人与自动化：--help 输出完整用法与示例，--yes 跳过所有问答使用默认值，缺必填参数时给明确提示而不是抛栈。问答是补缺而不是替代参数，脚本场景必须能完全非交互运行。",
 "发布闭环的验证分两步：npm publish --dry-run 确认 bin 与 src 都在清单里，npm link 之后换到另一个目录执行命令，验证 PATH 与 shebang 真的生效。这两步分别覆盖「包内容正确」与「安装后可运行」，缺一都可能在线上才发现。",
]
D[26] = [
 "六个阶段的顺序是 timers → pending callbacks → idle/prepare → poll → check → close callbacks。timers 执行到期的 setTimeout/setInterval；pending 处理上一轮延后的系统回调；poll 取就绪 IO 并可能阻塞等待；check 执行 setImmediate；close 处理关闭事件。每个阶段之后都会排空微任务队列。",
 "poll 阶段是否等待由两个因素决定：最近的定时器还有多久到期，以及是否存在 setImmediate/check 任务。队列为空且有 check 任务时，循环结束等待进入 check；有定时器快到期就回到 timers；都没有则阻塞在 poll 直到新事件到来。这解释了空闲服务 CPU 为零却仍存活。",
 "顶层调用 setTimeout(0) 与 setImmediate 的顺序不确定，受进程启动耗时与系统时钟粒度影响；但在 IO 回调里二者同时注册时，setImmediate 一定先执行，因为当前就在 poll 阶段，之后必到 check，再下一轮才回 timers。",
 "长任务的影响是整个阶段被占住：一个同步回调跑 100ms，后续阶段的所有回调都推迟 100ms。这不是「某个请求慢」，而是全局调度延迟。排查时看 monitorEventLoopDelay 的 P99，比看单接口耗时更能反映问题范围。",
 "把阶段顺序做成可复现实验：在同一个 tick 里注册 timer、microtask、nextTick、IO 回调、immediate 与 close 事件，逐行写出预期输出再运行。再把注册位置从顶层移到 fs.readFile 回调里，对比顺序变化，比死记六阶段更牢。",
]
D[27] = [
 "Node 有两套高优先级队列：在同一个宏任务回调内，nextTickQueue 在当前操作结束后最先排空，microTaskQueue 紧随其后，之后才进入下一个事件循环阶段。process.nextTick 的命名容易误解——它执行得比 Promise 微任务更早，且插在当前操作尾部而不是「下一轮」。注意 ESM 模块顶层求值本身就在一个微任务里，此时 nextTick 要等当前微任务结束，Promise.then 反而先打印；把注册放进 setImmediate 回调即可观察到标准的 nextTick 优先顺序。",
 "递归 nextTick 或 queueMicrotask 会让新任务在同一轮里继续排空，循环永远前进不到 poll，定时器与 IO 回调全部饿死。这类故障表现为进程 CPU 打满但请求完全无响应，日志里看不到报错，只能靠事件循环延迟指标发现。",
 "setImmediate 是让出当前轮的标准手段：每批处理固定数量的任务后 await 一个 setImmediate，让 poll 与 timers 有机会推进。分批大小要按任务耗时调，太小切换开销占比高，太大仍会占住阶段。",
 "nextTick 的设计初衷是让 API 在构造后、事件触发前完成回调注册（例如 EventEmitter 在构造后立即 emit），新代码多数场景应优先 queueMicrotask。ALS 与 async_hooks 都建立在异步资源追踪之上，钩子用得多时 nextTick 的调度顺序也会影响可观测数据。",
 "验证优先级有个稳妥实验：注册 nextTick、Promise.then、queueMicrotask、setTimeout(0)、setImmediate 各一个，观察输出；再写一个有上限的递归微任务循环（比如 100 万次），观察定时器是否被推迟到循环结束。两个实验分别说明顺序与饥饿。",
]
D[28] = [
 "定时器在 libuv 里按到期时间组织成最小堆，timers 阶段只取出已到期的那批。setTimeout 的 delay 是「最早检查时间」而非精确延迟：还要加上系统时钟粒度、主线程被占住的时间与阶段调度开销，因此实际等待只会大于等于声明值。",
 "setInterval 按固定周期注册回调，但回调本身耗时会让后续触发推迟甚至合并；Node 不会为错过的时间片补跑多次。递归 setTimeout 按实际结束时间排下一次，能避免堆积，代价是要自己处理错误、取消与漂移校正。",
 "Timeout 对象同时具备 ref()/unref()、hasRef() 与 refresh()。unref 把定时器从活跃引用计数里摘掉，进程不会因为它而不退出，但它在进程存活期间仍会触发；clearTimeout 才是真正取消。守护任务常用 unref，关键任务必须保持 ref。",
 "Node 20 的 timers/promises 提供可 await 的 setTimeout 并支持 { signal }，取消时以 AbortError 拒绝。配合 AbortSignal.timeout 与 AbortSignal.any，可以把「超时」「用户取消」「服务关闭」合并成同一个协作式协议，而不是层层包 race。",
 "把定时器知识落到验证：用 performance.now() 测 sleep(30) 的实际耗时；再制造一次忙等 100ms，看定时器被推迟多少；最后给定时任务加 SIGTERM 取消路径，确认没有残留句柄拖住进程退出。三项分别对应精度、调度与生命周期。",
]
D[29] = [
 "libuv 线程池默认 4 条，环境变量 UV_THREADPOOL_SIZE 必须在进程启动前设置，运行中修改无效。提交到池里的典型任务包括 fs 多数异步操作、dns.lookup、crypto.pbkdf2/scrypt、部分 zlib 方法；每个任务完成后把结果放回事件循环，由主线程消费 JS 回调。",
 "网络 socket 不需要线程池，是因为 epoll/kqueue/IOCP 能直接告知「哪个 fd 就绪」；而文件系统在多数平台上没有等价的高效就绪通知，只能用线程把阻塞的 read 包装成异步。这个区别决定了「IO 密集」在不同 API 上的成本模型并不相同。",
 "线程池解决的是响应性，不是算力上限：N 个 CPU 密集任务在 4 条线程上仍是排队执行，只是主线程不被卡住。池过大反而增加上下文切换与内存占用；CPU 密集扩展应靠 worker_threads 或多进程，把任务真正分散到多核。",
 "池满的表现常被误判成网络故障：文件读写、DNS 解析、加密运算一起变慢，健康检查可能超时。诊断用 UV_THREADPOOL_SIZE=1/4/8 跑同一段压测，若总耗时随池大小明显变化且事件循环延迟同步升高，就能确认瓶颈在线程池排队。",
 "工程上还有两招：把不依赖线程池的关键路径（如就绪探针）与共享池任务隔离；给文件与 DNS 操作设并发上限，避免一次批量任务把池占满。这两点在高并发服务里比调大池更稳。",
]
D[30] = [
 "Promise Resolution Procedure 规定 resolve 收到带 then 方法的对象时要异步调用它并防重入，还要处理 thenable 自我保护与循环引用。于是第三方 thenable 可能永远不 settle，await 它就永远挂住——任何外部来源的异步值都应该有超时兜底。",
 "四种组合器的差别在失败与等待：all 任一失败即拒绝但其余任务继续；allSettled 永远等全部结束并给出 status/value/reason；race 取第一个 settled，被放弃的任务仍在跑；any 忽略失败直到全部失败才抛 AggregateError，并带 errors 数组。",
 "race 实现的超时只是「不再等待」，不是「取消」。如果原任务是写库或扣款，超时后它仍可能完成并产生副作用。真正的取消要把 AbortSignal 一路透传到 fetch、定时器、数据库驱动与业务循环，让任务在检查点自行停止。",
 "unhandledRejection 在某轮循环结束仍无处理器时才判定，所以晚一拍挂 catch 有时能消除告警，但依赖这个时序很脆弱。生产里创建 Promise 时就挂 catch，或立即 await；进程级兜底只做记录与优雅退出，不做状态恢复。",
 "把组合语义做成用例很有价值：构造三个任务（成功、失败、慢），分别跑 all/allSettled/race/any，记录结果与耗时；再给 race 的慢任务加一个 AbortSignal，验证超时后它确实停止。前者考语义，后者考取消是否真的落地。",
]
D[31] = [
 "异步错误的传播要看它从哪个栈来：await 能把 rejection 带回当前 async 函数交给 catch；回调式 API 的抛错发生在另一个调用栈；EventEmitter 的 error 事件是一条独立通道；定时器回调里的异常则直接落到进程级兜底。混用四类通道最容易吞错。",
 "包装回调成 Promise 时，错误分支必须 return，否则 reject 之后的代码仍会执行并可能产生二次副作用；executor 内部还要 try/catch 包住回调调用，把同步抛错转成 reject。这两行是手写 promisify 最常见的漏项。",
 "EventEmitter 对没有 error 监听器的 emit('error') 直接抛未捕获异常，是刻意的安全默认，迫使调用方显式处理。events.once 与 { signal } 选项能自动解绑监听器，避免错误监听器堆积成 MaxListenersExceededWarning。",
 "进程级兜底的动作顺序固定：结构化日志（带 err.code 与 cause 链）、就绪探针置失败停止接流、排空在途连接、非零码退出，由守护进程重启。不要在兜底里重试或恢复业务状态，进程状态已经不可信。",
 "验证错误边界可以做三组对照：await 一个 rejection 看是否被 catch 接住；在 setTimeout 回调里抛错看外层 try/catch 是否无效；给 emitter 补/不补 error 监听器看进程行为差异。三组跑完，四类通道的边界就清楚了。",
]
D[32] = [
 "AsyncLocalStorage 基于 async_hooks 的异步资源树：run() 建立一段作用域，内部创建的所有异步资源都继承同一份 store。await 之后的续体、Promise 回调、定时器都能读回上下文，而不同请求之间互不干扰——这是它优于模块级全局变量的地方。",
 "ALS 的开销来自每个异步资源的 init/before 钩子，热路径上不应无意义嵌套。enterWith 会修改当前执行上下文而非建立明确作用域，容易造成作用域外泄漏；优先用 run() 或 asyncResource.runInAsyncScope，让作用域边界清晰可见。",
 "跨 worker_threads、child_process 与外部服务时 ALS 不会自动传播，因为那是全新的异步资源树或进程。必须把 traceId 显式放进 workerData、IPC 消息头或 HTTP 头，消费端再用 run() 重建作用域——这正是分布式追踪的起点。",
 "把 traceId 注入放在请求入口（中间件或网关层），logger 内部直接 als.getStore() 读取，业务函数签名就不需要层层传 context。日志、指标与追踪共享同一个 id，才能在故障排查时把三条数据串成一条链路。",
 "验证上下文隔离有个直观实验：并发跑两个带不同 traceId 的异步流程，每个都跨 await、微任务与定时器打印 store；再故意用全局变量做对照，观察并发下串值。差异能说明为什么 ALS 是请求级上下文的标准做法。",
]
D[33] = [
 "并发控制的本质是把无限的请求意愿映射成有限的在途数量，而这个上限必须与下游容量匹配：连接池大小、文件描述符上限、目标 QPS。分批 Promise.all 实现简单，但每批会被最慢的一个任务拖住；并发池让 worker 持续取任务，吞吐更平稳。",
 "结果顺序是容易被忽略的正确性问题：并发完成顺序与提交顺序无关，必须按下标写回预分配数组，而不是 push。并发池实现里用原子自增的游标分配任务索引，每个 worker 循环取下一个，既不重复也不遗漏。",
 "重试策略要同时满足四点：只对可重试错误重试、指数退避、加随机抖动、设次数与总时长双预算。抖动避免大量客户端在同一毫秒齐步重发形成惊群；总预算防止层层包装的调用各自重试形成乘法效应。",
 "所有重试都要配幂等键，否则重复请求会产生重复副作用。工程上把幂等键放在请求头或消息里，服务端持久化首次结果与状态，靠唯一索引兜住并发；只靠应用层「先查一次」挡不住竞态。",
 "验证并发上限可以用一个计数器：在任务开始/结束时更新 active 并记录 peak，跑 mapLimit(items, 2) 观察 peak 恒为 2；再对比同样的任务用一次性 Promise.all 时 active 陡增。数字比口号更能说明为什么要限流。",
]
D[34] = [
 "AbortController/AbortSignal 提供的是协作式取消：abort() 只把 signal.aborted 置真并派发 abort 事件，任务必须自己检查并停止。JS 没有从外部强制终止一段同步 CPU 循环的机制，所以长循环要周期性调用 throwIfAborted() 设置检查点。",
 "AbortSignal.timeout(ms) 生成到时自动 abort 的信号；AbortSignal.any([...]) 把「用户取消」「服务关闭」「单次超时」合并成一个，reason 还能区分取消来源，便于日志分类。fetch、timers/promises、部分流与数据库驱动都接受 signal。",
 "协作式取消的四个落点是 fetch/HTTP 客户端、定时器与睡眠、流式读取（要 destroy）、业务循环（检查点）。漏掉任何一个，取消都会退化成「不再等待」而不是「真正停手」，残留的写操作还可能造成副作用。",
 "finally 里统一释放资源：临时文件、打开的连接、订阅与定时器。abort 之后要清理在途 Map 里的记录，否则会形成另一类内存泄漏。取消与错误要分开统计，指标才能反映真实状态。",
 "验证取消是否落地，可以在超时后观察原任务的副作用计数是否还增长；再给一个同步长循环加/不加 throwIfAborted 对比响应时间。前者验证「停止」，后者验证「检查点密度决定取消延迟」。",
]
D[35] = [
 "调度器的核心不变量是在途数量不超上限。队列、在途 Map、固定数量 worker 与预分配结果数组构成状态；取消与重试都必须围绕这个不变量设计——重试会延长在途时间，取消要防止队列继续被消费，否则上限会被间接突破。",
 "任务可重放且幂等是崩溃恢复的前提：worker 异常退出时主进程把它的在途任务重新入队，若任务依赖 worker 本地状态或有副作用且无幂等键，重放就会出错。重启限频同样重要，否则崩溃循环会打满 CPU 与日志。",
 "平滑关闭的顺序是先停接新任务、等在途清空、再给 worker 发 shutdown 并等待退出，最后主进程退出。把 SIGTERM 与 in-flight 处理写进同一条流程，才能避免「进程退了但任务结果丢了」。",
 "指标要分三类统计：成功、失败、取消，外加重试次数。把 cancelled 与 failed 混在一起会让故障率失真；把重试次数单独打点，才能看出下游是否正在退化。",
 "压测这个调度器要覆盖三个变体：并发上限下的峰值在途数、注入崩溃后的结果完整性、中途 abort 后队列是否停止消费。三项分别验证容量、恢复与取消语义。",
]
D[36] = [
 "四种流按能力划分：Readable 被读取、Writable 被写入、Duplex 两者兼有、Transform 在读写之间做转换。net.Socket 是 Duplex，zlib.createGzip 是 Transform，fs.createReadStream 是 Readable，http.ServerResponse 是 Writable。类型决定它支持哪些事件与方法。",
 "两种消费模式要分清：流动模式由 data 事件主动推送，暂停模式由 read() 或 for await 主动拉取。添加 data 监听会把流切到流动模式，之后再混用 read() 容易丢数据。一条链路只用一种方式，是流编程的基本纪律。",
 "事件契约：Readable 有 data/end/readable/error，Writable 有 drain/finish/error，Duplex 两边都有。pipe 负责把两者连起来并转发背压，但不转发 error；stream/promises 的 pipeline 会在任一环节出错时销毁整条链路，避免句柄泄漏。",
 "end 只表示数据生产完毕，finish 只表示写入完成，都不等于底层资源已释放。需要时显式 destroy 或 close，并在 close 回调里做收尾。异步迭代器（for await）会在提前 break 时自动 destroy，比手写事件监听更安全。",
 "把四种流串成实验：用 Readable.from 生成数据、Transform 做一次转换、Writable 慢消费，用 pipeline 连接；再在中间注入一次错误，对比 pipe 与 pipeline 的清理行为。两项分别验证类型契约与错误传播。",
]
D[37] = [
 "highWaterMark 是触发写暂停的阈值，不是缓冲区的硬上限。Writable.write() 在缓冲超过水位时返回 false，这是「请暂停生产」的信号，不是错误；收到后停止写入，等 drain 事件再继续。read() 返回 null 只是当前无数据，要等 readable 事件。",
 "pipe 内部监听 data，把 dest.write() 的返回值作为暂停/恢复依据：返回 false 就 src.pause()，dest 触发 drain 再 src.resume()。整条链路因此自动按最慢的一段速度运行，无需中心调度，内存保持有界。",
 "忽略背压信号的后果可以直接量化：写一个不检查返回值的循环，持续记录 writableLength，会看到它单调上涨；加上 await once(dest,'drain') 后，曲线稳定在水位附近。前者就是流式处理里最常见的 OOM 根因。",
 "对象模式的 highWaterMark 按对象个数计，字节模式按字节数计，语义不同。Transform 的 readableHighWaterMark 与 writableHighWaterMark 可以分别设置，处理大小差异大的对象时应分别调，而不是共用一个默认值。",
 "把背压和上层能力连起来：HTTP 上传、SSE、文件复制、压缩、数据库批量导出，本质都是「生产快于消费」。只要有一环忽略 write() 返回值，前面所有环节的流式设计都会失效，所以背压是链路级约束而不是单个 API 的技巧。",
]
D[38] = [
 "_transform(chunk, enc, cb) 收到一段数据，用 this.push(...) 输出零个或多个结果，最后必须调用 cb() 表示这段处理完；cb(err) 表示失败。_flush(cb) 在输入结束前调用，用来输出残留缓冲区（如最后一行没换行的数据）。",
 "chunk 边界由生产者决定，与业务记录边界没有对应关系。逐行解析器必须把不完整的尾段放在实例字段 rest 上，_flush 里再输出；否则最后一条无分隔符的记录会被静默丢掉。有状态转换器的正确性主要在收尾，而不是中间过程。",
 "对象模式下 readableObjectMode/writableObjectMode 要分别声明，chunk 是任意 JS 对象，水位按对象个数计。跨 chunk 的状态（半行、半帧、累计计数）放在实例字段上，而不是闭包局部变量里随用随丢——worker 或管道重启时状态语义会变。",
 "常见错有三类：_transform 忘记 cb 会让流永久挂起；同一段 push 多次却没控制下游背压会造成缓冲膨胀；对象模式与字节模式混用会让下游收到非预期类型。三者都不会立刻报错，排查时只能从「流不动了」倒推。",
 "把 Transform 用到工程里：字段脱敏（对象模式）、逐行解析（rest + _flush）、滑动窗口聚合（实例累加器 + _flush 输出尾批）。三种形态覆盖了大多数自定义流需求，也说明为什么说 Transform 是流里最有价值的一类。",
]
D[39] = [
 "恒定内存的三个条件是流式读取、按记录边界解析、背压感知写出。缺一个都会退化成全量载入：readFile 把整个文件读进 Buffer，split('\\n') 再复制一份数组，统计结果攒数组，写出时一次性 writeFile——每一步都在放大内存。",
 "readline 的 crlfDelay: Infinity 解决 CRLF 跨 chunk：末尾的 \\r 会暂存，等下一块确认是否是 \\r\\n，避免多算一个空行。StringDecoder 解决另一类边界——多字节 utf8 字符被切断。两者处理的是不同层面的「半个单位」，不能互相替代。",
 "超长行是真实威胁：一次 readline 遇到 200MB 的单行，内存照样会被打满。生产级解析器要设单行长度上限、超限截断并计入 overflow 统计，而不是无限拼接。上限把最坏情况变成可预期的常量。",
 "统计用累加器而不是结果数组，转换逐块输出，写入遵守背压。任何一层 collect 成数组（包括把结果 push 进一个「待会一起写」的列表），都会让前面的流式努力作废。",
 "验证内存有界可以采样 process.memoryUsage().rss：对 10 行与 10 万行文件跑同一脚本，两条曲线应处于同一量级；再人为加入一行超长数据，观察上限是否把它拦住。数字比原则更有说服力。",
]
D[40] = [
 "TCP 是字节流：内核按 MSS/MTU 与发送时机决定分段，一次 send 可能被拆成多次 data，几次 send 也可能合并成一次 data。因此「消息边界」必须由应用层协议定义，常见方案有固定长度、分隔符（需要转义）、长度前缀、TLV。",
 "长度前缀帧的解析器是一个有限状态机：不足 4 字节头就等；读满头拿到长度，不足 body 也等；够了就切出一帧交给业务，剩余字节继续下一轮。把「等待更多字节」显式表达成 return 而不是抛错或丢弃，是它能在任意分片下都正确的原因。",
 "长度字段必须有上限（如 1MB），否则一个恶意的 4 字节就能让服务申请巨大内存；超限直接 destroy 连接。还要处理字节序（网络惯例大端 readUInt32BE/writeUInt32BE）与累积缓冲的增长策略，避免 Buffer.concat 无限复制。",
 "分隔符法对文本协议直观（每行一条 JSON），但载荷里出现分隔符就要转义或改用长度前缀；二进制载荷更不适合。固定长度简单但浪费带宽。TLV 在类型字段上可扩展，是很多 RPC 协议的基础。",
 "把协议放到真实 socket 上验证：客户端连发 100 帧并人为把 wire 切成 3 字节 + 剩余字节两次 write，服务端应完整解出 100 帧。真实分片不可预测，协议绝不能假设一次 data 恰好一帧。",
]
D[41] = [
 "UDP 无连接、不重传、不保证顺序，换来 8 字节头部与「一次 send 对应一个数据报」的边界语义。DNS 查询、指标上报、局域网发现适合它；关键业务数据则需要可靠传输或应用层补齐。",
 "按包交付意味着没有粘包半包，但 IP 层分片会放大风险：数据报超过 MTU 后被拆片，任一片丢失整包即废。实际载荷应控制在约 1500 字节以内，尤其在跨公网时。dgram 的 message 事件拿到完整一包或什么都拿不到。",
 "可靠性要应用层自己补：序号、ACK、超时重传、去重、拥塞控制。这正是 QUIC 在 UDP 之上做的一整套工作——把它理解为「在 UDP 上重新实现 TCP 的关键能力且针对队头阻塞做了改进」，比记「QUIC 更快」准确。",
 "服务端要维护连接注册表与心跳，close 时清理定时器；客户端要指数退避重连并避免惊群。UDP 没有连接状态，所谓「会话」完全由应用自己维护，超时与重试策略要显式设计。",
 "验证边界语义：连续 send 三个短消息，接收端应触发三次 message 而非合并成一次；再发一个超大包观察丢包率。前者对比 TCP 粘包，后者说明为什么 MTU 是硬性约束。",
]
D[42] = [
 "IncomingMessage 是 Readable，headers 在头部解析完成后立即可用，body 逐块到达。ServerResponse 是 Writable，writeHead 一旦发出就不能再改头。理解这两条流的生命周期，才能解释为什么 body 解析必须在路由之前、为什么头要在写之前定。",
 "Content-Length 与 Transfer-Encoding: chunked 是 HTTP/1.1 让接收方判断消息边界的两种方式：长度已知用前者，长度未知且多次 write 时 Node 自动选 chunked，以结束块标记完成。HTTP/2 改为基于帧的多路复用，不再需要 chunked，但应用层看到的 req/res 仍是流。",
 "请求体限流要按累计字节，Content-Length 只是客户端声明，chunked 请求甚至没有长度头。超限立即 destroy 并返回 413；只回错误但不停止读取仍会继续消耗带宽与内存。JSON 解析失败返回 400 而不是 500，因为它属于客户端错误。",
 "SSE 用 text/event-stream 保持连接打开，按 id/data/空行格式持续 write，不能 end；客户端靠 Last-Event-ID 续传。Nginx 后要关闭 proxy_buffering，否则事件被攒着不下发。close 事件里清理定时器，避免每个断开连接留下一个活跃句柄。",
 "把原生实现做成对照基线：写路由表、方法分发、404/405、体积上限、统一错误映射，然后为四个接口写黑盒契约测试。后面引入 Express/Koa/Fastify 时跑同一组测试，就能准确说出框架替你承担了哪一段。",
]
D[43] = [
 "zlib 的流接口（createGzip/createGunzip）是 Transform，可直接放进 pipeline，输入一块输出一块，内存与水位相关；同步 API（gzipSync）把整个输入与输出同时放在内存并阻塞主线程，只适合小片段。大响应压缩必须走流。",
 "内容协商要看 Accept-Encoding 与资源类型：文本可压，已经压缩的 JPEG/PNG/WebP 不必再压。设置 Vary: Accept-Encoding 是缓存正确性的前提，否则 CDN 可能把 gzip 版发给不支持解压的客户端。压缩级别与窗口大小会同时影响 CPU 与压缩率。",
 "BOM 是 UTF-8 文件开头的 EF BB BF，直接 JSON.parse 会失败；解析前要剥离。用 TextDecoder('utf-8', { fatal: true }) 能把非法字节变成可定位的失败，而不是静默替换成 U+FFFD——把静默数据损坏改成显式错误，是编码处理的关键原则。",
 "字符集问题的共同点是「不报错」：用 utf8 读 latin1 文件、把任意字节转成字符串、在代码 span 里误转义 HTML 实体，都会产出看似正常但内容已变的结果。无损传输任意字节用 base64/hex 或直接 Buffer。",
 "验证往返正确性：把一段含中文与 BOM 的文本经 gzip/gunzip 后还原，断言字节完全相等；再分别用 utf8 与 latin1 处理 0xff 字节，观察是否可逆。两个实验分别覆盖流式压缩与字符集选择。",
]
D[44] = [
 "一条 ETL 管道把四个正交问题分开：成帧（记录边界）、转换（业务规则）、聚合（状态）、写出（背压与编码）。每段只做一件事，组合起来才既有界又可靠。pipeline 负责把错误与销毁统一到整条链路。",
 "Lines 用 rest 保留跨 chunk 的半行，_flush 输出尾段；Filter 对脏行分流到 dirty 计数并继续，不让一条坏数据毁掉整批；Aggregator 只维护累加器，_flush 里输出不足一批的尾数；最后 gzip + 文件写出遵守背压。",
 "脏数据策略要显式：记录原始行到单独通道、计入指标、继续处理后续记录。终止整批的代价是丢失已处理结果，静默跳过则无法对账。两者之间还有第三种——降级标记后继续，但要让下游知道这批数据不完整。",
 "有界与可复现来自「任何一层都不做全量聚合」：统计用累加器、转换逐块输出、写出按 drain 等待。一旦某层 collect 成数组，峰值内存就与输入总量成正比，前面的流式设计全部作废。",
 "验收要跑真实规模：接 100MB 日志，采样 rss 峰值，确认与文件大小无关；再注入一条超长行与一条脏行，验证上限与分流都生效；最后对比输出行数与输入行数，确认 _flush 没有丢尾段。",
]
