---
title: 阶段导览 · 多进程、线程与并发
description: 用 cluster、worker_threads 与进程守护把多核真正用起来；8 讲，进阶 3 讲 / 高阶 4 讲 / 资深 1 讲。
---

# 阶段导览 · 多进程、线程与并发

单线程不等于单核。这个阶段讲清 spawn / exec / fork 的差别、cluster 的端口共享与 sticky session、worker_threads 的消息传递与共享内存，以及生产环境绕不开的进程守护与优雅退出。最后一讲实现多进程任务调度器，把 CPU 密集任务从事件循环里彻底搬出去。

<StageHeader stage='多进程、线程与并发' level='阶段导览' time='8 讲' goal='用 cluster、worker_threads 与进程守护把多核真正用起来' prereq='V8、内存与 libuv 底层' />

## 本阶段的能力画像

| 维度 | 说明 |
| --- | --- |
| 讲次范围 | 第 054 – 061 讲，共 8 讲 |
| 难度分布 | 进阶 3 讲 / 高阶 4 讲 / 资深 1 讲 |
| 起点 | 单线程不等于单核。这个阶段讲清 spawn / exec / fork 的差别、cluster 的端口共… |
| 出口能力 | 用 cluster、worker_threads 与进程守护把多核真正用起来 |
| 阶段综合 | [阶段综合：多进程任务调度器](/concurrency/capstone) |

<Callout type='idea' title='怎么读这个阶段' text='每讲都由问题场景切入，先跑通最小实现，再追原理，最后落到工程约束与自检清单。阶段末的综合讲会把这些散点收成一个可运行项目；时间紧的话可以先读综合讲，再回补不熟的小节。' />

## 本阶段讲次

| 讲次 | 标题 | 难度 | 时长 | 这一讲要拿下什么 |
| --- | --- | --- | --- | --- |
| 054 | [spawn / exec / fork 与 stdio 管道](/concurrency/child-process) | 进阶 | 50 分钟 | 能按场景选对子进程 API 并安全处理输出 |
| 055 | [cluster 主从模型、端口共享与 sticky session](/concurrency/cluster) | 高阶 | 55 分钟 | 能解释主进程如何把句柄分发给工作进程 |
| 056 | [worker_threads、消息传递与线程池](/concurrency/worker-threads) | 高阶 | 55 分钟 | 能用 worker 池处理 CPU 密集任务 |
| 057 | [SharedArrayBuffer、Atomics 与数据竞争](/concurrency/shared-memory) | 高阶 | 50 分钟 | 能用 Atomics 实现无锁计数并说明内存序 |
| 058 | [进程间通信、序列化与协议设计](/concurrency/ipc) | 进阶 | 50 分钟 | 能设计带请求应答关联的多进程消息协议 |
| 059 | [进程守护、PM2 与崩溃重启策略](/concurrency/daemon) | 进阶 | 45 分钟 | 能配置重启策略并避免无限崩溃循环 |
| 060 | [优雅退出：信号、连接排空与 SIGTERM](/concurrency/graceful-exit) | 高阶 | 55 分钟 | 能实现不停机发布所需的连接排空逻辑 |
| 061 | [阶段综合：多进程任务调度器](/concurrency/capstone) | 资深 | 65 分钟 | 能把 CPU 密集任务分发到进程池并稳定回收 |

## 阶段路线图

<ConceptDiagram type='layers3' title='多进程、线程与并发 · 分层视角' labels='多核与隔离|cluster 主从|worker_threads|进程守护' caption='先分清进程与线程，再决定状态怎么共享' />

<CheckList id='STAGE-L6' title='多进程、线程与并发 · 阶段自检' :items='["能用自己的话复述本阶段解决的核心问题：用 cluster、worker_threads 与进程守护…","能独立跑通阶段综合讲里的项目，并解释每个关键决策","能说出本阶段至少三个易错点及对应的排查顺序","能把本阶段的输出接到下一阶段的入口上"]' />

## 前后衔接

- 上一阶段：[V8、内存与 libuv 底层](/core/)
- 下一阶段：[工程化、TypeScript 与测试](/engineering/)


[返回课程总目录](/guide/curriculum)
