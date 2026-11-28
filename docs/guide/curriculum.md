---
title: 课程总目录（132 讲）
description: 15 个阶段、132 讲、12 篇专题与 6 个附录页的完整目录。
---

# 课程总目录

本站共 15 个阶段、132 讲。编号连续，前一讲的输出即后一讲的前置；每阶段末尾有一讲综合实战。

**先看终点再选路线**：[通关标准与能力自评](/practice/interview)给出从零基础到高级工程师的四级里程碑与八条可判定判据，每讲末尾还有四条「本讲达标判据」。零基础读者先读[编程地基](/foundation/)并做完页尾六道自测，再按[开始之前](/guide/before-you-start)选路线；只读不练不算通关。

## L0 · [导学 · 建立地图](/guide/)

先把 Node.js 放在整条请求链路里看清，再决定从哪一步开始

| 编号 | 讲次 | 难度 | 时长 |
| --- | --- | --- | --- |
| 001 | [开篇：Node.js 是什么，为什么值得学](/guide/what-is-nodejs) | 入门 | 50 分钟 |
| 002 | [环境与版本：Node LTS、版本管理与第一行代码](/guide/setup) | 入门 | 50 分钟 |
| 003 | [从源码到执行：一次 node 命令的完整链路](/guide/execution-model) | 入门 | 55 分钟 |
| 004 | [工具链全景：包管理、调试、格式化与质量门禁](/guide/toolchain) | 入门 | 50 分钟 |
| 005 | [学习路线：十五个阶段如何递进](/guide/roadmap) | 入门 | 45 分钟 |

## L1 · [JavaScript 语言地基](/basics/)

把异步、闭包、原型、迭代这些 Node.js 天天依赖的语言语义夯实

| 编号 | 讲次 | 难度 | 时长 |
| --- | --- | --- | --- |
| 006 | [ECMAScript、宿主环境与 V8 的分工](/basics/ecmascript-v8) | 基础 | 40 分钟 |
| 007 | [作用域、词法环境与闭包的真实代价](/basics/scope-closure) | 基础 | 45 分钟 |
| 008 | [this 绑定规则、原型链与 class 语法糖](/basics/this-prototype) | 基础 | 45 分钟 |
| 009 | [类型系统、装箱与隐式转换的边界](/basics/types-coercion) | 基础 | 40 分钟 |
| 010 | [属性描述符、Proxy 与 Reflect](/basics/object-descriptors) | 基础 | 45 分钟 |
| 011 | [迭代协议、生成器与惰性求值](/basics/iteration) | 基础 | 45 分钟 |
| 012 | [Promise 状态机与 then 的调度语义](/basics/promise-state) | 基础 | 50 分钟 |
| 013 | [async / await、错误传播与并发组合](/basics/async-await) | 基础 | 45 分钟 |
| 014 | [异常类型、错误因果与异步栈](/basics/errors) | 基础 | 40 分钟 |
| 015 | [阶段综合：手写符合 A+ 的 Promise](/basics/capstone) | 进阶 | 60 分钟 |

## L2 · [运行时、模块与包](/runtime/)

从架构总览到 CommonJS / ESM 双包、锁文件与 CLI 发布

| 编号 | 讲次 | 难度 | 时长 |
| --- | --- | --- | --- |
| 016 | [Node.js 架构总览：V8 / libuv / 标准库](/runtime/architecture) | 基础 | 40 分钟 |
| 017 | [CommonJS 加载原理、模块包装与 require 缓存](/runtime/commonjs) | 基础 | 50 分钟 |
| 018 | [Node 中的 ESM：解析、实例化与求值](/runtime/esm) | 基础 | 50 分钟 |
| 019 | [双包共存、exports 映射与条件导出](/runtime/dual-package) | 进阶 | 50 分钟 |
| 020 | [package.json 全字段与发布清单](/runtime/package-json) | 基础 | 40 分钟 |
| 021 | [依赖树、锁文件与 npm / pnpm / yarn](/runtime/dependency-tree) | 进阶 | 50 分钟 |
| 022 | [npm scripts、生命周期与 bin 全局指令](/runtime/scripts-bin) | 基础 | 45 分钟 |
| 023 | [Buffer、TypedArray 与字符编码](/runtime/buffer) | 基础 | 45 分钟 |
| 024 | [fs 模块：文件句柄、原子写与监听](/runtime/fs) | 基础 | 50 分钟 |
| 025 | [阶段综合：发布一个可用的 CLI 包](/runtime/capstone) | 进阶 | 60 分钟 |

