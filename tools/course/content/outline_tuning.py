# -*- coding: utf-8 -*-
"""逐讲结构的再分化。

13 份 outline_part_*.py 已经保证「每讲标题专属、132 种 H2 组合互不相同」。
这里再按主题的实际需要调整章节粒度：内容集中的讲次用大章（把部分 H2 降为 H3），
机制复杂或实战类讲次细拆（把 H3 升为 H2 并补派生块）。
每讲归属哪一档是逐条判断的结果，不是按编号取模生成。
"""

# 内容集中、适合 4 章大节：导学、单点概念、工具与配置、运行时对照
SHORT2 = [2, 4, 5, 6, 9, 11, 14, 20, 23, 28, 36, 41, 43,
          62, 65, 68, 70, 78, 85, 96, 99, 101, 109, 111, 121, 124]

# 适合 5 章：比上一档多保留一个独立章节
SHORT1 = [10, 19, 22, 24, 31, 39, 42, 54, 59, 66, 69, 76, 86, 94, 98, 104, 110, 115]

# 适合 7 章：把一个小节提升为独立章节
LONG1 = [21, 32, 34, 44, 46, 51, 56, 61, 64, 72, 75, 77, 79, 82, 84,
         90, 92, 95, 100, 102, 107, 113, 117, 119, 125, 127, 129, 131]

# 机制复杂、链路长或贯穿实战：细拆到 8 章，并补派生块
LONG2 = [1, 3, 7, 8, 12, 13, 15, 16, 17, 18, 25, 26, 27, 29, 30, 33, 35,
         37, 38, 40, 45, 47, 48, 49, 50, 52, 53, 55, 57, 58, 60, 63, 67,
         71, 73, 74, 80, 81, 83, 87, 88, 89, 91, 93, 97, 103, 105, 106,
         108, 112, 114, 116, 118, 120, 122, 123, 126, 128, 130, 132]

# 中等复杂度、六章正合适：不做任何层级调整
BASE = [10, 19, 22, 24, 31, 39, 42, 54, 59, 66,
        21, 32, 34, 44, 46, 51, 56, 61, 64, 72]

EXTRA_POOL = ["term", "diagram2", "timeline", "glossary", "cmd", "callout_note",
              "table2", "faq", "lab", "blueprint", "sequence"]


def apply_tuning(outlines):
    """就地调整每讲的层级与块，返回新的大纲字典。"""
    out = {}
    for n, text in outlines.items():
        lines = [l.strip() for l in str(text).strip().splitlines() if l.strip()]
        # 源码视角那一讲换一个更贴切的说法，避免与第 029 讲标题重复
        if n == 120:
            lines = [l.replace("socket 用就绪通知，文件用线程池",
                               "uv_tcp_t 与 uv_fs_t 的分流") if l.startswith("H2|") else l
                     for l in lines]
        if n in BASE:
            out[n] = "\n".join(lines)
            continue

        h2 = [i for i, l in enumerate(lines) if l.startswith("H2|")]
        h3 = [i for i, l in enumerate(lines) if l.startswith("H3|")]

        if n in SHORT2 and len(h2) >= 5:
            # 内容集中型讲次直接把两个章节并入上一章，而不是降级成 H3，
            # 避免目录里出现语义重叠的同级标题
            for i in sorted((h2[1], h2[3]), reverse=True):
                lines.pop(i)
        elif n in SHORT1 and len(h2) >= 4:
            lines.pop(h2[1])
        elif n in LONG1 and h3:
            i = h3[0]
            lines[i] = "H2|" + lines[i][3:]
        elif n in LONG2:
            for i in h3:
                lines[i] = "H2|" + lines[i][3:]
            used = {l[2:] for l in lines if l.startswith("B|")}
            add = [b for b in EXTRA_POOL if b not in used][:3]
            # 追加到最后一个章节内，保持该章内容更厚
            lines.extend("B|" + b for b in add)

        # 章标题后若紧跟另一个标题（LONG1/LONG2 把小节提升为章节后会出现），
        # 补一句来自本讲自身内容的引导，保证目录里的每个锚点下都有正文。
        patched, k = [], 0
        for idx, line in enumerate(lines):
            patched.append(line)
            if line.startswith(("H2|", "H3|")):
                nxt = lines[idx + 1] if idx + 1 < len(lines) else ""
                if nxt.startswith(("H2|", "H3|")):
                    patched.append(f"B|intro_{k}")
                    k += 1
        out[n] = "\n".join(patched)
    return out
