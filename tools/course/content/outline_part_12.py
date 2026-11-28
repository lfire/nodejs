# -*- coding: utf-8 -*-
"""第 111–120 讲逐讲大纲。"""

O = {}

O[111] = """
H2|HTTPS 不只是加一张证书
B|lead
B|code
B|linebyline
B|output
H2|握手、证书链与 SNI
B|table0
H3|TLS1.3 的 1-RTT 与会话恢复
B|sec0
H3|策略与运维
B|sec1
B|compare
H2|HSTS 要渐进启用
B|principle
B|sequence
B|blueprint
B|faq
H2|证书过期是完全可预防的故障
B|flow
B|table2
B|callout_warn
B|pitfalls
H2|写证书到期自检并做续期演练
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|到期时间与续期结果都要告警
B|card
B|glossary
B|summary
"""

O[112] = """
H2|负载均衡不是随便挑一台
B|lead
B|code
B|linebyline
B|output
H2|四层转发与七层路由的分界
B|table0
H3|LVS 不解析 HTTP，网关能按路径灰度
B|sec0
H3|算法与代价
B|sec1
B|compare
H2|轮询在耗时差异大时会失衡
B|principle
B|sequence
B|blueprint
B|faq
H2|sticky 换来热点与扩容不均
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|模拟失衡并对比最少连接
B|cmd
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|目标是利用率接近，不是请求数平均
B|card
B|summary
"""

O[113] = """
H2|服务间调用由谁选实例
B|lead
B|code
B|linebyline
B|output
H2|服务端发现与客户端发现
B|table0
H3|服务发现模型
B|sec0
H3|新实例要小权重预热
B|sec1
B|compare
H2|注册表一致性直接影响调用
B|principle
B|sequence
B|blueprint
B|faq
H2|调用侧局部熔断不能省
B|diagram
B|table2
B|callout_warn
B|pitfalls
H2|实现平滑权重与预热逻辑
B|cmd
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|实例上下线不是瞬时事件
B|card
B|glossary
B|summary
"""

O[114] = """
H2|发布是变更风险最集中的时刻
B|lead
B|code
B|linebyline
B|output
H2|滚动、蓝绿、金丝雀的取舍
B|table0
H3|回滚速度与资源成本
B|sec0
H3|灰度需要带版本标签的指标
B|sec1
B|compare
H2|回滚阈值必须事先量化
B|principle
B|sequence
B|blueprint
B|faq
H2|数据库迁移要明确不可逆点
B|flow
B|table2
B|callout_warn
B|pitfalls
H2|写回滚阈值表与兼容迁移
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|金丝雀让新旧版本在同一时间窗内可对比
B|card
B|summary
"""

O[115] = """
H2|镜像层顺序决定缓存命中率
B|lead
B|code
B|linebyline
B|output
H2|builder 与 runtime 两个阶段
B|table0
H3|先 COPY 锁文件再装依赖
B|sec0
H3|可复现与安全
B|sec1
B|compare
H2|.dockerignore 漏掉 .env 的后果
B|principle
B|sequence
B|blueprint
B|faq
H2|固定基础镜像版本与非 root
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|对比单阶段与多阶段镜像体积
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|可复现交付物不依赖「我机器上有」
B|card
B|glossary
B|summary
"""

O[116] = """
H2|K8s 与 Node 之间是一组时间契约
B|lead
B|code
B|linebyline
B|output
H2|三种探针各回答一个问题
B|table0
H3|startupProbe 给慢启动留时间
B|sec0
H3|资源与扩缩
B|sec1
B|compare
H2|CPU limit 过低会被节流
B|principle
B|blueprint
B|sequence
B|faq
H2|preStop、宽限期与清理超时逐层对齐
B|flow
B|timeline
B|table2
B|callout_warn
B|pitfalls
H2|设计 HPA 策略与缩容防抖
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|按 QPS 或 P95 扩，比按 CPU 更贴近 Node
B|card
B|summary
"""

O[117] = """
H2|CI/CD 的目标是每次上线可复现可回滚
B|lead
B|code
B|linebyline
B|output
H2|check 到灰度的六个阶段
B|table0
H3|制品只构建一次，按 digest 复用
B|sec0
H3|tag 用 SHA 不用 latest
B|sec1
B|compare
H2|GitOps 让生产变更都有 commit
B|principle
B|sequence
B|blueprint
B|faq
H2|短期 OIDC 凭据与环境隔离
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|写流水线配置与回滚记录
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|谁改了生产，必须一句话答得出来
B|card
B|glossary
B|summary
"""

O[118] = """
H2|高可用是每层都有降级路径
B|lead
B|table0
B|blueprint
H2|从 DNS 到数据库的七层拓扑
H3|入口、网关、服务、缓存、数据
B|sec0
H3|故障域与降级
B|sec1
B|compare
H2|缓存故障禁止直穿数据库
B|code
B|linebyline
B|output
B|principle
B|sequence
B|faq
H2|RPO / RTO 与数据冲突策略
B|flow
B|table2
B|callout_warn
B|pitfalls
H2|画拓扑并做一次故障演练
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|图的意义在于故障时能指导动作
B|card
B|glossary
B|summary
"""

O[119] = """
H2|读源码是为了把「据说」变成事实
B|lead
B|code
B|linebyline
B|output
H2|src、lib、deps 三层结构
B|table0
H3|启动从 node_main.cc 进入
B|sec0
H3|引导脚本注入宿主全局
B|sec1
B|compare
H2|内置模块通过 internalBinding 跨边界
B|principle
B|sequence
B|blueprint
B|faq
H2|按分段读，别从 main 逐行硬啃
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|跟一次 node:fs 的调用链
B|cmd
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|前面所有概念都能在源码里找到落点
B|card
B|summary
"""

O[120] = """
H2|uv_run 的一轮到底做了什么
B|lead
B|table0
B|blueprint
H2|六个阶段函数与 Node 概念一一对应
H3|uv_run 的阶段
B|sec0
H3|句柄、请求与线程池
B|sec1
B|compare
H2|socket 用就绪通知，文件用线程池
B|code
B|linebyline
B|output
B|principle
B|sequence
B|faq
H2|poll 超时由最近定时器决定
B|timeline
B|table2
B|callout_warn
B|pitfalls
H2|把 readFile 一路写到 uv_fs_read
B|cmd
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|循环空了且无引用句柄，进程才退出
B|card
B|glossary
B|summary
"""
