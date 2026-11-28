---
title: 第 116 讲 Kubernetes 部署、探针与 HPA
description: 能配置资源限制、探针与自动扩缩；部署、高可用与云原生 · 高阶 · 约 55 分钟
---

# 第 116 讲 · Kubernetes 部署、探针与 HPA

Kubernetes 把副本、健康检查、资源限制与自动扩缩变成声明式配置。对 Node 应用来说，最关键的是探针、资源 request/limit 与优雅退出三者和应用行为对齐。

<StageHeader stage='部署、高可用与云原生' level='高阶' time='55 分钟' goal='能配置资源限制、探针与自动扩缩' prereq='第 115 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/116-k8s.mjs`，在仓库根目录执行 `node examples/lessons/116-k8s.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## K8s 与 Node 之间是一组时间契约

K8s 把副本、健康检查、资源限制与自动扩缩变成声明式配置。对 Node 应用来说，探针、资源配额与优雅退出三者和应用行为必须对齐。

为什么 CPU limit 设太小会让 Node 变慢却看不出 CPU 高？为什么 liveness 配错会导致滚动发布一直重启？HPA 该按什么指标扩？

K8s 与 Node 应用之间是一组时间契约：探针周期决定多久发现故障，preStop 决定上游多久摘流，terminationGracePeriodSeconds 决定平台何时强杀。三者与应用自身的清理超时必须互相大于，否则优雅退出形同虚设。

**一份 Deployment 的关键片段**

```js
const yaml = `apiVersion: apps/v1
kind: Deployment
metadata: { name: node-api }
spec:
  replicas: 3
  template:
    spec:
      containers:
        - name: api
          image: registry.example.com/node-api:v1.8.0
          ports: [{ containerPort: 3000 }]
          resources:
            requests: { cpu: "200m", memory: "256Mi" }
            limits:   { cpu: "1000m", memory: "512Mi" }
          startupProbe:  { httpGet: { path: /health/live, port: 3000 }, failureThreshold: 30, periodSeconds: 2 }
          livenessProbe: { httpGet: { path: /health/live, port: 3000 }, periodSeconds: 10 }
          readinessProbe:{ httpGet: { path: /health/ready, port: 3000 }, periodSeconds: 5 }
          lifecycle:
            preStop: { exec: { command: ["sh","-c","sleep 5"] } }
  strategy: { type: RollingUpdate, rollingUpdate: { maxSurge: 1, maxUnavailable: 0 } }`
console.log(yaml.split('\n').filter(l => /replicas|image:|limits:|Probe:|preStop|strategy|maxUnavailable/.test(l)).join('\n'))
console.log('terminationGracePeriodSeconds 要大于应用清理超时 + preStop 时间')
console.log('CPU limit 过低会被节流：延迟上升但 CPU 指标不高')
```

<OutputBox title='一份 Deployment 的关键片段 · 运行结果' output='  replicas: 3\n          image: registry.example.com/node-api:v1.8.0\n            limits:   { cpu: &quot;1000m&quot;, memory: &quot;512Mi&quot; }\n          startupProbe:  { httpGet: { path: /health/live, port: 3000 }, failureThreshold: 30, periodSeconds: 2 }\n          livenessProbe: { httpGet: { path: /health/live, port: 3000 }, periodSeconds: 10 }\n          readinessProbe:{ httpGet: { path: /health/ready, port: 3000 }, periodSeconds: 5 }\n            preStop: { exec: { command: [&quot;sh&quot;,&quot;-c&quot;,&quot;sleep 5&quot;] } }\n  strategy: { type: RollingUpdate, rollingUpdate: { maxSurge: 1, maxUnavailable: 0 } }\nterminationGracePeriodSeconds 要大于应用清理超时 + preStop 时间\nCPU limit 过低会被节流：延迟上升但 CPU 指标不高' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 三种探针各回答一个问题

三种探针各回答一个问题：startupProbe 给慢启动留时间，liveness 判断是否卡死，readiness 决定能否接流。把下游检查放进 liveness 会让数据库抖动触发全量重启；把慢启动交给 liveness 则会反复杀掉还没就绪的进程。

「K8s 要点」按「配置」划分：startupProbe 对应 启动期不误杀；readinessProbe 对应 控制接流；requests / limits 对应 调度与上限。后面几项同样落在这套划分里：preStop + 宽限期 对应 留出摘流时间。最后一列「配错表现」依次是 慢启动被反复重启；未就绪就收到请求；CPU 节流、OOMKill；滚动发布时连接被硬断。

填空处要补的是 `readinessProbe`。就绪探针。它失败时 Pod 仍在运行，只是从 Service 的 Endpoints 中摘除。

preStop、terminationGracePeriodSeconds 与应用清理超时要逐层大于：先摘流、再排空连接、最后退出。时间不匹配时滚动发布丢连接几乎必然发生。

动手验证时，「基础：画时间契约」对应的是：列出探针周期、preStop、宽限期与应用清理超时，检查是否满足逐层大于关系。

**K8s 要点**

