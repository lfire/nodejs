# -*- coding: utf-8 -*-
"""第 041–070 讲分层讲解正文。"""

T = {}

T[41] = {"concept": "UDP 不建连接、不重传、不保证顺序，换来的是极低开销和「一次发送就是一个数据报」的边界语义。它适合可丢的指标上报、局域网发现与 DNS 查询，不适合要求不丢不重的关键数据。",
 "mechanism": "数据报按包交付，所以没有 TCP 那种粘包半包；但 IP 层可能分片，任一碎片丢失整包即废，载荷应控制在 MTU 附近。UDP 头部只有 8 字节，服务端用 message 事件收包，用 send 回包，close 才能释放句柄。",
 "practice": "需要可靠送达就得在应用层补序号、ACK、超时重传与去重，QUIC 正是在 UDP 之上补回这一整套。发送超大 UDP 包会显著抬高丢包率，实时推送类业务宁愿拆小包并重传关键帧。"}
T[42] = {"concept": "框架之下是两条流：req 是可读流，res 是可写流。先不借助框架把路由、请求体和响应亲手做一遍，后面看 Express 时才能准确说出它替你承担了哪一段。",
 "mechanism": "headers 在头部解析完成后立即可用，body 要逐块读取或用 for await 聚合。响应头必须在 writeHead 之前决定；长度未知且多次 write 时 Node 自动用 chunked 传输。HTTP/2 改用帧多路复用，但应用层看到的仍是流。",
 "practice": "永远不要假定一次 data 就是完整 body，同时按累计字节数设上限，超限立即 destroy 请求流并返回 413。SSE 要关闭代理缓冲、保持连接打开并在 close 时清理定时器。"}
T[43] = {"concept": "压缩能减小传输体积，也能把流式链路悄悄变成内存黑洞：一次性 gzip 整个大文件就等于取消背压。字符集问题同样隐蔽，用错编码不报错，只会静默产生错误内容。",
 "mechanism": "zlib.createGzip 是 Transform，能直接放进 pipeline，输入一块输出一块，内存与水位相关；gzipSync 会把输入与输出同时放在内存并阻塞主线程。带 BOM 的 UTF-8 文件开头有 EF BB BF，直接 JSON.parse 会失败。",
 "practice": "是否压缩要看 Accept-Encoding 与资源类型，并设置 Vary: Accept-Encoding 让缓存按客户端能力区分。任意字节用 base64 或 Buffer 保存，别用 utf8；解析前剥离 BOM，可用 TextDecoder 的 fatal 模式把乱码变成可定位的失败。"}
T[44] = {"concept": "一条日志 ETL 管道把读取、成帧、过滤脱敏、聚合、压缩写出串起来，考查的不是命令，而是四个正交问题有没有被分开解决：记录边界、状态、背压、错误传播。",
 "mechanism": "每段只做一件事：Lines 对齐记录边界，Filter 做业务过滤，Aggregator 维护累加状态并在 _flush 输出汇总，最后 gzip 加文件写入。pipeline 串联后，任一环节出错会统一拒绝并销毁整条链路。",
 "practice": "脏行按策略记录到单独通道并继续，不让一条坏数据毁掉整批；所有状态都在 _flush 里收尾，保证同一输入得到同一输出。任何一段 collect 成数组，内存有界这个性质立刻失效。"}
T[45] = {"concept": "性能问题最终要落到「这段代码被编译成了什么」。V8 不是逐行解释，也不是静态编译，而是持续维护一组关于输入相似性的假设。",
 "mechanism": "Parser 生成 AST，Ignition 生成字节码并收集类型反馈，TurboFan 依据反馈做内联、类型特化与边界检查消除。后续输入违反假设就 deopt 回字节码重新收集。频繁 deopt 往往比不优化更慢。",
 "practice": "优化前先剖析：用 --trace-opt/--trace-deopt 找到假设被打破的位置，再改热路径。构造对象时一次写全字段、保持参数类型单一，比微语法调整有效得多。"}
