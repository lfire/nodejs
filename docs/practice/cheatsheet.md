---
title: 语法与标准库速查表
description: 按阶段整理的 132 讲核心结论与模块索引。
---

# 语法与标准库速查表

下表按阶段列出每讲最该记住的一条结论；点击讲次可回到完整推导。

## L0 · 导学 · 建立地图

| 讲次 | 主题 | 速记要点 |
| --- | --- | --- |
| 001 | [开篇：Node.js 是什么，为什么值得学](/guide/what-is-nodejs) | Node.js = JS 引擎 + 调度层 + 内置模块，语言本身仍是 JavaScript |
| 002 | [环境与版本：Node LTS、版本管理与第一行代码](/guide/setup) | 偶数版本 10 月进 LTS，生产选 LTS 而不是 Current |
| 003 | [从源码到执行：一次 node 命令的完整链路](/guide/execution-model) | 启动顺序：参数 → Isolate/Context → 模块图 → 求值 → 事件循环 → 退出 |
| 004 | [工具链全景：包管理、调试、格式化与质量门禁](/guide/toolchain) | 格式化、lint、类型、测试检查的对象不同，不能互相替代 |
| 005 | [学习路线：十五个阶段如何递进](/guide/roadmap) | 十五个阶段按四段递进：直觉 → 机制 → 工程 → 架构 |

## L1 · JavaScript 语言地基

| 讲次 | 主题 | 速记要点 |
| --- | --- | --- |
| 006 | [ECMAScript、宿主环境与 V8 的分工](/basics/ecmascript-v8) | ECMAScript 定语义、宿主定 API、V8 定编译与内存策略 |
| 007 | [作用域、词法环境与闭包的真实代价](/basics/scope-closure) | 闭包持有词法环境的引用，不是创建时值的快照 |
| 008 | [this 绑定规则、原型链与 class 语法糖](/basics/this-prototype) | this 由调用形式决定，不由定义位置决定；箭头函数走词法 this |
| 009 | [类型系统、装箱与隐式转换的边界](/basics/types-coercion) | + 有字符串参与就拼接，- * / 走数值转换 |
| 010 | [属性描述符、Proxy 与 Reflect](/basics/object-descriptors) | 属性描述符决定可枚举、可写、可配置，defineProperty 默认全 false |
| 011 | [迭代协议、生成器与惰性求值](/basics/iteration) | 可迭代提供 `Symbol.iterator`，迭代器提供 `next()`，生成器两者兼备 |
| 012 | [Promise 状态机与 then 的调度语义](/basics/promise-state) | Promise 三态单向迁移一次，结果锁定 |
| 013 | [async / await、错误传播与并发组合](/basics/async-await) | await 让出的是函数执行权，不阻塞线程 |
| 014 | [异常类型、错误因果与异步栈](/basics/errors) | 用 { cause } 保留原始异常，包装时不丢根因 |
| 015 | [阶段综合：手写符合 A+ 的 Promise](/basics/capstone) | Promise 核心 = 状态锁定 + 回调异步调度 + then 返回新 Promise |

## L2 · 运行时、模块与包

