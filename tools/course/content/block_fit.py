# -*- coding: utf-8 -*-
"""逐讲「教学目标 → 表达手段」的选配表。

上一轮只让章节标题专属，块却仍按一套固定清单铺满每讲，导致 96% 的讲次
都出现「分层视图」、92% 出现「调用时序」——与主题并不相干。

这里从上到下重新判断：先看这一讲要教会什么，再决定用什么表达它。

  时序图 sequence 只用于「多方交互 / 请求-响应 / 消息传递 / 握手 / 信号流」；
  分层视图 blueprint 只用于「系统层次 / 架构分层 / 组件职责划分」；
  流程时间线 flow/timeline 用于「有先后阶段的机制或流程」；
  概念图 diagram 用于「概念关系与结构」；
  实验台 lab 用于「需要逐步观察状态变化」；
  对照 compare 用于「两种写法、两种模型、安全与不安全写法」；
  清单/步骤/命令 checklist/steps/cmd 用于「可执行的工程动作」；
  FAQ / 术语表 / 错因速查 faq/glossary/table2 用于「辨析与速查型」内容。

每讲一行：(该讲教学性质, 这一讲真正需要的可选块)。
核心教学块（讲解、代码、逐行、输出、表格、原理、易错、测验、练习、速记、
章节引导）是任何一讲都需要的，不参与裁剪。
"""

