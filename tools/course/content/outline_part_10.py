# -*- coding: utf-8 -*-
"""第 091–100 讲逐讲大纲。"""

O = {}

O[91] = """
H2|热度分怎么算才不会被老视频霸榜
B|lead
B|table0
B|blueprint
H2|写入、聚合、读取三条路径分开
H3|互动事件异步入队并幂等
B|sec0
H3|一致性与降级
B|sec1
B|compare
H2|读路径只取 TopN 再批量补详情
B|code
B|linebyline
B|output
B|principle
B|sequence
B|faq
H2|真相放在缓存，明细用来对账
B|flow
B|timeline
B|table2
B|callout_warn
B|pitfalls
H2|换成 ZINCRBY 并设计降级快照
B|cmd
B|lab
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|计算放写入侧，读路径才扛得住 QPS
B|card
B|glossary
B|summary
"""

O[92] = """
H2|先画信任边界，再谈检查清单
B|lead
B|code
B|linebyline
B|output
H2|不可信输入到敏感汇点的每条路径
B|table0
H3|SQL、命令、模板、文件、出站请求
B|sec0
H3|OWASP 视角的分类
B|sec1
B|compare
H2|OWASP 类别几乎都对应同一结构
B|principle
B|blueprint
B|sequence
B|faq
H2|纵深防御要求每层都有独立防线
B|diagram
B|table2
B|callout_warn
B|pitfalls
H2|给一个接口做威胁建模
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|安全设计先画图再写代码
B|card
B|summary
"""

O[93] = """
H2|注入都是数据被当成指令解释
B|lead
B|code
B|linebyline
B|output
H2|SQL、命令、路径三条硬防线
B|table0
H3|参数化查询让值不参与语法
B|sec0
H3|SSRF 与原型污染
B|sec1
B|compare
H2|SSRF 要按解析后的 IP 逐跳校验
B|principle
B|sequence
B|blueprint
B|faq
H2|原型污染来自递归合并不可信对象
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|给四类注入写回归用例
B|cmd
B|lab
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|白名单比枚举绕过形式可靠
B|card
B|glossary
B|summary
"""

O[94] = """
H2|四种机制管的根本不是同一件事
B|lead
B|code
B|linebyline
B|output
H2|脚本执行、请求来源、读取权限、加载来源
B|table0
H3|按输出上下文转义是第一位
B|sec0
H3|SameSite 与 Token 才是 CSRF 防线
B|sec1
B|compare
H2|CORS 不是服务端访问控制
B|principle
B|sequence
B|blueprint
B|faq
H2|带凭证时必须回显具体 origin
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|CSP 先用 Report-Only 观察
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|HttpOnly 挡不住 CSRF，CSP 替代不了转义
B|card
B|summary
"""

O[95] = """
H2|登录成功不代表能访问这条数据
B|lead
B|code
B|linebyline
B|output
H2|水平越权与垂直越权的区别
B|table0
H3|把 ownerId 下推进查询条件
B|sec0
H3|服务端守卫而不是前端隐藏
B|sec1
B|compare
H2|会话固定与登录后的 id 轮换
B|principle
B|sequence
B|blueprint
B|faq
H2|JWT 里的 role 是签发时的快照
B|diagram
B|table2
B|callout_warn
B|pitfalls
H2|给每个写接口补授权守卫
B|cmd
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|401 与 403 的语义必须分开
B|card
B|glossary
B|summary
"""

O[96] = """
H2|绝大部分代码来自依赖
B|lead
B|code
B|linebyline
B|output
H2|锁文件 integrity 与 npm ci
B|table0
H3|审查维护者与安装脚本
B|sec0
H3|密钥与最小权限
B|sec1
B|compare
H2|信任从包名变成内容哈希与来源
B|principle
B|sequence
B|blueprint
B|faq
H2|短期 OIDC 凭据与最小权限
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|.env 误提交后第一动作是轮换
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|删文件不等于凭据失效
B|card
B|summary
"""

O[97] = """
H2|限流保护自己，熔断保护下游
B|lead
B|code
B|linebyline
B|output
H2|固定窗口的边界突刺
B|table0
H3|令牌桶允许受控突发
B|sec0
H3|熔断与降级
B|sec1
B|compare
H2|熔断三态与 half-open 探测
B|principle
B|sequence
B|timeline
B|blueprint
B|faq
H2|分布式限流要 Redis + Lua
B|diagram
B|table2
B|callout_warn
B|pitfalls
H2|实现滑动窗口并对比边界行为
B|cmd
B|lab
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|降级必须有可观测信号
B|card
B|glossary
B|summary
"""

O[98] = """
H2|失败就重试是最容易写错的策略
B|lead
B|code
B|linebyline
B|output
H2|4xx、5xx、编程错误、资源耗尽
B|table0
H3|分类决定后续所有动作
B|sec0
H3|策略与兜底
B|sec1
B|compare
H2|重试放大流量，需要次数与时长双预算
B|principle
B|sequence
B|blueprint
B|faq
H2|抖动把重试时刻打散
B|flow
B|table2
B|callout_warn
B|pitfalls
H2|给推荐接口写三级降级
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|重试只作用在幂等操作上
B|card
B|summary
"""

O[99] = """
H2|加固目标是限制失守后的影响面
B|lead
B|code
B|linebyline
B|output
H2|非 root、只读根、最小端口
B|table0
H3|容器里 USER 与可写卷白名单
B|sec0
H3|默认响应头与信息泄露
B|sec1
B|compare
H2|默认响应头与指纹去除
B|principle
B|blueprint
B|sequence
B|faq
H2|生产错误体只回 traceId
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|写加固版 Dockerfile 并做审计
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|把加固写进镜像，而不是口头约定
B|card
B|summary
"""

O[100] = """
H2|检查顺序同时决定安全与成本
B|lead
B|table0
B|checklist
H2|体积、限流、认证、授权、校验、业务
H3|便宜的检查先短路
B|sec0
H3|可观测与容量
B|sec1
B|blueprint
H2|每次拦截都要有 reason 与 traceId
B|code
B|linebyline
B|output
B|principle
B|sequence
B|faq
H2|拦截率突增不等于防护生效
B|compare
B|flow
B|table2
B|callout_warn
B|pitfalls
H2|写六类输入的回归测试矩阵
B|cmd
B|lab
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|网关自身也要限流与可观测
B|card
B|glossary
B|summary
"""
