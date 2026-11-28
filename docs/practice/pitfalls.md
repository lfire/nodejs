---
title: 常见坑与反模式
description: 从 132 讲汇总的高频错因、根因与修正方式。
---

# 常见坑与反模式

每一条都来自某一讲的具体推导，不是泛泛的「注意性能」。点讲次链接可回到现场。

## L0 · 导学 · 建立地图

| 讲次 | 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- | --- |
| [001](/guide/what-is-nodejs) | 以为 Node 是多线程处理每个请求 | 把内核的 IO 并行误当成 JS 并行 | 记住 JS 回调串行进入主线程，只有 IO 等待被外包 |
| [001](/guide/what-is-nodejs) | 在浏览器里 `require('node:fs')` 报错 | 把宿主 API 当成语言内置 | 区分 ECMAScript 内置对象与 Node 模块 |
| [002](/guide/setup) | npm install 全局包装完，项目仍报找不到模块 | 全局包不在项目解析路径里 | 用本地 devDependencies 与 npx，不要依赖全局安装 |
| [002](/guide/setup) | 本地能跑、CI 报错 | Node 版本或锁文件不一致 | 固定 .nvmrc / engines，CI 用 npm ci 而不是 npm install |
| [003](/guide/execution-model) | 顶层 await 报语法错误 | 文件被当成 CommonJS（无 type: module 且扩展名是 .js） | 用 .mjs 或 `package.json` 里 type: module |
| [003](/guide/execution-model) | 循环引用时拿到 undefined | ESM 绑定尚未求值完成 | 把共享状态抽到第三个模块，或改成函数内延迟读取 |
| [004](/guide/toolchain) | 本地通过、CI 失败 | 两边命令或 Node 版本不同 | 统一 npm ci + 同一个 npm run check，固定 engines |
| [004](/guide/toolchain) | 格式化与 lint 互相打架 | 两套规则都管同一处排版 | 让 linter 关闭格式类规则，格式化只由 Prettier 负责 |
| [005](/guide/roadmap) | 从框架章节直接开始 | 缺运行时与异步前置，中间件、错误边界都会靠猜 | 至少补 L2 与 L3 的核心讲次 |
| [005](/guide/roadmap) | 把综合讲当目录看 | 综合讲是验收点，不是索引 | 先读对应阶段的小节再来做综合项目 |

## L1 · JavaScript 语言地基

| 讲次 | 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- | --- |
| [006](/basics/ecmascript-v8) | 把 fetch 说成「Node 发明的 API」 | fetch 来自 Web 标准，Node 18+ 才内置实现 | 区分标准来源与运行时实现 |
| [006](/basics/ecmascript-v8) | 以为 JS 逐行解释所以没有编译期 | V8 有解析、字节码与 JIT 优化阶段 | 读性能问题时用 --trace-opt / 火焰图 |
| [007](/basics/scope-closure) | 把整个 req 塞进回调 | 闭包让请求体与头部持续可达 | 只保留 traceId / userId 等必要字段 |
| [007](/basics/scope-closure) | 用 var 注册异步回调 | 共享同一个函数作用域绑定 | let 或立即执行函数固化当前值 |
| [008](/basics/this-prototype) | 把方法当回调传出去后报错 | 隐式绑定丢失，严格模式下 this 为 undefined | 用箭头函数包裹或提前 bind |
| [008](/basics/this-prototype) | 实例之间共享了数组状态 | 可变对象放在原型上，被所有实例共享 | 在构造函数/字段初始化里为每实例创建 |
| [009](/basics/types-coercion) | 用 if (query.flag) 判断字符串开关 | 'false' 与 '0' 都是真值 | 先解析成布尔，再判断 |
| [009](/basics/types-coercion) | 用 typeof 判断数组或 null | 二者都返回 object | `Array.isArray` / 直接 === null |
| [010](/basics/object-descriptors) | freeze 之后嵌套对象仍被修改 | freeze 是浅层，只处理自有属性 | 递归冻结或用不可变数据结构 |
| [010](/basics/object-descriptors) | defineProperty 加的属性枚举不到 | 布尔描述符默认是 false | 显式写 enumerable: true / configurable: true |
| [011](/basics/iteration) | 把生成器当数组重复遍历 | 迭代器是单次消费，用完 done 恒为 true | 每次遍历重新调用 `Symbol.iterator()` |
| [011](/basics/iteration) | break 后资源没释放 | 忘记在 finally 里清理 | 把清理放进生成器的 finally，for...of 会调用 `return()` |
| [012](/basics/promise-state) | 用 try/catch 接 then 里的异常 | 异常发生在微任务，栈已不同 | 用 .catch 或 async 内 await + try/catch |
| [012](/basics/promise-state) | `Promise.all` 里一个失败就以为其它任务取消 | 其它 Promise 仍会继续执行 | 需要取消就配 AbortSignal |
| [013](/basics/async-await) | 循环里逐个 await 导致超时 | 并发度被降到 1 | 分批 `Promise.all` 或并发池 |
| [013](/basics/async-await) | 忘记 await 导致异常丢失 | 旁路 Promise 的 rejection 无人处理 | return / await 每一条分支 |
| [014](/basics/errors) | 包装异常时丢掉原始错误 | 只 new `Error('失败')` 不传 cause | 用 { cause } 保留，日志里打完整链 |
| [014](/basics/errors) | 自定义错误 instanceof 失效 | 没设置 name/原型，或编译目标过低 | 显式 super、设置 name，必要时 `Object.setPrototypeOf` |
| [015](/basics/capstone) | then 回调同步执行 | 没用 queueMicrotask / MutationObserver 调度 | 所有回调统一异步化 |
| [015](/basics/capstone) | 链式断在第二步 | 回调里没 return 内层 Promise | resolve(fn(...)) 要能展开 thenable |

