---
title: 阶段导览 · 运行时、模块与包
description: 从架构总览到 CommonJS / ESM 双包、锁文件与 CLI 发布；10 讲，基础 7 讲 / 进阶 3 讲。
---

# 阶段导览 · 运行时、模块与包

从这里开始进入 Node.js 本体。你会看到 V8、libuv 与标准库各自负责什么，require 到底做了哪些事，ESM 与 CommonJS 为什么不能随便互引，以及一个包从 `package.json` 到全局指令要走几步。阶段末会把这些知识做成一个真正能发布、能全局调用的 CLI，而不是一堆零散示例。

<StageHeader stage='运行时、模块与包' level='阶段导览' time='10 讲' goal='从架构总览到 CommonJS / ESM 双包、锁文件与 CLI 发布' prereq='JavaScript 语言地基' />

## 本阶段的能力画像

| 维度 | 说明 |
| --- | --- |
| 讲次范围 | 第 016 – 025 讲，共 10 讲 |
| 难度分布 | 基础 7 讲 / 进阶 3 讲 |
| 起点 | 从这里开始进入 Node.js 本体。你会看到 V8、libuv 与标准库各自负责什么，require… |
| 出口能力 | 从架构总览到 CommonJS / ESM 双包、锁文件与 CLI 发布 |
| 阶段综合 | [阶段综合：发布一个可用的 CLI 包](/runtime/capstone) |

<Callout type='idea' title='怎么读这个阶段' text='每讲都由问题场景切入，先跑通最小实现，再追原理，最后落到工程约束与自检清单。阶段末的综合讲会把这些散点收成一个可运行项目；时间紧的话可以先读综合讲，再回补不熟的小节。' />

## 本阶段讲次

| 讲次 | 标题 | 难度 | 时长 | 这一讲要拿下什么 |
| --- | --- | --- | --- | --- |
| 016 | [Node.js 架构总览：V8 / libuv / 标准库](/runtime/architecture) | 基础 | 40 分钟 | 能画出 Node 各层职责并指出阻塞发生在哪一层 |
| 017 | [CommonJS 加载原理、模块包装与 require 缓存](/runtime/commonjs) | 基础 | 50 分钟 | 能解释 require 的解析、包装、执行与缓存全过程 |
| 018 | [Node 中的 ESM：解析、实例化与求值](/runtime/esm) | 基础 | 50 分钟 | 能说明 ESM 与 CJS 在绑定与时机上的根本差异 |
| 019 | [双包共存、exports 映射与条件导出](/runtime/dual-package) | 进阶 | 50 分钟 | 能为同一个包写出可被两种模块系统正确消费的导出 |
| 020 | [package.json 全字段与发布清单](/runtime/package-json) | 基础 | 40 分钟 | 能写清包的入口、文件白名单与发布元数据 |
| 021 | [依赖树、锁文件与 npm / pnpm / yarn](/runtime/dependency-tree) | 进阶 | 50 分钟 | 能解释扁平化、幽灵依赖与锁文件的可复现性 |
| 022 | [npm scripts、生命周期与 bin 全局指令](/runtime/scripts-bin) | 基础 | 45 分钟 | 能把命令行工具注册成可全局执行的指令 |
| 023 | [Buffer、TypedArray 与字符编码](/runtime/buffer) | 基础 | 45 分钟 | 能在二进制与文本之间正确转换且不乱码 |
| 024 | [fs 模块：文件句柄、原子写与监听](/runtime/fs) | 基础 | 50 分钟 | 能写出崩溃安全的文件写入与可靠的变更监听 |
| 025 | [阶段综合：发布一个可用的 CLI 包](/runtime/capstone) | 进阶 | 60 分钟 | 能完成从脚手架到 npm publish 的完整闭环 |

## 阶段路线图

<ConceptDiagram type='layers3' title='运行时、模块与包 · 分层视角' labels='运行时与包|V8 / libuv|CommonJS / ESM|CLI 与发布' caption='从架构分层到模块系统，再到可发布的包' />

<CheckList id='STAGE-L2' title='运行时、模块与包 · 阶段自检' :items='["能用自己的话复述本阶段解决的核心问题：从架构总览到 CommonJS / ESM 双包、锁文件与…","能独立跑通阶段综合讲里的项目，并解释每个关键决策","能说出本阶段至少三个易错点及对应的排查顺序","能把本阶段的输出接到下一阶段的入口上"]' />

## 前后衔接

- 上一阶段：[JavaScript 语言地基](/basics/)
- 下一阶段：[事件循环与异步编程](/async/)


[返回课程总目录](/guide/curriculum)