# 132 讲逐条判断
FIT = {
    # L0 导学：建立地图，重点是「是什么」「怎么走」，不需要时序与代码实验台
    1: ("概念辨析 + 一次请求链路", "sequence blueprint diagram compare faq cmd"),
    2: ("工具与环境配置", "compare cmd checklist steps callout_note"),
    3: ("启动链路与执行阶段", "sequence blueprint flow timeline faq"),
    4: ("工具链与门禁", "compare cmd checklist steps table2"),
    5: ("课程地图与递进关系", "blueprint diagram flow timeline table2"),

    # L1 语言地基：语义辨析，靠代码、对照、表格、术语，不靠架构图
    6: ("语言/宿主/引擎三层职责", "blueprint diagram compare faq term"),
    7: ("词法环境与可达性", "diagram diagram2 compare faq table2 term"),
    8: ("绑定规则与原型链", "diagram compare faq glossary"),
    9: ("类型转换与真值", "compare table2 faq callout_warn term"),
    10: ("属性描述符与内部方法", "diagram compare faq table2 term"),
    11: ("迭代协议与惰性管道", "flow timeline compare faq"),
    12: ("Promise 状态机与调度", "sequence timeline diagram2 compare table2"),
    13: ("并发组合与错误边界", "flow timeline compare faq cmd"),
    14: ("错误链与异步栈", "diagram2 compare faq table2 steps"),
    15: ("手写 Promise 综合验收", "lab compare faq table2 steps checklist"),

    # L2 运行时与模块：加载过程与职责分层，时序图只给加载/启动类主题
    16: ("Node 四层架构", "blueprint diagram sequence faq table2"),
    17: ("require 六步加载", "sequence flow timeline compare table2"),
    18: ("ESM 三阶段求值", "flow timeline compare faq term"),
    19: ("exports 边界与条件导出", "compare table2 faq callout_warn cmd"),
    20: ("配置字段与发布清单", "compare cmd checklist steps table2"),
    21: ("依赖树与锁文件", "diagram compare faq table2 cmd"),
    22: ("scripts 与 bin 生命周期", "compare cmd steps checklist table2"),
    23: ("字节、编码与内存视图", "compare faq table2 callout_warn term"),
    24: ("文件写入与监听", "flow timeline compare faq steps"),
    25: ("CLI 包综合交付", "blueprint cmd lab checklist steps compare"),

    # L3 事件循环与异步：机制流程，重点是阶段顺序，不是架构层次
    26: ("六阶段与一次 tick", "flow timeline diagram faq table2 lab"),
    27: ("两个队列与饥饿", "timeline lab diagram2 faq table2"),
    28: ("定时器语义与漂移", "flow timeline compare faq cmd"),
    29: ("线程池与阻塞分层", "blueprint flow timeline faq table2"),
    30: ("组合器失败语义", "compare table2 faq callout_warn term"),
    31: ("跨栈错误传播", "sequence diagram2 compare faq steps"),
    32: ("请求级上下文透传", "sequence flow faq table2 term"),
    33: ("并发上限与退避", "flow timeline lab compare table2"),
    34: ("协作式取消信号", "sequence timeline compare faq cmd"),
    35: ("任务调度器综合", "blueprint flow lab checklist steps table2"),

    # L4 流与网络 IO：数据流动用流程/时间线，协议交互才用时序
    36: ("四种流与状态机", "diagram compare faq table2 term"),
    37: ("背压传播", "flow timeline diagram compare table2"),
    38: ("Transform 与对象模式", "flow lab diagram2 compare table2"),
    39: ("大文件与恒定内存", "flow timeline cmd checklist table2"),
    40: ("TCP 成帧与半包", "sequence lab diagram2 compare table2"),
    41: ("UDP 数据报往返", "sequence flow compare faq table2"),
    42: ("HTTP 请求响应流", "sequence compare faq table2 cmd"),
    43: ("压缩与字符集", "compare table2 faq callout_warn cmd"),
    44: ("可背压 ETL 综合", "blueprint flow lab checklist steps table2"),

    # L5 V8 / 内存 / libuv：层次与阶段，重点在「为什么」
    45: ("V8 编译流水线", "blueprint flow timeline compare table2"),
    46: ("隐藏类与内联缓存", "diagram2 diagram compare faq lab"),
    47: ("分代 GC", "flow timeline diagram2 compare table2"),
    48: ("泄漏形态与引用链", "diagram diagram2 compare faq steps"),
    49: ("堆快照对比", "steps checklist cmd compare table2"),
    50: ("uv_run 六阶段", "blueprint flow timeline diagram table2"),
    51: ("句柄生命周期", "sequence flow timeline faq cmd"),
    52: ("插件 ABI 与沙箱边界", "blueprint compare faq table2 term"),
    53: ("泄漏定位综合", "steps checklist cmd lab compare"),

    # L6 多进程：进程间交互是这一阶段的主线，时序图用得最多
    54: ("子进程与 stdio", "sequence compare faq table2 cmd"),
    55: ("cluster 句柄分发", "sequence blueprint flow compare table2"),
    56: ("worker 消息传递", "sequence lab compare faq cmd"),
    57: ("共享内存与原子操作", "lab timeline compare faq table2"),
    58: ("IPC 请求应答协议", "sequence flow compare faq steps"),
    59: ("守护与重启限频", "steps checklist cmd compare table2"),
    60: ("优雅退出信号流", "sequence timeline checklist steps compare"),
    61: ("多进程调度器综合", "blueprint lab checklist steps table2"),

    # L7 工程化：门禁、配置与可重复动作，不需要时序/概念图
    62: ("项目分层与依赖方向", "blueprint diagram compare faq table2"),
    63: ("TS 配置矩阵", "compare table2 cmd checklist faq"),
    64: ("类型契约设计", "compare lab faq table2 term"),
    65: ("规范与提交前门禁", "checklist steps cmd compare table2"),
    66: ("用例组织与隔离", "cmd lab compare faq table2"),
    67: ("测试替身与注入", "lab compare faq table2 cmd"),
    68: ("覆盖率与变异", "compare table2 steps faq cmd"),
    69: ("基准与回归门禁", "cmd steps compare table2 faq"),
    70: ("版本与发布流程", "checklist steps cmd compare table2"),
    71: ("重构为可发布包综合", "blueprint checklist lab cmd steps"),

    # L8 Web 服务：请求-响应与框架控制流
    72: ("原生路由分发", "sequence compare faq table2 cmd"),
    73: ("请求体边界防护", "sequence steps compare faq cmd"),
    74: ("中间件链顺序", "flow timeline compare faq cmd"),
    75: ("洋葱模型", "flow timeline lab compare faq"),
    76: ("schema 与生命周期", "compare table2 faq cmd term"),
    77: ("模块与依赖注入", "blueprint diagram compare faq lab"),
    78: ("约定式与边缘运行时", "blueprint compare faq table2 term"),
    79: ("资源契约与幂等", "sequence compare table2 faq cmd"),
    80: ("认证授权链路", "sequence lab compare faq steps"),
    81: ("实时推送与断线", "sequence timeline compare faq cmd"),
    82: ("短链服务综合", "blueprint flow lab checklist steps table2"),

    # L9 数据：读写路径与一致性，图只给真正有路径/结构的主题
    83: ("索引与事务边界", "compare table2 steps faq cmd"),
    84: ("ORM 抽象与迁移", "flow timeline compare faq steps"),
    85: ("文档建模", "diagram diagram2 compare faq table2"),
    86: ("数据结构选型", "compare table2 lab faq cmd"),
    87: ("缓存回源与失效", "sequence flow timeline compare table2"),
    88: ("队列投递与重试", "sequence flow timeline compare table2"),
    89: ("幂等与锁", "sequence lab compare faq steps"),
    90: ("边界校验", "compare table2 cmd faq term"),
    91: ("热度榜综合", "blueprint flow timeline lab checklist table2"),

    # L10 安全：防线、攻击路径与可执行检查
    92: ("信任边界与攻击面", "blueprint diagram compare faq table2"),
    93: ("注入与逐项防线", "compare steps faq table2 cmd"),
    94: ("四种机制的职责", "compare table2 checklist steps faq"),
    95: ("越权与授权链路", "sequence compare faq table2 steps"),
    96: ("供应链与凭据", "checklist steps cmd compare table2"),
    97: ("限流与熔断状态机", "flow timeline lab compare table2"),
    98: ("错误分类与降级", "compare table2 steps faq callout_warn"),
    99: ("运行时加固", "checklist cmd table2 compare faq"),
    100: ("安全网关综合", "flow timeline checklist steps table2 lab"),

    # L11 可观测：链路、指标与复盘时间线
    101: ("结构化日志链路", "sequence compare faq table2 cmd"),
    102: ("指标与分位数", "compare table2 cmd faq term"),
    103: ("火焰图与剖析", "steps cmd compare faq table2"),
    104: ("索引建模与生命周期", "blueprint steps compare faq cmd"),
    105: ("错误聚合与指纹", "compare table2 steps faq cmd"),
    106: ("跨服务追踪链路", "sequence blueprint flow compare table2"),
    107: ("探针与摘流时序", "sequence timeline checklist steps table2"),
    108: ("故障复盘时间线", "timeline steps checklist compare cmd"),

    # L12 部署与高可用：拓扑与流程，分层视图在这一阶段最有用
    109: ("资源三层边界", "blueprint compare faq table2 cmd"),
    110: ("反向代理链路", "sequence blueprint compare faq cmd"),
    111: ("TLS 握手与证书链", "sequence timeline compare faq checklist"),
    112: ("四层七层与算法", "blueprint flow compare faq table2"),
    113: ("服务注册与选路", "sequence blueprint flow compare table2"),
    114: ("发布策略与回滚", "flow timeline compare faq checklist"),
    115: ("镜像层与构建缓存", "blueprint cmd checklist steps compare"),
    116: ("K8s 探针与时间契约", "blueprint timeline checklist steps table2"),
    117: ("流水线与制品", "flow timeline cmd checklist steps table2"),
    118: ("七层拓扑与降级", "blueprint flow timeline checklist table2"),

    # L13 源码与架构：层次结构与设计取舍
    119: ("源码三层结构", "blueprint diagram compare faq cmd"),
    120: ("uv_run 阶段函数", "flow timeline blueprint compare table2"),
    121: ("Isolate 与 Context", "blueprint diagram compare faq table2"),
    122: ("优化闭环", "flow timeline steps cmd compare table2"),
    123: ("方案评估与选型", "compare table2 checklist faq term"),
    124: ("运行时能力边界", "blueprint compare table2 faq cmd"),
    125: ("架构文档与取舍", "blueprint checklist compare table2 faq"),

    # L14 贯穿实战：按每个里程碑的产物决定表达手段
    126: ("脚手架交付", "blueprint lab cmd checklist steps table2"),
    127: ("原生服务器基线", "sequence blueprint lab checklist table2"),
    128: ("Express 重构", "blueprint flow checklist compare table2"),
    129: ("持久化与鉴权", "sequence blueprint lab checklist steps"),
    130: ("内容平台数据路径", "blueprint flow sequence timeline lab table2"),
    131: ("三框架迁移对照", "blueprint compare checklist table2 steps"),
    132: ("高可用集群收束", "blueprint flow sequence timeline checklist steps"),
}