## L2 · 运行时、模块与包

| 讲次 | 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- | --- |
| [016](/runtime/architecture) | 把「单线程」理解成「不能并发」 | IO 并发由内核与 libuv 承担 | 区分 JS 执行并发与 IO 并发 |
| [016](/runtime/architecture) | 线程池打满误判为网络问题 | 文件/DNS/crypto 排队，表现为整体变慢 | 测 UV_THREADPOOL_SIZE 与任务队列 |
| [017](/runtime/commonjs) | 给 exports 重新赋值导致导出丢失 | exports = {...} 切断了与 `module.exports` 的引用 | 用 `module.exports` = {...} |
| [017](/runtime/commonjs) | 循环引用拿到空对象 | 对方 exports 尚未填充完 | 把共享状态抽到第三模块，或改为函数内延迟读取 |
| [018](/runtime/esm) | 在 ESM 里直接用 __dirname | 该变量由 CJS 包装函数注入，ESM 没有 | 用 `import.meta.url` + fileURLToPath |
| [018](/runtime/esm) | 用变量拼接静态 import 路径 | 静态解析阶段不接受表达式 | 改用 await `import(expr)` |
| [019](/runtime/dual-package) | 加 exports 后子路径报错 | 未列出的路径被封死 | 显式导出允许的子路径，或调整内部引用 |
| [019](/runtime/dual-package) | 双包出现两份单例状态 | CJS/ESM 各初始化了一次 | 共享状态收敛到唯一实现，入口只做包装 |
| [020](/runtime/package-json) | 发布后缺少 dist 产物 | files 白名单没包含构建目录 | 把 dist 列入 files，并用 --dry-run 验证 |
| [020](/runtime/package-json) | 线上缺依赖 | 把运行时依赖误装成 devDependencies | 生产依赖放 dependencies，CI 用 --omit=dev 验证 |
| [021](/runtime/dependency-tree) | 依赖了未声明的幽灵包 | 被其它依赖提升到了顶层 | 显式写进 dependencies，或换 pnpm 暴露问题 |
| [021](/runtime/dependency-tree) | CI 用 npm install 导致行为漂移 | 锁文件被更新 | 统一 npm ci，并把锁文件纳入版本控制 |
| [022](/runtime/scripts-bin) | scripts 里写 shell 专属语法，Windows 上失败 | 跨平台 shell 差异 | 改用 Node 脚本或 cross-env 之类工具 |
| [022](/runtime/scripts-bin) | bin 命令安装了却执行不了 | 缺 shebang 或文件未被发布 | 首行加 #!/usr/bin/env node，检查 files 白名单 |
| [023](/runtime/buffer) | 按字节切分后中文变乱码 | utf8 字符被截断 | 用 StringDecoder 或按字符边界处理 |
| [023](/runtime/buffer) | 改了 slice 结果污染原数据 | subarray 共享底层内存 | 需要独立副本就 `Buffer.from` |
| [024](/runtime/fs) | 崩溃后配置变半个 JSON | 直接覆盖写入 | 临时文件 + sync + rename |
| [024](/runtime/fs) | `fs.watch` 触发两次 | 编辑器先写临时文件再重命名 | 去抖并重新读取内容校验 |
| [025](/runtime/capstone) | 把全部逻辑写进 `cli.mjs` | 核心逻辑无法被 import 与测试 | 拆出 src/core.mjs，CLI 只做 I/O 与退出码 |
| [025](/runtime/capstone) | 用 readFile 读整个日志 | 内存随文件大小线性增长 | 改用 createReadStream + for await |

## L3 · 事件循环与异步编程

