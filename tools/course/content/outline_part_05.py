# -*- coding: utf-8 -*-
"""第 041–050 讲逐讲大纲。"""

O = {}

O[41] = """
H2|一次 send 对应一个数据报
B|lead
B|code
B|linebyline
B|output
H2|无连接换来了什么，又放弃了什么
B|table0
H3|数据报边界与无连接
B|sec0
H3|不确认、不重排、不重传
B|sec1
B|compare
H2|可靠性要应用层自己补齐
B|principle
B|sequence
B|blueprint
B|faq
H2|IP 分片会放大丢包率
B|diagram
B|table2
B|callout_warn
B|pitfalls
H2|实现序号、ACK 与超时重传
B|cmd
B|steps
B|checklist
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|QUIC 就是在 UDP 之上补回这一整套
B|card
B|glossary
B|summary
"""

O[42] = """
H2|框架之下是 req 与 res 两条流
B|lead
B|code
B|linebyline
B|output
H2|IncomingMessage 逐块到达
B|table0
H3|headers 先到、body 后到
B|sec0
H3|ServerResponse 的 writeHead 边界
B|sec1
B|compare
H2|Content-Length 与 chunked 的分工
B|principle
B|sequence
B|blueprint
B|faq
H2|SSE 为什么不能 end
B|flow
B|timeline
B|table2
B|callout_warn
B|pitfalls
H2|给原生服务器加上体积上限
B|cmd
B|lab
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|HTTP/2 换了帧，但流模型没变
B|card
B|summary
"""

O[43] = """
H2|压缩也能把流式链路变成内存黑洞
B|lead
B|code
B|linebyline
B|output
H2|zlib 的 Transform 必须进 pipeline
B|sec0
B|table0
H3|Accept-Encoding 与 Vary 要成对
B|compare
H2|BOM 让 JSON.parse 直接失败
B|principle
B|sequence
B|faq
H2|utf8 存任意字节会静默损坏
B|table2
B|diagram2
B|callout_warn
B|pitfalls
H2|严格解码与流式压缩往返
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|同步压缩只适合小片段
B|card
B|glossary
B|summary
"""

O[44] = """
H2|一条日志 ETL 管道的四段职责
B|lead
B|table0
B|blueprint
H2|成帧、过滤、聚合、写出分别管什么
H3|Lines 对齐记录边界
B|sec0
H3|聚合器只留累加状态
B|sec1
B|compare
H2|背压与错误传播由 pipeline 统一
B|code
B|linebyline
B|output
B|principle
B|faq
H2|脏行分流而不是终止整批
B|sequence
B|flow
B|table2
B|callout_warn
B|pitfalls
H2|接 100MB 真实文件测内存曲线
B|cmd
B|lab
B|steps
B|checklist
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|有界与可复现来自四个正交问题被分开
B|card
B|summary
"""

O[45] = """
H2|JS 不是逐行解释，也不是静态编译
B|lead
B|code
B|linebyline
B|output
H2|Parser、Ignition、TurboFan 各留下什么
B|table0
H3|字节码兼顾启动与反馈收集
B|sec0
H3|热点函数依据反馈做推测优化
B|sec1
B|compare
H2|deopt 是保护机制，不是 bug
B|principle
B|blueprint
B|sequence
B|faq
H2|类型反馈失效的典型写法
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|读 --trace-opt 日志定位去优化
B|cmd
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|优化是持续维护的假设
B|card
B|glossary
B|summary
"""

O[46] = """
H2|动态对象在 V8 里尽量像结构体
B|lead
B|code
B|linebyline
B|output
H2|隐藏类按属性添加顺序建立转换链
B|sec0
B|table0
H3|赋值顺序不同就是两个 Map
B|compare
H2|内联缓存从单态到超多态
B|principle
B|sequence
B|blueprint
B|faq
H2|delete 让对象退化为字典模式
B|diagram
B|table2
B|callout_warn
B|pitfalls
H2|对比形状稳定与交错两种热点函数
B|cmd
B|lab
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|热路径先归一化结构再谈微优化
B|card
B|summary
"""

O[47] = """
H2|内存不回落不等于泄漏
B|lead
B|code
B|linebyline
B|output
H2|新生代 Scavenge 与老生代标记整理
B|table0
H3|复制成本与存活量成正比
B|sec0
H3|为什么内存不回落
B|sec1
B|compare
H2|rss 里不只有 V8 堆
B|principle
B|blueprint
B|sequence
B|faq
H2|heap_size_limit 管不到堆外内存
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|画 used_heap_size 与 rss 两条曲线
B|cmd
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|泄漏判据是 GC 后的趋势
B|card
B|glossary
B|summary
"""

O[48] = """
H2|泄漏只是「本该释放的仍然可达」
B|lead
B|code
B|linebyline
B|output
H2|服务端四类高发形态
B|table0
H3|全局缓存与监听器数组
B|sec0
H3|定位路径
B|sec1
B|compare
H2|从 GC root 回追引用链
B|principle
B|blueprint
B|diagram
B|faq
H2|MaxListenersExceededWarning 是早期信号
B|flow
B|table2
B|callout_warn
B|pitfalls
H2|把缓存改成 LRU 并解绑监听
B|cmd
B|lab
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|定位就是找到 retaining path
B|card
B|glossary
B|summary
"""

O[49] = """
H2|一张快照看不出谁是元凶
B|lead
B|code
B|linebyline
B|output
H2|Shallow Size 与 Retained Size 的分工
B|sec0
B|table0
H3|小容器可能持有巨大内存
B|compare
H2|对比视图按新增对象排序
B|principle
B|sequence
B|blueprint
B|faq
H2|沿 retaining path 追到业务可控节点
B|diagram2
B|table2
B|callout_warn
B|pitfalls
H2|前 / 后 / 清理后三张快照的排查流程
B|cmd
B|checklist
B|steps
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|快照留给复现环境，线上用指标与采样
B|card
B|summary
"""

O[50] = """
H2|Node 的六阶段来自 uv_run
B|lead
B|table0
B|blueprint
H2|uv_handle_t 与 uv_req_t 的生命周期
H3|长期资源与一次操作
B|sec0
H3|close 回调为什么单列一阶段
B|sec1
B|compare
H2|socket 用就绪通知，文件用线程池
B|code
B|linebyline
B|output
B|principle
B|faq
H2|poll 超时由谁决定
B|sequence
B|timeline
B|diagram
B|table2
B|callout_warn
H2|把 readFile 的调用链一路画到底
B|cmd
B|steps
B|pitfalls
B|exercise0
B|exercise1
B|predict
B|fill
B|quiz0
B|quiz1
H2|所有前面讲过的现象都能在源码里定位
B|card
B|glossary
B|summary
"""
