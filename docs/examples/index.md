---
title: 配套示例代码
description: 132 个可运行的 Node.js 示例文件与 12 个专题示例。
---

# 配套示例代码

把仓库克隆到本地后，直接用 Node.js 20+ 运行下面任意文件即可。主示例不依赖第三方包；需要外部服务的片段在课程页里以独立段落展示，并给出最小可复现的替代方案。

<Callout type='tip' title='版本要求' text='示例使用 ESM（.mjs）与 Node 内置模块；若你用的是 Node 18，部分 API（如 node:test 的稳定状态、AbortSignal.timeout）行为会有差异，建议用 20 或更高的 LTS。' />

| 讲次 | 文件 | 运行命令 |
| --- | --- | --- |
| 001 [开篇：Node.js 是什么，为什么值得学](/guide/what-is-nodejs) | `examples/lessons/001-what-is-nodejs.mjs` | `node examples/lessons/001-what-is-nodejs.mjs` |
| 002 [环境与版本：Node LTS、版本管理与第一行代码](/guide/setup) | `examples/lessons/002-setup.mjs` | `node examples/lessons/002-setup.mjs` |
| 003 [从源码到执行：一次 node 命令的完整链路](/guide/execution-model) | `examples/lessons/003-execution-model.mjs` | `node examples/lessons/003-execution-model.mjs` |
| 004 [工具链全景：包管理、调试、格式化与质量门禁](/guide/toolchain) | `examples/lessons/004-toolchain.mjs` | `node examples/lessons/004-toolchain.mjs` |
| 005 [学习路线：十五个阶段如何递进](/guide/roadmap) | `examples/lessons/005-roadmap.mjs` | `node examples/lessons/005-roadmap.mjs` |
| 006 [ECMAScript、宿主环境与 V8 的分工](/basics/ecmascript-v8) | `examples/lessons/006-ecmascript-v8.mjs` | `node examples/lessons/006-ecmascript-v8.mjs` |
| 007 [作用域、词法环境与闭包的真实代价](/basics/scope-closure) | `examples/lessons/007-scope-closure.mjs` | `node examples/lessons/007-scope-closure.mjs` |
| 008 [this 绑定规则、原型链与 class 语法糖](/basics/this-prototype) | `examples/lessons/008-this-prototype.mjs` | `node examples/lessons/008-this-prototype.mjs` |
| 009 [类型系统、装箱与隐式转换的边界](/basics/types-coercion) | `examples/lessons/009-types-coercion.mjs` | `node examples/lessons/009-types-coercion.mjs` |
| 010 [属性描述符、Proxy 与 Reflect](/basics/object-descriptors) | `examples/lessons/010-object-descriptors.mjs` | `node examples/lessons/010-object-descriptors.mjs` |
| 011 [迭代协议、生成器与惰性求值](/basics/iteration) | `examples/lessons/011-iteration.mjs` | `node examples/lessons/011-iteration.mjs` |
| 012 [Promise 状态机与 then 的调度语义](/basics/promise-state) | `examples/lessons/012-promise-state.mjs` | `node examples/lessons/012-promise-state.mjs` |
| 013 [async / await、错误传播与并发组合](/basics/async-await) | `examples/lessons/013-async-await.mjs` | `node examples/lessons/013-async-await.mjs` |
| 014 [异常类型、错误因果与异步栈](/basics/errors) | `examples/lessons/014-errors.mjs` | `node examples/lessons/014-errors.mjs` |
| 015 [阶段综合：手写符合 A+ 的 Promise](/basics/capstone) | `examples/lessons/015-capstone.mjs` | `node examples/lessons/015-capstone.mjs` |
| 016 [Node.js 架构总览：V8 / libuv / 标准库](/runtime/architecture) | `examples/lessons/016-architecture.mjs` | `node examples/lessons/016-architecture.mjs` |
| 017 [CommonJS 加载原理、模块包装与 require 缓存](/runtime/commonjs) | `examples/lessons/017-commonjs.mjs` | `node examples/lessons/017-commonjs.mjs` |
| 018 [Node 中的 ESM：解析、实例化与求值](/runtime/esm) | `examples/lessons/018-esm.mjs` | `node examples/lessons/018-esm.mjs` |
| 019 [双包共存、exports 映射与条件导出](/runtime/dual-package) | `examples/lessons/019-dual-package.mjs` | `node examples/lessons/019-dual-package.mjs` |
| 020 [package.json 全字段与发布清单](/runtime/package-json) | `examples/lessons/020-package-json.mjs` | `node examples/lessons/020-package-json.mjs` |
| 021 [依赖树、锁文件与 npm / pnpm / yarn](/runtime/dependency-tree) | `examples/lessons/021-dependency-tree.mjs` | `node examples/lessons/021-dependency-tree.mjs` |
| 022 [npm scripts、生命周期与 bin 全局指令](/runtime/scripts-bin) | `examples/lessons/022-scripts-bin.mjs` | `node examples/lessons/022-scripts-bin.mjs` |
| 023 [Buffer、TypedArray 与字符编码](/runtime/buffer) | `examples/lessons/023-buffer.mjs` | `node examples/lessons/023-buffer.mjs` |
| 024 [fs 模块：文件句柄、原子写与监听](/runtime/fs) | `examples/lessons/024-fs.mjs` | `node examples/lessons/024-fs.mjs` |
| 025 [阶段综合：发布一个可用的 CLI 包](/runtime/capstone) | `examples/lessons/025-capstone.mjs` | `node examples/lessons/025-capstone.mjs` |
| 026 [事件循环六阶段与一次 tick 的完整路径](/async/event-loop) | `examples/lessons/026-event-loop.mjs` | `node examples/lessons/026-event-loop.mjs` |
| 027 [微任务队列、nextTick 与饥饿问题](/async/microtasks) | `examples/lessons/027-microtasks.mjs` | `node examples/lessons/027-microtasks.mjs` |
| 028 [setTimeout / setInterval / setImmediate 的真实语义](/async/timers) | `examples/lessons/028-timers.mjs` | `node examples/lessons/028-timers.mjs` |
| 029 [libuv 线程池与阻塞的分界线](/async/threadpool) | `examples/lessons/029-threadpool.mjs` | `node examples/lessons/029-threadpool.mjs` |
| 030 [Promise 深入：thenable、聚合器与 unhandledRejection](/async/promise-internals) | `examples/lessons/030-promise-internals.mjs` | `node examples/lessons/030-promise-internals.mjs` |
| 031 [异步错误传播、边界与进程兜底](/async/async-errors) | `examples/lessons/031-async-errors.mjs` | `node examples/lessons/031-async-errors.mjs` |
| 032 [AsyncLocalStorage 与请求级上下文](/async/async-local-storage) | `examples/lessons/032-async-local-storage.mjs` | `node examples/lessons/032-async-local-storage.mjs` |
| 033 [并发控制：限流、批次、重试与退避](/async/concurrency) | `examples/lessons/033-concurrency.mjs` | `node examples/lessons/033-concurrency.mjs` |
| 034 [AbortController / AbortSignal 与可取消任务](/async/abort) | `examples/lessons/034-abort.mjs` | `node examples/lessons/034-abort.mjs` |
| 035 [阶段综合：带并发上限与取消能力的任务队列](/async/capstone) | `examples/lessons/035-capstone.mjs` | `node examples/lessons/035-capstone.mjs` |
| 036 [四种流、状态机与事件契约](/stream/stream-model) | `examples/lessons/036-stream-model.mjs` | `node examples/lessons/036-stream-model.mjs` |
| 037 [highWaterMark、pipe 与背压传播](/stream/backpressure) | `examples/lessons/037-backpressure.mjs` | `node examples/lessons/037-backpressure.mjs` |
| 038 [自定义 Transform 与对象模式](/stream/transform) | `examples/lessons/038-transform.mjs` | `node examples/lessons/038-transform.mjs` |
| 039 [大文件处理、逐行解析与内存边界](/stream/large-files) | `examples/lessons/039-large-files.mjs` | `node examples/lessons/039-large-files.mjs` |
| 040 [net 模块、TCP 粘包与协议帧设计](/stream/net-tcp) | `examples/lessons/040-net-tcp.mjs` | `node examples/lessons/040-net-tcp.mjs` |
| 041 [UDP / dgram 与无连接通信](/stream/udp) | `examples/lessons/041-udp.mjs` | `node examples/lessons/041-udp.mjs` |
| 042 [原生 http / http2 与分块传输](/stream/http-core) | `examples/lessons/042-http-core.mjs` | `node examples/lessons/042-http-core.mjs` |
| 043 [zlib、字符集与编码陷阱](/stream/compression) | `examples/lessons/043-compression.mjs` | `node examples/lessons/043-compression.mjs` |
| 044 [阶段综合：可背压的日志 ETL 管道](/stream/capstone) | `examples/lessons/044-capstone.mjs` | `node examples/lessons/044-capstone.mjs` |
| 045 [V8 编译流水线：解析、Ignition 与 TurboFan](/core/v8-pipeline) | `examples/lessons/045-v8-pipeline.mjs` | `node examples/lessons/045-v8-pipeline.mjs` |
| 046 [隐藏类、内联缓存与可优化写法](/core/hidden-class) | `examples/lessons/046-hidden-class.mjs` | `node examples/lessons/046-hidden-class.mjs` |
| 047 [堆布局、新生代 / 老生代与 GC 触发](/core/heap-gc) | `examples/lessons/047-heap-gc.mjs` | `node examples/lessons/047-heap-gc.mjs` |
| 048 [内存泄漏的常见形态与定位路径](/core/memory-leak) | `examples/lessons/048-memory-leak.mjs` | `node examples/lessons/048-memory-leak.mjs` |
| 049 [堆快照、分配时间线与对比分析](/core/heap-snapshot) | `examples/lessons/049-heap-snapshot.mjs` | `node examples/lessons/049-heap-snapshot.mjs` |
| 050 [libuv 源码视角：句柄、请求与循环](/core/libuv-loop) | `examples/lessons/050-libuv-loop.mjs` | `node examples/lessons/050-libuv-loop.mjs` |
| 051 [句柄、请求与异步资源的生命周期](/core/handles) | `examples/lessons/051-handles.mjs` | `node examples/lessons/051-handles.mjs` |
| 052 [N-API、原生插件与 WASM 沙箱](/core/napi) | `examples/lessons/052-napi.mjs` | `node examples/lessons/052-napi.mjs` |
| 053 [阶段综合：定位并修复一处真实泄漏](/core/capstone) | `examples/lessons/053-capstone.mjs` | `node examples/lessons/053-capstone.mjs` |
| 054 [spawn / exec / fork 与 stdio 管道](/concurrency/child-process) | `examples/lessons/054-child-process.mjs` | `node examples/lessons/054-child-process.mjs` |
| 055 [cluster 主从模型、端口共享与 sticky session](/concurrency/cluster) | `examples/lessons/055-cluster.mjs` | `node examples/lessons/055-cluster.mjs` |
| 056 [worker_threads、消息传递与线程池](/concurrency/worker-threads) | `examples/lessons/056-worker-threads.mjs` | `node examples/lessons/056-worker-threads.mjs` |
| 057 [SharedArrayBuffer、Atomics 与数据竞争](/concurrency/shared-memory) | `examples/lessons/057-shared-memory.mjs` | `node examples/lessons/057-shared-memory.mjs` |
| 058 [进程间通信、序列化与协议设计](/concurrency/ipc) | `examples/lessons/058-ipc.mjs` | `node examples/lessons/058-ipc.mjs` |
| 059 [进程守护、PM2 与崩溃重启策略](/concurrency/daemon) | `examples/lessons/059-daemon.mjs` | `node examples/lessons/059-daemon.mjs` |
| 060 [优雅退出：信号、连接排空与 SIGTERM](/concurrency/graceful-exit) | `examples/lessons/060-graceful-exit.mjs` | `node examples/lessons/060-graceful-exit.mjs` |
| 061 [阶段综合：多进程任务调度器](/concurrency/capstone) | `examples/lessons/061-capstone.mjs` | `node examples/lessons/061-capstone.mjs` |
| 062 [项目结构、src 布局与分层边界](/engineering/project-layout) | `examples/lessons/062-project-layout.mjs` | `node examples/lessons/062-project-layout.mjs` |
| 063 [TypeScript 接入：配置、编译与运行](/engineering/typescript-setup) | `examples/lessons/063-typescript-setup.mjs` | `node examples/lessons/063-typescript-setup.mjs` |
| 064 [类型设计：泛型、narrowing 与声明文件](/engineering/type-design) | `examples/lessons/064-type-design.mjs` | `node examples/lessons/064-type-design.mjs` |
| 065 [ESLint / Prettier / editorconfig 与门禁](/engineering/lint-format) | `examples/lessons/065-lint-format.mjs` | `node examples/lessons/065-lint-format.mjs` |
| 066 [node:test 与单元测试的组织方式](/engineering/node-test) | `examples/lessons/066-node-test.mjs` | `node examples/lessons/066-node-test.mjs` |
| 067 [测试替身：时间、网络、随机与模块替换](/engineering/mock) | `examples/lessons/067-mock.mjs` | `node examples/lessons/067-mock.mjs` |
| 068 [覆盖率、变异测试与测试有效性](/engineering/coverage) | `examples/lessons/068-coverage.mjs` | `node examples/lessons/068-coverage.mjs` |
| 069 [基准测试、性能回归与 Artillery 压测](/engineering/benchmark) | `examples/lessons/069-benchmark.mjs` | `node examples/lessons/069-benchmark.mjs` |
| 070 [版本语义、变更日志与发布 npm](/engineering/release) | `examples/lessons/070-release.mjs` | `node examples/lessons/070-release.mjs` |
| 071 [阶段综合：把脚本重构成可发布的包](/engineering/capstone) | `examples/lessons/071-capstone.mjs` | `node examples/lessons/071-capstone.mjs` |
| 072 [原生 http 服务器：请求、路由与响应](/web/http-server) | `examples/lessons/072-http-server.mjs` | `node examples/lessons/072-http-server.mjs` |
| 073 [请求体解析、上传与内容协商](/web/body-parse) | `examples/lessons/073-body-parse.mjs` | `node examples/lessons/073-body-parse.mjs` |
| 074 [Express：中间件链与路由分层](/web/express) | `examples/lessons/074-express.mjs` | `node examples/lessons/074-express.mjs` |
| 075 [Koa 洋葱模型与 Context 设计](/web/koa) | `examples/lessons/075-koa.mjs` | `node examples/lessons/075-koa.mjs` |
| 076 [Fastify：schema、钩子与序列化性能](/web/fastify) | `examples/lessons/076-fastify.mjs` | `node examples/lessons/076-fastify.mjs` |
| 077 [Nest：模块、依赖注入与装饰器](/web/nest) | `examples/lessons/077-nest.mjs` | `node examples/lessons/077-nest.mjs` |
| 078 [Egg 约定式与 Hono 边缘运行时](/web/egg-hono) | `examples/lessons/078-egg-hono.mjs` | `node examples/lessons/078-egg-hono.mjs` |
| 079 [RESTful 设计、幂等与 OpenAPI 契约](/web/rest-openapi) | `examples/lessons/079-rest-openapi.mjs` | `node examples/lessons/079-rest-openapi.mjs` |
| 080 [Session / JWT / OAuth2 与鉴权中间件](/web/auth) | `examples/lessons/080-auth.mjs` | `node examples/lessons/080-auth.mjs` |
| 081 [WebSocket / SSE / 长轮询与实时推送](/web/realtime) | `examples/lessons/081-realtime.mjs` | `node examples/lessons/081-realtime.mjs` |
| 082 [阶段综合：生产级短链服务](/web/capstone) | `examples/lessons/082-capstone.mjs` | `node examples/lessons/082-capstone.mjs` |
| 083 [SQL 建模、连接池与事务边界](/data/sql) | `examples/lessons/083-sql.mjs` | `node examples/lessons/083-sql.mjs` |
| 084 [Prisma / TypeORM / Sequelize 选型与迁移](/data/orm) | `examples/lessons/084-orm.mjs` | `node examples/lessons/084-orm.mjs` |
| 085 [MongoDB、Mongoose 与文档建模](/data/mongodb) | `examples/lessons/085-mongodb.mjs` | `node examples/lessons/085-mongodb.mjs` |
| 086 [Redis 数据结构与 Node 客户端](/data/redis-core) | `examples/lessons/086-redis-core.mjs` | `node examples/lessons/086-redis-core.mjs` |
| 087 [缓存穿透 / 击穿 / 雪崩与一致性](/data/cache-pattern) | `examples/lessons/087-cache-pattern.mjs` | `node examples/lessons/087-cache-pattern.mjs` |
| 088 [消息队列：BullMQ / RabbitMQ / Kafka](/data/mq) | `examples/lessons/088-mq.mjs` | `node examples/lessons/088-mq.mjs` |
| 089 [幂等、分布式锁与最终一致](/data/idempotency) | `examples/lessons/089-idempotency.mjs` | `node examples/lessons/089-idempotency.mjs` |
| 090 [zod 校验、DTO 与边界防护](/data/validation) | `examples/lessons/090-validation.mjs` | `node examples/lessons/090-validation.mjs` |
| 091 [阶段综合：视频热度榜与推荐服务](/data/capstone) | `examples/lessons/091-capstone.mjs` | `node examples/lessons/091-capstone.mjs` |
| 092 [OWASP Top 10 与 Node 应用的攻击面](/security/owasp) | `examples/lessons/092-owasp.mjs` | `node examples/lessons/092-owasp.mjs` |
| 093 [注入、SSRF、路径遍历与原型污染](/security/injection) | `examples/lessons/093-injection.mjs` | `node examples/lessons/093-injection.mjs` |
| 094 [XSS / CSRF / CORS / CSP 的防线](/security/xss-csrf) | `examples/lessons/094-xss-csrf.mjs` | `node examples/lessons/094-xss-csrf.mjs` |
| 095 [越权、会话固定与 JWT 常见误用](/security/authz) | `examples/lessons/095-authz.mjs` | `node examples/lessons/095-authz.mjs` |
| 096 [依赖供应链、锁文件审计与密钥管理](/security/supply-chain) | `examples/lessons/096-supply-chain.mjs` | `node examples/lessons/096-supply-chain.mjs` |
| 097 [限流算法与熔断降级](/security/rate-limit) | `examples/lessons/097-rate-limit.mjs` | `node examples/lessons/097-rate-limit.mjs` |
| 098 [错误分类、重试策略与兜底](/security/error-strategy) | `examples/lessons/098-error-strategy.mjs` | `node examples/lessons/098-error-strategy.mjs` |
| 099 [进程加固、权限最小化与 HTTP 头](/security/hardening) | `examples/lessons/099-hardening.mjs` | `node examples/lessons/099-hardening.mjs` |
| 100 [阶段综合：给服务加一层安全网关](/security/capstone) | `examples/lessons/100-capstone.mjs` | `node examples/lessons/100-capstone.mjs` |
| 101 [结构化日志、级别与 trace 关联](/observability/logging) | `examples/lessons/101-logging.mjs` | `node examples/lessons/101-logging.mjs` |
| 102 [三类指标、StatsD 与 Grafana 看板](/observability/metrics) | `examples/lessons/102-metrics.mjs` | `node examples/lessons/102-metrics.mjs` |
| 103 [APM、0x 火焰图与 CPU 剖析](/observability/apm-flame) | `examples/lessons/103-apm-flame.mjs` | `node examples/lessons/103-apm-flame.mjs` |
| 104 [ELK 日志平台与检索建模](/observability/elk) | `examples/lessons/104-elk.mjs` | `node examples/lessons/104-elk.mjs` |
| 105 [Sentry 错误聚合、source map 与告警](/observability/sentry) | `examples/lessons/105-sentry.mjs` | `node examples/lessons/105-sentry.mjs` |
| 106 [分布式追踪、OpenTelemetry 与采样](/observability/tracing) | `examples/lessons/106-tracing.mjs` | `node examples/lessons/106-tracing.mjs` |
| 107 [健康检查、就绪探针与优雅摘流](/observability/health-check) | `examples/lessons/107-health-check.mjs` | `node examples/lessons/107-health-check.mjs` |
| 108 [阶段综合：一次线上故障的完整复盘](/observability/capstone) | `examples/lessons/108-capstone.mjs` | `node examples/lessons/108-capstone.mjs` |
| 109 [Linux 基础、进程资源与 ulimit](/deploy/linux-runtime) | `examples/lessons/109-linux-runtime.mjs` | `node examples/lessons/109-linux-runtime.mjs` |
| 110 [Nginx 反向代理、静态与缓存](/deploy/nginx) | `examples/lessons/110-nginx.mjs` | `node examples/lessons/110-nginx.mjs` |
| 111 [TLS / HTTPS / HSTS 与证书轮换](/deploy/https) | `examples/lessons/111-https.mjs` | `node examples/lessons/111-https.mjs` |
| 112 [四层七层、LVS / Nginx 与负载均衡算法](/deploy/load-balancing) | `examples/lessons/112-load-balancing.mjs` | `node examples/lessons/112-load-balancing.mjs` |
| 113 [RPC 负载均衡与服务发现](/deploy/rpc-balance) | `examples/lessons/113-rpc-balance.mjs` | `node examples/lessons/113-rpc-balance.mjs` |
| 114 [金丝雀 / 蓝绿 / 滚动与灰度回滚](/deploy/release-strategy) | `examples/lessons/114-release-strategy.mjs` | `node examples/lessons/114-release-strategy.mjs` |
| 115 [Docker 多阶段构建与镜像瘦身](/deploy/docker) | `examples/lessons/115-docker.mjs` | `node examples/lessons/115-docker.mjs` |
| 116 [Kubernetes 部署、探针与 HPA](/deploy/k8s) | `examples/lessons/116-k8s.mjs` | `node examples/lessons/116-k8s.mjs` |
| 117 [CI/CD、GitOps 与可复现构建](/deploy/cicd) | `examples/lessons/117-cicd.mjs` | `node examples/lessons/117-cicd.mjs` |
| 118 [阶段综合：千万级流量的部署拓扑](/deploy/capstone) | `examples/lessons/118-capstone.mjs` | `node examples/lessons/118-capstone.mjs` |
| 119 [Node 源码结构与启动流程](/advanced/node-source) | `examples/lessons/119-node-source.mjs` | `node examples/lessons/119-node-source.mjs` |
| 120 [libuv 事件循环源码与线程池调度](/advanced/libuv-source) | `examples/lessons/120-libuv-source.mjs` | `node examples/lessons/120-libuv-source.mjs` |
| 121 [V8 Isolate、嵌入与内存上限](/advanced/v8-embed) | `examples/lessons/121-v8-embed.mjs` | `node examples/lessons/121-v8-embed.mjs` |
| 122 [极致优化：从剖析到热路径重写](/advanced/optimization) | `examples/lessons/122-optimization.mjs` | `node examples/lessons/122-optimization.mjs` |
| 123 [原生插件、N-API 与 WASM 插件沙箱](/advanced/addon-wasm) | `examples/lessons/123-addon-wasm.mjs` | `node examples/lessons/123-addon-wasm.mjs` |
| 124 [Bun / Deno / Node 的取舍与迁移](/advanced/runtimes) | `examples/lessons/124-runtimes.mjs` | `node examples/lessons/124-runtimes.mjs` |
| 125 [阶段综合：架构设计与技术选型](/advanced/capstone) | `examples/lessons/125-capstone.mjs` | `node examples/lessons/125-capstone.mjs` |
| 126 [实战一：打造自己的脚手架工具](/projects/scaffold-cli) | `examples/lessons/126-scaffold-cli.mjs` | `node examples/lessons/126-scaffold-cli.mjs` |
| 127 [实战二：原生 Node 构建 Web 服务器](/projects/native-http) | `examples/lessons/127-native-http.mjs` | `node examples/lessons/127-native-http.mjs` |
| 128 [实战三：Express 重构与用户系统](/projects/express-refactor) | `examples/lessons/128-express-refactor.mjs` | `node examples/lessons/128-express-refactor.mjs` |
| 129 [实战四：持久化、校验与 JWT 鉴权](/projects/data-layer) | `examples/lessons/129-data-layer.mjs` | `node examples/lessons/129-data-layer.mjs` |
| 130 [实战五：视频上传、VoD 与 Redis 热度](/projects/media-platform) | `examples/lessons/130-media-platform.mjs` | `node examples/lessons/130-media-platform.mjs` |
| 131 [实战六：Koa / Egg / Nest 三框架重构对照](/projects/framework-migration) | `examples/lessons/131-framework-migration.mjs` | `node examples/lessons/131-framework-migration.mjs` |
| 132 [实战七：从单体到高可用集群收束](/projects/high-availability) | `examples/lessons/132-high-availability.mjs` | `node examples/lessons/132-high-availability.mjs` |

[返回课程总目录](/guide/curriculum)