| 讲次 | 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- | --- |
| [026](/async/event-loop) | 以为 `setTimeout(0)` 精确为 0ms | 它只是最快在下一次 timers 阶段被检查 | 需要精确时序用 hrtime 测量，不要依赖 0 |
| [026](/async/event-loop) | 把 setImmediate 当成「同步之后马上」 | 它固定在 check 阶段 | 在 IO 回调里它先于 timer，在顶层不一定 |
| [027](/async/microtasks) | 递归 nextTick 导致服务无响应 | nextTickQueue 在本轮被反复填满 | 改成 setImmediate 分批，让每轮循环都能推进 |
| [027](/async/microtasks) | 以为 nextTick 是「下一个 tick」 | 它其实在当前操作尾部执行 | 命名误导，按「当前操作结束前」理解 |
| [028](/async/timers) | 用 setInterval 做耗时不确定的任务 | 回调堆积、漂移甚至重入 | 改递归 setTimeout 或任务队列 |
| [028](/async/timers) | 守护定时器阻止进程退出 | Timeout 仍是引用中的活跃句柄 | `unref()` 或退出流程里 clearTimeout |
| [029](/async/threadpool) | 把线程池当成 CPU 扩容手段 | 它只是排队搬运任务 | CPU 密集任务用 worker/进程并控制并发 |
| [029](/async/threadpool) | UV_THREADPOOL_SIZE 调得过大 | 上下文切换与内存上升 | 按实际并发与核数压测取值 |
| [030](/async/promise-internals) | 用 race 做超时就以为请求被取消 | 原任务继续执行，可能产生副作用 | 透传 AbortSignal 到 IO 层 |
| [030](/async/promise-internals) | 依赖「晚挂 catch」消除告警 | unhandledRejection 判定时机微妙 | 创建时就挂 catch，或立即 await |
| [031](/async/async-errors) | 在兜底里继续处理请求 | 进程状态不确定，可能放大故障 | 记录 → 停止接流 → 优雅退出 → 重启 |
| [031](/async/async-errors) | reject 之后没 return | 后续代码继续执行，产生二次副作用 | 错误分支里立即 return |
| [032](/async/async-local-storage) | 用模块级变量存当前用户 | 并发请求互相覆盖 | 改用 ALS 或显式传参 |
| [032](/async/async-local-storage) | 用 enterWith 导致作用域外泄漏 | 它修改当前执行上下文而非建立明确作用域 | 优先用 `als.run`(fn) |
| [033](/async/concurrency) | 一次性 `Promise.all` 上万任务 | 瞬时打满连接池与描述符 | 用并发池限制在途数 |
| [033](/async/concurrency) | 失败立即全量重试 | 惊群放大故障 | 指数退避 + 抖动 + 重试预算 |
| [034](/async/abort) | 用 race 实现超时就以为取消了 | 被放弃的任务仍在跑 | 把 signal 透传到下游 |
| [034](/async/abort) | 同步长循环无法响应取消 | 没有检查点 | 循环里周期性 `signal.throwIfAborted()` |
| [035](/async/capstone) | abort 后继续取任务 | 只在任务内部检查了信号 | worker 取任务前也要检查 `signal.aborted` |
| [035](/async/capstone) | 把取消计入失败率 | 指标语义被污染 | 分开统计 cancelled 与 failed |

## L4 · Stream、Buffer 与网络 IO

| 讲次 | 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- | --- |
| [036](/stream/stream-model) | 混用 `on('data')` 与 for await | 两种模式切换导致数据丢失 | 一条链路只用一种消费方式 |
| [036](/stream/stream-model) | pipe 后不监听 error | 某段失败无处上报，链路静默挂死 | 每段都注册 error，或用 `pipeline()` |
| [037](/stream/backpressure) | 忽略 `write()` 返回值 | 缓冲无限增长，最终 OOM | 检查返回值并 await drain |
| [037](/stream/backpressure) | 把 `read()` === null 当成结束 | 提前终止读取，丢数据 | 等 readable 或用 for await |
| [038](/stream/transform) | 按 chunk 直接 split 丢数据 | 记录跨 chunk 被切断 | 实例上保留 rest，_flush 里收尾 |
| [038](/stream/transform) | _transform 忘记调 callback | 流永久挂起 | 所有分支都要走到 cb |
| [039](/stream/large-files) | 用 readFile 再 split | 整文件进内存且再复制一份数组 | 改流式逐行处理 |
| [039](/stream/large-files) | 统计结果攒数组最后再算 | 结果与输入同量级 | 用累加器边读边算 |
| [040](/stream/net-tcp) | 假设一次 data 就是一条消息 | TCP 没有消息边界 | 必须自己成帧并缓存剩余字节 |
| [040](/stream/net-tcp) | 长度字段不设上限 | 恶意长度导致巨额内存分配 | 设 MAX_FRAME 并断开连接 |
| [041](/stream/udp) | 把 UDP 当成「更快的 TCP」 | 丢包与乱序会导致业务错误 | 按场景选：可丢的指标/发现用 UDP，关键数据用 TCP |
| [041](/stream/udp) | 发送超大 UDP 数据报 | IP 分片后任一片丢失即整包丢失 | 控制载荷在 MTU 附近 |
| [042](/stream/http-core) | 把 req 当字符串直接解析 | body 是流，可能分多次到达 | for await 聚合或管道处理 |
| [042](/stream/http-core) | 上传不设体积上限 | 超大请求打爆内存 | 按 content-length 与累计字节数双重限流 |
| [043](/stream/compression) | 用 gzipSync 压缩大响应 | 内存与文件大小成正比且阻塞主线程 | 改流式 createGzip + pipeline |
| [043](/stream/compression) | 忘记 Vary: Accept-Encoding | 缓存把压缩版发给不支持的客户端 | 响应头显式声明 Vary |
| [044](/stream/capstone) | 脏行直接抛错终止整批 | 一条坏数据毁掉全量结果 | 分流到 dirty 计数并继续 |
| [044](/stream/capstone) | 聚合器攒所有行 | 内存随输入增长 | 只保留累加状态 |

## L5 · V8、内存与 libuv 底层

