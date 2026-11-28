/** 由 tools/course/gen_course.py 生成；进度存储函数保持手写。 */
/** 学习进度：全部保存在浏览器本地，SSR 安全 */
import { withBase } from 'vitepress'

export type Stage = 'L0' | 'L1' | 'L2' | 'L3' | 'L4' | 'L5' | 'L6' | 'L7' | 'L8' | 'L9' | 'L10' | 'L11' | 'L12' | 'L13' | 'L14'

export interface Lesson { path: string; title: string; stage: Stage }

/** 可打卡页面清单：15 个阶段导览 + 132 讲 + 专题补遗 + 附录页。 */
export const LESSONS: Lesson[] = [
  {
    "path": "/guide/",
    "title": "阶段导览 · 导学 · 建立地图",
    "stage": "L0"
  },
  {
    "path": "/basics/",
    "title": "阶段导览 · JavaScript 语言地基",
    "stage": "L1"
  },
  {
    "path": "/runtime/",
    "title": "阶段导览 · 运行时、模块与包",
    "stage": "L2"
  },
  {
    "path": "/async/",
    "title": "阶段导览 · 事件循环与异步编程",
    "stage": "L3"
  },
  {
    "path": "/stream/",
    "title": "阶段导览 · Stream、Buffer 与网络 IO",
    "stage": "L4"
  },
  {
    "path": "/core/",
    "title": "阶段导览 · V8、内存与 libuv 底层",
    "stage": "L5"
  },
  {
    "path": "/concurrency/",
    "title": "阶段导览 · 多进程、线程与并发",
    "stage": "L6"
  },
  {
    "path": "/engineering/",
    "title": "阶段导览 · 工程化、TypeScript 与测试",
    "stage": "L7"
  },
  {
    "path": "/web/",
    "title": "阶段导览 · Web 服务与主流框架",
    "stage": "L8"
  },
  {
    "path": "/data/",
    "title": "阶段导览 · 数据持久化与中间件",
    "stage": "L9"
  },
  {
    "path": "/security/",
    "title": "阶段导览 · 安全与稳定性",
    "stage": "L10"
  },
  {
    "path": "/observability/",
    "title": "阶段导览 · 可观测与线上排查",
    "stage": "L11"
  },
  {
    "path": "/deploy/",
    "title": "阶段导览 · 部署、高可用与云原生",
    "stage": "L12"
  },
  {
    "path": "/advanced/",
    "title": "阶段导览 · 源码、性能与资深进阶",
    "stage": "L13"
  },
  {
    "path": "/projects/",
    "title": "阶段导览 · 工程实战贯穿线",
    "stage": "L14"
  },
  {
    "path": "/guide/what-is-nodejs",
    "title": "第 001 讲 · 开篇：Node.js 是什么，为什么值得学",
    "stage": "L0"
  },
  {
    "path": "/guide/setup",
    "title": "第 002 讲 · 环境与版本：Node LTS、版本管理与第一行代码",
    "stage": "L0"
  },
  {
    "path": "/guide/execution-model",
    "title": "第 003 讲 · 从源码到执行：一次 node 命令的完整链路",
    "stage": "L0"
  },
  {
    "path": "/guide/toolchain",
    "title": "第 004 讲 · 工具链全景：包管理、调试、格式化与质量门禁",
    "stage": "L0"
  },
  {
    "path": "/guide/roadmap",
    "title": "第 005 讲 · 学习路线：十五个阶段如何递进",
    "stage": "L0"
  },
  {
    "path": "/basics/ecmascript-v8",
    "title": "第 006 讲 · ECMAScript、宿主环境与 V8 的分工",
    "stage": "L1"
  },
  {
    "path": "/basics/scope-closure",
    "title": "第 007 讲 · 作用域、词法环境与闭包的真实代价",
    "stage": "L1"
  },
  {
    "path": "/basics/this-prototype",
    "title": "第 008 讲 · this 绑定规则、原型链与 class 语法糖",
    "stage": "L1"
  },
  {
    "path": "/basics/types-coercion",
    "title": "第 009 讲 · 类型系统、装箱与隐式转换的边界",
    "stage": "L1"
  },
  {
    "path": "/basics/object-descriptors",
    "title": "第 010 讲 · 属性描述符、Proxy 与 Reflect",
    "stage": "L1"
  },
  {
    "path": "/basics/iteration",
    "title": "第 011 讲 · 迭代协议、生成器与惰性求值",
    "stage": "L1"
  },
  {
    "path": "/basics/promise-state",
    "title": "第 012 讲 · Promise 状态机与 then 的调度语义",
    "stage": "L1"
  },
  {
    "path": "/basics/async-await",
    "title": "第 013 讲 · async / await、错误传播与并发组合",
    "stage": "L1"
  },
  {
    "path": "/basics/errors",
    "title": "第 014 讲 · 异常类型、错误因果与异步栈",
    "stage": "L1"
  },
  {
    "path": "/basics/capstone",
    "title": "第 015 讲 · 阶段综合：手写符合 A+ 的 Promise",
    "stage": "L1"
  },
  {
    "path": "/runtime/architecture",
    "title": "第 016 讲 · Node.js 架构总览：V8 / libuv / 标准库",
    "stage": "L2"
  },
  {
    "path": "/runtime/commonjs",
    "title": "第 017 讲 · CommonJS 加载原理、模块包装与 require 缓存",
    "stage": "L2"
  },
  {
    "path": "/runtime/esm",
    "title": "第 018 讲 · Node 中的 ESM：解析、实例化与求值",
    "stage": "L2"
  },
  {
    "path": "/runtime/dual-package",
    "title": "第 019 讲 · 双包共存、exports 映射与条件导出",
    "stage": "L2"
  },
  {
    "path": "/runtime/package-json",
    "title": "第 020 讲 · package.json 全字段与发布清单",
    "stage": "L2"
  },
  {
    "path": "/runtime/dependency-tree",
    "title": "第 021 讲 · 依赖树、锁文件与 npm / pnpm / yarn",
    "stage": "L2"
  },
  {
    "path": "/runtime/scripts-bin",
    "title": "第 022 讲 · npm scripts、生命周期与 bin 全局指令",
    "stage": "L2"
  },
  {
    "path": "/runtime/buffer",
    "title": "第 023 讲 · Buffer、TypedArray 与字符编码",
    "stage": "L2"
  },
  {
    "path": "/runtime/fs",
    "title": "第 024 讲 · fs 模块：文件句柄、原子写与监听",
    "stage": "L2"
  },
  {
    "path": "/runtime/capstone",
    "title": "第 025 讲 · 阶段综合：发布一个可用的 CLI 包",
    "stage": "L2"
  },
  {
    "path": "/async/event-loop",
    "title": "第 026 讲 · 事件循环六阶段与一次 tick 的完整路径",
    "stage": "L3"
  },
  {
    "path": "/async/microtasks",
    "title": "第 027 讲 · 微任务队列、nextTick 与饥饿问题",
    "stage": "L3"
  },
  {
    "path": "/async/timers",
    "title": "第 028 讲 · setTimeout / setInterval / setImmediate 的真实语义",
    "stage": "L3"
  },
  {
    "path": "/async/threadpool",
    "title": "第 029 讲 · libuv 线程池与阻塞的分界线",
    "stage": "L3"
  },
  {
    "path": "/async/promise-internals",
    "title": "第 030 讲 · Promise 深入：thenable、聚合器与 unhandledRejection",
    "stage": "L3"
  },
  {
    "path": "/async/async-errors",
    "title": "第 031 讲 · 异步错误传播、边界与进程兜底",
    "stage": "L3"
  },
  {
    "path": "/async/async-local-storage",
    "title": "第 032 讲 · AsyncLocalStorage 与请求级上下文",
    "stage": "L3"
  },
  {
    "path": "/async/concurrency",
    "title": "第 033 讲 · 并发控制：限流、批次、重试与退避",
    "stage": "L3"
  },
  {
    "path": "/async/abort",
    "title": "第 034 讲 · AbortController / AbortSignal 与可取消任务",
    "stage": "L3"
  },
  {
    "path": "/async/capstone",
    "title": "第 035 讲 · 阶段综合：带并发上限与取消能力的任务队列",
    "stage": "L3"
  },
  {
    "path": "/stream/stream-model",
    "title": "第 036 讲 · 四种流、状态机与事件契约",
    "stage": "L4"
  },
  {
    "path": "/stream/backpressure",
    "title": "第 037 讲 · highWaterMark、pipe 与背压传播",
    "stage": "L4"
  },
  {
    "path": "/stream/transform",
    "title": "第 038 讲 · 自定义 Transform 与对象模式",
    "stage": "L4"
  },
  {
    "path": "/stream/large-files",
    "title": "第 039 讲 · 大文件处理、逐行解析与内存边界",
    "stage": "L4"
  },
  {
    "path": "/stream/net-tcp",
    "title": "第 040 讲 · net 模块、TCP 粘包与协议帧设计",
    "stage": "L4"
  },
  {
    "path": "/stream/udp",
    "title": "第 041 讲 · UDP / dgram 与无连接通信",
    "stage": "L4"
  },
  {
    "path": "/stream/http-core",
    "title": "第 042 讲 · 原生 http / http2 与分块传输",
    "stage": "L4"
  },
  {
    "path": "/stream/compression",
    "title": "第 043 讲 · zlib、字符集与编码陷阱",
    "stage": "L4"
  },
  {
    "path": "/stream/capstone",
    "title": "第 044 讲 · 阶段综合：可背压的日志 ETL 管道",
    "stage": "L4"
  },
  {
    "path": "/core/v8-pipeline",
    "title": "第 045 讲 · V8 编译流水线：解析、Ignition 与 TurboFan",
    "stage": "L5"
  },
  {
    "path": "/core/hidden-class",
    "title": "第 046 讲 · 隐藏类、内联缓存与可优化写法",
    "stage": "L5"
  },
  {
    "path": "/core/heap-gc",
    "title": "第 047 讲 · 堆布局、新生代 / 老生代与 GC 触发",
    "stage": "L5"
  },
  {
    "path": "/core/memory-leak",
    "title": "第 048 讲 · 内存泄漏的常见形态与定位路径",
    "stage": "L5"
  },
  {
    "path": "/core/heap-snapshot",
    "title": "第 049 讲 · 堆快照、分配时间线与对比分析",
    "stage": "L5"
  },
  {
    "path": "/core/libuv-loop",
    "title": "第 050 讲 · libuv 源码视角：句柄、请求与循环",
    "stage": "L5"
  },
  {
    "path": "/core/handles",
    "title": "第 051 讲 · 句柄、请求与异步资源的生命周期",
    "stage": "L5"
  },
  {
    "path": "/core/napi",
    "title": "第 052 讲 · N-API、原生插件与 WASM 沙箱",
    "stage": "L5"
  },
  {
    "path": "/core/capstone",
    "title": "第 053 讲 · 阶段综合：定位并修复一处真实泄漏",
    "stage": "L5"
  },
  {
    "path": "/concurrency/child-process",
    "title": "第 054 讲 · spawn / exec / fork 与 stdio 管道",
    "stage": "L6"
  },
  {
    "path": "/concurrency/cluster",
    "title": "第 055 讲 · cluster 主从模型、端口共享与 sticky session",
    "stage": "L6"
  },
  {
    "path": "/concurrency/worker-threads",
    "title": "第 056 讲 · worker_threads、消息传递与线程池",
    "stage": "L6"
  },
  {
    "path": "/concurrency/shared-memory",
    "title": "第 057 讲 · SharedArrayBuffer、Atomics 与数据竞争",
    "stage": "L6"
  },
  {
    "path": "/concurrency/ipc",
    "title": "第 058 讲 · 进程间通信、序列化与协议设计",
    "stage": "L6"
  },
  {
    "path": "/concurrency/daemon",
    "title": "第 059 讲 · 进程守护、PM2 与崩溃重启策略",
    "stage": "L6"
  },
  {
    "path": "/concurrency/graceful-exit",
    "title": "第 060 讲 · 优雅退出：信号、连接排空与 SIGTERM",
    "stage": "L6"
  },
  {
    "path": "/concurrency/capstone",
    "title": "第 061 讲 · 阶段综合：多进程任务调度器",
    "stage": "L6"
  },
  {
    "path": "/engineering/project-layout",
    "title": "第 062 讲 · 项目结构、src 布局与分层边界",
    "stage": "L7"
  },
  {
    "path": "/engineering/typescript-setup",
    "title": "第 063 讲 · TypeScript 接入：配置、编译与运行",
    "stage": "L7"
  },
  {
    "path": "/engineering/type-design",
    "title": "第 064 讲 · 类型设计：泛型、narrowing 与声明文件",
    "stage": "L7"
  },
  {
    "path": "/engineering/lint-format",
    "title": "第 065 讲 · ESLint / Prettier / editorconfig 与门禁",
    "stage": "L7"
  },
  {
    "path": "/engineering/node-test",
    "title": "第 066 讲 · node:test 与单元测试的组织方式",
    "stage": "L7"
  },
  {
    "path": "/engineering/mock",
    "title": "第 067 讲 · 测试替身：时间、网络、随机与模块替换",
    "stage": "L7"
  },
  {
    "path": "/engineering/coverage",
    "title": "第 068 讲 · 覆盖率、变异测试与测试有效性",
    "stage": "L7"
  },
  {
    "path": "/engineering/benchmark",
    "title": "第 069 讲 · 基准测试、性能回归与 Artillery 压测",
    "stage": "L7"
  },
  {
    "path": "/engineering/release",
    "title": "第 070 讲 · 版本语义、变更日志与发布 npm",
    "stage": "L7"
  },
  {
    "path": "/engineering/capstone",
    "title": "第 071 讲 · 阶段综合：把脚本重构成可发布的包",
    "stage": "L7"
  },
  {
    "path": "/web/http-server",
    "title": "第 072 讲 · 原生 http 服务器：请求、路由与响应",
    "stage": "L8"
  },
  {
    "path": "/web/body-parse",
    "title": "第 073 讲 · 请求体解析、上传与内容协商",
    "stage": "L8"
  },
  {
    "path": "/web/express",
    "title": "第 074 讲 · Express：中间件链与路由分层",
    "stage": "L8"
  },
  {
    "path": "/web/koa",
    "title": "第 075 讲 · Koa 洋葱模型与 Context 设计",
    "stage": "L8"
  },
  {
    "path": "/web/fastify",
    "title": "第 076 讲 · Fastify：schema、钩子与序列化性能",
    "stage": "L8"
  },
  {
    "path": "/web/nest",
    "title": "第 077 讲 · Nest：模块、依赖注入与装饰器",
    "stage": "L8"
  },
  {
    "path": "/web/egg-hono",
    "title": "第 078 讲 · Egg 约定式与 Hono 边缘运行时",
    "stage": "L8"
  },
  {
    "path": "/web/rest-openapi",
    "title": "第 079 讲 · RESTful 设计、幂等与 OpenAPI 契约",
    "stage": "L8"
  },
  {
    "path": "/web/auth",
    "title": "第 080 讲 · Session / JWT / OAuth2 与鉴权中间件",
    "stage": "L8"
  },
  {
    "path": "/web/realtime",
    "title": "第 081 讲 · WebSocket / SSE / 长轮询与实时推送",
    "stage": "L8"
  },
  {
    "path": "/web/capstone",
    "title": "第 082 讲 · 阶段综合：生产级短链服务",
    "stage": "L8"
  },
  {
    "path": "/data/sql",
    "title": "第 083 讲 · SQL 建模、连接池与事务边界",
    "stage": "L9"
  },
  {
    "path": "/data/orm",
    "title": "第 084 讲 · Prisma / TypeORM / Sequelize 选型与迁移",
    "stage": "L9"
  },
  {
    "path": "/data/mongodb",
    "title": "第 085 讲 · MongoDB、Mongoose 与文档建模",
    "stage": "L9"
  },
  {
    "path": "/data/redis-core",
    "title": "第 086 讲 · Redis 数据结构与 Node 客户端",
    "stage": "L9"
  },
  {
    "path": "/data/cache-pattern",
    "title": "第 087 讲 · 缓存穿透 / 击穿 / 雪崩与一致性",
    "stage": "L9"
  },
  {
    "path": "/data/mq",
    "title": "第 088 讲 · 消息队列：BullMQ / RabbitMQ / Kafka",
    "stage": "L9"
  },
  {
    "path": "/data/idempotency",
    "title": "第 089 讲 · 幂等、分布式锁与最终一致",
    "stage": "L9"
  },
  {
    "path": "/data/validation",
    "title": "第 090 讲 · zod 校验、DTO 与边界防护",
    "stage": "L9"
  },
  {
    "path": "/data/capstone",
    "title": "第 091 讲 · 阶段综合：视频热度榜与推荐服务",
    "stage": "L9"
  },
  {
    "path": "/security/owasp",
    "title": "第 092 讲 · OWASP Top 10 与 Node 应用的攻击面",
    "stage": "L10"
  },
  {
    "path": "/security/injection",
    "title": "第 093 讲 · 注入、SSRF、路径遍历与原型污染",
    "stage": "L10"
  },
  {
    "path": "/security/xss-csrf",
    "title": "第 094 讲 · XSS / CSRF / CORS / CSP 的防线",
    "stage": "L10"
  },
  {
    "path": "/security/authz",
    "title": "第 095 讲 · 越权、会话固定与 JWT 常见误用",
    "stage": "L10"
  },
  {
    "path": "/security/supply-chain",
    "title": "第 096 讲 · 依赖供应链、锁文件审计与密钥管理",
    "stage": "L10"
  },
  {
    "path": "/security/rate-limit",
    "title": "第 097 讲 · 限流算法与熔断降级",
    "stage": "L10"
  },
  {
    "path": "/security/error-strategy",
    "title": "第 098 讲 · 错误分类、重试策略与兜底",
    "stage": "L10"
  },
  {
    "path": "/security/hardening",
    "title": "第 099 讲 · 进程加固、权限最小化与 HTTP 头",
    "stage": "L10"
  },
  {
    "path": "/security/capstone",
    "title": "第 100 讲 · 阶段综合：给服务加一层安全网关",
    "stage": "L10"
  },
  {
    "path": "/observability/logging",
    "title": "第 101 讲 · 结构化日志、级别与 trace 关联",
    "stage": "L11"
  },
  {
    "path": "/observability/metrics",
    "title": "第 102 讲 · 三类指标、StatsD 与 Grafana 看板",
    "stage": "L11"
  },
  {
    "path": "/observability/apm-flame",
    "title": "第 103 讲 · APM、0x 火焰图与 CPU 剖析",
    "stage": "L11"
  },
  {
    "path": "/observability/elk",
    "title": "第 104 讲 · ELK 日志平台与检索建模",
    "stage": "L11"
  },
  {
    "path": "/observability/sentry",
    "title": "第 105 讲 · Sentry 错误聚合、source map 与告警",
    "stage": "L11"
  },
  {
    "path": "/observability/tracing",
    "title": "第 106 讲 · 分布式追踪、OpenTelemetry 与采样",
    "stage": "L11"
  },
  {
    "path": "/observability/health-check",
    "title": "第 107 讲 · 健康检查、就绪探针与优雅摘流",
    "stage": "L11"
  },
  {
    "path": "/observability/capstone",
    "title": "第 108 讲 · 阶段综合：一次线上故障的完整复盘",
    "stage": "L11"
  },
  {
    "path": "/deploy/linux-runtime",
    "title": "第 109 讲 · Linux 基础、进程资源与 ulimit",
    "stage": "L12"
  },
  {
    "path": "/deploy/nginx",
    "title": "第 110 讲 · Nginx 反向代理、静态与缓存",
    "stage": "L12"
  },
  {
    "path": "/deploy/https",
    "title": "第 111 讲 · TLS / HTTPS / HSTS 与证书轮换",
    "stage": "L12"
  },
  {
    "path": "/deploy/load-balancing",
    "title": "第 112 讲 · 四层七层、LVS / Nginx 与负载均衡算法",
    "stage": "L12"
  },
  {
    "path": "/deploy/rpc-balance",
    "title": "第 113 讲 · RPC 负载均衡与服务发现",
    "stage": "L12"
  },
  {
    "path": "/deploy/release-strategy",
    "title": "第 114 讲 · 金丝雀 / 蓝绿 / 滚动与灰度回滚",
    "stage": "L12"
  },
  {
    "path": "/deploy/docker",
    "title": "第 115 讲 · Docker 多阶段构建与镜像瘦身",
    "stage": "L12"
  },
  {
    "path": "/deploy/k8s",
    "title": "第 116 讲 · Kubernetes 部署、探针与 HPA",
    "stage": "L12"
  },
  {
    "path": "/deploy/cicd",
    "title": "第 117 讲 · CI/CD、GitOps 与可复现构建",
    "stage": "L12"
  },
  {
    "path": "/deploy/capstone",
    "title": "第 118 讲 · 阶段综合：千万级流量的部署拓扑",
    "stage": "L12"
  },
  {
    "path": "/advanced/node-source",
    "title": "第 119 讲 · Node 源码结构与启动流程",
    "stage": "L13"
  },
  {
    "path": "/advanced/libuv-source",
    "title": "第 120 讲 · libuv 事件循环源码与线程池调度",
    "stage": "L13"
  },
  {
    "path": "/advanced/v8-embed",
    "title": "第 121 讲 · V8 Isolate、嵌入与内存上限",
    "stage": "L13"
  },
  {
    "path": "/advanced/optimization",
    "title": "第 122 讲 · 极致优化：从剖析到热路径重写",
    "stage": "L13"
  },
  {
    "path": "/advanced/addon-wasm",
    "title": "第 123 讲 · 原生插件、N-API 与 WASM 插件沙箱",
    "stage": "L13"
  },
  {
    "path": "/advanced/runtimes",
    "title": "第 124 讲 · Bun / Deno / Node 的取舍与迁移",
    "stage": "L13"
  },
  {
    "path": "/advanced/capstone",
    "title": "第 125 讲 · 阶段综合：架构设计与技术选型",
    "stage": "L13"
  },
  {
    "path": "/projects/scaffold-cli",
    "title": "第 126 讲 · 实战一：打造自己的脚手架工具",
    "stage": "L14"
  },
  {
    "path": "/projects/native-http",
    "title": "第 127 讲 · 实战二：原生 Node 构建 Web 服务器",
    "stage": "L14"
  },
  {
    "path": "/projects/express-refactor",
    "title": "第 128 讲 · 实战三：Express 重构与用户系统",
    "stage": "L14"
  },
  {
    "path": "/projects/data-layer",
    "title": "第 129 讲 · 实战四：持久化、校验与 JWT 鉴权",
    "stage": "L14"
  },
  {
    "path": "/projects/media-platform",
    "title": "第 130 讲 · 实战五：视频上传、VoD 与 Redis 热度",
    "stage": "L14"
  },
  {
    "path": "/projects/framework-migration",
    "title": "第 131 讲 · 实战六：Koa / Egg / Nest 三框架重构对照",
    "stage": "L14"
  },
  {
    "path": "/projects/high-availability",
    "title": "第 132 讲 · 实战七：从单体到高可用集群收束",
    "stage": "L14"
  },
  {
    "path": "/topics/web-security",
    "title": "Web 安全纵深：从攻击面到防线",
    "stage": "L0"
  },
  {
    "path": "/topics/apm",
    "title": "APM 与火焰图实战",
    "stage": "L0"
  },
  {
    "path": "/topics/elk-sentry",
    "title": "日志与错误平台搭建",
    "stage": "L0"
  },
  {
    "path": "/topics/graceful-exit",
    "title": "优雅退出与发布策略",
    "stage": "L0"
  },
  {
    "path": "/topics/load-balancing",
    "title": "负载均衡与网关深潜",
    "stage": "L0"
  },
  {
    "path": "/topics/memory-leak",
    "title": "内存泄漏排查实战",
    "stage": "L0"
  },
  {
    "path": "/topics/testing-deep",
    "title": "测试体系深潜",
    "stage": "L0"
  },
  {
    "path": "/topics/cli-scaffold",
    "title": "脚手架与 CLI 工程",
    "stage": "L0"
  },
  {
    "path": "/topics/framework-compare",
    "title": "五大框架对照重构",
    "stage": "L0"
  },
  {
    "path": "/topics/ts-nodejs",
    "title": "TypeScript 工程化深潜",
    "stage": "L0"
  },
  {
    "path": "/topics/interview",
    "title": "高频面试与异步执行逻辑",
    "stage": "L0"
  },
  {
    "path": "/topics/reference-map",
    "title": "参考课程对照与学习路线",
    "stage": "L0"
  },
  {
    "path": "/practice/cheatsheet",
    "title": "语法与标准库速查表",
    "stage": "L0"
  },
  {
    "path": "/practice/pitfalls",
    "title": "常见坑与反模式",
    "stage": "L0"
  },
  {
    "path": "/practice/faq",
    "title": "零基础常见问题",
    "stage": "L0"
  },
  {
    "path": "/practice/interview",
    "title": "面试与能力自评",
    "stage": "L0"
  },
  {
    "path": "/practice/ecosystem",
    "title": "Node.js 生态与选型地图",
    "stage": "L0"
  },
  {
    "path": "/practice/glossary",
    "title": "术语表",
    "stage": "L0"
  },
  {
    "path": "/guide/before-you-start",
    "title": "开始之前 · 教程使用说明",
    "stage": "L0"
  },
  {
    "path": "/guide/curriculum",
    "title": "课程总目录（132 讲）",
    "stage": "L0"
  },
  {
    "path": "/topics/",
    "title": "专题导览",
    "stage": "L0"
  },
  {
    "path": "/practice/",
    "title": "练习与速查",
    "stage": "L0"
  },
  {
    "path": "/examples/",
    "title": "示例代码索引",
    "stage": "L0"
  }
]

