---
title: Node.js 生态与选型地图
description: 60 个工程场景、12 类领域与站点讲次的对照索引。
---

# Node.js 生态与选型地图

选型先看约束，再看生态。下表按工程领域列出本站覆盖的场景、难度与落点讲次。

## 命令行与工具链

| 场景 | 你会练到什么 | 难度 | 落点 |
| --- | --- | --- | --- |
| 可发布的脚手架 CLI | commander、交互式问答、模板下载、进度提示与 npm 发布 | ★★ | [查看](/projects/scaffold-cli) |
| 批量文件整理器 | 流式遍历、dry-run、审计日志与可撤销路径 | ★★ | [查看](/stream/large-files) |
| 代码生成器与模板引擎 | AST 解析、模板渲染、插件注册与入口点 | ★★★ | [查看](/advanced/optimization) |
| 日志实时查看器 | 文件监听、逐行读取、高亮与背压控制 | ★★ | [查看](/stream/capstone) |
| 发布流水线脚本 | 语义化版本、变更日志、预发布校验 | ★★★ | [查看](/engineering/release) |

## 文件与数据管道

| 场景 | 你会练到什么 | 难度 | 落点 |
| --- | --- | --- | --- |
| 大日志 ETL 管道 | Transform、对象模式、脏数据隔离与窗口聚合 | ★★★ | [查看](/stream/capstone) |
| CSV 与 SQL 查询工具 | 流式解析、表达式求值与批量写入 | ★★★ | [查看](/stream/transform) |
| 图片批量压缩服务 | zlib、流式转换、并发上限与内存边界 | ★★★ | [查看](/stream/compression) |
| 增量备份与归档 | 原子写、校验和、断点续传与清理策略 | ★★★ | [查看](/runtime/fs) |
| 字符集修复工具 | Buffer、BOM、编码探测与无损转换 | ★★ | [查看](/stream/compression) |

## 网络服务

| 场景 | 你会练到什么 | 难度 | 落点 |
| --- | --- | --- | --- |
| 生产级短链服务 | Base62、缓存、限流、301/302 与压测 | ★★★ | [查看](/web/capstone) |
| RESTful 开放平台 API | OpenAPI、幂等键、版本策略与契约测试 | ★★★★ | [查看](/web/rest-openapi) |
| 文件上传与对象存储 | multipart、上传校验、ETag 与预签名直传 | ★★★ | [查看](/web/body-parse) |
| BFF 聚合层 | 并行下游调用、超时、部分失败与字段裁剪 | ★★★★ | [查看](/async/concurrency) |
| API 网关 | 路由、鉴权、限流、审计与灰度分流 | ★★★★ | [查看](/security/capstone) |

## 实时通信

| 场景 | 你会练到什么 | 难度 | 落点 |
| --- | --- | --- | --- |
| 多人聊天室 | WebSocket 握手、心跳、房间广播与断线重连 | ★★★ | [查看](/web/realtime) |
| 在线状态与协同光标 | 连接注册表、节流广播与状态合并 | ★★★★ | [查看](/web/realtime) |
| SSE 任务进度推送 | 分块传输、重连与 Last-Event-ID 续传 | ★★★ | [查看](/stream/http-core) |
| 跨实例消息广播 | Redis Pub/Sub、粘性会话与一致性边界 | ★★★★ | [查看](/data/redis-core) |
| 实时指标大盘 | 采样、聚合窗口、背压与推送频率控制 | ★★★★ | [查看](/observability/metrics) |

## 数据与存储

| 场景 | 你会练到什么 | 难度 | 落点 |
| --- | --- | --- | --- |
| 订单库建模与事务 | 索引、连接池、隔离级别与死锁排查 | ★★★ | [查看](/data/sql) |
| 内容库文档建模 | 嵌入与引用、索引与聚合管道 | ★★★ | [查看](/data/mongodb) |
| 视频热度排行榜 | 有序集合、时间衰减与分页游标 | ★★★ | [查看](/data/capstone) |
| 缓存一致性方案 | 旁路缓存、延迟双删与最终一致 | ★★★★ | [查看](/data/cache-pattern) |
| 日志检索服务 | 倒排思路、字段建模与查询 DSL | ★★★★ | [查看](/observability/elk) |

## 微服务与中间件

| 场景 | 你会练到什么 | 难度 | 落点 |
| --- | --- | --- | --- |
| 自研 RPC 框架 | 协议帧、序列化、超时与错误传播 | ★★★★ | [查看](/stream/net-tcp) |
| 分布式任务队列 | 可靠投递、重试退避、死信与可观测 | ★★★★ | [查看](/data/mq) |
| 分布式锁与幂等 | 租约、看门狗与幂等键去重 | ★★★★ | [查看](/data/idempotency) |
| 服务发现与客户端负载均衡 | 权重、健康摘除与注册心跳 | ★★★★ | [查看](/deploy/rpc-balance) |
| 配置中心客户端 | 长轮询、本地缓存与变更推送 | ★★★ | [查看](/engineering/project-layout) |

## 测试与质量