| 讲次 | 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- | --- |
| [045](/core/v8-pipeline) | 在热循环里改变对象形状 | 隐藏类变化触发去优化 | 构造时一次定型属性 |
| [045](/core/v8-pipeline) | 凭感觉重写代码 | 没有剖析依据 | 先火焰图定位热点 |
| [046](/core/hidden-class) | 热循环里给对象临时加字段 | 每次新建隐藏类 | 构造时预留字段 |
| [046](/core/hidden-class) | 用 delete 清理属性 | 破坏形状并可能退化 | 赋 null/undefined |
| [047](/core/heap-gc) | 把 rss 不回落当成泄漏 | 堆不会立刻归还 OS，且含堆外内存 | 看 GC 后 used_heap_size 的趋势 |
| [047](/core/heap-gc) | 用 --max-old-space-size 掩盖泄漏 | 只推迟 OOM | 定位 retaining path 并修引用 |
| [048](/core/memory-leak) | 把缓存当临时变量用 | 模块顶层 Map 永远可达 | 加容量上限或用 WeakMap |
| [048](/core/memory-leak) | 组件卸载不移除监听 | emitter 仍持有回调闭包 | 配对解绑，或用 { signal } 选项 |
| [049](/core/heap-snapshot) | 只拍一张快照就下结论 | 无法区分正常常驻对象与新增泄漏 | 至少前后两张做对比 |
| [049](/core/heap-snapshot) | 按 Shallow Size 排序找元凶 | 小容器可能持有巨大 Retained Size | 优先看 Retained Size 与新增数 |
| [050](/core/libuv-loop) | 以为 `close()` 立即释放资源 | close 回调才代表真正回收 | 把收尾逻辑放进 close 回调 |
| [050](/core/libuv-loop) | 忘记 unref 守护定时器 | 进程永不退出 | unref 或退出流程里 clear |
| [051](/core/handles) | async_hooks 里打同步日志 | 日志本身又创建异步资源导致递归 | 用 writeSync 或关闭钩子再输出 |
| [051](/core/handles) | 以为 `close()` 之后资源立刻消失 | close 回调才表示回收 | 收尾放进 close 回调 |
| [052](/core/napi) | 为几十次加法引入 WASM | 跨边界开销超过收益 | 先剖析，确认热点成立 |
| [052](/core/napi) | 原生插件里直接操作 V8 内部对象 | 版本升级即失效 | 只用 N-API 稳定接口 |
| [053](/core/capstone) | 一看到内存涨就调大 --max-old-space-size | 只推迟 OOM | 先取证再改引用 |
| [053](/core/capstone) | 只拍一张快照 | 无法区分常驻与新增 | 至少三张做对比 |

## L6 · 多进程、线程与并发

| 讲次 | 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- | --- |
| [054](/concurrency/child-process) | 把用户输入拼进 exec 命令 | shell 元字符导致任意命令执行 | 用 execFile/spawn 加数组参数 |
| [054](/concurrency/child-process) | 只监听 exit 不监听 close | stdio 可能还没读完，输出丢失 | 收尾等 close |
| [055](/concurrency/cluster) | 把会话存在 worker 内存里 | 轮询分发导致会话丢失 | 外置 Redis 或做粘性分发 |
| [055](/concurrency/cluster) | worker 崩溃直接整体重启 | 所有连接同时断开 | 逐个替换 + 优雅退出 |
| [056](/concurrency/worker-threads) | 每个请求开一个 worker | 创建与销毁开销压过收益 | 固定大小的 worker 池 |
| [056](/concurrency/worker-threads) | 用 postMessage 传大 Buffer 不 transfer | 结构化克隆产生大拷贝 | 用 transferList 或 SharedArrayBuffer |
| [057](/concurrency/shared-memory) | 用普通 ++ 做跨线程计数 | 读改写交错导致丢失更新 | 用 `Atomics.add` |
| [057](/concurrency/shared-memory) | 在主线程 `Atomics.wait` | 主线程不允许阻塞等待 | 只在 worker 里 wait |
| [058](/concurrency/ipc) | 不带 id 直接按顺序配对 | 并发请求结果错配 | 每条消息带唯一 id |
| [058](/concurrency/ipc) | 子进程抛错不回传 | 父进程只能等超时 | catch 后 send 结构化 error |
| [059](/concurrency/daemon) | 无限重启不设限 | 崩溃循环打满 CPU 与磁盘日志 | 加时间窗口与次数上限 |
| [059](/concurrency/daemon) | 用进程存在判断可用 | 无法反映下游与连接池状态 | 加业务级就绪探针 |
| [060](/concurrency/graceful-exit) | SIGTERM 里直接 `process.exit()` | 在途请求、日志与连接全部被截断 | 走排空流程，最后才退出 |
| [060](/concurrency/graceful-exit) | 以为 `server.close()` 会断开 keep-alive | 空闲连接可能让 close 回调迟迟不来 | 用 closeIdleConnections 或限时兜底 |
| [061](/concurrency/capstone) | 把任务状态放在 worker 本地内存 | 崩溃后无法恢复 | 主进程持有在途状态 |
| [061](/concurrency/capstone) | worker 崩溃直接丢弃任务 | 静默丢数据 | 重入队 + 幂等键 |

## L7 · 工程化、TypeScript 与测试

