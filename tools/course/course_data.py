# -*- coding: utf-8 -*-
"""Node.js 从零到资深 · 全站唯一数据源。

体系的任何结构性变更（阶段、讲次、场景、专题、附录）都只改这里，然后运行
`python3 tools/course/gen_course.py`。逐讲的正文内容在 content/part_*.py。

设计原则：
1. 十五个阶段按「认知负担」递进：先建直觉 → 语言与运行时 → 异步与 IO →
   底层机制 → 工程化 → 服务端与数据 → 稳定性与可观测 → 部署架构 → 源码 → 贯穿实战。
2. 每阶段末尾一个 capstone，把本阶段散落的知识点收束成可运行项目。
3. 参考课程覆盖的主题全部落位；参考课缺失的 JS 地基、事件循环、Stream、
   V8 / libuv 源码、TypeScript 工程化、云原生另设阶段补齐。
"""

# ---------------------------------------------------------------- 阶段
# key, slug, 名称, 一句话定位, 主题色, 讲次范围, 阶段导览引言
STAGES = [
    ("L0", "guide", "导学 · 建立地图", "先把 Node.js 放在整条请求链路里看清，再决定从哪一步开始",
     "#868e96", (1, 5),
     "很多人学 Node.js 的第一道坎不是语法，而是不知道它到底站在系统的哪个位置：既不是浏览器，也不只是「能跑 JS 的服务器」。这五讲不写业务逻辑，只做三件事——把运行时的边界画清楚、把环境一次装好、把十五个阶段的递进关系摊开。读完你会知道每一讲为什么排在这里，以及如果已经有经验，可以从哪里切入。"),
    ("L1", "basics", "JavaScript 语言地基", "把异步、闭包、原型、迭代这些 Node.js 天天依赖的语言语义夯实",
     "#2b8a3e", (6, 15),
     "Node.js 的绝大多数「玄学问题」最后都会追到 JavaScript 语言层面：为什么这个回调里的 this 变了，为什么闭包留住了一整块内存，为什么 Promise 的 then 比 setTimeout 先执行。这个阶段不教 API，只拆解语言语义与运行时的分工，并用手写 Promise 收束，让你后面读事件循环时不用边查边猜。"),
    ("L2", "runtime", "运行时、模块与包", "从架构总览到 CommonJS / ESM 双包、锁文件与 CLI 发布",
     "#1c7ed6", (16, 25),
     "从这里开始进入 Node.js 本体。你会看到 V8、libuv 与标准库各自负责什么，require 到底做了哪些事，ESM 与 CommonJS 为什么不能随便互引，以及一个包从 package.json 到全局指令要走几步。阶段末会把这些知识做成一个真正能发布、能全局调用的 CLI，而不是一堆零散示例。"),
    ("L3", "async", "事件循环与异步编程", "把一次 tick 走通，再谈微任务、线程池、并发控制与取消",
     "#7048e8", (26, 35),
     "事件循环是 Node.js 的分水岭：懂它的人写得出稳定服务，不懂它的人只会到处加 await。这个阶段把六个阶段、微任务队列、nextTick、libuv 线程池逐层拆开，再落到工程上真正会用到的上下文透传、并发上限、重试退避与取消信号。最后用带并发上限和取消能力的任务队列把整章收束。"),
    ("L4", "stream", "Stream、Buffer 与网络 IO", "用流和背压处理大数据，理解 TCP / UDP / HTTP 的字节边界",
     "#e8590c", (36, 44),
     "服务端真正区别于脚本的地方，是它要处理「比内存大、比请求久」的数据。这个阶段从四种流的状态机讲到 highWaterMark 与背压传播，再到 TCP 粘包与协议帧设计，最后做一个可背压的日志 ETL 管道。学完之后，看到 readFile 读整个大文件会本能地警觉。"),
    ("L5", "core", "V8、内存与 libuv 底层", "编译流水线、隐藏类、GC、堆快照与源码级句柄生命周期",
     "#495057", (45, 53),
     "到这里开始回答「为什么」：为什么同样两段代码性能差几倍，为什么内存一直涨不下来，为什么某些异步资源会阻止进程退出。你会读到 V8 的 Ignition / TurboFan、隐藏类与内联缓存、新生代老生代的回收策略，以及 libuv 里句柄与请求的生命周期。阶段末用一次完整的泄漏定位实战收束。"),
    ("L6", "concurrency", "多进程、线程与并发", "用 cluster、worker_threads 与进程守护把多核真正用起来",
     "#e8590c", (54, 61),
     "单线程不等于单核。这个阶段讲清 spawn / exec / fork 的差别、cluster 的端口共享与 sticky session、worker_threads 的消息传递与共享内存，以及生产环境绕不开的进程守护与优雅退出。最后一讲实现多进程任务调度器，把 CPU 密集任务从事件循环里彻底搬出去。"),
    ("L7", "engineering", "工程化、TypeScript 与测试", "从项目结构到类型设计、单测、压测与 npm 发布",
     "#0ca678", (62, 71),
     "能跑的脚本和能交付的工程之间，差的是结构、类型、测试与发布流程。这个阶段把分层边界、TypeScript 接入与类型设计、lint 门禁、node:test 与测试替身、覆盖率与压测、语义化版本与发布串成一条线，并用「把脚本重构成可发布的包」作为综合验收。"),
    ("L8", "web", "Web 服务与主流框架", "原生 http 起步，横向对照 Express / Koa / Fastify / Nest / Egg / Hono",
     "#1c7ed6", (72, 82),
     "先用原生 http 把请求、路由、请求体、内容协商亲手实现一遍，再看框架各自替你承担了什么：Express 的中间件链、Koa 的洋葱模型、Fastify 的 schema 序列化、Nest 的依赖注入、Egg 的约定式、Hono 的边缘运行时。之后补上 RESTful 契约、认证鉴权与实时推送，收束为生产级短链服务。"),
    ("L9", "data", "数据持久化与中间件", "SQL / ORM / MongoDB / Redis / 消息队列与一致性边界",
     "#7048e8", (83, 91),
     "业务复杂度最终会沉淀到数据层。这个阶段覆盖连接池与事务边界、ORM 选型与迁移、文档建模、Redis 数据结构与缓存三兄弟、消息队列与幂等，以及用 zod 把校验放在系统边界。综合项目是视频热度榜与推荐服务，正好对应参考课里的 Redis 实战，但会补上一致性与降级视角。"),
    ("L10", "security", "安全与稳定性", "OWASP 攻击面、注入与越权、供应链、限流熔断与错误兜底",
     "#c92a2a", (92, 100),
     "参考课程里这一块讲得很实，本站把它系统化：先画清 Node 应用的攻击面，再逐项拆注入、SSRF、原型污染、XSS / CSRF / CORS / CSP、越权与 JWT 误用、依赖供应链与密钥管理，最后落到限流算法、错误分类与进程加固。综合项目是给已有服务加一层安全网关。"),
    ("L11", "observability", "可观测与线上排查", "结构化日志、指标、APM 火焰图、ELK / Sentry、链路追踪与故障复盘",
     "#495057", (101, 108),
     "线上出问题时，能不能在十分钟内定位，取决于事前埋了什么。这个阶段覆盖结构化日志与 trace 关联、三类指标与 Grafana 看板、0x 火焰图与 CPU 剖析、ELK 检索建模、Sentry 错误聚合、OpenTelemetry 采样，以及健康检查与就绪探针。最后一讲用一次完整故障复盘把工具串成方法论。"),
    ("L12", "deploy", "部署、高可用与云原生", "Nginx / TLS / 负载均衡 / 灰度发布 / Docker / K8s / GitOps",
     "#1c7ed6", (109, 118),
     "这是第二门参考课的主场，也是「千万级」这个词的落点。从 Linux 进程资源与 ulimit 起步，经 Nginx 反向代理、HTTPS 与证书轮换、四层七层负载均衡与算法、RPC 负载均衡，到金丝雀 / 蓝绿 / 滚动发布、Docker 多阶段构建、K8s 探针与 HPA、CI/CD 与 GitOps，最后画出千万级流量的完整部署拓扑。"),
    ("L13", "advanced", "源码、性能与资深进阶", "Node 启动流程、libuv 源码、V8 Isolate、极致优化与运行时取舍",
     "#7048e8", (119, 125),
     "资深的标志不是会更多 API，而是能解释取舍。这个阶段读 Node 源码结构与启动流程、libuv 循环与线程池调度、V8 Isolate 与内存上限，做一次从剖析到热路径重写的完整优化，再看 N-API / WASM 插件沙箱与 Bun / Deno 的迁移成本，最后收束到架构设计和技术选型的方法论。"),
    ("L14", "projects", "工程实战贯穿线", "七个里程碑，把前十四阶段的能力拼成一套可上线的系统",
     "#c92a2a", (126, 132),
     "最后七讲不再引入新语法，而是把同一套业务从脚手架一路推到高可用集群：造脚手架、原生 Web 服务器、Express 重构与用户系统、持久化与 JWT、视频上传与 Redis 热度、三大框架重构对照、集群化收束。每个里程碑都明确承接上一阶段的产物，你会看到设计决策是怎么一步步被真实约束逼出来的。"),
]