T[46] = {"concept": "JS 对象看起来是动态字典，V8 却尽量把它们当成有固定布局的结构体。相同顺序创建的对象共享隐藏类，属性访问就能编译成固定偏移读取。",
 "mechanism": "隐藏类按属性添加顺序形成转换链；顺序不同或中途增删属性都会生成新 Map。调用点的内联缓存分单态、多态、超多态，越统一越快；delete 会让对象从快属性模式退化到字典模式。",
 "practice": "热路径上让对象形状单一，用 null/undefined 表示空值而不是 delete，把不同来源的对象先归一化再处理。可以用 --allow-natives-syntax 下的 %HasFastProperties 观察是否退化。"}
T[47] = {"concept": "内存不回落不等于泄漏。V8 申请到的堆不会立刻归还操作系统，rss 里还包含堆外 Buffer、代码空间与线程栈，所以单次峰值说明不了问题。",
 "mechanism": "新生代用 Scavenge 复制存活对象，成本与存活量成正比；存活两轮后晋升老生代，由标记清除与整理配合增量、并发标记减少停顿。heap_size_limit 只约束 V8 托管堆，管不到堆外内存。",
 "practice": "判断泄漏看多次 GC 之后 used_heap_size 是否持续上升，而不是 rss 是否下降。--max-old-space-size 只推迟 OOM，不解决引用链问题；大量 Buffer 可能让 rss 远超堆上限。"}
T[48] = {"concept": "内存泄漏的本质只有一句：本该释放的对象仍然可达。难点在于找到「谁在引用它」，而不是反复调内存参数。",
 "mechanism": "V8 从根集合（全局对象、当前栈、活跃句柄、JS 句柄）出发标记可达对象。服务端四类高发形态是无上限缓存、监听器堆积、闭包捕获大对象、未清理的定时器与句柄，它们都能从根连回目标对象。",
 "practice": "给缓存加 LRU/TTL 或容量上限，监听器配对解绑或用 signal 自动清理，只捕获必要字段。MaxListenersExceededWarning 是很有价值的早期信号，看到它先查注册与解绑是否成对。"}
T[49] = {"concept": "堆快照不是「拍一张图看看谁最大」，而是「在相同节拍拍两三张、只比较新增对象」。Shallow Size 与 Retained Size 的区别决定了该看谁。",
 "mechanism": "Shallow Size 是对象自身占用，Retained Size 是回收它能连带释放的量；一个很小的 Map 可能有巨大的 Retained Size。Inspector 协议以流式 chunk 返回快照 JSON，对比视图按新增对象数或新增 Retained Size 排序最能暴露泄漏。",
 "practice": "沿 retaining path 追到第一个业务可控节点即可，不必一路追到 GC root。快照会暂停 JS 且文件很大，只在复现环境或短时窗口开启；线上用指标与采样。"}
T[50] = {"concept": "Node 的事件循环六阶段不是抽象概念，而是 libuv 的 uv_run 里一段一段真实的函数。把两者对上，前面的现象都能在源码里找到落点。",
 "mechanism": "每轮先更新时间、跑到期定时器、处理 pending 与 idle/prepare、进 uv__io_poll 等待 IO、执行 check、最后处理 closing handles。网络 socket 用 epoll/kqueue/IOCP 就绪通知，文件等无法高效轮询的操作封装成 uv_fs_t 提交线程池。",
 "practice": "poll 的超时由最近定时器与是否有 check/idle 任务决定；close 回调单列一阶段是因为要等句柄上的在途请求全部完成。理解这些就能解释「服务空闲时 CPU 为零却仍活着」。"}
T[51] = {"concept": "每个异步资源都有 asyncId、type 与 triggerAsyncId，生命周期由 async_hooks 暴露。资源追踪有开销，但它是 ALS 与全链路诊断的地基。",
 "mechanism": "init 在创建时触发，before/after 围绕回调执行，destroy 在资源真正回收时才来；句柄若没 close，destroy 可能一直不触发。只有引用中的活跃句柄参与进程退出判定。",
 "practice": "清理顺序是停止接新工作、结束在途请求、close 句柄、在 close 回调里收尾。不要把同步日志写进 async_hooks 钩子，那会递归创建新的异步资源；长期开启的钩子要采样。"}