| 讲次 | 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- | --- |
| [062](/engineering/project-layout) | 领域层直接读 `process.env` | 测试要改全局环境，行为隐式 | 通过构造函数/参数注入配置 |
| [062](/engineering/project-layout) | 用 utils/ 承接所有东西 | 边界消失，逐渐变成大泥球 | 按职责命名目录，限制跨层引用 |
| [063](/engineering/typescript-setup) | module 与 moduleResolution 不成对 | 编译器解析与运行时不一致 | 统一用 NodeNext |
| [063](/engineering/typescript-setup) | 服务端项目里引入 DOM lib | 全局类型误导，误用浏览器 API | lib 只声明 ES 标准库，types 限定 node |
| [064](/engineering/type-design) | 给 `req.body` 直接 as User | 只是告诉编译器别检查，运行时仍可能缺字段 | 边界用 zod 校验再进业务层 |
| [064](/engineering/type-design) | 公共函数依赖返回类型推断 | 重构实现时签名被悄悄改变 | 显式声明公共 API 的返回类型 |
| [065](/engineering/lint-format) | ESLint 与 Prettier 都管引号 | 规则冲突、反复改写 | linter 关闭格式类规则 |
| [065](/engineering/lint-format) | 只在编辑器里配格式化 | 没装插件的同事提交未格式化代码 | CI 里加 --check |
| [066](/engineering/node-test) | 异步用例忘记 await | 用例提前通过，断言结果被忽略 | async 函数里 await 所有断言 |
| [066](/engineering/node-test) | 用例依赖执行顺序 | 并行/乱序时偶发失败 | beforeEach 重建夹具 |
| [067](/engineering/mock) | 测试里真的 sleep 一秒 | 慢且受调度影响 | 用 `mock.timers` 推进虚拟时间 |
| [067](/engineering/mock) | 事后替换 ESM 导出 | 绑定已确定，通常不生效 | 提前抽象注入点或用 `mock.module` |
| [068](/engineering/coverage) | 把覆盖率当质量目标 | 为凑数字写无断言用例 | 关注关键分支与变异得分 |
| [068](/engineering/coverage) | 忽略错误分支覆盖 | 线上异常路径全是盲区 | 为失败路径写用例 |
| [069](/engineering/benchmark) | 基准结果不累加输出 | JIT 可能把整段计算优化掉 | 把结果写进 sink 并最终使用 |
| [069](/engineering/benchmark) | 只跑一次就下结论 | 噪声与 GC 影响大 | 多轮取中位数 |
| [070](/engineering/release) | 破坏性变更只升 PATCH | 下游自动升级后崩溃 | 按 semver 升 MAJOR 并写迁移说明 |
| [070](/engineering/release) | 跳过 --dry-run | 发布后才发现漏了 dist 或 bin | 把 dry-run 写进发布脚本 |
| [071](/engineering/capstone) | 一次性全部重写 | 无法逐步对照行为，容易引入回归 | 每抽一层就跑一次对照 |
| [071](/engineering/capstone) | 领域层保留 `console.log` | 测试输出被污染、逻辑难复用 | 输出交给入口层 |

## L8 · Web 服务与主流框架

| 讲次 | 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- | --- |
| [072](/web/http-server) | 异步 handler 忘记 await | 抛错逃出 try/catch，触发未捕获异常 | await handler 或统一包装 |
| [072](/web/http-server) | 405 返回 404 | 客户端无法知道允许的方法 | 带 Allow 头并区分状态码 |
| [073](/web/body-parse) | 只信 Content-Length | 声明可被伪造或省略（chunked） | 按累计字节实时判断并 destroy |
| [073](/web/body-parse) | multipart 整体转字符串 | 二进制被破坏且内存暴涨 | 用流式解析器落盘 |
| [074](/web/express) | 中间件里忘记 next 或响应 | 请求永久挂起 | 每条分支都要有明确出口 |
| [074](/web/express) | 错误中间件注册在路由之前 | 后续路由抛的错它接不到 | 放在所有路由之后 |
| [075](/web/koa) | 中间件里不 await `next()` | 响应阶段代码提前执行，行为错乱 | 始终 await `next()` |
| [075](/web/koa) | 同一个中间件调用两次 `next()` | dispatch 检测到并抛错 | 保持一次调用 |
| [076](/web/fastify) | 不写 response schema | 退回通用序列化，性能优势打折 | 为核心接口补响应契约 |
| [076](/web/fastify) | 把钩子当中间件随意排序 | 阶段由框架固定，顺序不如预期 | 按生命周期选对应钩子 |
| [077](/web/nest) | 在 Controller 里直接 new Repository | 失去可替换性，测试要连真库 | 构造函数声明依赖 |
| [077](/web/nest) | 模块不写 exports 却到处 import | 运行时解析失败 | 显式声明对外暴露的 Provider |
| [078](/web/egg-hono) | 在边缘运行时里 import `node:fs` | 打包或运行直接失败 | 改用 Web API 或平台提供的 KV/存储 |
| [078](/web/egg-hono) | 把 Egg 约定当成限制随意绕过 | 团队结构不一致，插件生态失效 | 沿框架扩展点定制 |
| [079](/web/rest-openapi) | 用 POST 承载所有操作 | 语义丢失，缓存与重试都难做 | 按资源与方法建模 |
| [079](/web/rest-openapi) | 幂等键只在客户端生成不落库 | 进程重启后去重失效 | 服务端持久化键与首次结果 |
| [080](/web/auth) | 不校验 alg 或允许 none | 攻击者可伪造令牌 | 服务端固定允许的算法白名单 |
| [080](/web/auth) | 令牌长期有效且无刷新机制 | 泄漏后长期可用 | 短过期 + 可撤销刷新令牌 |
| [081](/web/realtime) | 不清理 close 事件的定时器 | 每个断开连接都留下一个活跃句柄 | close 里 clearInterval 并移除注册表 |
| [081](/web/realtime) | 心跳只由客户端发 | 半开连接服务端无法感知 | 双向 ping/pong 或服务端主动探测 |
| [082](/web/capstone) | 用 301 做需要统计的重定向 | 浏览器永久缓存，后续点击不到服务端 | 改 302 并设缓存策略 |
| [082](/web/capstone) | 不做 URL 协议白名单 | 开放重定向与 javascript: 风险 | 只放行 http/https 并校验域名 |

