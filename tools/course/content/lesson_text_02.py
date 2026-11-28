# -*- coding: utf-8 -*-
"""第 011–020 讲分层讲解正文。"""

T = {}

T[11] = {
 "concept": "地基页见过的 for...of、数组展开与解构看起来各不相关，背后却共用一份协议：对象只要提供 Symbol.iterator 并返回一个带 next() 的迭代器，就能被所有消费端统一处理。生成器同时实现两者，还在 yield 处保留整个执行上下文。先建立「按需拉取」的直觉，后面读流与异步迭代会顺很多。",
 "mechanism": "生成器只在被拉取时执行，yield 暂停、next() 恢复，因此一次只持有一个值；yield* 可以把多个生成器串成管道，内存与数据总量无关。for...of 在提前 break 时会调用迭代器的 return()，让 finally 里的清理有机会执行。数组、Readable 流、异步迭代器都是同一模型的不同实例。",
 "practice": "处理百万行日志时不要先读成数组再 map，那会让峰值内存与文件总量成正比。保持每一段都是 yield 转发，下游取够就停，上游自然停止生产。要注意迭代器是单次消费的，重复遍历必须重新调用 Symbol.iterator；在管道里误用展开或 Array.from 会悄悄把惰性全毁掉。",
 "code_walk": "示例先给 range 对象加 Symbol.iterator 让它能被展开，再用 take(map(range, ...)) 组一条惰性管道，最后用 for...of 提前 break 触发 finally 释放资源。三处输出分别验证可迭代、惰性与关闭语义。",
}

T[12] = {
 "concept": "Promise 不是「更好看的回调」，而是一台有明确状态与调度规则的机器。executor 在构造时同步执行，但 then 回调永远走微任务队列；状态只能从 pending 迁移一次，之后锁定。把这两条记住，所有输出顺序题都能推出来，而不是靠背结论。",
 "mechanism": "then 返回的是新 Promise，回调的返回值决定它的状态，抛错则 rejected；resolve 收到另一个 Promise 会跟随其状态。微任务在当前同步栈清空后立刻排空，所以链式 then 会在同一个 tick 内连续跑完，排在它们后面的定时器要等下一轮循环。四种组合器的差别全在失败语义：all 快速失败、allSettled 永远等完、race 取第一个 settled、any 等第一个成功。",
 "practice": "Promise.all 里一个任务失败并不意味着其它任务被取消，它们仍会继续跑完——需要取消必须自己透传 AbortSignal。链里忘记 return 内层 Promise 会让链断掉，错误也可能漏出 catch。生产代码里把 await 链上的每条分支都显式 return 或 await，比事后加兜底可靠。",
 "code_walk": "示例按编号打印 executor 同步执行、resolve 之后的同步代码、then 链、catch 恢复与定时器，最后才是同步栈结束之后的微任务。建议先手写期望顺序再运行，这是建立微任务直觉最快的方式。",
}

T[13] = {
 "concept": "async/await 让异步代码看起来像同步代码，但「看起来」正是风险：两个互不依赖的下游各要 100ms，用两次 await 就是 200ms，先发起再一起等待才是 100ms。await 让出的是当前 async 函数的执行权，不是阻塞线程，事件循环仍能处理其它回调。",
 "mechanism": "引擎把 await 之后的代码包装成微任务续体，注册到被等待值的 then 上；遇到非 Promise 值也会先包装。顶层 await 之所以只在 ESM 合法，是因为 ESM 的求值阶段允许等待，而 CommonJS 的同步加载模型没有可等待的求值阶段。",
 "practice": "无依赖任务先发起再 Promise.all；数量大且下游有限流时用分批或并发池，避免瞬时打满连接池。循环里逐个 await 会把并发度降到 1，是最常见的性能退化。try/catch 只能接住 await 链上的 rejection，未被 await 的旁路 Promise 必须显式 return 或挂 catch。",
 "code_walk": "示例用两个 30ms 的 delay 对比串行约 60ms 与并行约 30ms，再给出按 limit 分批的 batched。关键是把「发起」与「等待」拆成两步，而不是在循环体里一上来就 await。",
}

