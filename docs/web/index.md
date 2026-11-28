---
title: 阶段导览 · Web 服务与主流框架
description: 原生 http 起步，横向对照 Express / Koa / Fastify / Nest / Egg / Hono；11 讲，基础 3 讲 / 进阶 7 讲 / 高阶 1 讲。
---

# 阶段导览 · Web 服务与主流框架

先用原生 http 把请求、路由、请求体、内容协商亲手实现一遍，再看框架各自替你承担了什么：Express 的中间件链、Koa 的洋葱模型、Fastify 的 schema 序列化、Nest 的依赖注入、Egg 的约定式、Hono 的边缘运行时。之后补上 RESTful 契约、认证鉴权与实时推送，收束为生产级短链服务。

<StageHeader stage='Web 服务与主流框架' level='阶段导览' time='11 讲' goal='原生 http 起步，横向对照 Express / Koa / Fastify / Nest / Egg / Hono' prereq='工程化、TypeScript 与测试' />

## 本阶段的能力画像

| 维度 | 说明 |
| --- | --- |
| 讲次范围 | 第 072 – 082 讲，共 11 讲 |
| 难度分布 | 基础 3 讲 / 进阶 7 讲 / 高阶 1 讲 |
| 起点 | 先用原生 http 把请求、路由、请求体、内容协商亲手实现一遍，再看框架各自替你承担了什么… |
| 出口能力 | 原生 http 起步，横向对照 Express / Koa / Fastify / Nest / Egg / Hono |
| 阶段综合 | [阶段综合：生产级短链服务](/web/capstone) |

<Callout type='idea' title='怎么读这个阶段' text='每讲都由问题场景切入，先跑通最小实现，再追原理，最后落到工程约束与自检清单。阶段末的综合讲会把这些散点收成一个可运行项目；时间紧的话可以先读综合讲，再回补不熟的小节。' />

## 本阶段讲次

| 讲次 | 标题 | 难度 | 时长 | 这一讲要拿下什么 |
| --- | --- | --- | --- | --- |
| 072 | [原生 http 服务器：请求、路由与响应](/web/http-server) | 基础 | 50 分钟 | 能不用框架实现路由分发与多种响应类型 |
| 073 | [请求体解析、上传与内容协商](/web/body-parse) | 基础 | 50 分钟 | 能安全解析 JSON、表单与 multipart 请求体 |
| 074 | [Express：中间件链与路由分层](/web/express) | 基础 | 50 分钟 | 能组织中间件顺序、错误处理与路由模块 |
| 075 | [Koa 洋葱模型与 Context 设计](/web/koa) | 进阶 | 50 分钟 | 能解释洋葱模型的执行次序与 ctx 的封装 |
| 076 | [Fastify：schema、钩子与序列化性能](/web/fastify) | 进阶 | 50 分钟 | 能用 JSON Schema 同时完成校验与快速序列化 |
| 077 | [Nest：模块、依赖注入与装饰器](/web/nest) | 进阶 | 55 分钟 | 能搭出模块化、可注入、可测试的控制器层 |
| 078 | [Egg 约定式与 Hono 边缘运行时](/web/egg-hono) | 进阶 | 45 分钟 | 能对照约定式框架与边缘运行时的取舍 |
| 079 | [RESTful 设计、幂等与 OpenAPI 契约](/web/rest-openapi) | 进阶 | 55 分钟 | 能设计出资源清晰、幂等可控并带契约的 API |
| 080 | [Session / JWT / OAuth2 与鉴权中间件](/web/auth) | 进阶 | 55 分钟 | 能按场景选择会话方案并正确校验令牌 |
| 081 | [WebSocket / SSE / 长轮询与实时推送](/web/realtime) | 进阶 | 55 分钟 | 能为不同实时性需求选择推送方案并处理断线 |
| 082 | [阶段综合：生产级短链服务](/web/capstone) | 高阶 | 65 分钟 | 能把路由、存储、鉴权与限流整合成完整服务 |

## 阶段路线图

<ConceptDiagram type='layers3' title='Web 服务与主流框架 · 分层视角' labels='Web 服务|原生 http|中间件与路由|框架横向对照' caption='先自己实现一遍，才看得清框架替你做了什么' />

<CheckList id='STAGE-L8' title='Web 服务与主流框架 · 阶段自检' :items='["能用自己的话复述本阶段解决的核心问题：原生 http 起步，横向对照 Express / Koa…","能独立跑通阶段综合讲里的项目，并解释每个关键决策","能说出本阶段至少三个易错点及对应的排查顺序","能把本阶段的输出接到下一阶段的入口上"]' />

## 前后衔接

- 上一阶段：[工程化、TypeScript 与测试](/engineering/)
- 下一阶段：[数据持久化与中间件](/data/)


[返回课程总目录](/guide/curriculum)