## L3 · [事件循环与异步编程](/async/)

把一次 tick 走通，再谈微任务、线程池、并发控制与取消

| 编号 | 讲次 | 难度 | 时长 |
| --- | --- | --- | --- |
| 026 | [事件循环六阶段与一次 tick 的完整路径](/async/event-loop) | 进阶 | 55 分钟 |
| 027 | [微任务队列、nextTick 与饥饿问题](/async/microtasks) | 进阶 | 50 分钟 |
| 028 | [setTimeout / setInterval / setImmediate 的真实语义](/async/timers) | 进阶 | 45 分钟 |
| 029 | [libuv 线程池与阻塞的分界线](/async/threadpool) | 进阶 | 50 分钟 |
| 030 | [Promise 深入：thenable、聚合器与 unhandledRejection](/async/promise-internals) | 进阶 | 50 分钟 |
| 031 | [异步错误传播、边界与进程兜底](/async/async-errors) | 进阶 | 50 分钟 |
| 032 | [AsyncLocalStorage 与请求级上下文](/async/async-local-storage) | 进阶 | 50 分钟 |
| 033 | [并发控制：限流、批次、重试与退避](/async/concurrency) | 进阶 | 55 分钟 |
| 034 | [AbortController / AbortSignal 与可取消任务](/async/abort) | 进阶 | 45 分钟 |
| 035 | [阶段综合：带并发上限与取消能力的任务队列](/async/capstone) | 高阶 | 60 分钟 |

## L4 · [Stream、Buffer 与网络 IO](/stream/)

用流和背压处理大数据，理解 TCP / UDP / HTTP 的字节边界

| 编号 | 讲次 | 难度 | 时长 |
| --- | --- | --- | --- |
| 036 | [四种流、状态机与事件契约](/stream/stream-model) | 进阶 | 50 分钟 |
| 037 | [highWaterMark、pipe 与背压传播](/stream/backpressure) | 进阶 | 55 分钟 |
| 038 | [自定义 Transform 与对象模式](/stream/transform) | 进阶 | 50 分钟 |
| 039 | [大文件处理、逐行解析与内存边界](/stream/large-files) | 进阶 | 55 分钟 |
| 040 | [net 模块、TCP 粘包与协议帧设计](/stream/net-tcp) | 进阶 | 55 分钟 |
| 041 | [UDP / dgram 与无连接通信](/stream/udp) | 进阶 | 40 分钟 |
| 042 | [原生 http / http2 与分块传输](/stream/http-core) | 进阶 | 55 分钟 |
| 043 | [zlib、字符集与编码陷阱](/stream/compression) | 基础 | 40 分钟 |
| 044 | [阶段综合：可背压的日志 ETL 管道](/stream/capstone) | 高阶 | 60 分钟 |

## L5 · [V8、内存与 libuv 底层](/core/)

编译流水线、隐藏类、GC、堆快照与源码级句柄生命周期