## L9 · 数据持久化与中间件

| 讲次 | 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- | --- |
| [083](/data/sql) | 事务里调用第三方 HTTP | 外部延迟变成数据库持锁时间 | 把外部调用移出事务 |
| [083](/data/sql) | 每个请求新建连接 | 握手开销与连接数打满 | 用连接池并复用 |
| [084](/data/orm) | 默认加载全部关联 | N+1 与过量字段 | 显式 select/include |
| [084](/data/orm) | 迁移里直接重命名列 | 灰度期新旧版本同时运行会崩 | 分阶段：加列→双写→切读→删旧列 |
| [085](/data/mongodb) | 把评论/日志无限嵌进数组 | 文档膨胀、超过 16MB 上限 | 拆成独立集合并分页 |
| [085](/data/mongodb) | 上线后才补唯一索引 | 已有重复数据导致建索引失败 | 写入前建索引并做数据清洗 |
| [086](/data/redis-core) | GET 后加一再 SET 做计数 | 并发下丢失更新 | 用 INCR/HINCRBY |
| [086](/data/redis-core) | 缓存键不设 TTL | 内存单调增长 | 设过期并打散 |
| [087](/data/cache-pattern) | 缓存不存在的 key 不回填 | 每次都穿透到数据库 | 缓存短 TTL 的空值 |
| [087](/data/cache-pattern) | 更新时先删缓存再更新库 | 并发读写可能把旧值回填 | 先更新库再删缓存，必要时延迟双删 |
| [088](/data/mq) | 假设消息只会被投递一次 | 重试与网络抖动下出现重复副作用 | 消费者按业务键幂等 |
| [088](/data/mq) | 失败即无限重试 | 毒消息拖垮整个队列 | 设次数上限并进死信 |
| [089](/data/idempotency) | 释放锁时只 DEL 不比对令牌 | 可能删掉别人持有的锁 | 比对 value 后删除，用 Lua 保证原子 |
| [089](/data/idempotency) | 锁不设过期 | 持有者崩溃造成死锁 | 带租约 TTL + 看门狗 |
| [090](/data/validation) | 给 `req.body` 断言类型代替校验 | 编译期骗过自己，运行时照样崩 | 入口处 safeParse |
| [090](/data/validation) | 校验散落在各业务函数 | 规则不一致且容易漏 | 集中在边界一次校验 |
| [091](/data/capstone) | 每次请求实时全量算分 | 读路径被热点拖垮 | 写入侧累加 + 周期衰减 |
| [091](/data/capstone) | 互动请求里同步写 Redis 和数据库 | 任一依赖抖动就影响主流程 | 异步入队，主流程只做校验 |

## L10 · 安全与稳定性

| 讲次 | 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- | --- |
| [092](/security/owasp) | 认为内网调用可信 | 一旦边界被突破即横向移动 | 服务间也做认证与授权 |
| [092](/security/owasp) | 前端校验替代服务端校验 | 直接构造请求即可绕过 | 服务端边界重新校验 |
| [093](/security/injection) | 用黑名单过滤 ../ | 编码与绝对路径可绕过 | resolve 后校验前缀白名单 |
| [093](/security/injection) | 只校验首次请求的 URL | 重定向可跳到内网 | 逐跳解析并校验 IP |
| [094](/security/xss-csrf) | 用 CORS 白名单当接口鉴权 | 非浏览器客户端可直接调用 | 服务端仍需认证授权 |
| [094](/security/xss-csrf) | 带凭证时用 Allow-Origin: * | 浏览器拒绝，且语义上过度放行 | 显式回显白名单 origin + Vary |
| [095](/security/authz) | 前端隐藏管理按钮当权限控制 | 直接发请求即可绕过 | 服务端每个写接口都做守卫 |
| [095](/security/authz) | JWT 里 role 永久有效 | 权限变更后旧令牌仍有旧权限 | 短过期 + 实时查权限或版本号 |
| [096](/security/supply-chain) | CI 用长期 PAT 发布 | 泄漏后长期可用 | 改短期 OIDC，按仓库最小授权 |
| [096](/security/supply-chain) | .env 提交后只删文件 | 历史 commit 里仍可取出 | 轮换密钥 + 清理历史 + 预提交扫描 |
| [097](/security/rate-limit) | 固定窗口不处理边界突刺 | 窗口交界瞬间可能放行两倍 | 用滑动窗口或令牌桶 |
| [097](/security/rate-limit) | 下游故障仍无限重试 | 重试风暴延长恢复时间 | 熔断 + 重试预算 + 退避 |
| [098](/security/error-strategy) | 对所有错误一视同仁重试 | 4xx 与编程错误被无意义放大 | 先分类再决策 |
| [098](/security/error-strategy) | 重试没有总预算 | 层层包装的调用各自重试形成乘法效应 | 设次数与总时长双重上限 |
| [099](/security/hardening) | 容器默认 root 运行 | 漏洞直接获得容器内高权限 | Dockerfile 建用户并 USER 切换 |
| [099](/security/hardening) | 生产直接回传 `err.stack` | 泄露路径、依赖与配置线索 | 统一错误映射，只回 traceId |
| [100](/security/capstone) | 把鉴权放在限流之后但无审计 | 拦截不可追溯，无法区分攻击与误配 | 每次拦截写结构化审计 |
| [100](/security/capstone) | 业务接口各自实现一遍校验 | 规则逐渐漂移 | 集中在网关并做回归测试 |

