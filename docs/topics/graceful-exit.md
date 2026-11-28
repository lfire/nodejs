---
title: 优雅退出与发布策略
description: SIGTERM 排空、健康检查、PM2、金丝雀/蓝绿/滚动与回滚条件
---

# 优雅退出与发布策略

发布事故大多不是新版本有 bug，而是旧连接在切换瞬间被硬切断。这一专题把信号、连接排空、健康探针与灰度策略放在同一条时间线上解释。

<Callout type='idea' title='专题与主线的关系' text='本专题把主线里 5 讲的相关知识收束到一处，便于按问题查；每节都给出回到主线的链接，不会脱节。' />

## 对应的主线讲次

| 讲次 | 主题 | 难度 | 在这里补什么 |
| --- | --- | --- | --- |
| 059 | [进程守护、PM2 与崩溃重启策略](/concurrency/daemon) | 进阶 | 守护进程解决的是「进程级可用性」，而系统可用性还依赖依赖健康、资源与流量控制。把这两层混在一起，就会出现「进程一直被拉起… |
| 060 | [优雅退出：信号、连接排空与 SIGTERM](/concurrency/graceful-exit) | 高阶 | 优雅退出是分布式协作：实例自己宣布「不再接流」，负载均衡通过健康检查或注册中心把流量摘走，中间需要一点时间窗口。因此… |
| 107 | [健康检查、就绪探针与优雅摘流](/observability/health-check) | 进阶 | 探针是控制面与应用之间的协议：应用用 readiness 表达「我现在能不能干活」，平台据此调整流量。把下游检查放进… |
| 114 | [金丝雀 / 蓝绿 / 滚动与灰度回滚](/deploy/release-strategy) | 进阶 | 发布策略本质是在「暴露面」与「资源成本」之间取舍。金丝雀的价值不只是少放流量，而是让新版本与稳定版在同一时间窗内可对比… |
| 118 | [阶段综合：千万级流量的部署拓扑](/deploy/capstone) | 资深 | 高可用不是「每一层都不挂」，而是「任何一层挂了，整体仍能以提供降级服务的形式活着」。因此拓扑图的价值在于标注故障域与降级… |

## 关键要点深潜

### 1. 进程守护、PM2 与崩溃重启策略

守护进程解决的是「进程级可用性」，而系统可用性还依赖依赖健康、资源与流量控制。把这两层混在一起，就会出现「进程一直被拉起但所有请求都 500」的假可用状态——这正是健康检查与就绪探针存在的理由。

这一点的完整推导、可运行示例与边界条件见[第 059 讲](/concurrency/daemon)。

### 2. 信号、连接排空与 SIGTERM

优雅退出是分布式协作：实例自己宣布「不再接流」，负载均衡通过健康检查或注册中心把流量摘走，中间需要一点时间窗口。因此 K8s 的 preStop / terminationGracePeriodSeconds 与应用的 SIGTERM 处理必须一起设计。

这一点的完整推导、可运行示例与边界条件见[第 060 讲](/concurrency/graceful-exit)。

### 3. 健康检查、就绪探针与优雅摘流

探针是控制面与应用之间的协议：应用用 readiness 表达「我现在能不能干活」，平台据此调整流量。把下游检查放进 liveness，会让一次数据库抖动变成全集群重启，反而延长故障。

这一点的完整推导、可运行示例与边界条件见[第 107 讲](/observability/health-check)。

### 4. 金丝雀 / 蓝绿 / 滚动与灰度回滚

发布策略本质是在「暴露面」与「资源成本」之间取舍。金丝雀的价值不只是少放流量，而是让新版本与稳定版在同一时间窗内可对比：只有带版本标签的指标，才能判断差异来自版本还是流量本身。

这一点的完整推导、可运行示例与边界条件见[第 114 讲](/deploy/release-strategy)。

### 5. 千万级流量的部署拓扑