| 讲次 | 主题 | 速记要点 |
| --- | --- | --- |
| 016 | [Node.js 架构总览：V8 / libuv / 标准库](/runtime/architecture) | Node = V8 + 标准库/C++ 绑定 + libuv + 内核 |
| 017 | [CommonJS 加载原理、模块包装与 require 缓存](/runtime/commonjs) | require = 解析 → 补全 → 读取 → 包装 → 执行 → 缓存 |
| 018 | [Node 中的 ESM：解析、实例化与求值](/runtime/esm) | ESM 三阶段：解析建图 → 实例化建绑定 → 求值填值 |
| 019 | [双包共存、exports 映射与条件导出](/runtime/dual-package) | exports 是包的公开边界，存在时未列出子路径不可访问 |
| 020 | [package.json 全字段与发布清单](/runtime/package-json) | exports 优先于 main，且是包的公开边界 |
| 021 | [依赖树、锁文件与 npm / pnpm / yarn](/runtime/dependency-tree) | 锁文件记录精确版本与完整性哈希，是可复现构建的依据 |
| 022 | [npm scripts、生命周期与 bin 全局指令](/runtime/scripts-bin) | npm 执行 scripts 时注入 PATH 与 npm_package_* 环境变量 |
| 023 | [Buffer、TypedArray 与字符编码](/runtime/buffer) | Buffer 是 Uint8Array 子类，内存在 V8 堆外并池化 |
| 024 | [fs 模块：文件句柄、原子写与监听](/runtime/fs) | 同步 fs 只用于启动期，运行时用 Promise API 或流 |
| 025 | [阶段综合：发布一个可用的 CLI 包](/runtime/capstone) | CLI 分三层：bin 管参数与退出码、core 管纯逻辑、args 管解析 |

## L3 · 事件循环与异步编程

| 讲次 | 主题 | 速记要点 |
| --- | --- | --- |
| 026 | [事件循环六阶段与一次 tick 的完整路径](/async/event-loop) | 六阶段顺序：timers → pending → idle/prepare → poll → check → close |
| 027 | [微任务队列、nextTick 与饥饿问题](/async/microtasks) | 在宏任务回调内 nextTickQueue 先于 microTaskQueue 排空；ESM 模块顶层是例外 |
| 028 | [setTimeout / setInterval / setImmediate 的真实语义](/async/timers) | setTimeout 的延迟是最早检查时间，不是精确执行时间 |
| 029 | [libuv 线程池与阻塞的分界线](/async/threadpool) | 文件/DNS/部分 crypto 与 zlib 走默认 4 线程的 libuv 池 |
| 030 | [Promise 深入：thenable、聚合器与 unhandledRejection](/async/promise-internals) | await 会异步展开 thenable，需防不 settle 的第三方对象 |
| 031 | [异步错误传播、边界与进程兜底](/async/async-errors) | await 能把 rejection 带回当前栈，回调与事件不能 |
| 032 | [AsyncLocalStorage 与请求级上下文](/async/async-local-storage) | ALS 基于异步资源树传播上下文，能穿过 await 与微任务 |
| 033 | [并发控制：限流、批次、重试与退避](/async/concurrency) | 并发控制 = 限制在途数量，使其匹配下游容量 |
| 034 | [AbortController / AbortSignal 与可取消任务](/async/abort) | 取消是协作式协议，signal 只广播状态 |
| 035 | [阶段综合：带并发上限与取消能力的任务队列](/async/capstone) | 调度器 = 固定 worker + 队列游标 + 结果按序写回 |

## L4 · Stream、Buffer 与网络 IO

| 讲次 | 主题 | 速记要点 |
| --- | --- | --- |
| 036 | [四种流、状态机与事件契约](/stream/stream-model) | 四种流按能力划分，流动/暂停是按消费方式划分 |
| 037 | [highWaterMark、pipe 与背压传播](/stream/backpressure) | highWaterMark 是触发写暂停的阈值，不是硬容量 |
| 038 | [自定义 Transform 与对象模式](/stream/transform) | _transform 处理一段、`this.push` 输出、`cb()` 收尾，三者缺一不可 |
| 039 | [大文件处理、逐行解析与内存边界](/stream/large-files) | 恒定内存 = 流式读 + 按记录解析 + 背压写 + 不全量聚合 |
| 040 | [net 模块、TCP 粘包与协议帧设计](/stream/net-tcp) | TCP 是字节流，不保留 write 边界 |
| 041 | [UDP / dgram 与无连接通信](/stream/udp) | UDP 无连接、按数据报交付，天然没有粘包 |
| 042 | [原生 http / http2 与分块传输](/stream/http-core) | req 是 Readable、res 是 Writable，理解协议先看流 |
| 043 | [zlib、字符集与编码陷阱](/stream/compression) | zlib 的流接口纳入背压，gzipSync 只适合小数据 |
| 044 | [阶段综合：可背压的日志 ETL 管道](/stream/capstone) | ETL 管道 = 成帧 → 过滤脱敏 → 聚合 → 压缩写出 |

