# -*- coding: utf-8 -*-
"""第 121–132 讲逐讲大纲（含七个贯穿实战里程碑）。"""

O = {}

O[121] = """
H2|一个进程通常只有一个 Isolate
B|lead
B|code
B|linebyline
B|output
H2|Isolate 管堆，Context 管全局环境
B|table0
H3|同一 Isolate 可有多个 Context
B|sec0
H3|跨 Isolate 不能直接引用对象
B|sec1
B|compare
H2|heap_size_limit 只约束 V8 托管堆
B|principle
B|sequence
B|blueprint
B|faq
H2|Buffer、原生插件与线程栈在堆外
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|对比 rss 与 used_heap_size 两条曲线
B|cmd
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|隔离单位决定内存与并发模型
B|card
B|summary
"""

O[122] = """
H2|优化不是把代码写得更短
B|lead
B|code
B|linebyline
B|output
H2|基线、剖析、假设、只改热点、验证
B|table0
H3|控制变量与结果一致性
B|sec0
H3|常见有效手段
B|sec1
B|compare
H2|大头通常是 IO 次数与热路径分配
B|principle
B|sequence
B|blueprint
B|faq
H2|微语法调整容易被 JIT 抹平
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|把基线写进 JSON 做回归门禁
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|同时看分位数与分配量，别只看平均值
B|card
B|glossary
B|summary
"""

O[123] = """
H2|先列约束，再给方案评分
B|lead
B|code
B|linebyline
B|output
H2|N-API、WASM、纯 JS worker、换运行时
B|table0
H3|崩溃隔离是硬约束时直接排除原生插件
B|sec0
H3|运行时取舍
B|sec1
B|compare
H2|加权表让分歧落到具体维度
B|principle
B|blueprint
B|sequence
B|faq
H2|迁移成本大多在生态与运维
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|改权重看结论变化并写迁移清单
B|cmd
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|评分表是讨论起点，真实负载基准才是终点
B|card
B|summary
"""

O[124] = """
H2|三者差异在宿主默认给了什么
B|lead
B|code
B|linebyline
B|output
H2|Bun 兼容导向、Deno 显式权限、Node 生态成熟
B|table0
H3|差异来源
B|sec0
H3|监控 SDK 与 APM 探针最易低估
B|sec1
B|compare
H2|依赖兼容盘点先于跑分
B|principle
B|sequence
B|blueprint
B|faq
H2|没有回滚方案就不切换主链路
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|写兼容性盘点与双运行时验证
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|纯 Web 标准、无状态、可回滚的服务适合先试
B|card
B|glossary
B|summary
"""

O[125] = """
H2|资深能力体现在能写出取舍
B|lead
B|table0
B|blueprint
H2|约束、非目标、决策、代价、重评条件
H3|文档骨架
B|sec0
H3|取舍的表达
B|sec1
B|compare
H2|验收指标必须可测量
B|code
B|linebyline
B|output
B|principle
B|sequence
B|faq
H2|演进路径比最终架构图更重要
B|flow
B|table2
B|callout_warn
B|pitfalls
H2|写文档并做一次架构复审
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|重评阈值让架构可演进，而不是一次性定死
B|card
B|summary
"""

O[126] = """
H2|第一个里程碑：把 Node 工具做成可发布的包
B|lead
B|table0
B|checklist
H2|bin 管 argv，核心拆四个模块
H3|参数与 --help 是主路径
B|sec0
H3|可靠性与发布
B|sec1
B|blueprint
H2|临时目录 + rename 保证失败无残留
B|code
B|linebyline
B|output
B|principle
B|sequence
B|faq
H2|远程模板要超时、校验与清理
B|compare
B|flow
B|table2
B|callout_warn
B|pitfalls
H2|跑 npm link 与 publish --dry-run
B|cmd
B|lab
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|后面六个里程碑都用这个脚手架初始化
B|card
B|summary
"""

O[127] = """
H2|第二个里程碑：不引入框架搭出基线
B|lead
B|table0
B|blueprint
H2|server、router、body、static、handlers
H3|路由表与体积上限
B|sec0
H3|统一错误映射
B|sec1
B|compare
H2|契约测试是三次重构的共同安全网
B|code
B|linebyline
B|output
B|principle
B|sequence
B|faq
H2|静态资源最容易引入路径遍历
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|写四个黑盒用例并固化基线
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|后面每次重构都跑同一组测试
B|card
B|glossary
B|summary
"""

O[128] = """
H2|第三个里程碑：用 Express 替换适配层
B|lead
B|table0
B|checklist
H2|原生层与中间件的一一对应
H3|Router 取代路由表
B|sec0
H3|用户系统与分层
B|sec1
B|compare
H2|业务规则留在 service/repository
B|code
B|linebyline
B|output
B|principle
B|sequence
B|faq
H2|中间件顺序不能随意放
B|blueprint
B|table2
B|callout_warn
B|pitfalls
H2|跑契约测试并补分层测试
B|cmd
B|lab
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|repository 抽象让换库只改一处
B|card
B|summary
"""

O[129] = """
H2|第四个里程碑：把不可信输入变成可信身份
B|lead
B|table0
B|blueprint
H2|边界校验、加盐慢哈希、唯一索引
H3|注册并发靠唯一约束兜底
B|sec0
H3|鉴权链路
B|sec1
B|compare
H2|签发的短过期令牌怎么校验
B|code
B|linebyline
B|output
B|principle
B|sequence
B|faq
H2|认证通过不等于有权访问资源
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|补刷新令牌与注册幂等
B|cmd
B|steps
B|checklist
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|启动期校验依赖，失败快速退出
B|card
B|glossary
B|summary
"""

O[130] = """
H2|第五个里程碑：业务复杂度落到数据路径
B|lead
B|table0
B|blueprint
H2|上传、分页、订阅、互动、热度五条线
H3|预签名直传不让大文件穿过应用
B|sec0
H3|热度与推荐
B|sec1
B|compare
H2|互动事件进队列后按事件 id 去重
B|code
B|linebyline
B|output
B|principle
B|sequence
B|faq
H2|热度不在读路径重算
B|flow
B|timeline
B|table2
B|callout_warn
B|pitfalls
H2|接 VoD 凭证与失败补偿状态机
B|cmd
B|lab
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|这些决策和具体框架无关
B|card
B|summary
"""

O[131] = """
H2|第六个里程碑：同一业务三种适配层
B|lead
B|table0
B|checklist
H2|service 零改动，只换 HTTP 层
H3|保持契约不变
B|sec0
H3|Egg 按约定目录，Nest 用 DI
B|sec1
B|compare
H2|契约测试三次全绿才算迁移成功
B|code
B|linebyline
B|output
B|principle
B|sequence
B|faq
H2|性能跑分不该是首要选型依据
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|记录改动面并做压测对照
B|cmd
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|改动面、可测试性与团队约定才是判据
B|card
B|glossary
B|summary
"""

O[132] = """
H2|收束：把隐式状态全部显式化
B|lead
B|table0
B|blueprint
H2|会话、缓存、任务、锁、连接、配置
H3|任意副本能处理任意请求
B|sec0
H3|可观测、发布与容灾
B|sec1
B|compare
H2|traceId 与 release 标签串起可观测
B|code
B|linebyline
B|output
B|principle
B|sequence
B|faq
H2|灰度阈值自动回滚与优雅退出
B|flow
B|timeline
B|table2
B|callout_warn
B|pitfalls
H2|多区域容灾与 RPO/RTO 演练
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|从第一行请求到可灰度可容灾集群
B|card
B|glossary
B|summary
"""
