---
title: 术语表
description: 全站出现的关键术语与一句话定义。
---

# 术语表

| 术语 | 定义 | 出处 |
| --- | --- | --- |
| 运行时 | 让同一门语言获得不同能力的一套宿主环境：浏览器给 DOM，Node 给文件与网络。这一讲先用角色理解，专名后面再补。 | [第 001 讲](/guide/what-is-nodejs) |
| LTS | Long-Term Support：偶数主版本进入长期维护窗口，持续获得安全与缺陷修复，适合生产环境。 | [第 002 讲](/guide/setup) |
| Isolate | V8 中相互隔离的虚拟机实例，拥有独立的堆、GC 与执行状态；一个 Node 进程通常只用一个，worker_threads 会各建一个。 | [第 003 讲](/guide/execution-model) |
| 门禁 | 在代码进入仓库或发布前自动执行的一组检查，目标是让错误在成本最低的环节被发现。 | [第 004 讲](/guide/toolchain) |
| 前置依赖 | 某讲默认读者已经具备的知识；跳读时缺的不是代码，而是解释失败原因所需的心智模型。 | [第 005 讲](/guide/roadmap) |
| JIT | Just-In-Time：运行时根据收集到的类型反馈把热点字节码编译成机器码，假设失效时回退。 | [第 006 讲](/basics/ecmascript-v8) |
| 词法环境 | 编译期确定结构、运行期填入绑定的作用域记录；内部函数通过 [[Environment]] 引用它。 | [第 007 讲](/basics/scope-closure) |
| [[Prototype]] | 对象内部指向另一个对象的链接，属性查找在自身未命中时沿这条链向上，直到 null。 | [第 008 讲](/basics/this-prototype) |
| 装箱 | 访问原始值的属性时，引擎临时创建对应的包装对象；调用结束后丢弃，因此给原始值挂属性不会保留。 | [第 009 讲](/basics/types-coercion) |
| [[Get]] | 读取属性时被调用的内部方法：查自有属性、沿原型链、处理访问器，并把最初的 receiver 传下去。 | [第 010 讲](/basics/object-descriptors) |
| 惰性求值 | 只在消费端拉取时才计算下一个值，未消费的部分完全不产生开销。 | [第 011 讲](/basics/iteration) |
| 微任务队列 | 调用栈清空后立即排空的高优先级回调队列，Promise 回调与 queueMicrotask 都在这里执行。 | [第 012 讲](/basics/promise-state) |
| 续体 | await 之后要执行的代码，被引擎包装成回调注册到 Promise 上，在微任务队列里恢复执行。 | [第 013 讲](/basics/async-await) |
| 错误链 | 通过 cause 把多层包装的异常串起来，排障时能从表层现象一路追到根因。 | [第 014 讲](/basics/errors) |
| thenable | 任何带 then 方法的对象；Promise 会异步展开它并跟随其最终状态。 | [第 015 讲](/basics/capstone) |
| 长任务 | 在主线程上连续执行、使其它回调无法及时被取出的一段同步代码。 | [第 016 讲](/runtime/architecture) |
| `module.exports` | CommonJS 模块真正对外导出的对象，被 require 缓存并返回；exports 只是它的初始引用。 | [第 017 讲](/runtime/commonjs) |
| 活绑定 | 导入变量与导出变量指向同一个绑定，导出方后续赋值会实时反映到所有导入方。 | [第 018 讲](/runtime/esm) |
| 条件导出 | 按运行环境（import/require/node/browser）选择不同实现文件的 exports 子字段。 | [第 019 讲](/runtime/dual-package) |
| files | `package.json` 中声明的发布白名单；未声明时按 .npmignore/.gitignore 排除，但核心元数据文件始终包含。 | [第 020 讲](/runtime/package-json) |
| 幽灵依赖 | 代码使用了未在 `package.json` 声明、但因依赖提升而恰好可解析的包，换环境即失效。 | [第 021 讲](/runtime/dependency-tree) |
| shebang | 脚本首行的 #!/usr/bin/env node，告诉操作系统用哪个解释器执行该文件。 | [第 022 讲](/runtime/scripts-bin) |
| 堆外内存 | 由 Node 直接向系统申请、不受 V8 堆上限约束的内存区域，Buffer 就分配在这里。 | [第 023 讲](/runtime/buffer) |
| FileHandle | `fs.promises` 里代表一个已打开文件的对象，提供读写与 close，生命周期需要显式管理。 | [第 024 讲](/runtime/fs) |
| 退出码 | 进程结束时返回给调用方的整数，0 成功、非 0 失败；是 CLI 被自动化消费的接口。 | [第 025 讲](/runtime/capstone) |
| tick | 事件循环从 timers 到 close callbacks 走完一轮的过程；一轮里可能执行多个回调。 | [第 026 讲](/async/event-loop) |
| 事件循环饥饿 | 微任务或同步任务持续占满当前轮，使 timers/poll/check 等阶段永远得不到执行机会。 | [第 027 讲](/async/microtasks) |
| Timeout | Node 定时器返回的对象，持有引用状态、可 clear、可 unref/ref，也参与进程退出判定。 | [第 028 讲](/async/timers) |
| UV_THREADPOOL_SIZE | 启动时读取的环境变量，决定 libuv 用于异步阻塞型任务的工作线程数量，默认 4。 | [第 029 讲](/async/threadpool) |
| 协作式取消 | 任务主动检查 AbortSignal 并自行停止，而不是被外部强制终止；这是 JS 异步取消的主流模型。 | [第 030 讲](/async/promise-internals) |
| 导学 · 建立地图 | 先把 Node.js 放在整条请求链路里看清，再决定从哪一步开始 | [阶段导览](/guide/) |
| JavaScript 语言地基 | 把异步、闭包、原型、迭代这些 Node.js 天天依赖的语言语义夯实 | [阶段导览](/basics/) |
| 运行时、模块与包 | 从架构总览到 CommonJS / ESM 双包、锁文件与 CLI 发布 | [阶段导览](/runtime/) |
| 事件循环与异步编程 | 把一次 tick 走通，再谈微任务、线程池、并发控制与取消 | [阶段导览](/async/) |
| Stream、Buffer 与网络 IO | 用流和背压处理大数据，理解 TCP / UDP / HTTP 的字节边界 | [阶段导览](/stream/) |
| V8、内存与 libuv 底层 | 编译流水线、隐藏类、GC、堆快照与源码级句柄生命周期 | [阶段导览](/core/) |
| 多进程、线程与并发 | 用 cluster、worker_threads 与进程守护把多核真正用起来 | [阶段导览](/concurrency/) |
| 工程化、TypeScript 与测试 | 从项目结构到类型设计、单测、压测与 npm 发布 | [阶段导览](/engineering/) |
| Web 服务与主流框架 | 原生 http 起步，横向对照 Express / Koa / Fastify / Nest / Egg / Hono | [阶段导览](/web/) |
| 数据持久化与中间件 | SQL / ORM / MongoDB / Redis / 消息队列与一致性边界 | [阶段导览](/data/) |
| 安全与稳定性 | OWASP 攻击面、注入与越权、供应链、限流熔断与错误兜底 | [阶段导览](/security/) |
| 可观测与线上排查 | 结构化日志、指标、APM 火焰图、ELK / Sentry、链路追踪与故障复盘 | [阶段导览](/observability/) |
| 部署、高可用与云原生 | Nginx / TLS / 负载均衡 / 灰度发布 / Docker / K8s / GitOps | [阶段导览](/deploy/) |
| 源码、性能与资深进阶 | Node 启动流程、libuv 源码、V8 Isolate、极致优化与运行时取舍 | [阶段导览](/advanced/) |
| 工程实战贯穿线 | 七个里程碑，把前十四阶段的能力拼成一套可上线的系统 | [阶段导览](/projects/) |