## L5 · V8、内存与 libuv 底层

| 讲次 | 主题 | 速记要点 |
| --- | --- | --- |
| 045 | [V8 编译流水线：解析、Ignition 与 TurboFan](/core/v8-pipeline) | V8 走 Parser → Ignition 字节码 → TurboFan 优化机器码 |
| 046 | [隐藏类、内联缓存与可优化写法](/core/hidden-class) | 隐藏类按属性添加顺序建立转换链，形状稳定才能走固定偏移访问 |
| 047 | [堆布局、新生代 / 老生代与 GC 触发](/core/heap-gc) | 新生代 Scavenge 复制存活者，老生代标记-清除/整理 |
| 048 | [内存泄漏的常见形态与定位路径](/core/memory-leak) | 泄漏 = 从 GC root 出发仍可达；定位就是找 retaining path |
| 049 | [堆快照、分配时间线与对比分析](/core/heap-snapshot) | 堆快照靠 Inspector 协议流式产出，写 .heapsnapshot 后用 DevTools 分析 |
| 050 | [libuv 源码视角：句柄、请求与循环](/core/libuv-loop) | libuv 用 uv_handle_t 表示长期资源、uv_req_t 表示一次操作 |
| 051 | [句柄、请求与异步资源的生命周期](/core/handles) | 异步资源有 asyncId/type/triggerAsyncId，生命周期由 async_hooks 暴露 |
| 052 | [N-API、原生插件与 WASM 沙箱](/core/napi) | N-API 提供稳定 ABI，让原生插件跨 Node 版本复用 |
| 053 | [阶段综合：定位并修复一处真实泄漏](/core/capstone) | 泄漏排查五步：复现 → 基线 → 加压 → 追链 → 验证 |

## L6 · 多进程、线程与并发

| 讲次 | 主题 | 速记要点 |
| --- | --- | --- |
| 054 | [spawn / exec / fork 与 stdio 管道](/concurrency/child-process) | exec 经 shell、execFile/spawn 参数化，后者才能避免注入 |
| 055 | [cluster 主从模型、端口共享与 sticky session](/concurrency/cluster) | cluster = 主进程持有监听句柄 + 多 worker 分摊连接 |
| 056 | [worker_threads、消息传递与线程池](/concurrency/worker-threads) | worker 各有 Isolate 与事件循环，通信靠 postMessage |
| 057 | [SharedArrayBuffer、Atomics 与数据竞争](/concurrency/shared-memory) | SAB 让线程共享同一块内存，也引入数据竞争 |
| 058 | [进程间通信、序列化与协议设计](/concurrency/ipc) | IPC 协议必须有 id、结构化 error 与超时清理 |
| 059 | [进程守护、PM2 与崩溃重启策略](/concurrency/daemon) | 守护进程按退出原因决定是否拉起，必须限频 |
| 060 | [优雅退出：信号、连接排空与 SIGTERM](/concurrency/graceful-exit) | 优雅退出四步：摘流 → stop 监听 → 清资源 → 兜底退出 |
| 061 | [阶段综合：多进程任务调度器](/concurrency/capstone) | 调度器 = 队列 + 在途 Map + 固定 worker + 按 id 写回 |

## L7 · 工程化、TypeScript 与测试