export const STAGE_LABEL: Record<Stage, string> = {"L0": "导学 建立地图", "L1": "JavaScript 语言地基 JavaScript 语言地基", "L2": "运行时、模块与包 运行时、模块与包", "L3": "事件循环与异步编程 事件循环与异步编程", "L4": "Stream、Buffer 与网络 IO Stream、Buffer 与网络 IO", "L5": "V8、内存与 libuv 底层 V8、内存与 libuv 底层", "L6": "多进程、线程与并发 多进程、线程与并发", "L7": "工程化、TypeScript 与测试 工程化、TypeScript 与测试", "L8": "Web 服务与主流框架 Web 服务与主流框架", "L9": "数据持久化与中间件 数据持久化与中间件", "L10": "安全与稳定性 安全与稳定性", "L11": "可观测与线上排查 可观测与线上排查", "L12": "部署、高可用与云原生 部署、高可用与云原生", "L13": "源码、性能与资深进阶 源码、性能与资深进阶", "L14": "工程实战贯穿线 工程实战贯穿线"}
export const STAGE_COLOR: Record<Stage, string> = {"L0": "#868e96", "L1": "#2b8a3e", "L2": "#1c7ed6", "L3": "#7048e8", "L4": "#e8590c", "L5": "#495057", "L6": "#e8590c", "L7": "#0ca678", "L8": "#1c7ed6", "L9": "#7048e8", "L10": "#c92a2a", "L11": "#495057", "L12": "#1c7ed6", "L13": "#7048e8", "L14": "#c92a2a"}
export const STAGE_ORDER: Stage[] = ["L0", "L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8", "L9", "L10", "L11", "L12", "L13", "L14"]