| 编号 | 讲次 | 难度 | 时长 |
| --- | --- | --- | --- |
| 045 | [V8 编译流水线：解析、Ignition 与 TurboFan](/core/v8-pipeline) | 高阶 | 55 分钟 |
| 046 | [隐藏类、内联缓存与可优化写法](/core/hidden-class) | 高阶 | 55 分钟 |
| 047 | [堆布局、新生代 / 老生代与 GC 触发](/core/heap-gc) | 高阶 | 55 分钟 |
| 048 | [内存泄漏的常见形态与定位路径](/core/memory-leak) | 高阶 | 55 分钟 |
| 049 | [堆快照、分配时间线与对比分析](/core/heap-snapshot) | 高阶 | 55 分钟 |
| 050 | [libuv 源码视角：句柄、请求与循环](/core/libuv-loop) | 高阶 | 60 分钟 |
| 051 | [句柄、请求与异步资源的生命周期](/core/handles) | 高阶 | 50 分钟 |
| 052 | [N-API、原生插件与 WASM 沙箱](/core/napi) | 高阶 | 55 分钟 |
| 053 | [阶段综合：定位并修复一处真实泄漏](/core/capstone) | 资深 | 65 分钟 |

## L6 · [多进程、线程与并发](/concurrency/)

用 cluster、worker_threads 与进程守护把多核真正用起来

| 编号 | 讲次 | 难度 | 时长 |
| --- | --- | --- | --- |
| 054 | [spawn / exec / fork 与 stdio 管道](/concurrency/child-process) | 进阶 | 50 分钟 |
| 055 | [cluster 主从模型、端口共享与 sticky session](/concurrency/cluster) | 高阶 | 55 分钟 |
| 056 | [worker_threads、消息传递与线程池](/concurrency/worker-threads) | 高阶 | 55 分钟 |
| 057 | [SharedArrayBuffer、Atomics 与数据竞争](/concurrency/shared-memory) | 高阶 | 50 分钟 |
| 058 | [进程间通信、序列化与协议设计](/concurrency/ipc) | 进阶 | 50 分钟 |
| 059 | [进程守护、PM2 与崩溃重启策略](/concurrency/daemon) | 进阶 | 45 分钟 |
| 060 | [优雅退出：信号、连接排空与 SIGTERM](/concurrency/graceful-exit) | 高阶 | 55 分钟 |
| 061 | [阶段综合：多进程任务调度器](/concurrency/capstone) | 资深 | 65 分钟 |

## L7 · [工程化、TypeScript 与测试](/engineering/)

从项目结构到类型设计、单测、压测与 npm 发布

| 编号 | 讲次 | 难度 | 时长 |
| --- | --- | --- | --- |
| 062 | [项目结构、src 布局与分层边界](/engineering/project-layout) | 基础 | 40 分钟 |
| 063 | [TypeScript 接入：配置、编译与运行](/engineering/typescript-setup) | 基础 | 50 分钟 |
| 064 | [类型设计：泛型、narrowing 与声明文件](/engineering/type-design) | 进阶 | 55 分钟 |
| 065 | [ESLint / Prettier / editorconfig 与门禁](/engineering/lint-format) | 基础 | 40 分钟 |
| 066 | [node:test 与单元测试的组织方式](/engineering/node-test) | 基础 | 50 分钟 |
| 067 | [测试替身：时间、网络、随机与模块替换](/engineering/mock) | 进阶 | 50 分钟 |
| 068 | [覆盖率、变异测试与测试有效性](/engineering/coverage) | 进阶 | 50 分钟 |
| 069 | [基准测试、性能回归与 Artillery 压测](/engineering/benchmark) | 进阶 | 55 分钟 |
| 070 | [版本语义、变更日志与发布 npm](/engineering/release) | 进阶 | 50 分钟 |
| 071 | [阶段综合：把脚本重构成可发布的包](/engineering/capstone) | 高阶 | 65 分钟 |

## L8 · [Web 服务与主流框架](/web/)

原生 http 起步，横向对照 Express / Koa / Fastify / Nest / Egg / Hono

