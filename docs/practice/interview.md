---
title: 通关标准与能力自评
description: 从零基础到高级工程师的四级通关判据、15 阶段可判定能力矩阵与高频检测题索引。
---

# 通关标准与能力自评

## 通关标准：什么时候算「达到高级工程师」

读完全部 132 讲、把所有检测题答对，都**不等于通关**。这套教程的通关判据是下面八条可验证的动作——它们按工程师的实际职责组织，而不是按知识点罗列。每条都能对应到具体讲次或[高级实战手册](/senior/)。

| # | 通关判据（要能真的做出来） | 主要出处 |
| --- | --- | --- |
| 1 | 在一个空仓库里，从脚手架一路搭到可灰度、可观测、可容灾的集群，给出目录结构与启动命令，并通过[L14 结业验收四条](/projects/) | L14 · 126–132 |
| 2 | 写出一份有约束、非目标、被否决方案、代价与重评条件的设计文档，并据此做一次技术选型 | [125 讲](/advanced/capstone) |
| 3 | 对一次线上 P99 恶化，给出「建立基线 → 剖析 → 只改热点 → 同基线验证」的闭环与前后数据 | [103 讲](/observability/apm-flame) · [122 讲](/advanced/optimization) |
| 4 | 接手一个没有测试的遗留服务，给出不停机、新旧共存、每步可回退的渐进改造计划 | [084 讲](/data/orm) · [114 讲](/deploy/release-strategy) · [高级实战手册](/senior/) |
| 5 | 用峰值 QPS、耗时分布、连接池上限与 SLO 算出实例数，指出瓶颈层，并说明预算减半时先牺牲哪个指标 | [103 讲](/observability/apm-flame) · [116 讲](/deploy/k8s) · [高级实战手册](/senior/) |
| 6 | 在多包仓库里改一行底层代码后，判断要发布哪几个包、按什么顺序、如何验证外部安装，并说明整组回滚怎么做 | [070 讲](/engineering/release) · [117 讲](/deploy/cicd) · [高级实战手册](/senior/) |
| 7 | 设计灰度阈值与自动回滚，并在预发完成一次「发布 → 注入故障 → 自动回滚 → 复盘」演练，交出四段时间点与证据 | [114 讲](/deploy/release-strategy) · [116 讲](/deploy/k8s) · [132 讲](/projects/high-availability) |
| 8 | 能把一个机制讲给没学过的人听，并设计出能诊断误区（而不是考记忆）的检测题 | 全站教学结构 |

### 四级里程碑

| 层级 | 覆盖阶段 | 达标记号 |
| --- | --- | --- |
| 入门通关 | L0–L2 | 能独立运行示例、改一处看输出变化、建出可发布的包 |
| 进阶通关 | L3–L7 | 能推导异步输出顺序、用流处理大数据、给项目配上测试与类型 |
| 高阶通关 | L8–L12 | 能独立交付一个分层清晰、有鉴权、可观测、能灰度回滚的服务 |
| **通关（高级工程师）** | L13–L14 + 高级实战手册 | 上表八条全部能做到，且结业项目能真的跑起来 |

**怎么自测**：找一位同事（或对着录音）逐条讲这八件事，每讲一条都要能拿出可运行的代码、配置或文档作为证据。八条里有三条以上讲不清，就回到对应阶段补，而不是继续往后翻——高级工程师的差距通常不在「没读过」，而在「没独立做过一遍」。

零基础读者的额外前提：先完成[编程地基](/foundation/)页尾六道自测，再按[开始之前](/guide/before-you-start)的路线推进；每讲末尾都有「本讲达标判据」，四条做不到就不要点「标记学完」。


## 能力矩阵

这一列不是阶段内容概要，而是**做完能验证的动作**；做不到就回到对应讲次重跑示例与练习。