// 与同一域名下的其它教程站点共用 localStorage，键名必须区分，避免进度互相串数据。
const KEY = 'nodejs-course-done-v1'
const CHECK_KEY = 'nodejs-course-checks-v1'

// 内部事件名沿用框架命名空间（与教程语言无关），组件里监听的是同一个字符串。
const PROGRESS_EVENT = 'go-progress-change'

/** useRoute().path 会带部署 base（如 /nodejs/guide/），LESSONS 里记的是 /guide/。 */
function basePrefix(): string {
  try {
    const b = withBase('/')
    return b === '/' ? '' : b.replace(/\/$/, '')
  } catch { return '' }
}

export function normPath(path: string): string {
  let p = String(path || '').replace(/\.html$/, '')
  const base = basePrefix()
  if (base && p.startsWith(base + '/')) p = p.slice(base.length)
  else if (base && p === base) p = '/'
  return p
}

export function readDone(): string[] {
  if (typeof window === 'undefined') return []
  try {
    const raw = JSON.parse(localStorage.getItem(KEY) || '[]')
    return (Array.isArray(raw) ? raw : []).map((p) => normPath(String(p)))
  } catch { return [] }
}

export function isDone(path: string) { return readDone().includes(normPath(path)) }

export function setDone(path: string, done: boolean) {
  if (typeof window === 'undefined') return
  const key = normPath(path)
  const cur = new Set(readDone())
  done ? cur.add(key) : cur.delete(key)
  localStorage.setItem(KEY, JSON.stringify([...cur]))
  window.dispatchEvent(new CustomEvent(PROGRESS_EVENT))
}

export function readChecks(id: string): boolean[] {
  if (typeof window === 'undefined') return []
  try {
    const all = JSON.parse(localStorage.getItem(CHECK_KEY) || '{}')
    return all[id] || []
  } catch { return [] }
}

export function setChecks(id: string, arr: boolean[]) {
  if (typeof window === 'undefined') return
  let all: Record<string, boolean[]> = {}
  try { all = JSON.parse(localStorage.getItem(CHECK_KEY) || '{}') } catch { /* ignore */ }
  all[id] = arr
  localStorage.setItem(CHECK_KEY, JSON.stringify(all))
}