## L11 · 可观测与线上排查

| 讲次 | 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- | --- |
| [101](/observability/logging) | 用字符串拼接日志 | 字段难以解析，正则脆弱 | 一行一 JSON，字段固定 |
| [101](/observability/logging) | 在日志里打印完整请求体 | 泄露敏感信息且放大 IO | 只记必要字段并脱敏 |
| [102](/observability/metrics) | 只监控 CPU 与内存 | 无法发现下游变慢与队列积压 | 补齐 RED 四个信号 |
| [102](/observability/metrics) | 应用里预先算平均延迟 | 丢失分布，无法回算分位数 | 上报直方图分桶 |
| [103](/observability/apm-flame) | 按宽度直接优化最宽的库函数 | 可能只是被调用频繁 | 找宽且平的自消耗栈顶 |
| [103](/observability/apm-flame) | CPU 不高还一直看火焰图 | 瓶颈在 IO 或事件循环 | 改看延迟直方图与异步资源 |
| [104](/observability/elk) | 所有字段都建索引 | mapping 爆炸、写入变慢 | 只给过滤字段 keyword |
| [104](/observability/elk) | 时间字段格式/时区不统一 | 按时间检索查不到 | 统一 ISO8601 UTC |
| [105](/observability/sentry) | 错误消息里拼随机 id | 指纹发散，同 bug 被拆成无数问题 | 模板化消息，实例信息放上下文 |
| [105](/observability/sentry) | 不上传 source map 或把它公开 | 堆栈不可读或泄露源码 | 上传给平台、生产隐藏文件 |
| [106](/observability/tracing) | 只在本进程生成 traceId | 跨服务链路断裂 | 按 W3C traceparent 透传 |
| [106](/observability/tracing) | 每个 span 独立采样 | 同一 trace 只剩零星片段 | 采样决策随上下文传播 |
| [107](/observability/health-check) | liveness 里查数据库 | 下游抖动触发全量重启 | liveness 只看进程，依赖检查放 readiness |
| [107](/observability/health-check) | readiness 每次同步打多个依赖 | 探针本身成为负载 | 加短 TTL 缓存与超时 |
| [108](/observability/capstone) | 一边查根因一边让用户继续报错 | 影响面持续扩大 | 先止血再定位 |
| [108](/observability/capstone) | 复盘只写「加强监控」 | 无负责人无判据，改进不会发生 | 写具体动作与验证方式 |

## L12 · 部署、高可用与云原生

| 讲次 | 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- | --- |
| [109](/deploy/linux-runtime) | 把宿主机核数当容器可用核数 | 线程池与并发度配错 | 读 cgroup 配额或 availableParallelism |
| [109](/deploy/linux-runtime) | 只看 V8 堆判断内存 | Buffer 与原生内存在堆外 | 同时看 rss 与 cgroup 限额 |
| [110](/deploy/nginx) | 不透传 X-Forwarded-Proto | 应用生成 http 的重定向与回调 URL | 显式透传并只信任网关来源 |
| [110](/deploy/nginx) | SSE 开着 proxy_buffering | 事件被缓冲，客户端收不到实时推送 | location 里关闭缓冲 |
| [111](/deploy/https) | 只部署叶证书 | 部分客户端因缺中间证书报错 | 拼接完整链并用外部工具验证 |
| [111](/deploy/https) | 一上来设 HSTS max-age=一年 | 证书出问题时无法临时回退 HTTP | 从几分钟逐步放大 |
| [112](/deploy/load-balancing) | 用 DNS 轮询做实例摘流 | 客户端与递归 DNS 缓存导致摘除不生效 | 实例级用四层/七层 LB + 健康检查 |
| [112](/deploy/load-balancing) | 靠 sticky 兜本地会话 | 热点实例、扩容不均、重启丢会话 | 会话外置到共享存储 |
| [113](/deploy/rpc-balance) | 新实例上线立即给满权重 | 冷启动、JIT 与连接池未就绪导致超时 | 小权重预热并逐步提升 |
| [113](/deploy/rpc-balance) | 心跳失败立刻删除实例 | 网络抖动造成全表震荡 | 连续失败阈值 + 冷却窗口 |
| [114](/deploy/release-strategy) | 回滚条件临时讨论 | 犹豫期间影响面持续扩大 | 发布前量化阈值并自动触发 |
| [114](/deploy/release-strategy) | 代码与数据库变更绑在一次发布里 | 代码回滚后表结构不兼容 | 迁移分阶段、保持前后兼容 |
| [115](/deploy/docker) | 基础镜像用 latest | 构建随时间漂移，无法复现 | 固定到具体 Node 版本与 digest |
| [115](/deploy/docker) | 把本地 node_modules COPY 进去 | 平台差异与体积膨胀 | 用 .dockerignore 排除并在镜像内安装 |
| [116](/deploy/k8s) | liveness 里查数据库 | 依赖抖动触发全量重启 | liveness 只看进程 |
| [116](/deploy/k8s) | CPU limit 贴着平均值设 | 峰值被节流，长尾延迟上升 | 按 P95 用量留余量 |
| [117](/deploy/cicd) | CI 用 npm install | 锁文件被更新，构建漂移 | 统一 npm ci |
| [117](/deploy/cicd) | 镜像用 latest tag | 回滚时不知道回到哪个版本 | 用 SHA/版本打不可变 tag |
| [118](/deploy/capstone) | 缓存故障直穿数据库 | 瞬间放大为数据库故障 | 静态快照 / 限流 / 熔断 |
| [118](/deploy/capstone) | 拓扑图只画箭头不写降级 | 故障时无人知道该切哪里 | 每层标注单点与动作 |

