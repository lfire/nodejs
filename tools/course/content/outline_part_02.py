# -*- coding: utf-8 -*-
"""第 011–020 讲逐讲大纲。"""

O = {}

O[11] = """
H2|for...of 背后只认识一个 next()
B|lead
B|code
B|linebyline
B|output
H2|可迭代、迭代器、生成器各补哪一半
B|table0
H3|Symbol.iterator 建立契约
B|sec0
H3|惰性与组合
B|sec1
B|compare
H2|惰性求值为什么与数据总量无关
B|principle
B|flow
B|timeline
B|diagram
H2|组合管道里最容易漏的三件事
B|pitfalls
B|table2
B|callout_warn
B|faq
H2|用生成器写一条逐行读取管道
B|cmd
B|blueprint
B|checklist
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|async iterator 是同一模型的异步版
B|card
B|glossary
B|summary
"""

O[12] = """
H2|把输出顺序题拆成状态机与队列
B|lead
B|code
B|linebyline
B|output
B|table0
H2|pending 只能单向迁移一次
H3|三态与不可变结果
B|sec0
H3|then 返回的是新 Promise
B|sec1
B|compare
H2|微任务队列在什么时候被排空
B|principle
B|sequence
B|timeline
B|faq
H2|四种组合器的失败语义不一样
B|table2
B|diagram2
B|callout_warn
B|pitfalls
H2|手写最小 then 并做语义自检
B|cmd
B|lab
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|状态锁定与异步调度决定全部上层行为
B|card
B|summary
"""

O[13] = """
H2|两次 await 为什么把 100ms 变成 200ms
B|lead
B|code
B|linebyline
B|output
H2|await 让出的是函数帧而不是线程
B|sec0
B|blueprint
B|sequence
H2|把「发起」与「等待」拆成两步
B|compare
B|table0
B|principle
B|faq
H2|循环里的并发度不能被降到 1
B|table2
B|flow
B|callout_warn
B|pitfalls
H2|错误边界：哪条分支漏出了 try/catch
B|steps
B|checklist
H2|实现带上限的 mapLimit
B|cmd
B|lab
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|并发组合与错误传播要一起设计
B|card
B|glossary
B|summary
"""

O[14] = """
H2|最贵的不是报错，是丢掉了原因
B|lead
B|code
B|linebyline
B|output
H2|自定义错误类与 cause 链
B|sec0
B|table0
H3|异步边界与兜底
B|sec1
B|compare
H2|异步栈为什么能跨 await 拼接
B|principle
B|sequence
B|blueprint
B|faq
H2|进程级兜底该做与不该做的事
B|pitfalls
B|table2
B|callout_warn
B|steps
H2|按可重试性给错误分类
B|checklist
B|diagram2
B|cmd
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|错误链是排障时唯一可靠的线索
B|card
B|glossary
B|summary
"""

O[15] = """
H2|验收标准不是跑通 resolve
B|lead
B|table0
B|checklist
H2|先把状态机写对
H3|pending 锁定与两组回调队列
B|sec0
H3|resolve 收到 thenable 要展开
B|sec1
B|code
B|linebyline
B|output
H2|再补链式调度与错误传播
B|principle
B|sequence
B|compare
B|faq
H2|六个边界用例逐项过一遍
B|table2
B|blueprint
B|pitfalls
B|callout_warn
H2|补 finally 与静态组合器
B|cmd
B|lab
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|实现是否合格由边界用例说了算
B|card
B|glossary
B|summary
"""

O[16] = """
H2|把服务拆成四层之后，阻塞能归类了
B|lead
B|blueprint
B|table0
H2|V8、标准库、libuv、内核各管什么
H3|JS 执行只有一条主线程
B|sec0
H3|阻塞的分界线
B|sec1
B|compare
H2|事件循环延迟比 CPU 使用率更诚实
B|code
B|linebyline
B|output
B|principle
B|faq
H2|典型 API 落在哪一层
B|table2
B|diagram
B|sequence
B|callout_warn
H2|用 UV_THREADPOOL_SIZE 做一次归因实验
B|cmd
B|flow
B|pitfalls
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|这张分层图是后面所有性能判断的坐标
B|card
B|summary
"""

O[17] = """
H2|require 的六步比语法重要
B|lead
B|table0
B|blueprint
H2|路径解析与扩展名补全
H3|裸包沿 node_modules 逐级向上
B|sec0
H3|包装函数注入五个参数
B|sec1
B|code
B|linebyline
B|output
H2|module.exports 与缓存键
B|principle
B|compare
B|sequence
B|faq
H2|循环引用拿到的是未填充完的 exports
B|pitfalls
B|table2
B|callout_warn
B|diagram2
H2|复现一次循环引用并修好它
B|cmd
B|steps
B|checklist
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|同步执行与值导出决定了 CJS 的全部限制
B|card
B|glossary
B|summary
"""

O[18] = """
H2|ESM 把加载拆成三个独立阶段
B|lead
B|sequence
B|table0
H2|解析、实例化、求值各做什么
H3|解析、实例化、求值
B|sec0
H3|活绑定与静态性
B|sec1
B|compare
H2|活绑定与 CJS 值导出的差别
B|code
B|linebyline
B|output
B|principle
B|faq
H2|import 说明符必须静态可分析
B|blueprint
B|table2
B|callout_warn
B|pitfalls
H2|在 .mjs 里换算 __dirname
B|cmd
B|lab
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|三阶段模型解释了 TDZ 与顶层 await
B|card
B|glossary
B|summary
"""

O[19] = """
H2|exports 一旦出现就是唯一边界
B|lead
B|code
B|linebyline
B|output
B|table0
H2|公开子路径白名单怎么划
H3|未列出的路径对外不可见
B|sec0
H3|条件按书写顺序匹配
B|sec1
B|compare
H2|双包为什么会产生两份状态
B|principle
B|blueprint
B|diagram2
B|faq
H2|条件顺序写反会静默失效
B|pitfalls
B|table2
B|callout_warn
B|steps
H2|给一个包写完整的导出映射
B|cmd
B|checklist
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|共享实现只有一份，入口只做薄包装
B|card
B|glossary
B|summary
"""

O[20] = """
H2|package.json 同时管解析、发布与运行
B|lead
B|code
B|linebyline
B|output
H2|解析相关字段的优先级
H3|type 与 exports 谁说了算
B|sec0
B|table0
H3|发布与运行相关字段
B|sec1
B|compare
H2|发布白名单与 bin 指令
B|principle
B|blueprint
B|faq
H2|生产依赖放错组的后果
B|pitfalls
B|table2
B|callout_warn
B|steps
H2|用 --dry-run 核对真实文件清单
B|cmd
B|checklist
B|diagram2
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|字段分组比逐条记 API 更有用
B|card
B|summary
"""
