---
title: 负载均衡与网关深潜
description: 四层七层、LVS/Nginx/DNS、负载均衡算法与 RPC 侧负载均衡
---

# 负载均衡与网关深潜

从四层转发到七层路由，再到 RPC 侧的服务发现，负载均衡的难点从来不是算法本身，而是会话保持、健康摘除与权重更新带来的副作用。

<Callout type='idea' title='专题与主线的关系' text='本专题把主线里 5 讲的相关知识收束到一处，便于按问题查；每节都给出回到主线的链接，不会脱节。' />

## 对应的主线讲次

| 讲次 | 主题 | 难度 | 在这里补什么 |
| --- | --- | --- | --- |
| 110 | [Nginx 反向代理、静态与缓存](/deploy/nginx) | 基础 | 反向代理不只是转发字节，它重写了连接的边界：客户端与 Nginx 是一条连接，Nginx 与上游是另一条。原始 IP、协… |
| 112 | [四层七层、LVS / Nginx 与负载均衡算法](/deploy/load-balancing) | 进阶 | 负载均衡的目标不是「平均分请求数」，而是「让各实例的资源利用率接近且故障实例被及时摘除」。请求耗时差异大时，按连接数比按… |
| 113 | [RPC 负载均衡与服务发现](/deploy/rpc-balance) | 高阶 | 客户端负载均衡把「选谁」的决策放到调用方，好处是少一跳、可按调用特征定制策略；代价是注册表的一致性与 SDK 的统一维护… |
| 114 | [金丝雀 / 蓝绿 / 滚动与灰度回滚](/deploy/release-strategy) | 进阶 | 发布策略本质是在「暴露面」与「资源成本」之间取舍。金丝雀的价值不只是少放流量，而是让新版本与稳定版在同一时间窗内可对比… |
| 118 | [阶段综合：千万级流量的部署拓扑](/deploy/capstone) | 资深 | 高可用不是「每一层都不挂」，而是「任何一层挂了，整体仍能以提供降级服务的形式活着」。因此拓扑图的价值在于标注故障域与降级… |

## 关键要点深潜

### 1. Nginx 反向代理、静态与缓存

反向代理不只是转发字节，它重写了连接的边界：客户端与 Nginx 是一条连接，Nginx 与上游是另一条。原始 IP、协议、超时、缓冲都需要在这一层显式传递或配置，否则应用看到的是一个被「加工过」的请求。

这一点的完整推导、可运行示例与边界条件见[第 110 讲](/deploy/nginx)。

### 2. 四层七层、LVS / Nginx 与负载均衡算法

负载均衡的目标不是「平均分请求数」，而是「让各实例的资源利用率接近且故障实例被及时摘除」。请求耗时差异大时，按连接数比按次数更接近真实负载；而任何依赖本地会话的方案，都会让调度失去自由度。

这一点的完整推导、可运行示例与边界条件见[第 112 讲](/deploy/load-balancing)。

### 3. RPC 负载均衡与服务发现

客户端负载均衡把「选谁」的决策放到调用方，好处是少一跳、可按调用特征定制策略；代价是注册表的一致性与 SDK 的统一维护。实例上下线不是瞬时事件，注册表传播、连接池复用与在途请求都要一起考虑。

这一点的完整推导、可运行示例与边界条件见[第 113 讲](/deploy/rpc-balance)。

### 4. 金丝雀 / 蓝绿 / 滚动与灰度回滚

发布策略本质是在「暴露面」与「资源成本」之间取舍。金丝雀的价值不只是少放流量，而是让新版本与稳定版在同一时间窗内可对比：只有带版本标签的指标，才能判断差异来自版本还是流量本身。

这一点的完整推导、可运行示例与边界条件见[第 114 讲](/deploy/release-strategy)。

### 5. 千万级流量的部署拓扑

高可用不是「每一层都不挂」，而是「任何一层挂了，整体仍能以提供降级服务的形式活着」。因此拓扑图的价值在于标注故障域与降级路径：缓存故障若直接放流量到数据库，等于把一个局部故障放大成全站故障。