# ---------------------------------------------------------------- 132 讲
# 编号|slug|标题|难度|分钟|目标|前置
LESSON_TSV = """
1|what-is-nodejs|开篇：Node.js 是什么，为什么值得学|入门|50|能说清 Node.js 在一次请求链路里的位置与能力边界|无
2|setup|环境与版本：Node LTS、版本管理与第一行代码|入门|50|能装好多版本 Node 并跑通第一个程序与调试器|第 001 讲
3|execution-model|从源码到执行：一次 node 命令的完整链路|入门|55|能复述从 CLI 到 V8 编译再到事件循环退出的全过程|第 002 讲
4|toolchain|工具链全景：包管理、调试、格式化与质量门禁|入门|50|能搭起一套可复用的本地开发与检查工具链|第 002 讲
5|roadmap|学习路线：十五个阶段如何递进|入门|45|能按自身基础选一条合适的学习路线|第 001 讲
6|ecmascript-v8|ECMAScript、宿主环境与 V8 的分工|基础|40|能区分语言标准、宿主 API 与引擎职责|第 003 讲
7|scope-closure|作用域、词法环境与闭包的真实代价|基础|45|能解释闭包持有的是变量环境而非值的拷贝|第 006 讲
8|this-prototype|this 绑定规则、原型链与 class 语法糖|基础|45|能准确判断任意调用点的 this 与属性查找路径|第 006 讲
9|types-coercion|类型系统、装箱与隐式转换的边界|基础|40|能预判比较、加减与真值判断的结果|第 006 讲
10|object-descriptors|属性描述符、Proxy 与 Reflect|基础|45|能用描述符控制对象行为并说明 Proxy 的开销|第 009 讲
11|iteration|迭代协议、生成器与惰性求值|基础|45|能实现自定义可迭代对象与惰性数据管道|第 007 讲
12|promise-state|Promise 状态机与 then 的调度语义|基础|50|能手写符合 A+ 基本语义的 then 链式调度|第 011 讲
13|async-await|async / await、错误传播与并发组合|基础|45|能把回调链改写成正确的并发或串行异步流程|第 012 讲
14|errors|异常类型、错误因果与异步栈|基础|40|能设计跨异步边界且不丢原因的错误对象|第 013 讲
15|capstone|阶段综合：手写符合 A+ 的 Promise|进阶|60|能实现并通过一组 Promise 语义自检用例|第 012 讲
16|architecture|Node.js 架构总览：V8 / libuv / 标准库|基础|40|能画出 Node 各层职责并指出阻塞发生在哪一层|第 003 讲
17|commonjs|CommonJS 加载原理、模块包装与 require 缓存|基础|50|能解释 require 的解析、包装、执行与缓存全过程|第 016 讲
18|esm|Node 中的 ESM：解析、实例化与求值|基础|50|能说明 ESM 与 CJS 在绑定与时机上的根本差异|第 017 讲
19|dual-package|双包共存、exports 映射与条件导出|进阶|50|能为同一个包写出可被两种模块系统正确消费的导出|第 018 讲
20|package-json|package.json 全字段与发布清单|基础|40|能写清包的入口、文件白名单与发布元数据|第 019 讲
21|dependency-tree|依赖树、锁文件与 npm / pnpm / yarn|进阶|50|能解释扁平化、幽灵依赖与锁文件的可复现性|第 020 讲
22|scripts-bin|npm scripts、生命周期与 bin 全局指令|基础|45|能把命令行工具注册成可全局执行的指令|第 020 讲
23|buffer|Buffer、TypedArray 与字符编码|基础|45|能在二进制与文本之间正确转换且不乱码|第 016 讲
24|fs|fs 模块：文件句柄、原子写与监听|基础|50|能写出崩溃安全的文件写入与可靠的变更监听|第 023 讲
25|capstone|阶段综合：发布一个可用的 CLI 包|进阶|60|能完成从脚手架到 npm publish 的完整闭环|第 022 讲
26|event-loop|事件循环六阶段与一次 tick 的完整路径|进阶|55|能逐阶段说清一次 tick 里回调的执行顺序|第 016 讲
27|microtasks|微任务队列、nextTick 与饥饿问题|进阶|50|能解释微任务插队导致的定时器饥饿|第 026 讲
28|timers|setTimeout / setInterval / setImmediate 的真实语义|进阶|45|能说明定时器为何不精确以及在哪个阶段执行|第 026 讲
29|threadpool|libuv 线程池与阻塞的分界线|进阶|50|能判断哪些 API 会用线程池以及如何调大小|第 026 讲
30|promise-internals|Promise 深入：thenable、聚合器与 unhandledRejection|进阶|50|能解释 Promise 组合器的失败语义与拒绝兜底|第 012 讲
31|async-errors|异步错误传播、边界与进程兜底|进阶|50|能设计不会吞错的异步错误边界与进程级兜底|第 014 讲
32|async-local-storage|AsyncLocalStorage 与请求级上下文|进阶|50|能实现跨异步调用透传 traceId 而不污染参数|第 031 讲
33|concurrency|并发控制：限流、批次、重试与退避|进阶|55|能实现有上限、可重试且不会压垮下游的并发|第 013 讲
34|abort|AbortController / AbortSignal 与可取消任务|进阶|45|能让 fetch、定时器与自定义任务响应取消信号|第 033 讲
35|capstone|阶段综合：带并发上限与取消能力的任务队列|高阶|60|能把限流、取消、重试与结果汇总整合成一个调度器|第 034 讲
36|stream-model|四种流、状态机与事件契约|进阶|50|能区分 Readable / Writable / Duplex / Transform 的职责|第 024 讲
37|backpressure|highWaterMark、pipe 与背压传播|进阶|55|能解释背压如何沿管道向上游传递|第 036 讲
38|transform|自定义 Transform 与对象模式|进阶|50|能实现可复用的转换流并支持对象模式|第 036 讲
39|large-files|大文件处理、逐行解析与内存边界|进阶|55|能用恒定内存处理远超内存大小的日志文件|第 037 讲
40|net-tcp|net 模块、TCP 粘包与协议帧设计|进阶|55|能设计长度前缀帧解决粘包与半包|第 036 讲
41|udp|UDP / dgram 与无连接通信|进阶|40|能说明 UDP 的边界、丢包与应用层可靠性|第 040 讲
42|http-core|原生 http / http2 与分块传输|进阶|55|能不依赖框架处理分块请求与流式响应|第 040 讲
43|compression|zlib、字符集与编码陷阱|基础|40|能正确压缩流式数据并处理字符集与 BOM|第 023 讲
44|capstone|阶段综合：可背压的日志 ETL 管道|高阶|60|能把读取、解析、转换、写出串成有背压的管道|第 038 讲
45|v8-pipeline|V8 编译流水线：解析、Ignition 与 TurboFan|高阶|55|能说明字节码、反馈向量与优化去优化的触发|第 016 讲
46|hidden-class|隐藏类、内联缓存与可优化写法|高阶|55|能写出形状稳定、可被内联缓存加速的热点代码|第 045 讲
47|heap-gc|堆布局、新生代 / 老生代与 GC 触发|高阶|55|能解释 Scavenge、Mark-Sweep 与内存上限的由来|第 045 讲
48|memory-leak|内存泄漏的常见形态与定位路径|高阶|55|能列举闭包、缓存、监听器与句柄四类泄漏|第 047 讲
49|heap-snapshot|堆快照、分配时间线与对比分析|高阶|55|能用两次快照的对比找出 retaining path|第 048 讲
50|libuv-loop|libuv 源码视角：句柄、请求与循环|高阶|60|能把 Node 的异步 API 映射到 uv_handle 与 uv_req|第 029 讲
51|handles|句柄、请求与异步资源的生命周期|高阶|50|能解释为什么某个句柄会阻止进程自然退出|第 050 讲
52|napi|N-API、原生插件与 WASM 沙箱|高阶|55|能说明 ABI 稳定性与插件沙箱的资源边界|第 050 讲
53|capstone|阶段综合：定位并修复一处真实泄漏|资深|65|能独立完成从复现、采样到修复验证的全过程|第 049 讲
54|child-process|spawn / exec / fork 与 stdio 管道|进阶|50|能按场景选对子进程 API 并安全处理输出|第 024 讲
55|cluster|cluster 主从模型、端口共享与 sticky session|高阶|55|能解释主进程如何把句柄分发给工作进程|第 054 讲
56|worker-threads|worker_threads、消息传递与线程池|高阶|55|能用 worker 池处理 CPU 密集任务|第 055 讲
57|shared-memory|SharedArrayBuffer、Atomics 与数据竞争|高阶|50|能用 Atomics 实现无锁计数并说明内存序|第 056 讲
58|ipc|进程间通信、序列化与协议设计|进阶|50|能设计带请求应答关联的多进程消息协议|第 054 讲
59|daemon|进程守护、PM2 与崩溃重启策略|进阶|45|能配置重启策略并避免无限崩溃循环|第 055 讲
60|graceful-exit|优雅退出：信号、连接排空与 SIGTERM|高阶|55|能实现不停机发布所需的连接排空逻辑|第 059 讲
61|capstone|阶段综合：多进程任务调度器|资深|65|能把 CPU 密集任务分发到进程池并稳定回收|第 056 讲
62|project-layout|项目结构、src 布局与分层边界|基础|40|能按依赖方向划分目录并避免循环依赖|第 025 讲
63|typescript-setup|TypeScript 接入：配置、编译与运行|基础|50|能在 ESM / CJS 项目里正确配置编译与类型检查|第 019 讲
64|type-design|类型设计：泛型、narrowing 与声明文件|进阶|55|能写出可推导、可收窄且带声明的公共 API|第 063 讲
65|lint-format|ESLint / Prettier / editorconfig 与门禁|基础|40|能把规范固化成提交前自动检查|第 062 讲
66|node-test|node:test 与单元测试的组织方式|基础|50|能用内置测试框架写出可重复的用例|第 062 讲
67|mock|测试替身：时间、网络、随机与模块替换|进阶|50|能把外部不确定性隔离在测试边界之外|第 066 讲
68|coverage|覆盖率、变异测试与测试有效性|进阶|50|能判断一份覆盖率报告是否真的说明问题|第 066 讲
69|benchmark|基准测试、性能回归与 Artillery 压测|进阶|55|能设计有基线与回归阈值的性能验证|第 068 讲
70|release|版本语义、变更日志与发布 npm|进阶|50|能完成语义化版本、变更日志与发布前自检|第 025 讲
71|capstone|阶段综合：把脚本重构成可发布的包|高阶|65|能把一次性脚本改造成分层、有测试、可发布的包|第 070 讲
72|http-server|原生 http 服务器：请求、路由与响应|基础|50|能不用框架实现路由分发与多种响应类型|第 042 讲
73|body-parse|请求体解析、上传与内容协商|基础|50|能安全解析 JSON、表单与 multipart 请求体|第 072 讲
74|express|Express：中间件链与路由分层|基础|50|能组织中间件顺序、错误处理与路由模块|第 072 讲
75|koa|Koa 洋葱模型与 Context 设计|进阶|50|能解释洋葱模型的执行次序与 ctx 的封装|第 074 讲
76|fastify|Fastify：schema、钩子与序列化性能|进阶|50|能用 JSON Schema 同时完成校验与快速序列化|第 074 讲
77|nest|Nest：模块、依赖注入与装饰器|进阶|55|能搭出模块化、可注入、可测试的控制器层|第 063 讲
78|egg-hono|Egg 约定式与 Hono 边缘运行时|进阶|45|能对照约定式框架与边缘运行时的取舍|第 074 讲
79|rest-openapi|RESTful 设计、幂等与 OpenAPI 契约|进阶|55|能设计出资源清晰、幂等可控并带契约的 API|第 074 讲
80|auth|Session / JWT / OAuth2 与鉴权中间件|进阶|55|能按场景选择会话方案并正确校验令牌|第 079 讲
81|realtime|WebSocket / SSE / 长轮询与实时推送|进阶|55|能为不同实时性需求选择推送方案并处理断线|第 042 讲
82|capstone|阶段综合：生产级短链服务|高阶|65|能把路由、存储、鉴权与限流整合成完整服务|第 080 讲
83|sql|SQL 建模、连接池与事务边界|进阶|55|能设计索引与事务边界并避免连接泄漏|第 072 讲
84|orm|Prisma / TypeORM / Sequelize 选型与迁移|进阶|55|能对比 ORM 抽象代价并管理迁移版本|第 083 讲
85|mongodb|MongoDB、Mongoose 与文档建模|基础|50|能按读写模式设计文档结构与索引|第 083 讲
86|redis-core|Redis 数据结构与 Node 客户端|基础|50|能为计数、排行、去重选对数据结构|第 083 讲
87|cache-pattern|缓存穿透 / 击穿 / 雪崩与一致性|进阶|55|能设计空值、互斥重建与过期打散方案|第 086 讲
88|mq|消息队列：BullMQ / RabbitMQ / Kafka|进阶|55|能设计可重试、可追踪的异步任务流|第 086 讲
89|idempotency|幂等、分布式锁与最终一致|进阶|55|能用幂等键与锁避免重复消费造成的副作用|第 088 讲
90|validation|zod 校验、DTO 与边界防护|基础|45|能把校验集中在系统边界并生成类型|第 064 讲
91|capstone|阶段综合：视频热度榜与推荐服务|高阶|65|能用 Redis 有序集合实现热度与推荐闭环|第 087 讲
92|owasp|OWASP Top 10 与 Node 应用的攻击面|进阶|50|能列出自己服务的输入面与信任边界|第 082 讲
93|injection|注入、SSRF、路径遍历与原型污染|进阶|55|能识别并堵住四类高频注入路径|第 090 讲
94|xss-csrf|XSS / CSRF / CORS / CSP 的防线|进阶|55|能配置响应头与令牌校验形成纵深防御|第 080 讲
95|authz|越权、会话固定与 JWT 常见误用|进阶|50|能区分认证与授权并修掉水平越权|第 080 讲
96|supply-chain|依赖供应链、锁文件审计与密钥管理|进阶|50|能建立依赖审计、最小权限与轮换流程|第 021 讲
97|rate-limit|限流算法与熔断降级|进阶|55|能实现令牌桶并说明熔断状态机|第 033 讲
98|error-strategy|错误分类、重试策略与兜底|进阶|50|能按可重试性分类错误并设计退避|第 031 讲
99|hardening|进程加固、权限最小化与 HTTP 头|进阶|45|能收紧运行权限与默认响应头|第 092 讲
100|capstone|阶段综合：给服务加一层安全网关|高阶|65|能把校验、限流、鉴权与审计串成一道网关|第 097 讲
101|logging|结构化日志、级别与 trace 关联|进阶|50|能输出可检索、可关联且不打爆磁盘的日志|第 032 讲
102|metrics|三类指标、StatsD 与 Grafana 看板|进阶|50|能为服务选出真正能预警的指标|第 101 讲
103|apm-flame|APM、0x 火焰图与 CPU 剖析|高阶|55|能从火焰图定位到具体热点函数|第 045 讲
104|elk|ELK 日志平台与检索建模|进阶|50|能设计索引与字段以支持快速检索|第 101 讲
105|sentry|Sentry 错误聚合、source map 与告警|进阶|50|能把错误按指纹聚合而不是按条数刷屏|第 031 讲
106|tracing|分布式追踪、OpenTelemetry 与采样|高阶|55|能串起跨服务的 span 并控制采样成本|第 032 讲
107|health-check|健康检查、就绪探针与优雅摘流|进阶|45|能区分存活与就绪并正确摘流量|第 060 讲
108|capstone|阶段综合：一次线上故障的完整复盘|资深|65|能按时间线还原故障并给出可验证的改进项|第 103 讲
109|linux-runtime|Linux 基础、进程资源与 ulimit|基础|45|能看懂线上进程的资源限制与文件描述符|第 059 讲
110|nginx|Nginx 反向代理、静态与缓存|基础|50|能配置反向代理、静态托管与缓存策略|第 072 讲
111|https|TLS / HTTPS / HSTS 与证书轮换|进阶|50|能说明握手开销、证书链与自动续期|第 110 讲
112|load-balancing|四层七层、LVS / Nginx 与负载均衡算法|进阶|55|能对比常见算法并说明会话保持的代价|第 110 讲
113|rpc-balance|RPC 负载均衡与服务发现|高阶|50|能设计客户端发现与权重新热的机制|第 112 讲
114|release-strategy|金丝雀 / 蓝绿 / 滚动与灰度回滚|进阶|55|能按风险等级选发布策略并设计回滚条件|第 060 讲
115|docker|Docker 多阶段构建与镜像瘦身|基础|50|能写出层数少、非 root、含锁文件的镜像|第 062 讲
116|k8s|Kubernetes 部署、探针与 HPA|高阶|55|能配置资源限制、探针与自动扩缩|第 115 讲
117|cicd|CI/CD、GitOps 与可复现构建|进阶|50|能把构建、测试、发布串成可审计流水线|第 070 讲
118|capstone|阶段综合：千万级流量的部署拓扑|资深|65|能画出从 DNS 到多区域容灾的完整拓扑|第 116 讲
119|node-source|Node 源码结构与启动流程|高阶|55|能从入口跟到环境创建与事件循环启动|第 050 讲
120|libuv-source|libuv 事件循环源码与线程池调度|资深|60|能读懂 uv_run 各阶段与线程池提交路径|第 050 讲
121|v8-embed|V8 Isolate、嵌入与内存上限|资深|55|能解释 isolate、context 与堆限制的关系|第 047 讲
122|optimization|极致优化：从剖析到热路径重写|资深|60|能完成一次有数据支撑的热路径优化|第 103 讲
123|addon-wasm|原生插件、N-API 与 WASM 插件沙箱|资深|55|能评估插件方案的 ABI、性能与隔离成本|第 052 讲
124|runtimes|Bun / Deno / Node 的取舍与迁移|高阶|50|能按兼容性、生态与运维成本做运行时选型|第 019 讲
125|capstone|阶段综合：架构设计与技术选型|资深|65|能写出有约束、有取舍、有演进路径的设计文档|第 122 讲
126|scaffold-cli|实战一：打造自己的脚手架工具|进阶|60|能用 commander 与交互式问答做出可发布的脚手架|第 025 讲
127|native-http|实战二：原生 Node 构建 Web 服务器|进阶|60|能用原生模块搭出路由、请求体与响应分层|第 072 讲
128|express-refactor|实战三：Express 重构与用户系统|进阶|65|能用中间件与分层结构重构原生服务器|第 074 讲
129|data-layer|实战四：持久化、校验与 JWT 鉴权|高阶|65|能把注册登录、校验与令牌串成完整闭环|第 085 讲
130|media-platform|实战五：视频上传、VoD 与 Redis 热度|高阶|70|能实现上传、分页、订阅、评论与热度推荐|第 091 讲
131|framework-migration|实战六：Koa / Egg / Nest 三框架重构对照|高阶|70|能在保持接口不变的前提下完成框架迁移|第 077 讲
132|high-availability|实战七：从单体到高可用集群收束|资深|75|能把贯穿项目升级为可灰度、可观测、可容灾的集群|第 118 讲
"""