## L13 · 源码、性能与资深进阶

| 讲次 | 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- | --- |
| [119](/advanced/node-source) | 从 main 函数逐行读到底 | 很快迷失在初始化细节里 | 按「启动 → 注入 → 执行 → 循环」分段读 |
| [119](/advanced/node-source) | 把 JS 标准库当成纯 JS 实现 | 忽略 internalBinding 边界 | 同时看 lib 与 src 的配对文件 |
| [120](/advanced/libuv-source) | 把 libuv 当成线程池 | 它主要是事件循环，线程池只是补位 | 区分 uv__io_poll 与 threadpool |
| [120](/advanced/libuv-source) | 以为所有 IO 都走线程池 | socket 用就绪通知 | 按 API 类型分别判断 |
| [121](/advanced/v8-embed) | 把 heap_size_limit 当进程总内存上限 | 堆外内存可能让 rss 远超它 | 同时监控 rss 与 cgroup 限额 |
| [121](/advanced/v8-embed) | 以为 worker 能共享对象引用 | 跨 Isolate 不能直接引用 | 用克隆、转移或 SAB |
| [122](/advanced/optimization) | 没有基线就改代码 | 无法证明改善，也无法发现回退 | 先固化基线脚本与阈值 |
| [122](/advanced/optimization) | 同时改五处 | 无法归因，出现回退也难定位 | 一次只改一个假设 |
| [123](/advanced/addon-wasm) | 只看 toy benchmark 就换运行时 | 忽略依赖兼容与运维体系 | 按迁移检查逐项验证 |
| [123](/advanced/addon-wasm) | 为小热点引入原生插件 | 构建与崩溃风险远超收益 | 先剖析确认热点成立 |
| [124](/advanced/runtimes) | 用一个 hello world 基准决定迁移 | 忽略依赖与运维差异 | 做兼容性盘点与集成验证 |
| [124](/advanced/runtimes) | 忽略监控 SDK | 迁移后线上成为盲区 | 把可观测对齐列为阻塞项 |
| [125](/advanced/capstone) | 只画最终架构图 | 看不出为什么这样设计、何时该改 | 记录决策、代价与重评阈值 |
| [125](/advanced/capstone) | 不写非目标 | 范围悄悄膨胀 | 明确这一版不解决什么 |

## L14 · 工程实战贯穿线

| 讲次 | 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- | --- |
| [126](/projects/scaffold-cli) | 直接在目标目录写文件 | 中途失败留下半个项目 | 临时目录 + rename |
| [126](/projects/scaffold-cli) | 把逻辑全写进 bin | 无法测试与复用 | 拆核心模块 |
| [127](/projects/native-http) | 把路由与业务写在同一个文件 | 后续重构无法逐层替换 | 按职责拆模块 |
| [127](/projects/native-http) | 不写契约测试就重构 | 无法证明行为不变 | 先固化一组黑盒测试 |
| [128](/projects/express-refactor) | 重构时顺手改响应格式 | 契约测试失败且无法归因 | 一次只改一层，逐次跑测试 |
| [128](/projects/express-refactor) | 把业务规则写进控制器 | 换框架/换库时要整体重写 | 下沉到 service |
| [129](/projects/data-layer) | 用快速哈希存密码 | 暴力破解成本过低 | 用 scrypt/argon2 加盐 |
| [129](/projects/data-layer) | 用户不存在与密码错误给不同提示 | 账号枚举漏洞 | 统一 401 文案 |
| [130](/projects/media-platform) | 应用进程接收并转发整个视频文件 | 内存与带宽被上传打满 | 预签名直传，应用只管元数据 |
| [130](/projects/media-platform) | 深分页用 OFFSET 100000 | 扫描成本随偏移量增长 | 用 createdAt+id 游标 |
| [131](/projects/framework-migration) | 迁移时顺手改业务规则 | 无法区分是框架问题还是逻辑问题 | service 层零改动 |
| [131](/projects/framework-migration) | 用单次 benchmark 决定框架 | 忽略真实瓶颈与团队成本 | 按改动面与可维护性评估 |
| [132](/projects/high-availability) | 副本里保留本地会话与定时任务状态 | 扩容与故障转移时行为不一致 | 全部外置，副本无状态 |
| [132](/projects/high-availability) | 灰度期间做破坏性数据库变更 | 新旧版本无法共存，回滚失效 | 迁移分阶段兼容 |
