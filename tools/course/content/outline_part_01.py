# -*- coding: utf-8 -*-
"""第 001–010 讲逐讲大纲。

每份大纲只服务一讲：H2/H3 标题取自该讲的真实知识点，章节数、层级、
块顺序与篇幅完全按主题需要决定，不套任何统一模具。
DSL：H2|章节标题 / H3|小节标题 / B|块ID
"""

O = {}

O[1] = """
H2|一次 GET 请求里，Node.js 接手了哪一段
B|lead
B|code
B|linebyline
B|output
H2|把语言、宿主与引擎拆成三张名片
H3|运行时不是语言，也不是框架
B|sec0
B|table0
H3|标准库把文件与网络交给 JS
B|sec1
B|compare
B|diagram
H2|请求从内核队列走到 JS 调用栈
B|sequence
B|blueprint
B|flow
H2|单线程执行到底阻塞了什么
B|principle
B|pitfalls
B|callout_warn
B|faq
H2|把这条链路在本机跑一遍
B|cmd
B|lab
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|离开这一讲前带走四个判断
B|card
B|glossary
B|summary
"""

O[2] = """
H2|为什么生产环境只认 LTS
B|lead
B|table0
H3|版本节奏与 .nvmrc
B|sec0
B|compare
H3|第一行代码与调试入口
B|sec1
B|callout_note
H2|第一行代码：环境指纹与启动参数
B|code
B|linebyline
B|output
B|table2
H2|调试器不是出错才用
B|principle
B|sequence
B|faq
H2|把版本约束固化进项目
B|cmd
B|checklist
B|steps
B|pitfalls
B|callout_warn
H2|验证你真的能切换与调试
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|环境这一步的三条底线
B|card
B|glossary
B|summary
"""

O[3] = """
H2|从敲下 node 到第一行输出之间
B|lead
B|sequence
B|table0
H2|Isolate、Context 与宿主对象注入
H3|从 CLI 到 Isolate
B|sec0
B|blueprint
H3|模块图、执行与循环
B|sec1
B|code
B|linebyline
B|output
H2|模块图的解析、实例化与求值
B|principle
B|compare
B|diagram
B|faq
H2|事件循环开始后，谁决定进程退出
B|table2
B|flow
B|timeline
B|callout_warn
H2|复现一次完整启动链路
B|cmd
B|lab
B|pitfalls
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|把六个启动阶段记成一张坐标图
B|card
B|glossary
B|summary
"""

O[4] = """
H2|四道门禁分别防住哪一类错误
B|lead
B|table0
B|compare
H2|格式化负责排版，linter 负责语义
H3|四道门禁各管什么
B|sec0
B|callout_warn
H3|把门禁固化到提交前
B|sec1
B|diagram2
H2|让本地、钩子与 CI 跑同一条命令
B|code
B|linebyline
B|output
B|blueprint
H2|scripts 是唯一被共同认识的入口
B|principle
B|faq
B|table2
H2|把检查放到成本最低的环节
B|checklist
B|steps
B|pitfalls
B|cmd
H2|搭一条自己的检查流水线
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|工具链只解决「不记得也会发生」
B|card
B|summary
"""

O[5] = """
H2|十五个阶段不是十五个孤立知识点
B|lead
B|blueprint
B|table0
H2|四段递进各自的出口能力
H3|四段式递进各负责什么
B|sec0
H3|三条选路分别怎么切入
B|sec1
B|diagram
H2|分水岭在哪里，为什么不能跳过
B|principle
B|flow
B|timeline
B|faq
H2|三种起点对应三条选路
B|compare
B|table2
B|callout_note
H2|把路线落到具体讲次
B|code
B|linebyline
B|output
B|cmd
B|checklist
H2|验证你建立了地图而不是背了目录
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|阶段之间的依赖边比目录更重要
B|card
B|glossary
B|summary
"""

O[6] = """
H2|同一行 const x = 1 分属三层
B|lead
B|code
B|linebyline
B|output
H2|规范、宿主、引擎的边界
H3|ECMAScript 约束可观察行为
B|sec0
B|table0
H3|从源码到字节码
B|sec1
B|compare
H2|AST、Ignition 字节码与 TurboFan
B|principle
B|blueprint
B|sequence
B|diagram
H2|隐藏类为什么怕形状变化
B|faq
B|table2
B|callout_warn
B|pitfalls
H2|把 API 归到它该在的一层
B|cmd
B|lab
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|三层分界线会反复出现在后面
B|card
B|glossary
B|summary
"""

O[7] = """
H2|闭包记住的不是值的快照
B|lead
B|code
B|linebyline
B|output
H2|词法环境与作用域链
H3|内部函数持有 [[Environment]]
B|sec0
B|blueprint
H3|作用域链与回收边界
B|sec1
B|compare
B|table0
H2|可达性：泄漏其实是引用链
B|principle
B|diagram2
B|flow
B|faq
H2|服务端里四种典型的长期引用
B|pitfalls
B|table2
B|callout_warn
B|steps
H2|缩小捕获范围并重跑内存曲线
B|cmd
B|checklist
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|闭包是后面三层能力的共同底座
B|card
B|glossary
B|summary
"""

O[8] = """
H2|this 由调用点决定，不由定义位置决定
B|lead
B|code
B|linebyline
B|output
H2|四种绑定与它们的优先级
H3|默认、隐式、显式、new
B|sec0
B|table0
H3|原型链与 class
B|sec1
B|compare
H2|属性查找沿 [[Prototype]] 向上
B|principle
B|blueprint
B|diagram
B|faq
H2|class 只是原型链的一层语法
B|sequence
B|table2
B|callout_warn
B|pitfalls
H2|修复丢失的 this 与共享状态
B|cmd
B|lab
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|绑定规则与查找路径要分开记
B|card
B|glossary
B|summary
"""

O[9] = """
H2|动态类型不等于没有类型
B|lead
B|code
B|linebyline
B|output
H2|七种原始值与临时装箱
H3|访问属性时发生了什么
B|sec0
B|table0
H3|ToPrimitive 在哪些位置被触发
B|sec1
B|compare
H2|真值表：'0' 为什么是真的
B|principle
B|diagram2
B|faq
B|callout_warn
H2|把边界上的字符串显式转成数值
B|table2
B|blueprint
B|pitfalls
B|steps
H2|给查询参数补上完整校验
B|cmd
B|checklist
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|把转换决策从引擎手里拿回来
B|card
B|glossary
B|summary
"""

O[10] = """
H2|对象不是一张随意的哈希表
B|lead
B|code
B|linebyline
B|output
H2|数据描述符与访问器描述符
H3|defineProperty 的三个默认 false
B|sec0
B|table0
H3|Proxy 与 Reflect 的分工
B|sec1
B|compare
H2|[[Get]] 与 receiver 的传递
B|principle
B|sequence
B|blueprint
B|faq
H2|Proxy 拦在哪里，Reflect 做什么
B|diagram
B|table2
B|callout_warn
B|pitfalls
H2|写一个深冻结并验证形状
B|cmd
B|lab
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|元编程能力来自描述符这一层
B|card
B|glossary
B|summary
"""