| 配置 | 作用 | 配错表现 |
| --- | --- | --- |
| startupProbe | 启动期不误杀 | 慢启动被反复重启 |
| readinessProbe | 控制接流 | 未就绪就收到请求 |
| requests / limits | 调度与上限 | CPU 节流、OOMKill |
| preStop + 宽限期 | 留出摘流时间 | 滚动发布时连接被硬断 |


## startupProbe 给慢启动留时间

startupProbe 给慢启动留时间，liveness 判断卡死，readiness 决定能否接流。requests 决定调度、limits 决定上限；CPU limit 过低会被节流，表现为延迟上升但 CPU 指标不高。

**工作负载与探针**

Deployment 管理无状态副本，Service 提供稳定入口；startupProbe 给启动留时间、liveness 判断卡死、readiness 决定能否接流。探针路径、超时与失败阈值要与第 107 讲的应用状态一致，否则会出现「应用没病但被重启」。

「宽限期小于应用清理时间」的根因：连接排空未完成就被 SIGKILL。逐层时间预算对齐。

「liveness 里查数据库」的根因：依赖抖动触发全量重启。liveness 只看进程。

动手验证时，「进阶：设计 HPA 策略」对应的是：为一个 IO 密集 API 选择扩缩指标，设置扩容/缩容冷却时间并说明如何防抖。


## 资源与扩缩


requests 决定调度、limits 决定上限；CPU limit 过低会被节流，表现为延迟上升但 CPU 使用率不高，Node 这种单主线程应用尤其敏感。内存 limit 要留堆外 Buffer 余量。HPA 按 QPS、P95 或队列长度扩，比按 CPU 更贴近真实压力。

关于「CPU limit 过低时典型表现是？」，先自己给出判断再往下看：cgroup 节流让进程拿不到时间片，指标看起来反而不高。

验证 HPA：按 QPS/P95 与按 CPU 两种策略在 IO 密集负载下对比扩缩容响应。

收束时把这一讲与第 107 讲探针、第 60 讲退出连起来：应用暴露语义、平台负责阈值与摘流。

关于「工作负载与探针」：Deployment 管理无状态副本，Service 提供稳定入口；startupProbe 给启动留时间、liveness 判断卡死、readiness 决定能否接流。


## CPU limit 过低会被节流

requests 决定调度到哪个节点，limits 决定运行时上限。CPU limit 过低会被 cgroup 节流，表现为延迟上升但 CPU 指标不高；内存 limit 要给堆外 Buffer 留余量，否则 V8 堆没满也可能被 OOM Killer 杀掉。

「CPU limit 贴着平均值设」的根因：峰值被节流，长尾延迟上升。按 P95 用量留余量。

把探针和第 107 讲连起来：应用侧只需暴露 /health/live 与 /health/ready 两个轻量端点，语义分离；平台侧负责失败阈值、冷却与流量摘除。职责分清后，配置才不会两边互相抵消。


## preStop、宽限期与清理超时逐层对齐

preStop、宽限期与应用清理超时逐层大于，否则连接排空未完成就被 SIGKILL。HPA 按 QPS/P95/队列长度比按 CPU 更贴近 Node 负载，扩容快、缩容要设稳定窗口防抖。

「基础：画时间契约」要验证的是：列出探针周期、preStop、宽限期与应用清理超时，检查是否满足逐层大于关系。动手时把 「写具体秒数」、「说明依据」 作为观察点。时间不匹配是滚动发布丢连接最常见的根因。

本讲的核心结论：Deployment/Service + 三种探针，职责不能混；CPU limit 过低会被节流，内存要留堆外余量；preStop、宽限期与应用清理超时必须逐层对齐；HPA 按 QPS/P95/队列长度比按 CPU 更贴近 Node 负载。

把 preStop 与宽限期连起来：三层时间窗逐层大于，否则滚动发布丢连接。

关于「资源与扩缩」：requests 决定调度、limits 决定上限；CPU limit 过低会被节流，表现为延迟上升但 CPU 使用率不高，Node 这种单主线程应用尤其敏感。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| liveness 里查数据库 | 依赖抖动触发全量重启 | liveness 只看进程 |
| CPU limit 贴着平均值设 | 峰值被节流，长尾延迟上升 | 按 P95 用量留余量 |
| 宽限期小于应用清理时间 | 连接排空未完成就被 SIGKILL | 逐层时间预算对齐 |


## 设计 HPA 策略与缩容防抖

「HPA 对 Node API 更贴近压力的指标是？」的正确答案是「QPS / P95 延迟 / 队列长度」：IO 密集服务的 CPU 与负载常常不同步。

「preStop 的主要作用是？」的正确答案是「在 SIGTERM 前留出摘流传播时间」：上游需要时间感知 readiness 变化。

「进阶：设计 HPA 策略」要验证的是：为一个 IO 密集 API 选择扩缩指标，设置扩容/缩容冷却时间并说明如何防抖。动手时把 「扩容快、缩容慢」、「设稳定窗口」 作为观察点。缩容太快会在流量回升时反复震荡。

