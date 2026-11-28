# -*- coding: utf-8 -*-
"""第 101–110 讲逐讲大纲。"""

O = {}

O[101] = """
H2|日志的价值是十分钟定位，不是打得多
B|lead
B|code
B|linebyline
B|output
H2|一行一 JSON 与固定字段
B|table0
H3|级别按是否需要人行动划分
B|sec0
H3|traceId 由入口统一注入
B|sec1
B|compare
H2|结构化让聚合与告警规则稳定
B|principle
B|sequence
B|blueprint
B|faq
H2|脱敏、cause 链与采样
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|写 stdout 交给平台收集
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|日志量必须与采样策略一起设计
B|card
B|glossary
B|summary
"""

O[102] = """
H2|CPU 30% 但用户说很慢
B|lead
B|code
B|linebyline
B|output
H2|Counter、Gauge、Histogram 各记什么
B|table0
H3|分位数不能由应用预先算平均
B|sec0
H3|RED 与 USE 两套视角
B|sec1
B|compare
H2|平均值对长尾不敏感
B|principle
B|blueprint
B|sequence
B|faq
H2|告警要贴近用户影响
B|diagram
B|table2
B|callout_warn
B|pitfalls
H2|用直方图算 P50/P95/P99
B|cmd
B|steps
B|checklist
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|SLO 与错误预算把发布变成数据判断
B|card
B|summary
"""

O[103] = """
H2|指标说变慢，火焰图说慢在哪一行
B|lead
B|code
B|linebyline
B|output
H2|采样占比与调用深度
B|table0
H3|横轴宽度不是时间顺序
B|sec0
H3|不同瓶颈不同工具
B|sec1
B|compare
H2|CPU 不高时瓶颈根本不在计算
B|principle
B|sequence
B|blueprint
B|faq
H2|不同瓶颈对应不同工具
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|生成 cpuprofile 并对比优化前后
B|cmd
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|剖析只在复现环境或短时窗口开启
B|card
B|glossary
B|summary
"""

O[104] = """
H2|集群日志必须能被检索
B|lead
B|code
B|linebyline
B|output
H2|采集、字段建模、按天索引
B|table0
H3|keyword 与 text 的分工
B|sec0
H3|索引生命周期
B|sec1
B|compare
H2|索引生命周期控制存储成本
B|principle
B|sequence
B|blueprint
B|faq
H2|mapping 爆炸与大字段
B|diagram
B|table2
B|callout_warn
B|pitfalls
H2|从 traceId 入手写一条排障查询
B|cmd
B|steps
B|checklist
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|字段类型决定检索能力
B|card
B|summary
"""

O[105] = """
H2|一万条错误日志可能只是同一个 bug
B|lead
B|code
B|linebyline
B|output
H2|fingerprint 把同根因聚成问题
B|table0
H3|指纹与聚合
B|sec0
H3|source map 与告警
B|sec1
B|compare
H2|source map 上传但生产隐藏
B|principle
B|sequence
B|blueprint
B|faq
H2|告警按新问题、突增、回归触发
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|给三类错误设计指纹规则
B|cmd
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|影响用户数比错误条数更接近严重度
B|card
B|glossary
B|summary
"""

O[106] = """
H2|每个服务都打了日志，却拼不出链路
B|lead
B|code
B|linebyline
B|output
H2|trace、span、parentSpanId
B|table0
H3|traceparent 跨进程传播
B|sec0
H3|采样与成本
B|sec1
B|compare
H2|采样决策必须沿链路一致
B|principle
B|sequence
B|blueprint
B|faq
H2|头部采样与尾部采样的取舍
B|diagram
B|table2
B|callout_warn
B|pitfalls
H2|给 span 补属性并实现采样传播
B|cmd
B|steps
B|checklist
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|任何一段漏传上下文，链路就断成两截
B|card
B|summary
"""

O[107] = """
H2|进程在跑不等于可以接流量
B|lead
B|code
B|linebyline
B|output
H2|liveness 与 readiness 的职责分离
B|table0
H3|下游抖动不该触发全量重启
B|sec0
H3|探针要有超时与短 TTL 缓存
B|sec1
B|compare
H2|探针是控制面与应用之间的协议
B|principle
B|sequence
B|blueprint
B|faq
H2|readiness=false 后要留摘流窗口
B|flow
B|timeline
B|table2
B|callout_warn
B|pitfalls
H2|发布时序与三层时间契约
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|失败时摘流，而不是重启
B|card
B|glossary
B|summary
"""

O[108] = """
H2|凌晨两点 P99 升高，先看哪个面板
B|lead
B|code
B|linebyline
B|output
B|table0
H2|发现、影响面、止血、定位、修复、验证
H3|六步流程
B|sec0
H3|证据链
B|sec1
B|compare
H2|证据链把拐点、版本、trace、配置对上
B|principle
B|sequence
B|blueprint
B|faq
H2|改进项要有负责人与可验证判据
B|flow
B|table2
B|callout_warn
B|pitfalls
H2|写复盘并设计防复发验证
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|「重启后好了」不是结论
B|card
B|summary
"""

O[109] = """
H2|很多线上怪现象来自资源限制
B|lead
B|code
B|linebyline
B|output
H2|V8 堆、ulimit、cgroup 三层边界
B|table0
H3|每个 socket 都占一个 fd
B|sec0
H3|堆没满也可能被 OOM Killer 杀掉
B|sec1
B|compare
H2|CPU 配额被节流时指标反而不高
B|principle
B|blueprint
B|sequence
B|faq
H2|时区不统一会让日志时间线错位
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|列一份资源清单并复现 EMFILE
B|cmd
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|别把宿主机总资源当容器可用资源
B|card
B|glossary
B|summary
"""

O[110] = """
H2|反向代理重写了连接边界
B|lead
B|code
B|linebyline
B|output
H2|proxy_pass 之后应用看到了什么
B|table0
H3|X-Forwarded-* 必须显式透传
B|sec0
H3|超时与业务最长耗时匹配
B|sec1
B|compare
H2|缓冲决定 SSE 能不能实时推送
B|principle
B|sequence
B|blueprint
B|faq
H2|WebSocket 要透传 Upgrade
B|diagram
B|table2
B|callout_warn
B|pitfalls
H2|统一四层超时预算
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|客户端与上游是两条独立连接
B|card
B|summary
"""