T[14] = {
 "concept": "线上最贵的往往不是报错，而是报错信息丢掉了原因：上层只看到「请求失败」，下层真正的超时、连接拒绝或字段校验失败全被吞掉。Error 自带 name、message、stack，ES2022 起还能用 { cause } 把原始异常挂在包装错误上。先把错误对象设计好，日志与 APM 才有可追的链。",
 "mechanism": "stack 是捕获时生成的字符串，跨异步边界不会自动续接；async 函数之所以保留较完整的栈，是因为引擎拼接了各 await 帧的信息。await 能把 rejection 带回当前栈交给 catch，而 setTimeout 回调里的抛错发生在另一个调用栈，只能通过 error 事件或 error-first 回调传递。",
 "practice": "自定义错误类要显式设置 name 与 code，日志聚合和告警规则才能按类型区分，而不是按 message 文本匹配。包装回调成 Promise 时，reject 之后必须 return，且要用 try/catch 包住 executor 里的同步抛错。进程级兜底只做记录与优雅退出，不要在那里尝试恢复业务状态。",
 "code_walk": "示例定义带 code 的 ServiceError，用 cause 保留原始 ECONNRESET，再分别验证 instanceof 与 cause 链；随后演示 emitter 的 error 事件、回调包装里的 return，以及 unhandledRejection 兜底。",
}

T[15] = {
 "concept": "这一讲不引入新知识，而是把语言地基压进一个可验证的交付物：手写符合 Promise A+ 核心语义的 MyPromise。评判标准不是「resolve 能跑通」，而是一组边界——多次 resolve 是否只生效一次、resolve 另一个 Promise 会不会跟随、then 回调抛错会不会传给下一环、回调是否异步。",
 "mechanism": "实现要保存 state、value 与两组回调队列，resolve/reject 开头检查 pending 保证状态锁定。Promise Resolution Procedure 要求 resolve 收到 thenable 时异步展开并防重入；then 必须返回新 Promise，回调统一用 queueMicrotask 调度。catch、finally、静态 all 都只是基于 then 的组合。",
 "practice": "真实引擎还处理 thenable 的自我保护与循环引用，生产里不要自己造轮子；但写过一遍之后，看 unhandledRejection、组合器失败语义会直观得多。实现是否合格要靠边界用例验证，而不是跑通 happy path，这也是后面所有工程实践的通用纪律。",
 "code_walk": "示例给出最小实现并用四组自检验证：同步 resolve 后 then 仍异步、链式传递、catch 恢复、all 的顺序与空数组边界。建议先删掉 queueMicrotask 跑一次，观察回调同步执行会怎样破坏语义。",
}

T[16] = {
 "concept": "把 Node 拆成几层之后，很多性能问题会自动归类。V8 执行 JS 与管理堆，Node 标准库把 JS API 绑定到 C++ 层，libuv 提供事件循环、线程池与跨平台 IO，内核负责真实的 socket 与文件。业务代码在最上层，任何耗时都会沿这条链向下传导。",
 "mechanism": "JS 同步执行占用主线程；网络 IO 大多由内核就绪通知驱动，不占线程池；文件 IO、DNS lookup、部分 crypto 与 zlib 会提交到默认 4 线程的 libuv 池。CPU 密集任务既不在内核也不在线程池，只能靠 worker_threads 或进程卸载。monitorEventLoopDelay 测的是回调被推迟多久，比 CPU 使用率更贴近服务响应能力。",
 "practice": "看到 P99 升高先判断是主线程被长任务占住、线程池排队还是下游等待，三者对应的解法完全不同。把 CPU 密集段搬到 worker、把大 JSON 解析改流式、控制 fs 并发，往往比调 V8 参数有效。可以用 UV_THREADPOOL_SIZE=1/4 做对比实验验证归类。",
 "code_walk": "示例用 monitorEventLoopDelay 采样基线，再忙等 40ms 观察 P99 抬升。注意 unref 与采样窗口的处理：直方图在定时器回调里读取，避免进程因监控句柄无法退出。",
}

