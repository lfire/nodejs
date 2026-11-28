# -*- coding: utf-8 -*-
"""第 021–030 讲逐讲大纲。"""

O = {}

O[21] = """
H2|「我这边能跑」多数不是代码问题
B|lead
B|code
B|linebyline
B|output
H2|扁平化安装与提升的副作用
H3|兼容版本为什么被放到顶层
B|sec0
H3|锁文件与可复现
B|sec1
B|compare
B|table0
H2|package.json 是范围，锁文件才是结果
B|principle
B|blueprint
B|sequence
B|faq
H2|npm ci 为什么不改写锁文件
B|table2
B|diagram
B|callout_warn
B|pitfalls
H2|制造并修复一次幽灵依赖
B|cmd
B|steps
B|checklist
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|完整性哈希是可复现与供应链的交叉点
B|card
B|glossary
B|summary
"""

O[22] = """
H2|scripts 不只是快捷方式
B|lead
B|code
B|linebyline
B|output
H2|npm 执行脚本时注入了什么
H3|PATH 里的 node_modules/.bin
B|sec0
H3|pre / post 钩子自动成对
B|sec1
B|compare
B|table0
H2|bin 字段与 shebang 的分工
B|principle
B|blueprint
B|sequence
B|faq
H2|Windows 上的 shell 语法陷阱
B|pitfalls
B|table2
B|callout_warn
H2|把脚本发布成全局命令
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|所有工具都认识同一个入口才有门禁
B|card
B|summary
"""

O[23] = """
H2|服务端处理的是字节，不只是字符串
B|lead
B|code
B|linebyline
B|output
H2|Buffer 是 Uint8Array 的子类
H3|内存在堆外并池化
B|sec0
B|table0
H3|编码与边界
B|sec1
B|compare
H2|utf8 变长编码被按字节截断
B|principle
B|sequence
B|flow
B|faq
H2|StringDecoder 保留未完成的字节
B|table2
B|diagram2
B|callout_warn
B|pitfalls
H2|无损保存一段任意二进制
B|cmd
B|lab
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|视图让整块池内存继续可达
B|card
B|glossary
B|summary
"""

O[24] = """
H2|写一半崩了，留下半个 JSON
B|lead
B|code
B|linebyline
B|output
H2|同步、回调、流三种 API 形态
B|table0
H3|FileHandle 的显式生命周期
B|sec0
H3|为什么 rename 要求同目录
B|sec1
B|compare
H2|原子写 = 临时文件 + sync + rename
B|principle
B|sequence
B|blueprint
B|faq
H2|fs.watch 的事件不能全信
B|pitfalls
B|table2
B|callout_warn
B|steps
H2|实现 writeJsonAtomic 并验证崩溃路径
B|cmd
B|checklist
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|句柄必须 close，否则进程不退出
B|card
B|glossary
B|summary
"""

O[25] = """
H2|验收点是能发布、能全局调用
B|lead
B|table0
B|checklist
H2|目录与入口怎么分层
H3|bin 只管 argv 与退出码
B|sec0
H3|错误与退出码
B|sec1
B|blueprint
H2|参数错误与运行时错误分开
B|compare
B|code
B|linebyline
B|output
B|faq
H2|大文件不能整体载入内存
B|principle
B|flow
B|timeline
B|table2
H2|报告写入要崩溃安全
B|pitfalls
B|callout_warn
B|steps
H2|跑完 dry-run 与 npm link
B|cmd
B|sequence
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|这个 CLI 是后面六个里程碑的入口
B|card
B|glossary
B|summary
"""

O[26] = """
H2|把事件循环画成圈不足以解释输出顺序
B|lead
B|code
B|linebyline
B|output
H2|六个阶段各取出什么回调
B|table0
H3|poll 是唯一可能停下来的地方
B|sec0
H3|一次 tick 的边界
B|sec1
B|compare
H2|一次 tick 从哪里开始、在哪里结束
B|sequence
B|timeline
B|blueprint
B|principle
H2|顶层调用与 IO 回调里的顺序不一样
B|diagram
B|faq
B|table2
B|callout_warn
H2|长回调为什么会推迟所有阶段
B|pitfalls
B|steps
B|cmd
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|阶段顺序是后面所有异步题的坐标
B|card
B|glossary
B|summary
"""

O[27] = """
H2|nextTick 比 Promise 还要早
B|lead
B|code
B|linebyline
B|output
B|table0
H2|两个队列、两个优先级
H3|nextTickQueue 先被排空
B|sec0
H3|微任务在同一轮里继续追加
B|sec1
B|compare
H2|饥饿：循环永远前进不到 poll
B|principle
B|sequence
B|timeline
B|faq
H2|递归微任务为什么让服务无响应
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|用 setImmediate 把长任务切批
B|cmd
B|lab
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|优先级越高，越要给它设边界
B|card
B|glossary
B|summary
"""

O[28] = """
H2|setTimeout(0) 不是零毫秒
B|lead
B|code
B|linebyline
B|output
H2|三种定时器分属不同阶段
B|table0
H3|延迟只是最早检查时间
B|sec0
H3|清理、unref 与超时控制
B|sec1
B|compare
H2|递归 setTimeout 按实际结束时间排下一次
B|principle
B|flow
B|timeline
B|faq
H2|unref 与 clear 不是一回事
B|blueprint
B|table2
B|callout_warn
B|pitfalls
H2|给定时任务加取消信号
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|定时任务不能当精确节流用
B|card
B|summary
"""

O[29] = """
H2|单线程不等于单核
B|lead
B|code
B|linebyline
B|output
H2|哪些 API 会提交到线程池
B|table0
H3|哪些 API 会占线程池
B|sec0
H3|池大小与排队
B|sec1
B|compare
H2|池解决响应性，不解决算力上限
B|principle
B|blueprint
B|sequence
B|faq
H2|池打满常被误判成网络故障
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|用三组 UV_THREADPOOL_SIZE 做对比实验
B|cmd
B|steps
B|checklist
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|把阻塞型任务挪出主线程只是第一步
B|card
B|glossary
B|summary
"""

O[30] = """
H2|race 超时之后原任务还在跑吗
B|lead
B|code
B|linebyline
B|output
H2|thenable 的展开规则
B|sec0
B|table0
H3|thenable 永不 settle 时怎么兜底
B|compare
H2|四种组合器的失败语义
B|principle
B|sequence
B|blueprint
B|faq
H2|unhandledRejection 在轮次末尾才判定
B|table2
B|diagram
B|callout_warn
B|pitfalls
H2|取消必须靠 AbortSignal 协作
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|Promise 没有内建取消，只有协作式协议
B|card
B|glossary
B|summary
"""