| 编号 | 讲次 | 难度 | 时长 |
| --- | --- | --- | --- |
| 072 | [原生 http 服务器：请求、路由与响应](/web/http-server) | 基础 | 50 分钟 |
| 073 | [请求体解析、上传与内容协商](/web/body-parse) | 基础 | 50 分钟 |
| 074 | [Express：中间件链与路由分层](/web/express) | 基础 | 50 分钟 |
| 075 | [Koa 洋葱模型与 Context 设计](/web/koa) | 进阶 | 50 分钟 |
| 076 | [Fastify：schema、钩子与序列化性能](/web/fastify) | 进阶 | 50 分钟 |
| 077 | [Nest：模块、依赖注入与装饰器](/web/nest) | 进阶 | 55 分钟 |
| 078 | [Egg 约定式与 Hono 边缘运行时](/web/egg-hono) | 进阶 | 45 分钟 |
| 079 | [RESTful 设计、幂等与 OpenAPI 契约](/web/rest-openapi) | 进阶 | 55 分钟 |
| 080 | [Session / JWT / OAuth2 与鉴权中间件](/web/auth) | 进阶 | 55 分钟 |
| 081 | [WebSocket / SSE / 长轮询与实时推送](/web/realtime) | 进阶 | 55 分钟 |
| 082 | [阶段综合：生产级短链服务](/web/capstone) | 高阶 | 65 分钟 |

## L9 · [数据持久化与中间件](/data/)

SQL / ORM / MongoDB / Redis / 消息队列与一致性边界

| 编号 | 讲次 | 难度 | 时长 |
| --- | --- | --- | --- |
| 083 | [SQL 建模、连接池与事务边界](/data/sql) | 进阶 | 55 分钟 |
| 084 | [Prisma / TypeORM / Sequelize 选型与迁移](/data/orm) | 进阶 | 55 分钟 |
| 085 | [MongoDB、Mongoose 与文档建模](/data/mongodb) | 基础 | 50 分钟 |
| 086 | [Redis 数据结构与 Node 客户端](/data/redis-core) | 基础 | 50 分钟 |
| 087 | [缓存穿透 / 击穿 / 雪崩与一致性](/data/cache-pattern) | 进阶 | 55 分钟 |
| 088 | [消息队列：BullMQ / RabbitMQ / Kafka](/data/mq) | 进阶 | 55 分钟 |
| 089 | [幂等、分布式锁与最终一致](/data/idempotency) | 进阶 | 55 分钟 |
| 090 | [zod 校验、DTO 与边界防护](/data/validation) | 基础 | 45 分钟 |
| 091 | [阶段综合：视频热度榜与推荐服务](/data/capstone) | 高阶 | 65 分钟 |

## L10 · [安全与稳定性](/security/)

OWASP 攻击面、注入与越权、供应链、限流熔断与错误兜底

| 编号 | 讲次 | 难度 | 时长 |
| --- | --- | --- | --- |
| 092 | [OWASP Top 10 与 Node 应用的攻击面](/security/owasp) | 进阶 | 50 分钟 |
| 093 | [注入、SSRF、路径遍历与原型污染](/security/injection) | 进阶 | 55 分钟 |
| 094 | [XSS / CSRF / CORS / CSP 的防线](/security/xss-csrf) | 进阶 | 55 分钟 |
| 095 | [越权、会话固定与 JWT 常见误用](/security/authz) | 进阶 | 50 分钟 |
| 096 | [依赖供应链、锁文件审计与密钥管理](/security/supply-chain) | 进阶 | 50 分钟 |
| 097 | [限流算法与熔断降级](/security/rate-limit) | 进阶 | 55 分钟 |
| 098 | [错误分类、重试策略与兜底](/security/error-strategy) | 进阶 | 50 分钟 |
| 099 | [进程加固、权限最小化与 HTTP 头](/security/hardening) | 进阶 | 45 分钟 |
| 100 | [阶段综合：给服务加一层安全网关](/security/capstone) | 高阶 | 65 分钟 |

## L11 · [可观测与线上排查](/observability/)

结构化日志、指标、APM 火焰图、ELK / Sentry、链路追踪与故障复盘