这一点的完整推导、可运行示例与边界条件见[第 118 讲](/deploy/capstone)。

## 一个可以直接跑的最小示例

**一份可读的反向代理配置片段**

```js
const conf = `# /etc/nginx/conf.d/app.conf（节选）
upstream node_app {
  server 127.0.0.1:3000 max_fails=3 fail_timeout=10s;
  keepalive 32;
}
server {
  listen 443 ssl http2;
  server_name app.example.com;
  client_max_body_size 10m;

  location /static/ { root /srv/app/public; expires 7d; }

  location / {
    proxy_pass http://node_app;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_read_timeout 30s;
  }

  location /events {
    proxy_pass http://node_app;
    proxy_buffering off;      # SSE 必须关闭缓冲
    proxy_read_timeout 3600s;
  }
}`
console.log(conf.split('\n').filter(l => l.includes('proxy_') || l.includes('client_max')).join('\n'))
console.log('要点: 透传真实 IP/协议、超时与业务匹配、SSE 关闭缓冲、WS 透传 Upgrade')
```

<OutputBox title='运行结果' output='  client_max_body_size 10m;\n    proxy_pass http://node_app;\n    proxy_http_version 1.1;\n    proxy_set_header Host $host;\n    proxy_set_header X-Real-IP $remote_addr;\n    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\n    proxy_set_header X-Forwarded-Proto $scheme;\n    proxy_read_timeout 30s;\n    proxy_pass http://node_app;\n    proxy_buffering off;      # SSE 必须关闭缓冲\n    proxy_read_timeout 3600s;\n要点: 透传真实 IP/协议、超时与业务匹配、SSE 关闭缓冲、WS 透传 Upgrade' note='示例只用 Node 内置模块，完整文件见配套示例代码索引。' />

## 常见误区汇总

| 现象 | 原因 | 修正 |
| --- | --- | --- |
| 不透传 X-Forwarded-Proto | 应用生成 http 的重定向与回调 URL | 显式透传并只信任网关来源 |
| SSE 开着 proxy_buffering | 事件被缓冲，客户端收不到实时推送 | location 里关闭缓冲 |
| 用 DNS 轮询做实例摘流 | 客户端与递归 DNS 缓存导致摘除不生效 | 实例级用四层/七层 LB + 健康检查 |
| 靠 sticky 兜本地会话 | 热点实例、扩容不均、重启丢会话 | 会话外置到共享存储 |
| 新实例上线立即给满权重 | 冷启动、JIT 与连接池未就绪导致超时 | 小权重预热并逐步提升 |
| 心跳失败立刻删除实例 | 网络抖动造成全表震荡 | 连续失败阈值 + 冷却窗口 |
| 回滚条件临时讨论 | 犹豫期间影响面持续扩大 | 发布前量化阈值并自动触发 |
| 代码与数据库变更绑在一次发布里 | 代码回滚后表结构不兼容 | 迁移分阶段、保持前后兼容 |
| 缓存故障直穿数据库 | 瞬间放大为数据库故障 | 静态快照 / 限流 / 熔断 |
| 拓扑图只画箭头不写降级 | 故障时无人知道该切哪里 | 每层标注单点与动作 |

## 自检与检测

<CheckList id='TOPIC-load-balancing' title='负载均衡与网关深潜 · 自检' :items='["能说清本专题覆盖的攻击面 / 机制边界，而不只是记住几个工具名","能在自己的项目里复现最小示例并解释输出","能把自检项对应到具体的配置或代码位置"]' />

<Quiz no='T-load-balancing-1' q='应用里 client IP 全是网关地址，通常缺？' :options='["keepalive","HTTP/2","gzip","X-Real-IP / X-Forwarded-For 透传"]' answer='3' explain='代理会新建一条到上游的连接，源地址变成网关。' />

<ConceptDiagram type='flow4' title='负载均衡与网关深潜 · 四个关键点' labels='四层转发|七层路由|算法与健康摘除|RPC 侧均衡' caption='从传输层到应用层，越往上可用来路由的信息越多' />

[返回专题导览](/topics/) · [返回课程总目录](/guide/curriculum)