# ---------------------------------------------------------------- 工程场景
# 分类|场景名|你会练到什么|难度1-5|建议前置|落点链接
SCENARIO_TSV = """
命令行与工具链|可发布的脚手架 CLI|commander、交互式问答、模板下载、进度提示与 npm 发布|2|L2 运行时|/projects/scaffold-cli
命令行与工具链|批量文件整理器|流式遍历、dry-run、审计日志与可撤销路径|2|L4 流|/stream/large-files
命令行与工具链|代码生成器与模板引擎|AST 解析、模板渲染、插件注册与入口点|3|L2 运行时|/advanced/optimization
命令行与工具链|日志实时查看器|文件监听、逐行读取、高亮与背压控制|2|L4 流|/stream/capstone
命令行与工具链|发布流水线脚本|语义化版本、变更日志、预发布校验|3|L7 工程化|/engineering/release
文件与数据管道|大日志 ETL 管道|Transform、对象模式、脏数据隔离与窗口聚合|3|L4 流|/stream/capstone
文件与数据管道|CSV 与 SQL 查询工具|流式解析、表达式求值与批量写入|3|L4 流|/stream/transform
文件与数据管道|图片批量压缩服务|zlib、流式转换、并发上限与内存边界|3|L4 流|/stream/compression
文件与数据管道|增量备份与归档|原子写、校验和、断点续传与清理策略|3|L2 运行时|/runtime/fs
文件与数据管道|字符集修复工具|Buffer、BOM、编码探测与无损转换|2|L2 运行时|/stream/compression
网络服务|生产级短链服务|Base62、缓存、限流、301/302 与压测|3|L8 Web|/web/capstone
网络服务|RESTful 开放平台 API|OpenAPI、幂等键、版本策略与契约测试|4|L8 Web|/web/rest-openapi
网络服务|文件上传与对象存储|multipart、上传校验、ETag 与预签名直传|3|L8 Web|/web/body-parse
网络服务|BFF 聚合层|并行下游调用、超时、部分失败与字段裁剪|4|L8 Web|/async/concurrency
网络服务|API 网关|路由、鉴权、限流、审计与灰度分流|4|L10 安全|/security/capstone
实时通信|多人聊天室|WebSocket 握手、心跳、房间广播与断线重连|3|L8 Web|/web/realtime
实时通信|在线状态与协同光标|连接注册表、节流广播与状态合并|4|L8 Web|/web/realtime
实时通信|SSE 任务进度推送|分块传输、重连与 Last-Event-ID 续传|3|L4 流|/stream/http-core
实时通信|跨实例消息广播|Redis Pub/Sub、粘性会话与一致性边界|4|L9 数据|/data/redis-core
实时通信|实时指标大盘|采样、聚合窗口、背压与推送频率控制|4|L11 可观测|/observability/metrics
数据与存储|订单库建模与事务|索引、连接池、隔离级别与死锁排查|3|L9 数据|/data/sql
数据与存储|内容库文档建模|嵌入与引用、索引与聚合管道|3|L9 数据|/data/mongodb
数据与存储|视频热度排行榜|有序集合、时间衰减与分页游标|3|L9 数据|/data/capstone
数据与存储|缓存一致性方案|旁路缓存、延迟双删与最终一致|4|L9 数据|/data/cache-pattern
数据与存储|日志检索服务|倒排思路、字段建模与查询 DSL|4|L9 数据|/observability/elk
微服务与中间件|自研 RPC 框架|协议帧、序列化、超时与错误传播|4|L4 流|/stream/net-tcp
微服务与中间件|分布式任务队列|可靠投递、重试退避、死信与可观测|4|L9 数据|/data/mq
微服务与中间件|分布式锁与幂等|租约、看门狗与幂等键去重|4|L9 数据|/data/idempotency
微服务与中间件|服务发现与客户端负载均衡|权重、健康摘除与注册心跳|4|L12 部署|/deploy/rpc-balance
微服务与中间件|配置中心客户端|长轮询、本地缓存与变更推送|3|L7 工程化|/engineering/project-layout
测试与质量|核心模块单测套件|node:test、替身隔离与参数化用例|2|L7 工程化|/engineering/node-test
测试与质量|接口契约测试|OpenAPI 驱动、消费者契约与 CI 门禁|3|L8 Web|/web/rest-openapi
测试与质量|端到端关键路径|登录到下单、环境隔离与失败截图|3|L7 工程化|/engineering/mock
测试与质量|性能基线与回归|基准、压测、阈值与火焰图联动|4|L7 工程化|/engineering/benchmark
测试与质量|覆盖率门禁|行/分支覆盖、变异测试与有效性评估|3|L7 工程化|/engineering/coverage
安全与治理|统一鉴权网关|JWT 校验、刷新、撤销与审计日志|4|L10 安全|/web/auth
安全与治理|CSRF 与 XSS 加固|同源校验、令牌、转义与 CSP|3|L10 安全|/security/xss-csrf
安全与治理|依赖供应链审计|锁文件、来源白名单、SBOM 与告警|3|L10 安全|/security/supply-chain
安全与治理|密钥托管与轮换|环境变量、最小权限、泄漏检测|4|L10 安全|/security/supply-chain
安全与治理|上传文件安全网关|类型校验、路径遍历、大小与病毒扫描|3|L10 安全|/security/injection
可观测与 SRE|结构化日志平台|字段规范、trace 关联、分级与采样|3|L11 可观测|/observability/logging
可观测与 SRE|指标看板与告警|RED/USE 指标、阈值与告警降噪|3|L11 可观测|/observability/metrics
可观测与 SRE|全链路追踪|OpenTelemetry、span 传播与采样策略|4|L11 可观测|/observability/tracing
可观测与 SRE|错误聚合平台|Sentry 指纹、source map 与归属路由|3|L11 可观测|/observability/sentry
可观测与 SRE|故障复盘机制|时间线、根因、改进项与验证方式|4|L11 可观测|/observability/capstone
部署与云原生|多阶段镜像构建|层数、非 root、锁文件与冷启动|3|L12 部署|/deploy/docker
部署与云原生|K8s 部署与 HPA|资源限制、探针、优雅退出与扩缩|4|L12 部署|/deploy/k8s
部署与云原生|金丝雀灰度发布|流量比例、指标联动与自动回滚|4|L12 部署|/deploy/release-strategy
部署与云原生|健康检查与优雅摘流|存活/就绪分离、连接排空与 SIGTERM|3|L12 部署|/observability/health-check
部署与云原生|多区域容灾拓扑|DNS、四层七层、故障转移与数据一致性|5|L12 部署|/deploy/capstone
性能与底层|CPU 火焰图定位|0x、采样、热点函数与优化验证|4|L11 可观测|/observability/apm-flame
性能与底层|内存泄漏排查|堆快照对比、retaining path 与修复|4|L5 核心|/core/capstone
性能与底层|事件循环延迟诊断|延迟直方图、阻塞定位与任务拆分|4|L3 异步|/async/threadpool
性能与底层|N-API 热点加速|ABI 稳定、参数转换与回退路径|5|L13 资深|/advanced/addon-wasm
性能与底层|WASM 插件沙箱|导入白名单、内存上限与资源隔离|5|L13 资深|/core/napi
前端协同|服务端渲染与流式输出|模板、流式 HTML、注水与缓存|3|L8 Web|/web/capstone
前端协同|构建工具插件|模块解析、虚拟模块与 HMR 钩子|3|L2 运行时|/runtime/esm
前端协同|Monorepo 工具链|工作区、共享配置与增量构建|3|L7 工程化|/engineering/project-layout
前端协同|组件文档站生成器|AST 提取、类型解析与静态产出|4|L7 工程化|/engineering/type-design
前端协同|本地开发代理|请求转发、mock、HTTPS 与热更新|2|L12 部署|/deploy/nginx
"""