| 场景 | 你会练到什么 | 难度 | 落点 |
| --- | --- | --- | --- |
| 核心模块单测套件 | `node:test`、替身隔离与参数化用例 | ★★ | [查看](/engineering/node-test) |
| 接口契约测试 | OpenAPI 驱动、消费者契约与 CI 门禁 | ★★★ | [查看](/web/rest-openapi) |
| 端到端关键路径 | 登录到下单、环境隔离与失败截图 | ★★★ | [查看](/engineering/mock) |
| 性能基线与回归 | 基准、压测、阈值与火焰图联动 | ★★★★ | [查看](/engineering/benchmark) |
| 覆盖率门禁 | 行/分支覆盖、变异测试与有效性评估 | ★★★ | [查看](/engineering/coverage) |

## 安全与治理

| 场景 | 你会练到什么 | 难度 | 落点 |
| --- | --- | --- | --- |
| 统一鉴权网关 | JWT 校验、刷新、撤销与审计日志 | ★★★★ | [查看](/web/auth) |
| CSRF 与 XSS 加固 | 同源校验、令牌、转义与 CSP | ★★★ | [查看](/security/xss-csrf) |
| 依赖供应链审计 | 锁文件、来源白名单、SBOM 与告警 | ★★★ | [查看](/security/supply-chain) |
| 密钥托管与轮换 | 环境变量、最小权限、泄漏检测 | ★★★★ | [查看](/security/supply-chain) |
| 上传文件安全网关 | 类型校验、路径遍历、大小与病毒扫描 | ★★★ | [查看](/security/injection) |

## 可观测与 SRE

| 场景 | 你会练到什么 | 难度 | 落点 |
| --- | --- | --- | --- |
| 结构化日志平台 | 字段规范、trace 关联、分级与采样 | ★★★ | [查看](/observability/logging) |
| 指标看板与告警 | RED/USE 指标、阈值与告警降噪 | ★★★ | [查看](/observability/metrics) |
| 全链路追踪 | OpenTelemetry、span 传播与采样策略 | ★★★★ | [查看](/observability/tracing) |
| 错误聚合平台 | Sentry 指纹、source map 与归属路由 | ★★★ | [查看](/observability/sentry) |
| 故障复盘机制 | 时间线、根因、改进项与验证方式 | ★★★★ | [查看](/observability/capstone) |

## 部署与云原生

| 场景 | 你会练到什么 | 难度 | 落点 |
| --- | --- | --- | --- |
| 多阶段镜像构建 | 层数、非 root、锁文件与冷启动 | ★★★ | [查看](/deploy/docker) |
| K8s 部署与 HPA | 资源限制、探针、优雅退出与扩缩 | ★★★★ | [查看](/deploy/k8s) |
| 金丝雀灰度发布 | 流量比例、指标联动与自动回滚 | ★★★★ | [查看](/deploy/release-strategy) |
| 健康检查与优雅摘流 | 存活/就绪分离、连接排空与 SIGTERM | ★★★ | [查看](/observability/health-check) |
| 多区域容灾拓扑 | DNS、四层七层、故障转移与数据一致性 | ★★★★★ | [查看](/deploy/capstone) |

## 性能与底层

| 场景 | 你会练到什么 | 难度 | 落点 |
| --- | --- | --- | --- |
| CPU 火焰图定位 | 0x、采样、热点函数与优化验证 | ★★★★ | [查看](/observability/apm-flame) |
| 内存泄漏排查 | 堆快照对比、retaining path 与修复 | ★★★★ | [查看](/core/capstone) |
| 事件循环延迟诊断 | 延迟直方图、阻塞定位与任务拆分 | ★★★★ | [查看](/async/threadpool) |
| N-API 热点加速 | ABI 稳定、参数转换与回退路径 | ★★★★★ | [查看](/advanced/addon-wasm) |
| WASM 插件沙箱 | 导入白名单、内存上限与资源隔离 | ★★★★★ | [查看](/core/napi) |

## 前端协同

| 场景 | 你会练到什么 | 难度 | 落点 |
| --- | --- | --- | --- |
| 服务端渲染与流式输出 | 模板、流式 HTML、注水与缓存 | ★★★ | [查看](/web/capstone) |
| 构建工具插件 | 模块解析、虚拟模块与 HMR 钩子 | ★★★ | [查看](/runtime/esm) |
| Monorepo 工具链 | 工作区、共享配置与增量构建 | ★★★ | [查看](/engineering/project-layout) |
| 组件文档站生成器 | AST 提取、类型解析与静态产出 | ★★★★ | [查看](/engineering/type-design) |
| 本地开发代理 | 请求转发、mock、HTTPS 与热更新 | ★★ | [查看](/deploy/nginx) |

## 运行时与框架选型

| 维度 | 选项 | 本站落点 |
| --- | --- | --- |
| Web 框架 | Express / Koa / Fastify / Nest / Egg / Hono | [第 074–078 讲](/web/express) · [框架对照专题](/topics/framework-compare) |
| 模块系统 | CommonJS / ESM / 双包 | [第 017–019 讲](/runtime/commonjs) |
| 包管理 | npm / pnpm / yarn | [第 021 讲](/runtime/dependency-tree) |
| 测试 | `node:test` / Vitest / Artillery | [第 066–069 讲](/engineering/node-test) |
| 运行时 | Node / Bun / Deno | [第 124 讲](/advanced/runtimes) |
| 部署 | PM2 / Docker / K8s / Serverless | [第 115–118 讲](/deploy/docker) |
