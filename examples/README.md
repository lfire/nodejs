# 配套示例代码

132 讲各有一个可直接运行的 `.mjs` 文件，专题另有 12 个。所有主示例只依赖 Node.js 20+ 内置模块，不需要数据库或密钥。

```bash
node examples/lessons/001-what-is-nodejs.mjs
```

| 讲次 | 文件 | 课程页 |
| --- | --- | --- |
| 001 | [001-what-is-nodejs.mjs](lessons/001-what-is-nodejs.mjs) | [开篇：Node.js 是什么，为什么值得学](../docs/guide/what-is-nodejs.md) |
| 002 | [002-setup.mjs](lessons/002-setup.mjs) | [环境与版本：Node LTS、版本管理与第一行代码](../docs/guide/setup.md) |
| 003 | [003-execution-model.mjs](lessons/003-execution-model.mjs) | [从源码到执行：一次 node 命令的完整链路](../docs/guide/execution-model.md) |
| 004 | [004-toolchain.mjs](lessons/004-toolchain.mjs) | [工具链全景：包管理、调试、格式化与质量门禁](../docs/guide/toolchain.md) |
| 005 | [005-roadmap.mjs](lessons/005-roadmap.mjs) | [学习路线：十五个阶段如何递进](../docs/guide/roadmap.md) |
| 006 | [006-ecmascript-v8.mjs](lessons/006-ecmascript-v8.mjs) | [ECMAScript、宿主环境与 V8 的分工](../docs/basics/ecmascript-v8.md) |
| 007 | [007-scope-closure.mjs](lessons/007-scope-closure.mjs) | [作用域、词法环境与闭包的真实代价](../docs/basics/scope-closure.md) |
| 008 | [008-this-prototype.mjs](lessons/008-this-prototype.mjs) | [this 绑定规则、原型链与 class 语法糖](../docs/basics/this-prototype.md) |
| 009 | [009-types-coercion.mjs](lessons/009-types-coercion.mjs) | [类型系统、装箱与隐式转换的边界](../docs/basics/types-coercion.md) |
| 010 | [010-object-descriptors.mjs](lessons/010-object-descriptors.mjs) | [属性描述符、Proxy 与 Reflect](../docs/basics/object-descriptors.md) |
| 011 | [011-iteration.mjs](lessons/011-iteration.mjs) | [迭代协议、生成器与惰性求值](../docs/basics/iteration.md) |
| 012 | [012-promise-state.mjs](lessons/012-promise-state.mjs) | [Promise 状态机与 then 的调度语义](../docs/basics/promise-state.md) |
| 013 | [013-async-await.mjs](lessons/013-async-await.mjs) | [async / await、错误传播与并发组合](../docs/basics/async-await.md) |
| 014 | [014-errors.mjs](lessons/014-errors.mjs) | [异常类型、错误因果与异步栈](../docs/basics/errors.md) |
| 015 | [015-capstone.mjs](lessons/015-capstone.mjs) | [阶段综合：手写符合 A+ 的 Promise](../docs/basics/capstone.md) |
| 016 | [016-architecture.mjs](lessons/016-architecture.mjs) | [Node.js 架构总览：V8 / libuv / 标准库](../docs/runtime/architecture.md) |
| 017 | [017-commonjs.mjs](lessons/017-commonjs.mjs) | [CommonJS 加载原理、模块包装与 require 缓存](../docs/runtime/commonjs.md) |
| 018 | [018-esm.mjs](lessons/018-esm.mjs) | [Node 中的 ESM：解析、实例化与求值](../docs/runtime/esm.md) |
| 019 | [019-dual-package.mjs](lessons/019-dual-package.mjs) | [双包共存、exports 映射与条件导出](../docs/runtime/dual-package.md) |
| 020 | [020-package-json.mjs](lessons/020-package-json.mjs) | [package.json 全字段与发布清单](../docs/runtime/package-json.md) |
| 021 | [021-dependency-tree.mjs](lessons/021-dependency-tree.mjs) | [依赖树、锁文件与 npm / pnpm / yarn](../docs/runtime/dependency-tree.md) |
| 022 | [022-scripts-bin.mjs](lessons/022-scripts-bin.mjs) | [npm scripts、生命周期与 bin 全局指令](../docs/runtime/scripts-bin.md) |
| 023 | [023-buffer.mjs](lessons/023-buffer.mjs) | [Buffer、TypedArray 与字符编码](../docs/runtime/buffer.md) |
| 024 | [024-fs.mjs](lessons/024-fs.mjs) | [fs 模块：文件句柄、原子写与监听](../docs/runtime/fs.md) |
| 025 | [025-capstone.mjs](lessons/025-capstone.mjs) | [阶段综合：发布一个可用的 CLI 包](../docs/runtime/capstone.md) |
| 026 | [026-event-loop.mjs](lessons/026-event-loop.mjs) | [事件循环六阶段与一次 tick 的完整路径](../docs/async/event-loop.md) |
| 027 | [027-microtasks.mjs](lessons/027-microtasks.mjs) | [微任务队列、nextTick 与饥饿问题](../docs/async/microtasks.md) |
| 028 | [028-timers.mjs](lessons/028-timers.mjs) | [setTimeout / setInterval / setImmediate 的真实语义](../docs/async/timers.md) |
| 029 | [029-threadpool.mjs](lessons/029-threadpool.mjs) | [libuv 线程池与阻塞的分界线](../docs/async/threadpool.md) |
| 030 | [030-promise-internals.mjs](lessons/030-promise-internals.mjs) | [Promise 深入：thenable、聚合器与 unhandledRejection](../docs/async/promise-internals.md) |
| 031 | [031-async-errors.mjs](lessons/031-async-errors.mjs) | [异步错误传播、边界与进程兜底](../docs/async/async-errors.md) |
| 032 | [032-async-local-storage.mjs](lessons/032-async-local-storage.mjs) | [AsyncLocalStorage 与请求级上下文](../docs/async/async-local-storage.md) |
| 033 | [033-concurrency.mjs](lessons/033-concurrency.mjs) | [并发控制：限流、批次、重试与退避](../docs/async/concurrency.md) |
| 034 | [034-abort.mjs](lessons/034-abort.mjs) | [AbortController / AbortSignal 与可取消任务](../docs/async/abort.md) |
| 035 | [035-capstone.mjs](lessons/035-capstone.mjs) | [阶段综合：带并发上限与取消能力的任务队列](../docs/async/capstone.md) |
| 036 | [036-stream-model.mjs](lessons/036-stream-model.mjs) | [四种流、状态机与事件契约](../docs/stream/stream-model.md) |
| 037 | [037-backpressure.mjs](lessons/037-backpressure.mjs) | [highWaterMark、pipe 与背压传播](../docs/stream/backpressure.md) |
| 038 | [038-transform.mjs](lessons/038-transform.mjs) | [自定义 Transform 与对象模式](../docs/stream/transform.md) |
| 039 | [039-large-files.mjs](lessons/039-large-files.mjs) | [大文件处理、逐行解析与内存边界](../docs/stream/large-files.md) |
| 040 | [040-net-tcp.mjs](lessons/040-net-tcp.mjs) | [net 模块、TCP 粘包与协议帧设计](../docs/stream/net-tcp.md) |
| 041 | [041-udp.mjs](lessons/041-udp.mjs) | [UDP / dgram 与无连接通信](../docs/stream/udp.md) |
| 042 | [042-http-core.mjs](lessons/042-http-core.mjs) | [原生 http / http2 与分块传输](../docs/stream/http-core.md) |
| 043 | [043-compression.mjs](lessons/043-compression.mjs) | [zlib、字符集与编码陷阱](../docs/stream/compression.md) |
| 044 | [044-capstone.mjs](lessons/044-capstone.mjs) | [阶段综合：可背压的日志 ETL 管道](../docs/stream/capstone.md) |
| 045 | [045-v8-pipeline.mjs](lessons/045-v8-pipeline.mjs) | [V8 编译流水线：解析、Ignition 与 TurboFan](../docs/core/v8-pipeline.md) |
| 046 | [046-hidden-class.mjs](lessons/046-hidden-class.mjs) | [隐藏类、内联缓存与可优化写法](../docs/core/hidden-class.md) |
| 047 | [047-heap-gc.mjs](lessons/047-heap-gc.mjs) | [堆布局、新生代 / 老生代与 GC 触发](../docs/core/heap-gc.md) |
| 048 | [048-memory-leak.mjs](lessons/048-memory-leak.mjs) | [内存泄漏的常见形态与定位路径](../docs/core/memory-leak.md) |
| 049 | [049-heap-snapshot.mjs](lessons/049-heap-snapshot.mjs) | [堆快照、分配时间线与对比分析](../docs/core/heap-snapshot.md) |
| 050 | [050-libuv-loop.mjs](lessons/050-libuv-loop.mjs) | [libuv 源码视角：句柄、请求与循环](../docs/core/libuv-loop.md) |
| 051 | [051-handles.mjs](lessons/051-handles.mjs) | [句柄、请求与异步资源的生命周期](../docs/core/handles.md) |
| 052 | [052-napi.mjs](lessons/052-napi.mjs) | [N-API、原生插件与 WASM 沙箱](../docs/core/napi.md) |
| 053 | [053-capstone.mjs](lessons/053-capstone.mjs) | [阶段综合：定位并修复一处真实泄漏](../docs/core/capstone.md) |
| 054 | [054-child-process.mjs](lessons/054-child-process.mjs) | [spawn / exec / fork 与 stdio 管道](../docs/concurrency/child-process.md) |
| 055 | [055-cluster.mjs](lessons/055-cluster.mjs) | [cluster 主从模型、端口共享与 sticky session](../docs/concurrency/cluster.md) |
| 056 | [056-worker-threads.mjs](lessons/056-worker-threads.mjs) | [worker_threads、消息传递与线程池](../docs/concurrency/worker-threads.md) |
| 057 | [057-shared-memory.mjs](lessons/057-shared-memory.mjs) | [SharedArrayBuffer、Atomics 与数据竞争](../docs/concurrency/shared-memory.md) |
| 058 | [058-ipc.mjs](lessons/058-ipc.mjs) | [进程间通信、序列化与协议设计](../docs/concurrency/ipc.md) |
| 059 | [059-daemon.mjs](lessons/059-daemon.mjs) | [进程守护、PM2 与崩溃重启策略](../docs/concurrency/daemon.md) |
| 060 | [060-graceful-exit.mjs](lessons/060-graceful-exit.mjs) | [优雅退出：信号、连接排空与 SIGTERM](../docs/concurrency/graceful-exit.md) |
| 061 | [061-capstone.mjs](lessons/061-capstone.mjs) | [阶段综合：多进程任务调度器](../docs/concurrency/capstone.md) |
| 062 | [062-project-layout.mjs](lessons/062-project-layout.mjs) | [项目结构、src 布局与分层边界](../docs/engineering/project-layout.md) |
| 063 | [063-typescript-setup.mjs](lessons/063-typescript-setup.mjs) | [TypeScript 接入：配置、编译与运行](../docs/engineering/typescript-setup.md) |
| 064 | [064-type-design.mjs](lessons/064-type-design.mjs) | [类型设计：泛型、narrowing 与声明文件](../docs/engineering/type-design.md) |
| 065 | [065-lint-format.mjs](lessons/065-lint-format.mjs) | [ESLint / Prettier / editorconfig 与门禁](../docs/engineering/lint-format.md) |
| 066 | [066-node-test.mjs](lessons/066-node-test.mjs) | [node:test 与单元测试的组织方式](../docs/engineering/node-test.md) |
| 067 | [067-mock.mjs](lessons/067-mock.mjs) | [测试替身：时间、网络、随机与模块替换](../docs/engineering/mock.md) |
| 068 | [068-coverage.mjs](lessons/068-coverage.mjs) | [覆盖率、变异测试与测试有效性](../docs/engineering/coverage.md) |
| 069 | [069-benchmark.mjs](lessons/069-benchmark.mjs) | [基准测试、性能回归与 Artillery 压测](../docs/engineering/benchmark.md) |
| 070 | [070-release.mjs](lessons/070-release.mjs) | [版本语义、变更日志与发布 npm](../docs/engineering/release.md) |
| 071 | [071-capstone.mjs](lessons/071-capstone.mjs) | [阶段综合：把脚本重构成可发布的包](../docs/engineering/capstone.md) |
| 072 | [072-http-server.mjs](lessons/072-http-server.mjs) | [原生 http 服务器：请求、路由与响应](../docs/web/http-server.md) |
| 073 | [073-body-parse.mjs](lessons/073-body-parse.mjs) | [请求体解析、上传与内容协商](../docs/web/body-parse.md) |
| 074 | [074-express.mjs](lessons/074-express.mjs) | [Express：中间件链与路由分层](../docs/web/express.md) |
| 075 | [075-koa.mjs](lessons/075-koa.mjs) | [Koa 洋葱模型与 Context 设计](../docs/web/koa.md) |
| 076 | [076-fastify.mjs](lessons/076-fastify.mjs) | [Fastify：schema、钩子与序列化性能](../docs/web/fastify.md) |
| 077 | [077-nest.mjs](lessons/077-nest.mjs) | [Nest：模块、依赖注入与装饰器](../docs/web/nest.md) |
| 078 | [078-egg-hono.mjs](lessons/078-egg-hono.mjs) | [Egg 约定式与 Hono 边缘运行时](../docs/web/egg-hono.md) |
| 079 | [079-rest-openapi.mjs](lessons/079-rest-openapi.mjs) | [RESTful 设计、幂等与 OpenAPI 契约](../docs/web/rest-openapi.md) |
| 080 | [080-auth.mjs](lessons/080-auth.mjs) | [Session / JWT / OAuth2 与鉴权中间件](../docs/web/auth.md) |
| 081 | [081-realtime.mjs](lessons/081-realtime.mjs) | [WebSocket / SSE / 长轮询与实时推送](../docs/web/realtime.md) |
| 082 | [082-capstone.mjs](lessons/082-capstone.mjs) | [阶段综合：生产级短链服务](../docs/web/capstone.md) |
| 083 | [083-sql.mjs](lessons/083-sql.mjs) | [SQL 建模、连接池与事务边界](../docs/data/sql.md) |
| 084 | [084-orm.mjs](lessons/084-orm.mjs) | [Prisma / TypeORM / Sequelize 选型与迁移](../docs/data/orm.md) |
| 085 | [085-mongodb.mjs](lessons/085-mongodb.mjs) | [MongoDB、Mongoose 与文档建模](../docs/data/mongodb.md) |
| 086 | [086-redis-core.mjs](lessons/086-redis-core.mjs) | [Redis 数据结构与 Node 客户端](../docs/data/redis-core.md) |
| 087 | [087-cache-pattern.mjs](lessons/087-cache-pattern.mjs) | [缓存穿透 / 击穿 / 雪崩与一致性](../docs/data/cache-pattern.md) |
| 088 | [088-mq.mjs](lessons/088-mq.mjs) | [消息队列：BullMQ / RabbitMQ / Kafka](../docs/data/mq.md) |
| 089 | [089-idempotency.mjs](lessons/089-idempotency.mjs) | [幂等、分布式锁与最终一致](../docs/data/idempotency.md) |
| 090 | [090-validation.mjs](lessons/090-validation.mjs) | [zod 校验、DTO 与边界防护](../docs/data/validation.md) |
| 091 | [091-capstone.mjs](lessons/091-capstone.mjs) | [阶段综合：视频热度榜与推荐服务](../docs/data/capstone.md) |
| 092 | [092-owasp.mjs](lessons/092-owasp.mjs) | [OWASP Top 10 与 Node 应用的攻击面](../docs/security/owasp.md) |
| 093 | [093-injection.mjs](lessons/093-injection.mjs) | [注入、SSRF、路径遍历与原型污染](../docs/security/injection.md) |
| 094 | [094-xss-csrf.mjs](lessons/094-xss-csrf.mjs) | [XSS / CSRF / CORS / CSP 的防线](../docs/security/xss-csrf.md) |
| 095 | [095-authz.mjs](lessons/095-authz.mjs) | [越权、会话固定与 JWT 常见误用](../docs/security/authz.md) |
| 096 | [096-supply-chain.mjs](lessons/096-supply-chain.mjs) | [依赖供应链、锁文件审计与密钥管理](../docs/security/supply-chain.md) |
| 097 | [097-rate-limit.mjs](lessons/097-rate-limit.mjs) | [限流算法与熔断降级](../docs/security/rate-limit.md) |
| 098 | [098-error-strategy.mjs](lessons/098-error-strategy.mjs) | [错误分类、重试策略与兜底](../docs/security/error-strategy.md) |
| 099 | [099-hardening.mjs](lessons/099-hardening.mjs) | [进程加固、权限最小化与 HTTP 头](../docs/security/hardening.md) |
| 100 | [100-capstone.mjs](lessons/100-capstone.mjs) | [阶段综合：给服务加一层安全网关](../docs/security/capstone.md) |
| 101 | [101-logging.mjs](lessons/101-logging.mjs) | [结构化日志、级别与 trace 关联](../docs/observability/logging.md) |
| 102 | [102-metrics.mjs](lessons/102-metrics.mjs) | [三类指标、StatsD 与 Grafana 看板](../docs/observability/metrics.md) |
| 103 | [103-apm-flame.mjs](lessons/103-apm-flame.mjs) | [APM、0x 火焰图与 CPU 剖析](../docs/observability/apm-flame.md) |
| 104 | [104-elk.mjs](lessons/104-elk.mjs) | [ELK 日志平台与检索建模](../docs/observability/elk.md) |
| 105 | [105-sentry.mjs](lessons/105-sentry.mjs) | [Sentry 错误聚合、source map 与告警](../docs/observability/sentry.md) |
| 106 | [106-tracing.mjs](lessons/106-tracing.mjs) | [分布式追踪、OpenTelemetry 与采样](../docs/observability/tracing.md) |
| 107 | [107-health-check.mjs](lessons/107-health-check.mjs) | [健康检查、就绪探针与优雅摘流](../docs/observability/health-check.md) |
| 108 | [108-capstone.mjs](lessons/108-capstone.mjs) | [阶段综合：一次线上故障的完整复盘](../docs/observability/capstone.md) |
| 109 | [109-linux-runtime.mjs](lessons/109-linux-runtime.mjs) | [Linux 基础、进程资源与 ulimit](../docs/deploy/linux-runtime.md) |
| 110 | [110-nginx.mjs](lessons/110-nginx.mjs) | [Nginx 反向代理、静态与缓存](../docs/deploy/nginx.md) |
| 111 | [111-https.mjs](lessons/111-https.mjs) | [TLS / HTTPS / HSTS 与证书轮换](../docs/deploy/https.md) |
| 112 | [112-load-balancing.mjs](lessons/112-load-balancing.mjs) | [四层七层、LVS / Nginx 与负载均衡算法](../docs/deploy/load-balancing.md) |
| 113 | [113-rpc-balance.mjs](lessons/113-rpc-balance.mjs) | [RPC 负载均衡与服务发现](../docs/deploy/rpc-balance.md) |
| 114 | [114-release-strategy.mjs](lessons/114-release-strategy.mjs) | [金丝雀 / 蓝绿 / 滚动与灰度回滚](../docs/deploy/release-strategy.md) |
| 115 | [115-docker.mjs](lessons/115-docker.mjs) | [Docker 多阶段构建与镜像瘦身](../docs/deploy/docker.md) |
| 116 | [116-k8s.mjs](lessons/116-k8s.mjs) | [Kubernetes 部署、探针与 HPA](../docs/deploy/k8s.md) |
| 117 | [117-cicd.mjs](lessons/117-cicd.mjs) | [CI/CD、GitOps 与可复现构建](../docs/deploy/cicd.md) |
| 118 | [118-capstone.mjs](lessons/118-capstone.mjs) | [阶段综合：千万级流量的部署拓扑](../docs/deploy/capstone.md) |
| 119 | [119-node-source.mjs](lessons/119-node-source.mjs) | [Node 源码结构与启动流程](../docs/advanced/node-source.md) |
| 120 | [120-libuv-source.mjs](lessons/120-libuv-source.mjs) | [libuv 事件循环源码与线程池调度](../docs/advanced/libuv-source.md) |
| 121 | [121-v8-embed.mjs](lessons/121-v8-embed.mjs) | [V8 Isolate、嵌入与内存上限](../docs/advanced/v8-embed.md) |
| 122 | [122-optimization.mjs](lessons/122-optimization.mjs) | [极致优化：从剖析到热路径重写](../docs/advanced/optimization.md) |
| 123 | [123-addon-wasm.mjs](lessons/123-addon-wasm.mjs) | [原生插件、N-API 与 WASM 插件沙箱](../docs/advanced/addon-wasm.md) |
| 124 | [124-runtimes.mjs](lessons/124-runtimes.mjs) | [Bun / Deno / Node 的取舍与迁移](../docs/advanced/runtimes.md) |
| 125 | [125-capstone.mjs](lessons/125-capstone.mjs) | [阶段综合：架构设计与技术选型](../docs/advanced/capstone.md) |
| 126 | [126-scaffold-cli.mjs](lessons/126-scaffold-cli.mjs) | [实战一：打造自己的脚手架工具](../docs/projects/scaffold-cli.md) |
| 127 | [127-native-http.mjs](lessons/127-native-http.mjs) | [实战二：原生 Node 构建 Web 服务器](../docs/projects/native-http.md) |
| 128 | [128-express-refactor.mjs](lessons/128-express-refactor.mjs) | [实战三：Express 重构与用户系统](../docs/projects/express-refactor.md) |
| 129 | [129-data-layer.mjs](lessons/129-data-layer.mjs) | [实战四：持久化、校验与 JWT 鉴权](../docs/projects/data-layer.md) |
| 130 | [130-media-platform.mjs](lessons/130-media-platform.mjs) | [实战五：视频上传、VoD 与 Redis 热度](../docs/projects/media-platform.md) |
| 131 | [131-framework-migration.mjs](lessons/131-framework-migration.mjs) | [实战六：Koa / Egg / Nest 三框架重构对照](../docs/projects/framework-migration.md) |
| 132 | [132-high-availability.mjs](lessons/132-high-availability.mjs) | [实战七：从单体到高可用集群收束](../docs/projects/high-availability.md) |
| 专题 | [web-security.mjs](topics/web-security.mjs) | [Web 安全纵深：从攻击面到防线](../docs/topics/web-security.md) |
| 专题 | [apm.mjs](topics/apm.mjs) | [APM 与火焰图实战](../docs/topics/apm.md) |
| 专题 | [elk-sentry.mjs](topics/elk-sentry.mjs) | [日志与错误平台搭建](../docs/topics/elk-sentry.md) |
| 专题 | [graceful-exit.mjs](topics/graceful-exit.mjs) | [优雅退出与发布策略](../docs/topics/graceful-exit.md) |
| 专题 | [load-balancing.mjs](topics/load-balancing.mjs) | [负载均衡与网关深潜](../docs/topics/load-balancing.md) |
| 专题 | [memory-leak.mjs](topics/memory-leak.mjs) | [内存泄漏排查实战](../docs/topics/memory-leak.md) |
| 专题 | [testing-deep.mjs](topics/testing-deep.mjs) | [测试体系深潜](../docs/topics/testing-deep.md) |
| 专题 | [cli-scaffold.mjs](topics/cli-scaffold.mjs) | [脚手架与 CLI 工程](../docs/topics/cli-scaffold.md) |
| 专题 | [framework-compare.mjs](topics/framework-compare.mjs) | [五大框架对照重构](../docs/topics/framework-compare.md) |
| 专题 | [ts-nodejs.mjs](topics/ts-nodejs.mjs) | [TypeScript 工程化深潜](../docs/topics/ts-nodejs.md) |
| 专题 | [interview.mjs](topics/interview.mjs) | [高频面试与异步执行逻辑](../docs/topics/interview.md) |
| 专题 | [reference-map.mjs](topics/reference-map.mjs) | [参考课程对照与学习路线](../docs/topics/reference-map.md) |