<CheckList id='L116' title='第 116 讲 · 落地自检' :items='["验证「liveness 里查数据库」不会复现：liveness 只看进程","验证「CPU limit 贴着平均值设」不会复现：按 P95 用量留余量","完成练习「基础：画时间契约」"]' />

<StepBox title='Kubernetes 部署、探针与… · 排查顺序' :steps='[{"title":"排查：liveness 里查数据库","body":"根因：依赖抖动触发全量重启。修正：liveness 只看进程。"},{"title":"排查：CPU limit 贴着平均值设","body":"根因：峰值被节流，长尾延迟上升。修正：按 P95 用量留余量。"},{"title":"排查：宽限期小于应用清理时间","body":"根因：连接排空未完成就被 SIGKILL。修正：逐层时间预算对齐。"}]' startLabel='从第一步开始' />

<Exercise title='基础：画时间契约' task='列出探针周期、preStop、宽限期与应用清理超时，检查是否满足逐层大于关系。' :hints='["写具体秒数","说明依据"]' solution='// 5s 探针 + 5s preStop + 20s 清理 &lt; 30s 宽限期' explain='时间不匹配是滚动发布丢连接最常见的根因。' />

<Exercise title='进阶：设计 HPA 策略' task='为一个 IO 密集 API 选择扩缩指标，设置扩容/缩容冷却时间并说明如何防抖。' :hints='["扩容快、缩容慢","设稳定窗口"]' solution='behavior.scaleDown.stabilizationWindowSeconds: 300' explain='缩容太快会在流量回升时反复震荡。' />

<Predict no='116-1' q='CPU limit 过低时典型表现是？' :options='["CPU 使用率飙高","内存溢出","延迟上升但 CPU 指标不高（被节流）","进程立即退出"]' answer='2' output='延迟上升但 CPU 指标不高（被节流）' explain='cgroup 节流让进程拿不到时间片，指标看起来反而不高。' />

<FillBlank no='116-2' tpl='___: { httpGet: { path: /health/ready } }  // 控制是否接流' :answers='["readinessProbe"]' hint='就绪探针。' explain='它失败时 Pod 仍在运行，只是从 Service 的 Endpoints 中摘除。' />

<Quiz no='116-3' q='HPA 对 Node API 更贴近压力的指标是？' :options='["CPU 使用率","镜像层数","磁盘容量","QPS / P95 延迟 / 队列长度"]' answer='3' explain='IO 密集服务的 CPU 与负载常常不同步。' />

<Quiz no='116-4' q='preStop 的主要作用是？' :options='["在 SIGTERM 前留出摘流传播时间","加速启动","清理镜像","设置环境变量"]' answer='0' explain='上游需要时间感知 readiness 变化。' />


## 按 QPS 或 P95 扩，比按 CPU 更贴近 Node

按 QPS 或 P95 扩缩，比按 CPU 更贴近 Node 的 IO 密集模型，但扩容阈值本身要由 SLO 反推而不是拍脑袋：「99.9% 请求在 200ms 内成功」对应一个月约 43 分钟错误预算，预算没花完时可以多发版，花超了就冻结变更。镜像还要遵守一次构建多环境复用：不可变配置随代码走，环境差异走环境变量，机密走密钥管理且可轮换。最后别忘了演练——只在文档里写「支持自动回滚」不算数，要在预发注入一次 5xx，记录信号出现、回滚触发、服务恢复三个时间点和证据链，详见[高级实战手册](/senior/)。

HPA 按 QPS、P95 或队列长度比按 CPU 更贴近 Node 负载：IO 密集服务 CPU 与压力常常不同步。扩容要快、缩容要设稳定窗口，避免流量回升时反复震荡。自定义指标要能反映真实在途量而不是请求计数。

把 requests/limits 与节流连起来：CPU limit 过低时延迟上升但 CPU 指标不高；内存 limit 要给堆外留余量。

<KnowledgeCard title='第 116 讲 · 一页纸速记' :points='["Deployment/Service + 三种探针，职责不能混","CPU limit 过低会被节流，内存要留堆外余量","preStop、宽限期与应用清理超时必须逐层对齐","HPA 按 QPS/P95/队列长度比按 CPU 更贴近 Node 负载"]' :pitfalls='["liveness 里查数据库","CPU limit 贴着平均值设","宽限期小于应用清理时间"]' summary='编排讲完，下一讲把构建到发布串成可审计的流水线。' />


<CheckList id='LESSON-116' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「Deployment/Service + 三种探针，职责不能混」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/116-k8s.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：画时间契约」：列出探针周期、preStop、宽限期与应用清理超时，检查是否满足逐层大于关系。","遇到「liveness 里查数据库」时，能说出原因并给出修正：liveness 只看进程"]' />

---

配套示例：`examples/lessons/116-k8s.mjs`，运行 `node examples/lessons/116-k8s.mjs` 即可复现本讲主示例。

[上一讲](/deploy/docker) · [返回课程总目录](/guide/curriculum) · [下一讲](/deploy/cicd)