T[52] = {"concept": "当 JS 层优化到头，还有 N-API 原生插件与 WASM 沙箱两条路。判断标准不是「哪个更快」，而是崩溃隔离、构建链与跨边界拷贝的综合成本。",
 "mechanism": "N-API 把插件与 V8 内部结构解耦，按 ABI 版本编译一次可跨多个 Node 版本运行，代价是显式管内存所有权，且原生崩溃会带走进程。WASM 用线性内存加导入白名单，默认无文件与网络能力，能力完全由宿主注入。",
 "practice": "把大数组从 JS 堆拷进 WASM 线性内存可能吃掉算法省下的时间，只有「批量数据进、批量结果出且计算远大于拷贝」才值得评估。不可信插件优先 WASM 沙箱。"}
T[53] = {"concept": "把 V8、GC、快照与句柄四讲串成一次完整实战：构造泄漏、复现、采样、对比快照、追 retaining path、修复、同流程验证。取证比改代码更重要。",
 "mechanism": "控制变量是关键：固定请求量与并发，记录 rss 与 used_heap_size 的时间序列，在基线、加压 N 次后、清理后各拍一张快照。只有 GC 后仍持续上升才进入定位阶段。",
 "practice": "修复要落到引用链上第一个业务可控节点，比如给 Map 加上限、注销监听器。修完用同一脚本复跑，曲线变平才算真的修好；「重启后好了」不是结论。"}
T[54] = {"concept": "child_process 提供四种启动方式，选错会直接导致命令注入、输出截断或子进程僵死。exec 的便利性来自 shell，而 shell 也正是风险来源。",
 "mechanism": "exec 走 shell 且把输出攒在缓冲区，有 maxBuffer 上限；execFile 直接执行文件不经 shell；spawn 返回流式 stdio 适合大量输出；fork 是 spawn 的特例并自带 IPC。exit 与 close 不同，后者表示 stdio 全部关闭。",
 "practice": "永远用参数数组而不是字符串拼接，避免分号与管道被解释。三条分支都要处理：error（启动失败）、非零 code、signal（被杀），并给长任务设 timeout 与 kill 兜底。"}
T[55] = {"concept": "cluster 让多个进程共享同一监听端口。理解主进程持有句柄并分发连接之后，sticky session 与重启抖动就不再神秘。",
 "mechanism": "worker 的 listen 被转成向主进程要句柄，新连接由主进程按轮询或 SCHED_RR 把句柄发给某个 worker。进程之间不共享内存，会话、缓存、计数器都要外置。",
 "practice": "轮询分发不保证同一客户端落到同一 worker，依赖本地会话的方案会失效；把会话外置到 Redis 比做粘性分发更彻底。worker 退出只影响它持有的连接，滚动重启要配合优雅退出。"}
T[56] = {"concept": "worker_threads 让一个进程内跑多条 JS 执行线程，各有独立 Isolate 与事件循环。它解决「主线程不能被 CPU 占住」，不解决「多核自动加速」。",
 "mechanism": "跨线程不能直接共享普通对象引用，默认用结构化克隆；transferList 可零拷贝转移 ArrayBuffer 所有权，SharedArrayBuffer 才真正共享。创建线程有固定成本，高频任务应复用固定大小的池。",
 "practice": "error 与 exit 两条事件都要兜底，否则任务 Promise 永远挂着。计算耗时必须远大于创建线程与传递数据的成本；把任务拆成可并行单元，再用同一基线测加速比。"}
T[57] = {"concept": "SharedArrayBuffer 让线程看到同一块内存，也把数据竞争带进 JS。普通 ++ 是读改写三步，交错执行会丢失更新。",
 "mechanism": "Atomics.add 等提供不可分割的读改写与顺序一致的内存序；load/store 管可见性，compareExchange 做 CAS，wait/notify 做阻塞等待（主线程不允许 wait）。原子操作有额外成本且阻止部分优化。",
 "practice": "共享内存适合计数器、标志位这类高频小数据同步，复杂对象仍用消息传递。主线程不能 wait，忙等会吃满 CPU，长临界区应改用 wait/notify。"}