| 讲次 | 主题 | 速记要点 |
| --- | --- | --- |
| 062 | [项目结构、src 布局与分层边界](/engineering/project-layout) | 分层本质是依赖方向：入口 → 应用 → 领域 ← 基础设施 |
| 063 | [TypeScript 接入：配置、编译与运行](/engineering/typescript-setup) | TypeScript 配置要与 Node 的模块规则对齐，ESM 用 NodeNext 成对设置 |
| 064 | [类型设计：泛型、narrowing 与声明文件](/engineering/type-design) | 泛型保留输入输出关系，判别联合让分支类型精确 |
| 065 | [ESLint / Prettier / editorconfig 与门禁](/engineering/lint-format) | Prettier 管排版、ESLint 管语义，职责必须分离 |
| 066 | [node:test 与单元测试的组织方式](/engineering/node-test) | `node:test` 自带 test/describe/hooks，Node 20+ 无需额外依赖 |
| 067 | [测试替身：时间、网络、随机与模块替换](/engineering/mock) | 测试不稳定的根源是时间/网络/随机/全局状态 |
| 068 | [覆盖率、变异测试与测试有效性](/engineering/coverage) | 覆盖率只说明代码被执行，不说明断言有效 |
| 069 | [基准测试、性能回归与 Artillery 压测](/engineering/benchmark) | 微基准要预热、足量迭代并让结果被使用 |
| 070 | [版本语义、变更日志与发布 npm](/engineering/release) | semver 是给依赖解析器与使用者看的兼容契约 |
| 071 | [阶段综合：把脚本重构成可发布的包](/engineering/capstone) | 重构顺序：识别外部依赖 → 抽纯规则 → 装配入口 → 补门禁 |

## L8 · Web 服务与主流框架

| 讲次 | 主题 | 速记要点 |
| --- | --- | --- |
| 072 | [原生 http 服务器：请求、路由与响应](/web/http-server) | 原生服务器 = 路由表 + 方法分发 + 统一错误边界 |
| 073 | [请求体解析、上传与内容协商](/web/body-parse) | 请求体三道边界：体积、类型、结构 |
| 074 | [Express：中间件链与路由分层](/web/express) | Express = 按注册顺序执行的中间件链，`next()` 移交控制权 |
| 075 | [Koa 洋葱模型与 Context 设计](/web/koa) | Koa 洋葱模型：await `next()` 前请求阶段、后响应阶段 |
| 076 | [Fastify：schema、钩子与序列化性能](/web/fastify) | Fastify 以 JSON Schema 为核心：校验、文档、序列化共用一份契约 |
| 077 | [Nest：模块、依赖注入与装饰器](/web/nest) | Nest = Module 组织边界 + Controller 处理 HTTP + Provider 承载逻辑 |
| 078 | [Egg 约定式与 Hono 边缘运行时](/web/egg-hono) | Egg 用约定目录与插件换团队一致性，定制要走扩展点 |
| 079 | [RESTful 设计、幂等与 OpenAPI 契约](/web/rest-openapi) | URL 描述资源、方法描述操作，状态码要落在正确语义上 |
| 080 | [Session / JWT / OAuth2 与鉴权中间件](/web/auth) | 认证与授权是两件事，JWT 只解决前者的一部分 |
| 081 | [WebSocket / SSE / 长轮询与实时推送](/web/realtime) | WebSocket 双向、SSE 单向自动重连、长轮询是兼容兜底 |
| 082 | [阶段综合：生产级短链服务](/web/capstone) | 短链 = 读多写少 + 热点集中，同步路径越短越好 |

## L9 · 数据持久化与中间件

| 讲次 | 主题 | 速记要点 |
| --- | --- | --- |
| 083 | [SQL 建模、连接池与事务边界](/data/sql) | 索引用 EXPLAIN 验证，注意最左前缀与失效写法 |
| 084 | [Prisma / TypeORM / Sequelize 选型与迁移](/data/orm) | ORM 换效率，代价是查询不可见与迁移复杂度 |
| 085 | [MongoDB、Mongoose 与文档建模](/data/mongodb) | 嵌入 vs 引用由读写模式、增长性与一致性边界决定 |
| 086 | [Redis 数据结构与 Node 客户端](/data/redis-core) | Redis 的价值在数据结构：String/Hash/List/Set/ZSet 各对应一类问题 |
| 087 | [缓存穿透 / 击穿 / 雪崩与一致性](/data/cache-pattern) | 穿透查不存在、击穿单 key 失效、雪崩批量失效，三者粒度不同 |
| 088 | [消息队列：BullMQ / RabbitMQ / Kafka](/data/mq) | 队列提供削峰、解耦与异步副作用，代价是完成语义变化 |
| 089 | [幂等、分布式锁与最终一致](/data/idempotency) | 幂等保证结果不变，锁保证互斥，两者常一起用 |
| 090 | [zod 校验、DTO 与边界防护](/data/validation) | 所有外部输入都要在边界校验：HTTP、消息、环境变量、回调 |
| 091 | [阶段综合：视频热度榜与推荐服务](/data/capstone) | 读多写少把计算放写入侧：去重、计分、衰减 |

