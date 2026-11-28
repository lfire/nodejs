---
title: 阶段导览 · JavaScript 语言地基
description: 把异步、闭包、原型、迭代这些 Node.js 天天依赖的语言语义夯实；10 讲，基础 9 讲 / 进阶 1 讲。
---

# 阶段导览 · JavaScript 语言地基

Node.js 的绝大多数「玄学问题」最后都会追到 JavaScript 语言层面：为什么这个回调里的 this 变了，为什么闭包留住了一整块内存，为什么 Promise 的 then 比 setTimeout 先执行。这个阶段不教 API，只拆解语言语义与运行时的分工，并用手写 Promise 收束，让你后面读事件循环时不用边查边猜。

<StageHeader stage='JavaScript 语言地基' level='阶段导览' time='10 讲' goal='把异步、闭包、原型、迭代这些 Node.js 天天依赖的语言语义夯实' prereq='导学 · 建立地图' />

## 本阶段的能力画像

| 维度 | 说明 |
| --- | --- |
| 讲次范围 | 第 006 – 015 讲，共 10 讲 |
| 难度分布 | 基础 9 讲 / 进阶 1 讲 |
| 起点 | Node.js 的绝大多数「玄学问题」最后都会追到 JavaScript 语言层面：为什么这个回调里的… |
| 出口能力 | 把异步、闭包、原型、迭代这些 Node.js 天天依赖的语言语义夯实 |
| 阶段综合 | [阶段综合：手写符合 A+ 的 Promise](/basics/capstone) |

<Callout type='idea' title='怎么读这个阶段' text='每讲都由问题场景切入，先跑通最小实现，再追原理，最后落到工程约束与自检清单。阶段末的综合讲会把这些散点收成一个可运行项目；时间紧的话可以先读综合讲，再回补不熟的小节。' />

## 本阶段讲次

| 讲次 | 标题 | 难度 | 时长 | 这一讲要拿下什么 |
| --- | --- | --- | --- | --- |
| 006 | [ECMAScript、宿主环境与 V8 的分工](/basics/ecmascript-v8) | 基础 | 40 分钟 | 能区分语言标准、宿主 API 与引擎职责 |
| 007 | [作用域、词法环境与闭包的真实代价](/basics/scope-closure) | 基础 | 45 分钟 | 能解释闭包持有的是变量环境而非值的拷贝 |
| 008 | [this 绑定规则、原型链与 class 语法糖](/basics/this-prototype) | 基础 | 45 分钟 | 能准确判断任意调用点的 this 与属性查找路径 |
| 009 | [类型系统、装箱与隐式转换的边界](/basics/types-coercion) | 基础 | 40 分钟 | 能预判比较、加减与真值判断的结果 |
| 010 | [属性描述符、Proxy 与 Reflect](/basics/object-descriptors) | 基础 | 45 分钟 | 能用描述符控制对象行为并说明 Proxy 的开销 |
| 011 | [迭代协议、生成器与惰性求值](/basics/iteration) | 基础 | 45 分钟 | 能实现自定义可迭代对象与惰性数据管道 |
| 012 | [Promise 状态机与 then 的调度语义](/basics/promise-state) | 基础 | 50 分钟 | 能手写符合 A+ 基本语义的 then 链式调度 |
| 013 | [async / await、错误传播与并发组合](/basics/async-await) | 基础 | 45 分钟 | 能把回调链改写成正确的并发或串行异步流程 |
| 014 | [异常类型、错误因果与异步栈](/basics/errors) | 基础 | 40 分钟 | 能设计跨异步边界且不丢原因的错误对象 |
| 015 | [阶段综合：手写符合 A+ 的 Promise](/basics/capstone) | 进阶 | 60 分钟 | 能实现并通过一组 Promise 语义自检用例 |

## 阶段路线图

<ConceptDiagram type='layers3' title='JavaScript 语言地基 · 分层视角' labels='语言地基|作用域与闭包|异步与迭代|原型与 this' caption='语言语义是后面所有运行时机制的共同前提' />

<CheckList id='STAGE-L1' title='JavaScript 语言地基 · 阶段自检' :items='["能用自己的话复述本阶段解决的核心问题：把异步、闭包、原型、迭代这些 Node.js 天天依赖的语言…","能独立跑通阶段综合讲里的项目，并解释每个关键决策","能说出本阶段至少三个易错点及对应的排查顺序","能把本阶段的输出接到下一阶段的入口上"]' />

## 前后衔接

- 上一阶段：[导学 · 建立地图](/guide/)
- 下一阶段：[运行时、模块与包](/runtime/)


[返回课程总目录](/guide/curriculum)
