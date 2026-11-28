---
title: 阶段导览 · Stream、Buffer 与网络 IO
description: 用流和背压处理大数据，理解 TCP / UDP / HTTP 的字节边界；9 讲，进阶 7 讲 / 基础 1 讲 / 高阶 1 讲。
---

# 阶段导览 · Stream、Buffer 与网络 IO

服务端真正区别于脚本的地方，是它要处理「比内存大、比请求久」的数据。这个阶段从四种流的状态机讲到 highWaterMark 与背压传播，再到 TCP 粘包与协议帧设计，最后做一个可背压的日志 ETL 管道。学完之后，看到 readFile 读整个大文件会本能地警觉。

<StageHeader stage='Stream、Buffer 与网络 IO' level='阶段导览' time='9 讲' goal='用流和背压处理大数据，理解 TCP / UDP / HTTP 的字节边界' prereq='事件循环与异步编程' />

## 本阶段的能力画像

| 维度 | 说明 |
| --- | --- |
| 讲次范围 | 第 036 – 044 讲，共 9 讲 |
| 难度分布 | 进阶 7 讲 / 基础 1 讲 / 高阶 1 讲 |
| 起点 | 服务端真正区别于脚本的地方，是它要处理「比内存大、比请求久」的数据。这个阶段从四种流的状态机讲到… |
| 出口能力 | 用流和背压处理大数据，理解 TCP / UDP / HTTP 的字节边界 |
| 阶段综合 | [阶段综合：可背压的日志 ETL 管道](/stream/capstone) |

<Callout type='idea' title='怎么读这个阶段' text='每讲都由问题场景切入，先跑通最小实现，再追原理，最后落到工程约束与自检清单。阶段末的综合讲会把这些散点收成一个可运行项目；时间紧的话可以先读综合讲，再回补不熟的小节。' />

## 本阶段讲次

| 讲次 | 标题 | 难度 | 时长 | 这一讲要拿下什么 |
| --- | --- | --- | --- | --- |
| 036 | [四种流、状态机与事件契约](/stream/stream-model) | 进阶 | 50 分钟 | 能区分 Readable / Writable / Duplex / Transform 的职责 |
| 037 | [highWaterMark、pipe 与背压传播](/stream/backpressure) | 进阶 | 55 分钟 | 能解释背压如何沿管道向上游传递 |
| 038 | [自定义 Transform 与对象模式](/stream/transform) | 进阶 | 50 分钟 | 能实现可复用的转换流并支持对象模式 |
| 039 | [大文件处理、逐行解析与内存边界](/stream/large-files) | 进阶 | 55 分钟 | 能用恒定内存处理远超内存大小的日志文件 |
| 040 | [net 模块、TCP 粘包与协议帧设计](/stream/net-tcp) | 进阶 | 55 分钟 | 能设计长度前缀帧解决粘包与半包 |
| 041 | [UDP / dgram 与无连接通信](/stream/udp) | 进阶 | 40 分钟 | 能说明 UDP 的边界、丢包与应用层可靠性 |
| 042 | [原生 http / http2 与分块传输](/stream/http-core) | 进阶 | 55 分钟 | 能不依赖框架处理分块请求与流式响应 |
| 043 | [zlib、字符集与编码陷阱](/stream/compression) | 基础 | 40 分钟 | 能正确压缩流式数据并处理字符集与 BOM |
| 044 | [阶段综合：可背压的日志 ETL 管道](/stream/capstone) | 高阶 | 60 分钟 | 能把读取、解析、转换、写出串成有背压的管道 |

## 阶段路线图

<ConceptDiagram type='layers3' title='Stream、Buffer 与网络 IO · 分层视角' labels='流与字节|四种流|背压与水位|TCP / HTTP 边界' caption='大数据不靠一次性读入，靠流与背压逐段处理' />

<CheckList id='STAGE-L4' title='Stream、Buffer 与网络 IO · 阶段自检' :items='["能用自己的话复述本阶段解决的核心问题：用流和背压处理大数据，理解 TCP / UDP / HTTP…","能独立跑通阶段综合讲里的项目，并解释每个关键决策","能说出本阶段至少三个易错点及对应的排查顺序","能把本阶段的输出接到下一阶段的入口上"]' />

## 前后衔接

- 上一阶段：[事件循环与异步编程](/async/)
- 下一阶段：[V8、内存与 libuv 底层](/core/)


[返回课程总目录](/guide/curriculum)