T[17] = {
 "concept": "require 看起来只是取一个模块，实际包含路径解析、扩展名补全、读取、包装、执行与缓存六步。理解这六步，循环引用、单例、热更新失效和「改了文件没生效」都有确定答案，而不是靠猜。",
 "mechanism": "解析时先区分相对/绝对/裸包路径，再依次尝试精确文件、.js/.json/.node 与目录入口。找到后把源码包进一个函数，注入 exports、require、module、__filename、__dirname，这就是模块作用域的来源。首次加载执行包装函数并把 module.exports 写进缓存，后续 require 直接返回缓存引用。",
 "practice": "循环引用时后加载的一方拿到的是对方尚未填充完的 exports，函数声明可用、赋值表达式可能还没跑；把共享状态抽到第三个模块，或改成函数内延迟读取，都能消除顺序依赖。热更新要删缓存条目，但已有的旧引用仍然存在，不能指望全局瞬间替换。",
 "code_walk": "示例用 createRequire 观察 require.resolve 的结果、两次 require 得到同一引用，并打印包装函数注入的五个参数名。最后提示缓存按解析后的绝对路径保存，这是理解单例行为的关键。",
}

T[18] = {
 "concept": "ESM 把「找文件、建立绑定、执行代码」拆成三个阶段，因此能做静态分析、让循环引用更可预测，也支持顶层 await。代价是它与 CommonJS 的互操作有明确边界，不能简单当成另一种 require 语法。",
 "mechanism": "解析阶段只处理静态 import/export 并构建模块图；实例化阶段为每个导出创建绑定，此时还没有值，读 const 会进暂时性死区；求值阶段按依赖顺序执行顶层代码。导出的是活绑定而非值快照，导出方后续赋值会被导入方看到。",
 "practice": "import 说明符必须静态可分析，需要运行时决定就改用 await import()。ESM 里没有 __dirname/__filename，要用 import.meta.url 配合 fileURLToPath 换算；在 ESM 里加载 CJS 用 createRequire。双包发布时给 import 与 require 分别指向正确制式的实现文件。",
 "code_walk": "示例演示 await import('node:path') 的动态导入、import.meta.url 的形态，以及用 createRequire 桥接 CJS。顶层 await 能直接写，是因为整个文件在 ESM 求值阶段执行。",
}

T[19] = {
 "concept": "发布一个既要被 require 又要被 import 的包，最容易踩的不是语法而是解析规则：exports 一旦声明就取代 main 成为唯一入口映射，未列出的子路径对外不可见。先把它理解成「包的公开边界」，再谈条件导出。",
 "mechanism": "import、require、node、browser、default 按对象键的书写顺序匹配，最具体的条件放前面、default 兜底放最后。Node 在解析阶段就按条件挑好目标文件，不会执行代码再判断。若 CJS 与 ESM 入口各自初始化了一份共享状态，运行时就会出现两个实例。",
 "practice": "把共享实现收敛到唯一核心模块，两个入口只做薄包装，是避免双包状态分裂的可靠做法。加 exports 之后记得显式导出 ./package.json 等常用子路径，否则老用户会撞上 ERR_PACKAGE_PATH_NOT_EXPORTED。发布前用两种消费者分别验证。",
 "code_walk": "示例构造一份 exports 对象并打印 import/require/default 三条命中结果，同时检查未导出的子路径是否可见。它不读写磁盘，用来把条件匹配规则讲清楚。",
}

T[20] = {
 "concept": "package.json 不只是依赖清单，它同时决定模块类型、入口、哪些文件会被发布、脚本如何执行以及安装时的兼容性提示。按「解析 / 发布 / 运行」三组去记，比逐条背字段更不容易漏。",
 "mechanism": "type 决定 .js 被当 ESM 还是 CJS；exports 优先于 main；imports 定义包内私有别名；engines 声明运行时约束。files 是发布白名单，但 package.json、README、LICENSE 与 main 指向的文件始终包含。dependencies 与 devDependencies 决定 npm ci --omit=dev 之后还剩什么。",
 "practice": "「本地能跑但发布后缺文件」通常是构建产物没进 files 白名单，或 main 指向了 dist 却忘了打包。用 npm publish --dry-run 查看真实文件列表，再在干净目录里 npm install --omit=dev 跑一次入口，是发布前最省事的两道检查。",
 "code_walk": "示例读取本仓库的 package.json，打印 name、type、scripts、devDependencies、files 与 bin，并提示用 --dry-run 复核清单。它同时演示了读配置时应该关注哪几组字段。",
}