## L10 · 安全与稳定性

| 讲次 | 主题 | 速记要点 |
| --- | --- | --- |
| 092 | [OWASP Top 10 与 Node 应用的攻击面](/security/owasp) | 安全先画信任边界：输入 → 处理 → 敏感汇点 |
| 093 | [注入、SSRF、路径遍历与原型污染](/security/injection) | 注入的本质是数据被当成指令/路径解释 |
| 094 | [XSS / CSRF / CORS / CSP 的防线](/security/xss-csrf) | XSS 靠按上下文转义，CSP 是最后一层 |
| 095 | [越权、会话固定与 JWT 常见误用](/security/authz) | 认证确认身份，授权判断对该资源的该操作 |
| 096 | [依赖供应链、锁文件审计与密钥管理](/security/supply-chain) | 锁文件 integrity 保证下载内容可校验，CI 用 npm ci |
| 097 | [限流算法与熔断降级](/security/rate-limit) | 限流保护自己，熔断保护下游，二者都要主动降级 |
| 098 | [错误分类、重试策略与兜底](/security/error-strategy) | 错误先分类：4xx 不可重试、5xx/超时可重试、编程错误要修代码 |
| 099 | [进程加固、权限最小化与 HTTP 头](/security/hardening) | 加固目标是限制影响面：非 root、只读根、最小端口 |
| 100 | [阶段综合：给服务加一层安全网关](/security/capstone) | 网关顺序：体积/方法 → 限流 → 认证 → 授权 → 校验 → 业务 → 审计 |

## L11 · 可观测与线上排查

| 讲次 | 主题 | 速记要点 |
| --- | --- | --- |
| 101 | [结构化日志、级别与 trace 关联](/observability/logging) | 一行一 JSON、固定字段、级别按「是否要行动」划分 |
| 102 | [三类指标、StatsD 与 Grafana 看板](/observability/metrics) | Counter/Gauge/Histogram 三类，延迟用分桶保留分布 |
| 103 | [APM、0x 火焰图与 CPU 剖析](/observability/apm-flame) | 火焰图横轴是采样占比，纵轴是调用深度 |
| 104 | [ELK 日志平台与检索建模](/observability/elk) | 结构化日志经采集器进 ES，字段类型决定检索能力 |
| 105 | [Sentry 错误聚合、source map 与告警](/observability/sentry) | 错误平台按 fingerprint 把同根因聚成问题 |
| 106 | [分布式追踪、OpenTelemetry 与采样](/observability/tracing) | trace 由多个 span 组成，父子关系还原调用路径 |
| 107 | [健康检查、就绪探针与优雅摘流](/observability/health-check) | liveness 只看进程，readiness 判断能否接流量 |
| 108 | [阶段综合：一次线上故障的完整复盘](/observability/capstone) | 复盘六步：发现 → 影响面 → 止血 → 定位 → 修复 → 验证改进 |

## L12 · 部署、高可用与云原生