T[58] = {"concept": "进程间通信不只是发消息：请求与应答要能对上、错误要能传回、超时要能取消。没有 id 的协议无法支持并发。",
 "mechanism": "每条请求带唯一 id、方法与参数，应答带同一个 id 与结果或结构化错误；父进程用 Map<id, {resolve, reject, timer}> 管理在途请求，超时后拒绝并清理。结构化克隆能传对象、Buffer、Map/Set，传不了函数与句柄。",
 "practice": "这一步本质上是最小分布式模型：应答可能乱序、进程可能崩溃、错误需要显式编码。子进程分支要按 method 分派，catch 里把错误结构化回传，别让父进程只能等超时。"}
T[59] = {"concept": "进程会崩，关键不是永不崩，而是崩了能自动恢复且不会陷入无限重启循环。守护逻辑要区分预期退出与异常退出。",
 "mechanism": "按退出码决定动作：code 0 或 SIGTERM 属部署预期，非零码、OOM、SIGKILL 才拉起。用滑动窗口记录近期重启时间，达到阈值停止拉起并告警，避免崩溃循环打满 CPU 与日志。",
 "practice": "进程存在只说明事件循环还在跑，连接池耗尽或下游不可用都可能让它无法正确响应，所以还要有业务级就绪探针。生产把这一层交给 PM2、systemd 或 K8s。"}
T[60] = {"concept": "优雅退出不是尽快结束进程，而是不再接新请求、把在途请求处理完、关闭资源、再退出。它本质上是实例与负载均衡之间的协作。",
 "mechanism": "先把就绪探针置失败让上游摘流，再 server.close() 停止监听并等在途结束，随后关闭连接池、消费者、定时器与 watcher，最后设强制超时兜底。server.close 只管监听与在途连接，不主动断开 keep-alive 空闲连接。",
 "practice": "应用层清理超时、preStop 延迟与平台 terminationGracePeriodSeconds 必须逐层匹配，否则会出现「平台先杀进程」。SIGKILL 无法捕获，所以平台会先发 SIGTERM 留宽限期。"}
T[61] = {"concept": "把队列、worker、IPC、守护与优雅退出拼成一个多进程调度器，核心不变量只有一个：在途数量不超上限。",
 "mechanism": "主进程持有任务队列、在途 Map 与 worker 列表；worker 只执行单任务并回传 {id, result, error}。任务必须可重试且不依赖 worker 本地状态，崩溃后才能在途重入队；重启要限频。",
 "practice": "平滑关闭先停接新、等在途清空、再给 worker 发 shutdown。被取消与做错了要分开统计，否则指标会误导。这些显式状态管理正是分布式任务系统的最小原型。"}
T[62] = {"concept": "项目结构不是审美问题，而是依赖方向问题：谁可以 import 谁、边界在哪里。循环依赖往往是结构没设计好的信号，不是加载技巧问题。",
 "mechanism": "依赖只允许从外向内：入口层装配，应用层编排用例，领域层放纯规则，基础设施层封装数据库与 HTTP。领域层不读 process.env、不碰 IO，外部能力通过参数注入。",
 "practice": "判断分层是否成功，看新增一个需求要动几个文件。barrels 会把一大片模块绑进同一张加载图；把依赖方向写成 CI 里的静态检查，能避免结构随时间腐化。"}
T[63] = {"concept": "TypeScript 接入 Node 的难点不是语法，而是配置矩阵：模块系统、解析策略、编译目标与运行时执行方式必须互相匹配。",
 "mechanism": "target 决定生成的 JS 级别，module/moduleResolution 决定模块制式与解析算法，NodeNext 会跟随 package.json 的 type 决定输出 ESM 还是 CJS。@types/node 提供内置 API 声明，lib 决定可用标准库。",
 "practice": "检查、编译、运行是三条独立命令，都要进 CI。ESM 项目里 module 与 moduleResolution 成对用 NodeNext；双包发布时类型声明也要按条件导出对齐。"}
