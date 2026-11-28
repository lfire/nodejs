# -*- coding: utf-8 -*-
"""第 021–040 讲分层讲解正文。"""

T = {}

T[21] = {
 "concept": "「我这边能跑」多半不是代码问题，而是依赖树不一致。package.json 里的 ^1.2.3 描述的是范围，锁文件才记录这一次的确定结果。先分清「范围」与「结果」，才能理解为什么换台机器或换个包管理器就出错。",
 "mechanism": "npm 把兼容版本尽量提升到顶层 node_modules，好处是少重复，副作用是幽灵依赖：没声明的包因被别人提升也恰好能解析到。pnpm 用内容寻址仓库加符号链接，默认不暴露未声明的包。锁文件里的 integrity 是内容哈希，保证下载内容未被替换。",
 "practice": "CI 与生产构建只用 npm ci，它会清空 node_modules 并严格按锁文件安装，不一致直接失败。不要靠 --force 绕过 peer 冲突，那只是把运行时风险往后推。把锁文件纳入版本控制并在 PR 里评审它的变化，是供应链安全的第一道闸。",
}
T[22] = {
 "concept": "npm scripts 不只是快捷方式，它有一套确定的执行环境。理解 PATH 注入、pre/post 钩子和参数透传，才能把脚本变成能全局调用的 bin 命令，而不是一堆散落的字符串。",
 "mechanism": "npm 执行脚本时临时把 node_modules/.bin 加进 PATH，并注入 npm_package_* 环境变量，所以局部安装的 CLI 可以直接写名字。pre<name>/post<name> 自动成对触发，prepare 在 install 与 publish 前运行。参数用 -- 与 npm 自己的参数分开。",
 "practice": "跨平台脚本不要依赖 shell 特有语法，改用 Node 脚本或专用工具。bin 入口首行必须有 shebang，且文件要进 files 白名单；prepare 里不宜放重构建，那会拖慢每次本地安装。聚合一条 check 命令让编辑器、钩子与 CI 共用。",
}
T[23] = {
 "concept": "服务端处理的不只是字符串：上传文件、网络帧、图片都是字节。Buffer 是 Node 在 V8 堆外管理这段内存的容器，理解它与编码和视图的关系，才能避免乱码、越界与不必要的拷贝。",
 "mechanism": "Buffer 是 Uint8Array 子类，小对象从预分配池里切分；subarray 返回共享内存的视图，Buffer.from 才产生副本。utf8 是变长编码，按字节截断会把多字节字符切坏，解出替换字符；StringDecoder 会暂存未完成的字节序列等下一块补齐。",
 "practice": "流式分块解码一律用 StringDecoder，不要对每块直接 toString('utf8')。长期持有 subarray 会让整块池内存保持可达，需要独立副本就显式复制。文本协议里承载二进制用 base64 或 hex，utf8 存任意字节会静默损坏数据。",
}
T[24] = {
 "concept": "文件写入最怕的不是写不进去，而是写了一半进程崩了，留下一个不完整的 JSON。原子写解决的正是这件事：先写同目录临时文件、sync 落盘、再 rename 覆盖，读者只会看到旧版或新版。",
 "mechanism": "同步 fs API 阻塞主线程，只适合启动期读小配置；Promise API 走线程池，流适合大文件。FileHandle 提供显式生命周期。rename 的原子性由文件系统保证，但要求同一挂载点，跨分区会退化成拷贝加删除；fsync 确保数据不在页缓存里停留。",
 "practice": "失败路径要删临时文件，否则目录里会积累垃圾。fs.watch 的事件可能重复、丢失或合并，生产里用「监听 + 去抖 + 重新读取校验」而不是直接信任事件。所有句柄和 watcher 都要显式 close，否则进程不会自然退出。",
}
T[25] = {
 "concept": "把模块制式、参数解析、异步错误、原子写与发布清单拼成一个可发布的 CLI 包，价值不在功能，而在它迫使你同时处理工程交付的每个环节。验收点是别人装完能直接运行。",
 "mechanism": "bin/cli.mjs 只管 argv 与退出码，src/core.mjs 放纯逻辑，src/args.mjs 管参数。核心逻辑不依赖 process 才能被单测直接 import；逐行读取用 createReadStream 配 readline，内存只与单行长度相关；写报告用临时文件加 rename。",
 "practice": "参数错误用退出码 2、运行时错误用 1、成功用 0；错误写 stderr，结果写 stdout。异步分支都要 await，顶层 main 用 catch 兜底。配置 bin/files/engines 后用 --dry-run 检查清单，再用 npm link 从另一个目录验证全局执行。",
}
T[26] = {
 "concept": "把事件循环画成一个圈不足以解释输出顺序。真正有用的是六个阶段和阶段之间的边界：每阶段取出什么回调、微任务何时插入、一次 tick 从哪里开始又在哪里结束。",
 "mechanism": "timers 处理到期定时器，pending callbacks 处理延后的系统回调，idle/prepare 内部使用，poll 取就绪 IO 并可能等待，check 执行 setImmediate，close callbacks 处理关闭事件。每个阶段后都会排空微任务队列。poll 是唯一可能停下来等的阶段，是否等待由最近定时器与是否有 check 任务共同决定。",
 "practice": "在 IO 回调里 setImmediate 一定先于下一轮 timers，顶层调用则受启动耗时影响可能相反。setTimeout(0) 是最早检查时间而非精确延迟。长回调会占住整个阶段，把后续所有阶段推迟，所以要拆任务或交给 worker。",
}
T[27] = {
 "concept": "微任务优先级高不代表「越快越好」：一个不断产生微任务的链能把事件循环彻底饿死，定时器与 IO 永远得不到执行。在宏任务回调里还有比 Promise 更早的 nextTick 队列；ESM 顶层求值是微任务，属于例外，本讲会专门拆这个边界。",
 "mechanism": "在同一个宏任务回调内，当前操作结束后先排空 nextTickQueue，再排空 microTaskQueue，然后才进入下一阶段；ESM 模块顶层求值本身是微任务，此时 nextTick 会排到当前微任务之后。nextTick 名字容易误导，它其实在当前操作尾部执行。递归 queueMicrotask 会让新任务在同一轮继续排空，循环无法前进。",
 "practice": "大批量数据处理用 setImmediate 切批，让每轮循环都能推进到 poll。nextTick 主要留给需要在事件触发前完成回调注册的兼容场景，新代码优先 queueMicrotask。监控事件循环延迟的 P99，能及时发现这类饥饿。",
}
T[28] = {
 "concept": "setTimeout、setInterval、setImmediate 看着都是「稍后执行」，但分属不同阶段，精度、漂移与清理方式都不一样。把它们当作定时语义而不是睡眠函数来用，才能写出可靠任务。",
 "mechanism": "libuv 按到期时间把定时器组织成最小堆，timers 阶段只取已到期的那批；回调执行耗时会让 setInterval 的后续触发推迟甚至合并。递归 setTimeout 按实际结束时间排下一次，避免堆积。unref 让定时器不参与进程退出判定，clear 才是真正取消。",
 "practice": "定时任务不能当精确节流：延迟只是下限，还要加上主线程被占住的时间。timers/promises 配合 AbortSignal 能写出可取消的等待。优雅退出时要让在途睡眠响应取消信号，而不是等它自然到期。",
}
T[29] = {
 "concept": "单线程不等于单核。网络 IO 靠内核就绪通知，而文件 IO、DNS、部分加密运算会提交到 libuv 的默认线程池；池打满时表现为「所有请求一起变慢」，很容易被误判成网络故障。",
 "mechanism": "默认 4 个工作线程，任务按提交顺序排队。线程池解决的是不让主线程被阻塞，不是增加算力：CPU 密集任务放到池里仍是排队占核。同步版本如 pbkdf2Sync 直接在主线程执行，既不占池也会卡住整条事件循环。",
 "practice": "用 UV_THREADPOOL_SIZE=1/4/8 跑同一段压测，观察总耗时与事件循环延迟是否同步变化，就能确认瓶颈归属。健康检查之类关键路径不要依赖线程池 API，避免共享排队拖垮探活。CPU 密集任务改用 worker_threads 或多进程。",
}
T[30] = {
 "concept": "Promise 的基本状态机之外，工程里真正容易咬人的是 thenable 展开、组合器的失败语义以及 unhandledRejection 的判定时机。核心结论是：Promise 没有内建取消，只有协作式协议。",
 "mechanism": "await 或 Promise.resolve 遇到带 then 方法的对象会异步调用它并防重入，所以第三方 thenable 可能永远不 settle。race 只取第一个 settled，其余任务仍在运行；allSettled 永远等全部完成。unhandledRejection 在某轮循环结束时仍无 handler 才判定。",
 "practice": "race 实现的超时只是「不再等待」，不是「取消」；要真正停手必须把 AbortSignal 一路透传到 fetch、定时器和业务循环。创建 Promise 时就挂 catch，不要依赖晚一拍补处理器消除告警。",
}
T[31] = {
 "concept": "异步错误最麻烦的是「从哪个栈、以什么形态」到达你面前。await 边界、EventEmitter 的 error 事件和进程级兜底是三条不同的路径，混着处理就会吞错或崩进程。",
 "mechanism": "await 会把 rejection 带回当前 async 函数的栈交给 catch；回调式 API 的异常发生在另一个调用栈，只能通过 error-first 回调或 error 事件传递。包装回调成 Promise 时 reject 之后必须 return，且 executor 内的同步抛错要用 try/catch 兜住。",
 "practice": "EventEmitter 没有 error 监听器会直接抛未捕获异常，这是刻意的安全默认。unhandledRejection/uncaughtException 里只做结构化日志、停止接流、优雅退出，不在那里恢复业务状态。错误按 code 分类，日志和告警才能稳定聚合。",
}
T[32] = {
 "concept": "给每个请求分配 traceId 很容易，难的是让它在几十层异步调用里自动可用，而不必把参数一路手传。用全局变量在并发下会串，AsyncLocalStorage 解决的就是这件事。",
 "mechanism": "ALS 基于 async_hooks 的异步资源树：run() 建立作用域，内部创建的所有异步资源继承同一份 store，所以 await 之后的续体、定时器和 Promise 回调都能读回上下文。跨 worker_threads 与子进程是全新的资源树，不会自动传播。",
 "practice": "把 traceId 注入放在请求入口，让 logger 自动读取，业务函数签名保持干净。ALS 有额外开销，热路径不要无意义嵌套；优先用 run() 建立明确作用域而不是 enterWith。跨边界时把 traceId 放进消息头或任务载荷显式传递。",
}
T[33] = {
 "concept": "不加控制地 Promise.all 一万个任务，往往不是快，而是把连接池、文件描述符和下游服务一起打满。并发控制的本质是把「无限的请求意愿」映射成「有限的在途数量」。",
 "mechanism": "分批把数组切成固定大小，每批 Promise.all，简单但批次之间会等最慢的一个；并发池让固定数量 worker 持续从队列取下一个任务，吞吐更平稳。两者都要把结果按原下标写回预分配数组，而不是按完成顺序 push。",
 "practice": "重试只针对可重试错误，用指数退避加随机抖动，并设次数与总时长双预算；否则故障期间重试会放大在途数量。所有重试都要配幂等键，重复请求不能产生重复副作用。下游容量决定并发上限，不是越大越好。",
}
T[34] = {
 "concept": "超时、用户取消、连接断开、服务关闭，本质都是让已经开始的工作停下来。JS 无法从外部强制终止一段同步循环，所以取消只能是协作式协议。",
 "mechanism": "abort() 把 signal.aborted 置真并派发事件；消费方监听事件或周期性调用 throwIfAborted 主动停止。AbortSignal.any 合并多个信号，timeout 生成定时信号。fetch、timers/promises 和流式读取都接受 signal。",
 "practice": "把同一个 signal 透传到所有下游，并在 finally 里释放临时文件、流和连接。race 超时之后原任务仍在跑，可能写库或扣配额，这不是取消。长循环要设检查点，检查点密度决定取消响应延迟。",
}
T[35] = {
 "concept": "把限流、取消、重试和结果汇总压进一个调度器，验收标准不是能跑完，而是并发不超上限、结果顺序稳定、取消后不再启动新任务、失败按分类重试且不影响他人。",
 "mechanism": "用游标指向下一个任务，固定数量 worker 循环取值；每个任务包一层 withRetry；用统一 signal 控制整体取消；结果写回预分配数组。重试会延长在途时间，取消要防止队列继续被消费，否则上限会被间接突破。",
 "practice": "cancelled、failed、retries 分开统计，指标才有意义。任务必须可重放且不依赖 worker 本地状态，崩溃后才能重入队。进程收到 SIGTERM 时先停接新任务，等在途清空再退出。",
}
T[36] = {
 "concept": "Node 里的流不是读文件的另一种写法，而是一套有状态、有事件契约的抽象。Readable 生产、Writable 消费、Duplex 双向、Transform 边读边改；先分清能力，再谈流动与暂停两种模式。",
 "mechanism": "流动模式靠 data 事件主动推送，暂停模式靠 read() 或 for await 主动拉取，混用容易丢数据。Readable 有 data/end/readable/error，Writable 有 drain/finish/error；pipe 负责连接两者并转发背压，但不转发 error。",
 "practice": "一条链路只用一种消费方式。多段串联优先用 stream/promises 的 pipeline，它会在任一环节出错时销毁整条链路，避免句柄泄漏。end 只表示数据读完，不等于底层资源已释放。",
}
T[37] = {
 "concept": "生产快、消费慢时，不减速就会让缓冲区无限膨胀。背压就是把「速度匹配」下沉到流协议：每一段都能向上游表达自己的处理能力，无需中心调度。",
 "mechanism": "highWaterMark 是触发写暂停的阈值而非硬上限。Writable.write() 在缓冲超过水位时返回 false，这是「请暂停生产」的信号；收到后停止写入，等 drain 事件再继续。pipe 内部按这个返回值对源流 pause/resume，整条链路自动按最慢一段运行。",
 "practice": "手写循环必须检查 write() 返回值并 await once(dest,'drain')，忽略它是最常见的 OOM 根因。read() 返回 null 只是当前无数据，要等 readable 或改用异步迭代，不能当成结束。",
}
T[38] = {
 "concept": "业务里真正有价值的流往往是你自己写的 Transform：逐行解析、字段脱敏、格式转换、聚合窗口。它把「读进来、改一下、写出去」标准化，难点全在跨 chunk 的状态。",
 "mechanism": "_transform(chunk, enc, cb) 用 this.push 输出零个或多个结果，最后必须调用 cb；cb(err) 表示失败。_flush(cb) 在输入结束前调用，用来输出残留缓冲区。对象模式下 chunk 是任意 JS 对象，highWaterMark 按对象个数计。",
 "practice": "chunk 边界由生产者决定，与业务记录边界无关，所以逐行解析器必须把半行保存在实例字段上并在 _flush 里收尾，否则最后一条无分隔符的记录会被静默丢掉。有状态转换器的正确性主要在收尾，而不是中间过程。",
}
T[39] = {
 "concept": "「文件比内存大」是服务端常态。恒定内存不是靠更大的机器，而是靠三个条件同时成立：流式读取、按记录边界解析、背压感知写出。缺一个都会退化成全量载入。",
 "mechanism": "readline 的 crlfDelay: Infinity 能正确处理 CRLF 跨 chunk；StringDecoder 处理多字节字符被切断。统计用累加器而不是结果数组，转换逐块输出，写入遵守背压，峰值内存就只与单行长度和水位线有关。",
 "practice": "超长行是真实威胁，生产级解析器要设单行长度上限并单独计数。任何一层偷偷 collect 成数组都会让前面的努力作废。用 rss 采样对比 10 行与 10 万行文件，是验证内存有界最直接的实验。",
}
T[40] = {
 "concept": "TCP 是字节流，没有消息概念：一次 send 可能被拆成多次 data，几次 send 也可能合并成一次 data。所有基于 TCP 的协议都必须自己定义帧边界，这是协议设计的起点。",
 "mechanism": "固定长度、分隔符和长度前缀是三种成帧方式，长度前缀最通用且能承载二进制。解析器维护累积 buffer 与状态：不足 4 字节头就等，读满头拿到长度但 body 不足也等，够了就切出一帧并把剩余字节留给下一轮。",
 "practice": "长度字段必须有上限，否则一个恶意的 4 字节就能让服务申请巨大内存；超限直接销毁连接。真实 socket 上的分片不可预测，协议绝不能假设一次 data 恰好一帧。后面 HTTP/2、RPC、WebSocket 的分帧思路都与此同源。",
}