# ---------------------------------------------------------------- 专题补遗
# slug|标题|简介|难度|所属主题
TOPIC_TSV = """
web-security|Web 安全纵深：从攻击面到防线|把 OWASP、CSRF/XSS/SSRF/越权/HPP/目录遍历/计时攻击逐项拆开并给出服务端校验实现|高阶|安全与治理
apm|APM 与火焰图实战|0x、clinic、Grafana 与 Alinode 的指标口径、采集方式与看板搭建|高阶|可观测与 SRE
elk-sentry|日志与错误平台搭建|ELK 索引建模、检索语法、Sentry 指纹聚合与告警降噪|进阶|可观测与 SRE
graceful-exit|优雅退出与发布策略|SIGTERM 排空、健康检查、PM2、金丝雀/蓝绿/滚动与回滚条件|高阶|部署与云原生
load-balancing|负载均衡与网关深潜|四层七层、LVS/Nginx/DNS、负载均衡算法与 RPC 侧负载均衡|高阶|部署与云原生
memory-leak|内存泄漏排查实战|堆快照对比、retaining path、V8 GC 日志与四类典型泄漏复现|资深|性能与底层
testing-deep|测试体系深潜|Mocha/FIRST、node:test、Artillery 压测、契约测试与覆盖率有效性|进阶|测试与质量
cli-scaffold|脚手架与 CLI 工程|commander、inquirer、模板下载、进度样式与发布到 npm|进阶|命令行与工具链
framework-compare|五大框架对照重构|Express/Koa/Egg/Nest/Fastify 的中间件模型、依赖注入与同一业务的四种写法|高阶|网络服务
ts-nodejs|TypeScript 工程化深潜|配置矩阵、类型设计、装饰器与 DI、声明文件与 d.ts 发布|进阶|工程化
interview|高频面试与异步执行逻辑|事件循环输出题、Promise 链、async/await、闭包与 this 的系统拆解|进阶|面试与能力
reference-map|参考课程对照与学习路线|两门慕课课程的全部章节映射到本站讲次，并给出补遗落点与选路建议|入门|导学
"""