# ---- 二次复核 ----------------------------------------------------------
# FIT 首轮把图类块按主题收敛了，但「两种写法对照 / 错因速查 / FAQ」仍铺得过满，
# 而术语卡、术语表又被裁得过狠。下面按每讲实际内容做定点修正：
#   + 用于补回该讲真正需要的表达手段；- 用于移除与主题不相干的补充块。
REFINE = {
    # 术语密集、需要建立概念词汇的讲次：补术语卡与术语表
    1: "+term +glossary", 6: "+term +glossary", 7: "+term +glossary",
    9: "+term +glossary", 10: "+term +glossary", 12: "+term +diagram",
    14: "+term +glossary", 18: "+term +glossary", 23: "+term +glossary",
    26: "+term +glossary", 36: "+term +glossary", 46: "+term +diagram",
    47: "+term +glossary", 48: "+term +glossary", 50: "+term +glossary",
    52: "+term +glossary", 62: "+term +glossary", 76: "+term +glossary",
    78: "+term +glossary", 85: "+diagram +glossary", 90: "+term +glossary",
    92: "+term +glossary", 102: "+term +glossary", 119: "+term +glossary",
    121: "+term +glossary", 123: "+term +glossary", 124: "+term +glossary",
    # 机制 / 流程 / 部署类讲次：不需要「两种写法对照」，把版面让给流程与结构
    3: "-compare -table2 -faq", 5: "-compare -table2 -faq",
    11: "-compare -table2", 26: "-compare -faq", 27: "-compare -table2",
    28: "-compare -faq", 29: "-compare -table2", 33: "-compare -table2",
    37: "-compare -faq", 38: "-compare -table2", 40: "-compare -faq",
    44: "-compare -table2", 45: "-compare -table2", 47: "-compare -faq",
    50: "-compare -table2", 51: "-compare -faq", 55: "-compare -table2",
    60: "-compare -faq", 74: "-compare -table2", 75: "-compare -faq",
    81: "-compare -table2", 87: "-compare -faq", 88: "-compare -table2",
    91: "-compare -faq", 97: "-compare -table2", 100: "-compare -faq",
    106: "-compare -table2", 108: "-compare -faq", 110: "-compare -table2",
    112: "-compare -faq", 114: "-compare -table2", 117: "-compare -faq",
    118: "-compare -table2", 120: "-compare -faq", 122: "-compare -table2",
    126: "-compare -faq", 130: "-compare -table2", 132: "-compare -faq",
    # 配置、门禁、运维类讲次：补一条「适用边界」说明，比 FAQ 更贴题
    2: "+callout_note", 4: "+callout_note", 19: "+callout_note",
    20: "+callout_note", 24: "+callout_note", 49: "+callout_note",
    59: "+callout_note", 63: "+callout_note", 65: "+callout_note",
    70: "+callout_note", 83: "+callout_note", 96: "+callout_note",
    99: "+callout_note", 103: "+callout_note", 105: "+callout_note",
    109: "+callout_note", 115: "+callout_note", 116: "+callout_note",
}