高可用不是「每一层都不挂」，而是「任何一层挂了，整体仍能以提供降级服务的形式活着」。因此拓扑图的价值在于标注故障域与降级路径：缓存故障若直接放流量到数据库，等于把一个局部故障放大成全站故障。

这一点的完整推导、可运行示例与边界条件见[第 118 讲](/deploy/capstone)。

## 一个可以直接跑的最小示例

**带限频的重启守护**

```js
import { fork } from 'node:child_process'
import { fileURLToPath } from 'node:url'

const MAX = 3, WINDOW = 10_000
const history = []
let running = true, restarts = 0

function allowRestart() {
  const now = Date.now()
  while (history.length && now - history[0] > WINDOW) history.shift()
  if (history.length >= MAX) return false
  history.push(now)
  return true
}
function start() {
  const child = fork(fileURLToPath(new URL(import.meta.url)), [], { stdio: 'ignore' })
  child.on('exit', (code, signal) => {
    if (!running || code === 0) return
    if (!allowRestart()) { console.log('重启过频，停止拉起并告警'); return }
    console.log('异常退出，准备重启:', { code, signal, n: ++restarts })
    start()
  })
}
console.log('守护策略:', { MAX, WINDOW, restarts })
console.log('真实项目用 PM2 / systemd / K8s 承担这一层')
console.log('健康检查应基于业务可用性，而不只是进程存在')
running = false
```

<OutputBox title='运行结果' output='守护策略: { MAX: 3, WINDOW: 10000, restarts: 0 }\n真实项目用 PM2 / systemd / K8s 承担这一层\n健康检查应基于业务可用性，而不只是进程存在' note='示例只用 Node 内置模块，完整文件见配套示例代码索引。' />

## 常见误区汇总

| 现象 | 原因 | 修正 |
| --- | --- | --- |
| 无限重启不设限 | 崩溃循环打满 CPU 与磁盘日志 | 加时间窗口与次数上限 |
| 用进程存在判断可用 | 无法反映下游与连接池状态 | 加业务级就绪探针 |
| SIGTERM 里直接 `process.exit()` | 在途请求、日志与连接全部被截断 | 走排空流程，最后才退出 |
| 以为 `server.close()` 会断开 keep-alive | 空闲连接可能让 close 回调迟迟不来 | 用 closeIdleConnections 或限时兜底 |
| liveness 里查数据库 | 下游抖动触发全量重启 | liveness 只看进程，依赖检查放 readiness |
| readiness 每次同步打多个依赖 | 探针本身成为负载 | 加短 TTL 缓存与超时 |
| 回滚条件临时讨论 | 犹豫期间影响面持续扩大 | 发布前量化阈值并自动触发 |
| 代码与数据库变更绑在一次发布里 | 代码回滚后表结构不兼容 | 迁移分阶段、保持前后兼容 |
| 缓存故障直穿数据库 | 瞬间放大为数据库故障 | 静态快照 / 限流 / 熔断 |
| 拓扑图只画箭头不写降级 | 故障时无人知道该切哪里 | 每层标注单点与动作 |

## 自检与检测

<CheckList id='TOPIC-graceful-exit' title='优雅退出与发布策略 · 自检' :items='["能说清本专题覆盖的攻击面 / 机制边界，而不只是记住几个工具名","能在自己的项目里复现最小示例并解释输出","能把自检项对应到具体的配置或代码位置"]' />

<Quiz no='T-graceful-exit-1' q='重启限频的主要目的是？' :options='["节省内存","加快启动","避免崩溃-重启循环放大故障","减少日志"]' answer='2' explain='无限重启会让故障自我放大，必须有熔断。' />

<ConceptDiagram type='flow4' title='优雅退出与发布策略 · 四个关键点' labels='SIGTERM 信号|连接排空|健康探针|灰度与回滚' caption='发布不断连的关键，是把摘流窗口排在所有超时之前' />

[返回专题导览](/topics/) · [返回课程总目录](/guide/curriculum)