| 编号 | 讲次 | 难度 | 时长 |
| --- | --- | --- | --- |
| 101 | [结构化日志、级别与 trace 关联](/observability/logging) | 进阶 | 50 分钟 |
| 102 | [三类指标、StatsD 与 Grafana 看板](/observability/metrics) | 进阶 | 50 分钟 |
| 103 | [APM、0x 火焰图与 CPU 剖析](/observability/apm-flame) | 高阶 | 55 分钟 |
| 104 | [ELK 日志平台与检索建模](/observability/elk) | 进阶 | 50 分钟 |
| 105 | [Sentry 错误聚合、source map 与告警](/observability/sentry) | 进阶 | 50 分钟 |
| 106 | [分布式追踪、OpenTelemetry 与采样](/observability/tracing) | 高阶 | 55 分钟 |
| 107 | [健康检查、就绪探针与优雅摘流](/observability/health-check) | 进阶 | 45 分钟 |
| 108 | [阶段综合：一次线上故障的完整复盘](/observability/capstone) | 资深 | 65 分钟 |

## L12 · [部署、高可用与云原生](/deploy/)

Nginx / TLS / 负载均衡 / 灰度发布 / Docker / K8s / GitOps

| 编号 | 讲次 | 难度 | 时长 |
| --- | --- | --- | --- |
| 109 | [Linux 基础、进程资源与 ulimit](/deploy/linux-runtime) | 基础 | 45 分钟 |
| 110 | [Nginx 反向代理、静态与缓存](/deploy/nginx) | 基础 | 50 分钟 |
| 111 | [TLS / HTTPS / HSTS 与证书轮换](/deploy/https) | 进阶 | 50 分钟 |
| 112 | [四层七层、LVS / Nginx 与负载均衡算法](/deploy/load-balancing) | 进阶 | 55 分钟 |
| 113 | [RPC 负载均衡与服务发现](/deploy/rpc-balance) | 高阶 | 50 分钟 |
| 114 | [金丝雀 / 蓝绿 / 滚动与灰度回滚](/deploy/release-strategy) | 进阶 | 55 分钟 |
| 115 | [Docker 多阶段构建与镜像瘦身](/deploy/docker) | 基础 | 50 分钟 |
| 116 | [Kubernetes 部署、探针与 HPA](/deploy/k8s) | 高阶 | 55 分钟 |
| 117 | [CI/CD、GitOps 与可复现构建](/deploy/cicd) | 进阶 | 50 分钟 |
| 118 | [阶段综合：千万级流量的部署拓扑](/deploy/capstone) | 资深 | 65 分钟 |

## L13 · [源码、性能与资深进阶](/advanced/)

Node 启动流程、libuv 源码、V8 Isolate、极致优化与运行时取舍

| 编号 | 讲次 | 难度 | 时长 |
| --- | --- | --- | --- |
| 119 | [Node 源码结构与启动流程](/advanced/node-source) | 高阶 | 55 分钟 |
| 120 | [libuv 事件循环源码与线程池调度](/advanced/libuv-source) | 资深 | 60 分钟 |
| 121 | [V8 Isolate、嵌入与内存上限](/advanced/v8-embed) | 资深 | 55 分钟 |
| 122 | [极致优化：从剖析到热路径重写](/advanced/optimization) | 资深 | 60 分钟 |
| 123 | [原生插件、N-API 与 WASM 插件沙箱](/advanced/addon-wasm) | 资深 | 55 分钟 |
| 124 | [Bun / Deno / Node 的取舍与迁移](/advanced/runtimes) | 高阶 | 50 分钟 |
| 125 | [阶段综合：架构设计与技术选型](/advanced/capstone) | 资深 | 65 分钟 |

## L14 · [工程实战贯穿线](/projects/)

七个里程碑，把前十四阶段的能力拼成一套可上线的系统