# 可以按教学需要裁剪的块；核心教学块与章节引导块永不裁剪
OPTIONAL = {
    "diagram", "diagram2", "flow", "timeline", "blueprint", "sequence",
    "lab", "compare", "table2", "faq", "glossary", "cmd",
    "callout_warn", "callout_note", "term", "steps", "checklist",
}


def apply_block_fit(outlines):
    """按逐讲 FIT 裁剪可选块，并保证每个章节仍有实质内容。"""
    out = {}
    for n, text in outlines.items():
        lines = [l.strip() for l in str(text).strip().splitlines() if l.strip()]
        if n not in FIT:
            out[n] = "\n".join(lines)
            continue
        nature, keep_str = FIT[n]
        keep = set(keep_str.split())
        for token in REFINE.get(n, "").split():
            op, block = token[0], token[1:]
            if op == "+":
                keep.add(block)
            elif op == "-":
                keep.discard(block)

        # 以 H2 为界分段：段内删除不需要的可选块，但至少保留一个块
        segments, cur = [], None
        for line in lines:
            if line.startswith("H2|"):
                cur = [line]
                segments.append(cur)
            elif cur is not None:
                cur.append(line)
            else:
                segments.append([line])   # 极少数大纲在首个 H2 之前的内容

        patched_segments = []
        for seg in segments:
            kept, dropped = [], []
            for line in seg:
                if line.startswith("B|") and line[2:] in OPTIONAL and line[2:] not in keep:
                    dropped.append(line)
                else:
                    kept.append(line)
            has_block = any(x.startswith("B|") for x in kept)
            if not has_block and dropped:
                # 该章节的全部可选块都被裁掉：保留第一个，避免只剩标题
                first = dropped[0]
                pos = next((i for i, x in enumerate(kept) if x.startswith(("H2|", "H3|"))), len(kept))
                kept.insert(pos + 1, first)
            patched_segments.append(kept)

        flat = [x for seg in patched_segments for x in seg]

        # 裁剪后可能新出现「标题后紧跟标题」，补一句专属引导，编号独立避免冲突
        final, k = [], 0
        for idx, line in enumerate(flat):
            final.append(line)
            if line.startswith(("H2|", "H3|")):
                nxt = flat[idx + 1] if idx + 1 < len(flat) else ""
                if nxt.startswith(("H2|", "H3|")):
                    final.append(f"B|intro_x{k}")
                    k += 1
        out[n] = "\n".join(final)
    return out
