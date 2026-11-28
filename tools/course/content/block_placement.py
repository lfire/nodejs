# -*- coding: utf-8 -*-
"""块与章节标题的语义对齐。

前几轮解决了「讲次整体该用哪些块」，但块仍按写大纲时的顺序堆放，
导致「分层视图」出现在「按下标写回保证顺序」这类毫不相关的小节里。

这里逐章核对：每个可选表达块都要挂在标题语义相关的章节下。
  - 当前章节已有语义关联 → 保持原位；
  - 当前章节无关联、但本讲有更贴切的章节 → 移动到该章节；
  - 整讲都找不到与该手段相关的章节 → 移除该块（宁缺毋滥）。
核心教学块与章节引导块不参与重排。
"""

# 每类表达手段适用的章节语义（标题里出现这些词即视为相关）
RULES = {
    # 只认明确表示「架构/职责分层」的复合词，去掉「层 / 路径 / 边界」等泛词
    "blueprint": ["架构", "层次", "分层", "四层", "三层", "每层", "四段", "拓扑",
                  "职责", "组成", "拆解", "拆成", "划分", "三张名片", "地图",
                  "总览", "体系", "结构", "分层视图", "三层结构", "模块边界"],
    # 只认明确的「多方交互 / 请求应答 / 调用链」语义
    "sequence": ["链路", "调用", "交互", "消息传递", "握手", "信号", "时序",
                 "往返", "分发", "应答", "摘流", "推送", "代理", "追踪",
                 "跨进程", "跨服务", "协议帧", "调用链", "请求应答", "启动链路"],
    "diagram": ["概念", "关系", "结构", "模型", "对照", "引用链", "状态", "形状",
                "分界", "组成", "地图", "辨析", "三层", "四层"],
    "diagram2": ["概念", "关系", "结构", "对照", "引用链", "状态", "视角", "辨析",
                 "模型", "另一种"],
    "flow": ["流程", "步骤", "阶段", "顺序", "路径", "生命周期", "闭环", "递进",
             "迁移", "发布", "复盘", "链路", "管道", "如何", "怎么", "先后"],
    "timeline": ["流程", "步骤", "阶段", "顺序", "路径", "生命周期", "闭环", "递进",
                 "迁移", "发布", "复盘", "时间", "先后", "阶段顺序"],
    "lab": ["状态", "逐步", "执行", "演示", "代码", "实验", "验证", "实现", "跑一遍"],
    "compare": ["对照", "两种", "写法", "差异", "取舍", "对比", "分界", "边界",
                "不同", "对照", "分野", "取舍"],
    "faq": ["问题", "为什么", "辨析", "常见", "困惑", "误区", "什么", "边界"],
    "glossary": ["术语", "概念", "定义", "词汇", "分界", "辨析", "三层", "四层"],
    "term": ["术语", "概念", "定义", "词汇", "分界"],
    "cmd": ["命令", "复现", "运行", "本机", "验证", "实践", "实现", "落地", "跑"],
    "steps": ["排查", "步骤", "顺序", "检查", "定位", "防线", "修复", "验证"],
    "checklist": ["自检", "清单", "验收", "检查", "交付", "上线", "落地"],
    "callout_note": ["边界", "适用", "范围", "注意", "取舍", "局限"],
    "callout_warn": ["当心", "风险", "误", "坑", "错", "注意", "越界"],
    "table2": ["错因", "速查", "排查", "常见", "坑", "误", "错"],
}

# 只有「图形 / 结构 / 实验台」这类强语义表达块需要按章节标题对齐。
# 对照、FAQ、速查表、命令、清单等文字块在任何章节都能自然承接，保持原位，
# 避免为了「不相关」而把讲义内容削薄。
PLACEABLE = {"blueprint", "sequence", "diagram", "diagram2", "flow", "timeline", "lab"}