| 编号 | 讲次 | 难度 | 时长 |
| --- | --- | --- | --- |
| 126 | [实战一：打造自己的脚手架工具](/projects/scaffold-cli) | 进阶 | 60 分钟 |
| 127 | [实战二：原生 Node 构建 Web 服务器](/projects/native-http) | 进阶 | 60 分钟 |
| 128 | [实战三：Express 重构与用户系统](/projects/express-refactor) | 进阶 | 65 分钟 |
| 129 | [实战四：持久化、校验与 JWT 鉴权](/projects/data-layer) | 高阶 | 65 分钟 |
| 130 | [实战五：视频上传、VoD 与 Redis 热度](/projects/media-platform) | 高阶 | 70 分钟 |
| 131 | [实战六：Koa / Egg / Nest 三框架重构对照](/projects/framework-migration) | 高阶 | 70 分钟 |
| 132 | [实战七：从单体到高可用集群收束](/projects/high-availability) | 资深 | 75 分钟 |

## 专题补遗

| 专题 | 主题 | 难度 |
| --- | --- | --- |
| [Web 安全纵深：从攻击面到防线](/topics/web-security) | 把 OWASP、CSRF/XSS/SSRF/越权/HPP/目录遍历/计时攻击逐项拆开并给出服务端校验实现 | 高阶 |
| [APM 与火焰图实战](/topics/apm) | 0x、clinic、Grafana 与 Alinode 的指标口径、采集方式与看板搭建 | 高阶 |
| [日志与错误平台搭建](/topics/elk-sentry) | ELK 索引建模、检索语法、Sentry 指纹聚合与告警降噪 | 进阶 |
| [优雅退出与发布策略](/topics/graceful-exit) | SIGTERM 排空、健康检查、PM2、金丝雀/蓝绿/滚动与回滚条件 | 高阶 |
| [负载均衡与网关深潜](/topics/load-balancing) | 四层七层、LVS/Nginx/DNS、负载均衡算法与 RPC 侧负载均衡 | 高阶 |
| [内存泄漏排查实战](/topics/memory-leak) | 堆快照对比、retaining path、V8 GC 日志与四类典型泄漏复现 | 资深 |
| [测试体系深潜](/topics/testing-deep) | Mocha/FIRST、`node:test`、Artillery 压测、契约测试与覆盖率有效性 | 进阶 |
| [脚手架与 CLI 工程](/topics/cli-scaffold) | commander、inquirer、模板下载、进度样式与发布到 npm | 进阶 |
| [五大框架对照重构](/topics/framework-compare) | Express/Koa/Egg/Nest/Fastify 的中间件模型、依赖注入与同一业务的四种写法 | 高阶 |
| [TypeScript 工程化深潜](/topics/ts-nodejs) | 配置矩阵、类型设计、装饰器与 DI、声明文件与 `d.ts` 发布 | 进阶 |
| [高频面试与异步执行逻辑](/topics/interview) | 事件循环输出题、Promise 链、async/await、闭包与 this 的系统拆解 | 进阶 |
| [参考课程对照与学习路线](/topics/reference-map) | 两门慕课课程的全部章节映射到本站讲次，并给出补遗落点与选路建议 | 入门 |

## 附录与工具页

| 页面 | 用途 |
| --- | --- |
| [语法与标准库速查表](/practice/cheatsheet) | 语法与标准库速查表，按主题检索与自测 |
| [常见坑与反模式](/practice/pitfalls) | 常见坑与反模式，按主题检索与自测 |
| [零基础常见问题](/practice/faq) | 零基础常见问题，按主题检索与自测 |
| [面试与能力自评](/practice/interview) | 面试与能力自评，按主题检索与自测 |
| [Node.js 生态与选型地图](/practice/ecosystem) | Node.js 生态与选型地图，按主题检索与自测 |
| [术语表](/practice/glossary) | 术语表，按主题检索与自测 |
| [配套示例代码](/examples/) | 132 个可运行的 .mjs 文件索引 |
| [开始之前](/guide/before-you-start) | 教程定位与站点用法 |
| [关于本站](/about/) | 内容编排与维护说明 |