# ---------------------------------------------------------------- 附录页
# slug|标题|栏目
APPENDIX = [
    ("cheatsheet", "语法与标准库速查表", "practice"),
    ("pitfalls", "常见坑与反模式", "practice"),
    ("faq", "零基础常见问题", "practice"),
    ("interview", "面试与能力自评", "practice"),
    ("ecosystem", "Node.js 生态与选型地图", "practice"),
    ("glossary", "术语表", "practice"),
]


def _rows(tsv, width):
    out = []
    for line in tsv.strip().splitlines():
        parts = [p.strip() for p in line.split("|")]
        if len(parts) != width:
            raise ValueError(f"字段数不符（期望 {width}）：{line}")
        out.append(parts)
    return out


LESSONS = []
for n, slug, title, level, minutes, goal, prereq in _rows(LESSON_TSV, 7):
    stage = next(s for s in STAGES if s[5][0] <= int(n) <= s[5][1])
    LESSONS.append({
        "n": int(n), "slug": slug, "title": title, "level": level,
        "minutes": int(minutes), "goal": goal, "prereq": prereq,
        "stage": stage[0], "dir": stage[1],
        "path": f"/{stage[1]}/{slug}",
    })

SCENARIOS = []
for cat, name, desc, level, prereq, link in _rows(SCENARIO_TSV, 6):
    SCENARIOS.append({
        "cat": cat, "name": name, "desc": desc,
        "level": int(level), "prereq": prereq, "link": link,
    })

TOPICS = []
for slug, title, desc, level, theme in _rows(TOPIC_TSV, 5):
    TOPICS.append({
        "slug": slug, "title": title, "desc": desc,
        "level": level, "theme": theme, "path": f"/topics/{slug}",
    })

# 场景分类，顺序即首页标签顺序
SCENARIO_CATS = ["全部"] + list(dict.fromkeys(s["cat"] for s in SCENARIOS))

# 供校验器使用：所有合法的站内链接前缀
VALID_DIRS = {s[1] for s in STAGES} | {"topics", "practice", "examples", "about", "guide"}

assert len(LESSONS) == 132, len(LESSONS)
assert [l["n"] for l in LESSONS] == list(range(1, 133))
# slug 允许跨阶段复用（如各阶段的 capstone），站内路径必须唯一
assert len({(l["dir"], l["slug"]) for l in LESSONS}) == 132
assert len({l["path"] for l in LESSONS}) == 132
assert len(SCENARIOS) >= 55, len(SCENARIOS)
assert len(TOPICS) == 12, len(TOPICS)