| 阶段 | 达到「能独立交付」的判据 | 自检页 |
| --- | --- | --- |
| L0 · 导学 · 建立地图 | 能跑通任意一个 `.mjs` 示例，并用一句话说清语言、引擎、运行时、框架各自负责什么 | [阶段自检](/guide/) |
| L1 · JavaScript 语言地基 | 能不运行代码就推导闭包、this、类型转换的输出，并解释为什么 | [阶段自检](/basics/) |
| L2 · 运行时、模块与包 | 能独立建一个可发布的包，说清 CommonJS / ESM 的差别与锁文件的作用 | [阶段自检](/runtime/) |
| L3 · 事件循环与异步编程 | 能预测含微任务、定时器与 IO 回调的输出顺序，并用 AbortSignal 取消一次等待 | [阶段自检](/async/) |
| L4 · Stream、Buffer 与网络 IO | 能用流处理超过内存大小的文件，并解释背压怎么一路传回源流 | [阶段自检](/stream/) |
| L5 · V8、内存与 libuv 底层 | 能用两次堆快照对比定位一处泄漏，并说出火焰图与堆快照各自回答什么问题 | [阶段自检](/core/) |
| L6 · 多进程、线程与并发 | 能判断一个 CPU 密集任务该进 worker_threads 还是子进程，并说清状态怎么传 | [阶段自检](/concurrency/) |
| L7 · 工程化、TypeScript 与测试 | 能把 lint / typecheck / test 串成一条命令，并写出带边界断言的单测 | [阶段自检](/engineering/) |
| L8 · Web 服务与主流框架 | 能用原生 http 搭出路由与请求体限制，再说清框架替你承担了哪几层 | [阶段自检](/web/) |
| L9 · 数据持久化与中间件 | 能为注册接口设计唯一索引兜底、加盐哈希与幂等键，并说明事务边界在哪 | [阶段自检](/data/) |
| L10 · 安全与稳定性 | 能对一个接口列出注入、越权、CSRF 的具体防线，并配好限流与统一错误响应 | [阶段自检](/security/) |
| L11 · 可观测与线上排查 | 能用结构化日志、指标与火焰图定位一次 P99 恶化，并写出带证据链的复盘 | [阶段自检](/observability/) |
| L12 · 部署、高可用与云原生 | 能配出 Nginx 超时预算、灰度阈值与就绪探针，并说明什么条件触发回滚 | [阶段自检](/deploy/) |
| L13 · 源码、性能与资深进阶 | 能读一次 CPU profile 指出热路径，并写出带代价与重评条件的架构决策 | [阶段自检](/advanced/) |
| L14 · 工程实战贯穿线 | 能把七个里程碑落成同一个仓库，换框架不改 service，并跑通结业验收四条 | [阶段自检](/projects/) |

## 高频检测题索引

下表题目都能在对应讲次里现场作答并看到逐项解析；完整题干与选项在讲次页面。

### L0 · 导学 · 建立地图

- [第 001 讲](/guide/what-is-nodejs)：下面哪一项最准确地描述 Node.js？
- [第 002 讲](/guide/setup)：为什么生产项目优先选 LTS？
- [第 003 讲](/guide/execution-model)：ESM 模块图的求值顺序是？
- [第 004 讲](/guide/toolchain)：把 no-unused-vars 交给格式化工具合适吗？

### L1 · JavaScript 语言地基

- [第 006 讲](/basics/ecmascript-v8)：Promise 属于哪一层？
- [第 007 讲](/basics/scope-closure)：闭包捕获的是？
- [第 008 讲](/basics/this-prototype)：ESM 里直接调用一个普通函数，this 是？
- [第 009 讲](/basics/types-coercion)：'5' + 1 与 '5' - 1 的结果分别是？

### L2 · 运行时、模块与包

- [第 016 讲](/runtime/architecture)：`fs.readFile` 的等待主要由谁承担？
- [第 017 讲](/runtime/commonjs)：同一个模块被 require 多次，顶层代码执行几次？
- [第 018 讲](/runtime/esm)：ESM 导出的是？
- [第 019 讲](/runtime/dual-package)：exports 字段存在时，未列出的子路径会？

### L3 · 事件循环与异步编程

- [第 026 讲](/async/event-loop)：在 `fs.readFile` 的回调里同时注册 setImmediate 与 `setTimeout(0)`，通常？
- [第 027 讲](/async/microtasks)：在 setImmediate 回调里同时注册 nextTick 与 `Promise.then`，谁先执行？
- [第 028 讲](/async/timers)：`setInterval(fn, 100)` 中 fn 耗时 150ms，会发生？
- [第 029 讲](/async/threadpool)：下列哪项不占 libuv 线程池？

### L4 · Stream、Buffer 与网络 IO

- [第 036 讲](/stream/stream-model)：Transform 流的特点是？
- [第 037 讲](/stream/backpressure)：`Writable.write()` 返回 false 表示？
- [第 038 讲](/stream/transform)：_flush 的典型用途是？
- [第 039 讲](/stream/large-files)：流式处理的峰值内存主要取决于？