| 讲次 | 主题 | 速记要点 |
| --- | --- | --- |
| 109 | [Linux 基础、进程资源与 ulimit](/deploy/linux-runtime) | Node 资源边界分三层：V8 堆、进程 ulimit、cgroup 配额 |
| 110 | [Nginx 反向代理、静态与缓存](/deploy/nginx) | Nginx 与上游是两条连接，原始信息必须显式透传 |
| 111 | [TLS / HTTPS / HSTS 与证书轮换](/deploy/https) | TLS1.3 握手 1-RTT，复用与会话恢复摊薄成本 |
| 112 | [四层七层、LVS / Nginx 与负载均衡算法](/deploy/load-balancing) | 四层转发性能高，七层可按路径/Header 路由与灰度 |
| 113 | [RPC 负载均衡与服务发现](/deploy/rpc-balance) | 服务发现分服务端代理与客户端选路两种模型 |
| 114 | [金丝雀 / 蓝绿 / 滚动与灰度回滚](/deploy/release-strategy) | 滚动省资源、蓝绿回滚快、金丝雀风险最细 |
| 115 | [Docker 多阶段构建与镜像瘦身](/deploy/docker) | 多阶段构建：builder 编译、runtime 只带产物与生产依赖 |
| 116 | [Kubernetes 部署、探针与 HPA](/deploy/k8s) | Deployment/Service + 三种探针，职责不能混 |
| 117 | [CI/CD、GitOps 与可复现构建](/deploy/cicd) | 流水线 check → build → 镜像 → 预发 → 灰度，失败即停 |
| 118 | [阶段综合：千万级流量的部署拓扑](/deploy/capstone) | 高可用 = 每层都有故障域与降级路径，而不是每层都不挂 |

## L13 · 源码、性能与资深进阶

| 讲次 | 主题 | 速记要点 |
| --- | --- | --- |
| 119 | [Node 源码结构与启动流程](/advanced/node-source) | Node 源码分 `src(C++)`、`lib(JS 标准库)`、`deps(V8/libuv)` |
| 120 | [libuv 事件循环源码与线程池调度](/advanced/libuv-source) | uv_run 六阶段与 Node 事件循环一一对应 |
| 121 | [V8 Isolate、嵌入与内存上限](/advanced/v8-embed) | Isolate 拥有独立堆与 GC，Context 是其内的全局环境 |
| 122 | [极致优化：从剖析到热路径重写](/advanced/optimization) | 优化闭环：基线 → 剖析 → 假设 → 只改热点 → 同脚本验证 |
| 123 | [原生插件、N-API 与 WASM 插件沙箱](/advanced/addon-wasm) | N-API 性能最高但隔离差、运维重；WASM 隔离好但有跨边界成本 |
| 124 | [Bun / Deno / Node 的取舍与迁移](/advanced/runtimes) | 三者差异在宿主 API、权限模型与工具链，不在 JS 语言 |
| 125 | [阶段综合：架构设计与技术选型](/advanced/capstone) | 架构文档 = 约束/非目标/决策/代价/风险/验收/演进/回滚 |

## L14 · 工程实战贯穿线

| 讲次 | 主题 | 速记要点 |
| --- | --- | --- |
| 126 | [实战一：打造自己的脚手架工具](/projects/scaffold-cli) | 脚手架分层：bin 管 argv/退出码，核心管问答/下载/渲染 |
| 127 | [实战二：原生 Node 构建 Web 服务器](/projects/native-http) | 原生实现分 server/router/body/static/handlers 五层 |
| 128 | [实战三：Express 重构与用户系统](/projects/express-refactor) | 重构只替换 HTTP 适配层，业务规则留在 service/repository |
| 129 | [实战四：持久化、校验与 JWT 鉴权](/projects/data-layer) | 边界校验 → 加盐慢哈希 → 唯一索引 → 短过期 JWT → 按资源授权 |
| 130 | [实战五：视频上传、VoD 与 Redis 热度](/projects/media-platform) | 大文件走预签名直传，应用只存元数据与凭证 |
| 131 | [实战六：Koa / Egg / Nest 三框架重构对照](/projects/framework-migration) | 三次迁移共用 service/repository，只替换 HTTP 适配层 |
| 132 | [实战七：从单体到高可用集群收束](/projects/high-availability) | 从单体到集群 = 把隐式状态全部显式外置 |