T[64] = {"concept": "类型系统的价值不在给变量加冒号，而在把业务约束表达成编译期可检查的契约：输入边界、状态机、公共 API。",
 "mechanism": "泛型保留输入与输出之间的关系，判别联合配合字面量字段让分支里的类型精确。TypeScript 在编译后消失，无法校验 HTTP 请求体、环境变量或数据库返回；边界上要用 zod 之类做运行时校验并用 z.infer 反推类型。",
 "practice": "公共 API 显式写返回类型，防止重构实现时签名被悄悄改变。给 req.body 断言类型只是骗过编译器，外部数据必须运行时校验；一份 schema 两边都用才不会漂移。"}
T[65] = {"concept": "规范的价值是不需要讨论：排版交给格式化工具，语义问题交给 linter，规则随仓库走而不是靠口头约定。",
 "mechanism": "ESLint 9 起用 eslint.config.js 扁平配置按文件匹配规则；Prettier 只管排版，两者重叠会互相改写。editorconfig 保证编辑器行为一致，npm scripts 是编辑器、钩子与 CI 共同认识的入口。",
 "practice": "关掉 linter 里的格式类规则，提交前只跑秒级检查，重测试留给 CI。CI 里加 --check 才能真正成为约束，编辑器插件只是体验。"}
T[66] = {"concept": "Node 20 起内置测试框架趋于稳定，不装依赖就能写单测。用例的价值在可重复，而可重复来自隔离。",
 "mechanism": "test/describe 组织用例，before/after 系列管理夹具，异步用例必须返回或 await Promise，否则断言发生在用例结束后被误判通过。断言用 node:assert/strict，语义明确且不会因隐式转换假通过。",
 "practice": "每个用例自己准备数据、自己清理，不依赖执行顺序。测试名描述外部可观察行为而不是实现细节，这样重构时用例不用跟着改。"}
T[67] = {"concept": "单元测试之所以不稳定，大多不是逻辑错，而是时间、网络、随机与全局状态在捣乱。把它们挡在测试边界之外，用例才确定。",
 "mechanism": "ESM 绑定在解析阶段确定，事后替换模块导出往往不生效，所以依赖注入比打补丁可靠。mock.method 适合替换对象方法，mock.timers 用虚拟时间推进，用完要 reset。",
 "practice": "把时钟、随机源、HTTP 客户端作为参数传进去，测试里给可控实现；mock 之后必须 reset，否则污染后续用例。领域层本就不碰 IO，也就不需要 mock 数据库。"}
T[68] = {"concept": "80% 覆盖率听起来让人安心，但它只说明代码被执行过，不说明断言有效。一个没有断言的用例也能把数字拉满。",
 "mechanism": "行、分支、函数覆盖率各自有盲区；变异测试给代码注入小改动（把 > 改成 >=、取反条件），看测试是否失败，能杀死变异体的用例才真正约束了行为。",
 "practice": "把预算投在核心逻辑的边界值与错误路径上，比把配置文件从 85% 推到 100% 更有价值。按模块风险设阈值，别一刀切追满分。"}
T[69] = {"concept": "性能优化最怕凭感觉。改完觉得快了，其实只是噪声；正确的做法是先建立可重复的基线，再只改热点。",
 "mechanism": "V8 会做常量折叠与死代码消除，所以基准必须预热并让结果被使用（累加到 sink 并输出）。宏压测看吞吐、P95/P99 与错误率，平均值对长尾不敏感。",
 "practice": "固定输入、预热次数与运行规格，多轮取中位数；把基线写进 JSON，CI 里退化超过 15% 即失败。CPU 不高但 P99 高时，瓶颈多半不在计算，要看事件循环延迟与 IO 等待。"}
T[70] = {"concept": "版本号是给依赖解析器与使用者看的契约：semver 范围依赖它决定能升级到哪个版本。改了行为却不升 MAJOR，等于把破坏性变更悄悄推给下游。",
 "mechanism": "MAJOR 表示不兼容、MINOR 表示兼容新增、PATCH 表示修复，预发布用 -rc.N。变更日志按用户可感知的变化组织，而不是按 commit 罗列，并标注迁移方式。",
 "practice": "流程固化为 check → build → --dry-run → version → publish → 干净目录 --omit=dev 验证。自动化到 dry-run 为止，最终 publish 保留人工确认点。"}