### L5 · V8、内存与 libuv 底层

- [第 045 讲](/core/v8-pipeline)：Ignition 的主要职责是？
- [第 046 讲](/core/hidden-class)：两个对象属性相同但赋值顺序不同，隐藏类会？
- [第 047 讲](/core/heap-gc)：新生代 Scavenge 的成本主要取决于？
- [第 048 讲](/core/memory-leak)：MaxListenersExceededWarning 通常提示？

### L6 · 多进程、线程与并发

- [第 054 讲](/concurrency/child-process)：输出量很大时应选？
- [第 055 讲](/concurrency/cluster)：cluster 里真正持有监听套接字的是？
- [第 056 讲](/concurrency/worker-threads)：worker_threads 之间默认如何传递数据？
- [第 057 讲](/concurrency/shared-memory)：`Atomics.compareExchange` 的典型用途是？

### L7 · 工程化、TypeScript 与测试

- [第 062 讲](/engineering/project-layout)：领域层不应该出现的是？
- [第 063 讲](/engineering/typescript-setup)：ESM 项目里 module/moduleResolution 推荐？
- [第 064 讲](/engineering/type-design)：TypeScript 能校验 HTTP 请求体吗？
- [第 065 讲](/engineering/lint-format)：ESLint 与 Prettier 的正确分工是？

### L8 · Web 服务与主流框架

- [第 072 讲](/web/http-server)：路径存在但方法不支持应返回？
- [第 073 讲](/web/body-parse)：限制上传体积时，最可靠的判据是？
- [第 074 讲](/web/express)：Express 错误中间件的识别特征是？
- [第 075 讲](/web/koa)：Koa 里 await `next()` 之后的代码在什么时候执行？

### L9 · 数据持久化与中间件

- [第 083 讲](/data/sql)：组合索引 (a, b) 上只按 b 查询，通常？
- [第 084 讲](/data/orm)：N+1 查询的典型成因是？
- [第 085 讲](/data/mongodb)：评论这类会持续增长的数据更适合？
- [第 086 讲](/data/redis-core)：排行榜最适合？

### L10 · 安全与稳定性

- [第 092 讲](/security/owasp)：纵深防御的核心是？
- [第 093 讲](/security/injection)：参数化查询防注入的根本原因是？
- [第 094 讲](/security/xss-csrf)：CSRF 利用的是？
- [第 095 讲](/security/authz)：水平越权的典型表现是？

### L11 · 可观测与线上排查

- [第 101 讲](/observability/logging)：结构化日志相对文本日志的核心优势是？
- [第 102 讲](/observability/metrics)：延迟指标更推荐用？
- [第 103 讲](/observability/apm-flame)：火焰图横轴表示？
- [第 104 讲](/observability/elk)：traceId 在 ES 里更适合？

### L12 · 部署、高可用与云原生

- [第 109 讲](/deploy/linux-runtime)：容器里出现 EMFILE 最可能关联？
- [第 110 讲](/deploy/nginx)：应用里 client IP 全是网关地址，通常缺？
- [第 111 讲](/deploy/https)：证书链不完整为什么难排查？
- [第 112 讲](/deploy/load-balancing)：请求耗时差异很大时更合适的是？

### L13 · 源码、性能与资深进阶

- [第 119 讲](/advanced/node-source)：Node 启动时全局对象主要由谁注入？
- [第 120 讲](/advanced/libuv-source)：网络 socket 的就绪通知主要由？
- [第 121 讲](/advanced/v8-embed)：worker_threads 之间不能直接共享普通对象，是因为？
- [第 122 讲](/advanced/optimization)：优化闭环中最容易被跳过、却最关键的是？

### L14 · 工程实战贯穿线

- [第 126 讲](/projects/scaffold-cli)：脚手架先写临时目录再 rename 的主要收益是？
- [第 127 讲](/projects/native-http)：这一里程碑刻意不用框架，主要为了？
- [第 128 讲](/projects/express-refactor)：重构验收最可靠的依据是？
- [第 129 讲](/projects/data-layer)：并发重复注册最终靠什么兜底？

<Callout type='tip' title='面试专题' text='异步执行顺序、Promise 链、闭包与 this 的系统拆解见[高频面试与异步执行逻辑](/topics/interview)。' />