# 命中这些短语时，即便含相关词也判定为不相关（避免「四层超时」「分层测试」之类误吸）
EXCLUDE = {
    "blueprint": ["分层测试", "逐层对齐", "超时预算", "路径遍历", "数据路径",
                  "降级路径", "隐式状态", "唯一索引", "热路径",
                  "验证你建立了地图", "演进路径比最终架构图"],
    "sequence": ["响应头", "契约测试", "唯一约束", "自报", "死信", "id 轮换",
                 "约束兜底", "能处理任意请求", "资源追踪有开销"],
}


def _score(title, block):
    if any(x in title for x in EXCLUDE.get(block, ())):
        return 0
    words = RULES.get(block, ())
    return sum(1 for w in words if w in title)


def _refill_intro(flat):
    """重排/移除后补回空壳标题的专属引导，编号独立避免与已有 intro 冲突。"""
    final, k = [], 0
    for idx, line in enumerate(flat):
        final.append(line)
        if line.startswith(("H2|", "H3|")):
            nxt = flat[idx + 1] if idx + 1 < len(flat) else ""
            if nxt.startswith(("H2|", "H3|")):
                final.append(f"B|intro_p{k}")
                k += 1
    return final


def apply_placement(outlines):
    out = {}
    for n, text in outlines.items():
        lines = [l.strip() for l in str(text).strip().splitlines() if l.strip()]

        # 拆成章节：每章记录标题行、块行，以及该章所有标题文本（H2 + 其下 H3）
        chapters, cur = [], None
        for line in lines:
            if line.startswith("H2|"):
                cur = {"head": line, "subs": [], "blocks": []}
                chapters.append(cur)
            elif cur is None:
                continue
            elif line.startswith("H3|"):
                cur["subs"].append(line)
                cur["blocks"].append(line)
            elif line.startswith("B|"):
                cur["blocks"].append(line)
        if not chapters:
            out[n] = "\n".join(lines)
            continue

        # 章节语义 = H2 标题 + 该章所有 H3 标题
        def chapter_titles(ch):
            return [ch["head"][3:]] + [s[3:] for s in ch["subs"]]

        flat_titles = [" ".join(chapter_titles(ch)) for ch in chapters]

        # 先把所有可安置块从原章节抽出，记录它原本所在章节
        moving = []
        for ci, ch in enumerate(chapters):
            kept = []
            last_title = ch["head"][3:]      # 块实际紧跟的那个小节标题
            for line in ch["blocks"]:
                if line.startswith("H3|"):
                    last_title = line[3:]
                    kept.append(line)
                    continue
                b = line[2:]
                if b in PLACEABLE:
                    moving.append((b, ci, last_title))
                else:
                    kept.append(line)
            ch["blocks"] = kept

        # 逐个重新安置
        dropped = []
        for b, origin, origin_titles in moving:
            cur_score = _score(origin_titles, b)
            if cur_score > 0:
                chapters[origin]["blocks"].append("B|" + b)
                continue
            scores = [_score(t, b) for t in flat_titles]
            best = max(scores) if scores else 0
            if best <= 0:
                dropped.append(b)
                continue
            target = scores.index(best)
            # 在目标章节内部再挑最贴切的小节，把块紧跟在该标题之后
            body = chapters[target]["blocks"]
            candidates = [(-1, chapters[target]["head"][3:])]
            for i, x in enumerate(body):
                if x.startswith("H3|"):
                    candidates.append((i, x[3:]))
            best_i = max(candidates, key=lambda t: (_score(t[1], b), -t[0]))[0]
            body.insert(best_i + 1 if best_i >= 0 else 0, "B|" + b)

        # 保证每章至少有一个块；若整章被抽空，用本讲内容补一段引导
        flat = []
        for ci, ch in enumerate(chapters):
            flat.append(ch["head"])
            body = ch["blocks"]
            if not any(x.startswith("B|") for x in body):
                flat.append(f"B|intro_p{900 + ci}")
            flat.extend(body)

        out[n] = "\n".join(_refill_intro(flat))
    return out
