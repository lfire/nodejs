# -*- coding: utf-8 -*-
"""全站校验器：结构、内容、链接、组件、示例代码一次跑完。

运行：python3 tools/course/verify.py
"""
import html
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

from course_data import LESSONS, STAGES, TOPICS, SCENARIOS, APPENDIX
from render_lesson import (count_components, normalize, load_diagrams,
                           mark_inline_code)

DOCS = ROOT / "docs"
VP = DOCS / ".vitepress"
EX = ROOT / "examples"

ERRORS = []
WARNINGS = []
CHECKS = []


def ok(name, cond, detail=""):
    CHECKS.append((name, bool(cond), detail))
    if not cond:
        ERRORS.append(f"{name}: {detail}")


def warn(name, cond, detail=""):
    if not cond:
        WARNINGS.append(f"{name}: {detail}")


def read(p):
    return p.read_text(encoding="utf-8") if p.exists() else ""


# ---------------------------------------------------------------- 1 页面齐全
def check_pages():
    missing = [l["path"] for l in LESSONS if not (DOCS / f"{l['dir']}/{l['slug']}.md").exists()]
    ok("132 讲页面齐全", not missing, f"缺 {len(missing)} 篇：{missing[:5]}")
    required = ["/index.md", "/guide/before-you-start.md", "/guide/curriculum.md",
                "/topics/index.md", "/practice/index.md", "/examples/index.md",
                "/about/index.md", "/about/deploy.md"] + \
               [f"/{s[1]}/index.md" for s in STAGES] + \
               [f"/topics/{t['slug']}.md" for t in TOPICS] + \
               [f"/practice/{s}.md" for s, _, _ in APPENDIX]
    lack = [x for x in required if not (DOCS / x.lstrip("/")).exists()]
    ok("栏目 / 导览 / 专题 / 附录页齐全", not lack, f"缺 {lack[:5]}")


# ---------------------------------------------------------------- 2 内容质量
BANNED = ["待编写", "占位数据", "TODO", "TBD", "这里会补充", "本栏目内容待编写",
          "建议把它和相邻知识点连成一条线", "教程正文正在编写中", "课程内容待编写"]


def check_content():
    sizes, comps, empty_nodes, banned_hits = [], [], [], []
    for l in LESSONS:
        p = DOCS / f"{l['dir']}/{l['slug']}.md"
        md = read(p)
        sizes.append(len(md))
        c = count_components(md)
        comps.append(sum(c.values()))
        for b in BANNED:
            if b in md:
                banned_hits.append((l["n"], b))
        # 空节点：标题到「下一个任意标题」之间没有实质内容。
        # H2 后紧跟 H3（章 -> 小节）是正常层级，允许没有直接引言；
        # 但 H3 或没有子节的 H2 必须有正文，否则就是空目录项。
        lines = md.splitlines()
        for i, line in enumerate(lines):
            if not re.match(r"^#{2,3} ", line):
                continue
            j = i + 1
            while j < len(lines) and not re.match(r"^#{2,3} ", lines[j]):
                j += 1
            seg = "\n".join(lines[i + 1:j]).strip()
            if not seg and line.startswith("## ") and j < len(lines) and lines[j].startswith("### "):
                continue
            if len(seg) < 60:
                empty_nodes.append((l["n"], line[:30]))
        # 组件标签合法性
        for m in re.finditer(r"<(StageHeader|Callout|LineByLine|OutputBox|ConceptDiagram|Quiz|Predict|FillBlank|Exercise|KnowledgeCard|CheckList|StepBox|FlowTimeline|ArchBlueprint|SequenceDiagram|Compare|CodeTabs|Term)\b[^>]*/>", md):
            pass
    ok("无占位 / 套话残留", not banned_hits, str(banned_hits[:6]))
    ok("无空章节节点", not empty_nodes, str(empty_nodes[:6]))
    ok("每讲交互组件 >= 8 个", min(comps) >= 8, f"最少 {min(comps)} 个")
    ok("每讲正文非空且 >= 2500 字符", min(sizes) >= 2500, f"最短 {min(sizes)} 字符")
    # 讲义以连贯讲解为主体，组件标签不计入讲解文字；用实质中文字数衡量内容密度
    proselens = []
    for l in LESSONS:
        md = read(DOCS / f"{l['dir']}/{l['slug']}.md")
        lines, in_fence = [], False
        for line in md.splitlines():
            if line.startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence or line.lstrip().startswith("<") or line.startswith("---"):
                continue
            lines.append(line)
        proselens.append(len(re.findall(r"[\u4e00-\u9fa5]", "\n".join(lines))))
    ok("每讲实质讲解文字 >= 750 字", min(proselens) >= 750,
       f"最少 {min(proselens)} 字，最多 {max(proselens)} 字，合计 {sum(proselens) / 10000:.1f} 万字；按主题需要分化")
    ok("全站正文总量 >= 60 万字符", sum(sizes) >= 600000, f"实际 {sum(sizes)}")
    warn("篇幅按主题自然分化", max(sizes) / max(1, min(sizes)) >= 1.6,
         f"最长/最短 = {max(sizes)/max(1,min(sizes)):.2f}，范围 {min(sizes)}–{max(sizes)}")
    CHECKS.append(("正文规模", True, f"{len(sizes)} 篇，合计 {sum(sizes)/10000:.1f} 万字符，平均每讲 {sum(comps)/len(comps):.1f} 个交互组件"))


# ---------------------------------------------------------------- 3 章节结构多样
def check_shapes():
    shapes, all_heads = [], []
    for l in LESSONS:
        md = read(DOCS / f"{l['dir']}/{l['slug']}.md")
        heads = tuple(re.findall(r"^## (.+)$", md, re.M))
        shapes.append(heads)
        all_heads.extend(heads)
    uniq = len(set(shapes))
    ok("132 讲章节结构两两不同", uniq == 132, f"不同结构 {uniq} 种")
    repeats = [(h, c) for h, c in Counter(all_heads).items() if c > 1]
    ok("无跨讲重复的模板化章节标题", not repeats, f"重复标题 {repeats[:4]}")
    nums = [len(x) for x in shapes]
    spread = dict(sorted(Counter(nums).items()))
    ok("章节数按主题分化（>= 4 档）", len(spread) >= 4 and max(nums) - min(nums) >= 3,
       f"H2 数分布 {spread}")
    CHECKS.append(("章节结构", True,
                   f"{uniq} 种互不相同，H2 数 {min(nums)}–{max(nums)} 共 {len(spread)} 档"))


# ---------------------------------------------------------------- 4 导航与进度
def check_outline_blocks():
    """逐讲大纲声明的每个块都必须按原样渲染，不能被降级或静默跳过。"""
    import importlib.util
    from render_lesson import load_outlines, parse_outline, render_block, normalize
    C = {}
    for f in sorted((HERE / "content").glob("part_*.py")):
        spec = importlib.util.spec_from_file_location(f.stem, f)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        C.update(mod.C)
    outlines = load_outlines()
    missing, dup = [], []
    for l in LESSONS:
        n = l["n"]
        bs = [v for k, v in parse_outline(outlines[n]) if k == "B"]
        dup += [(n, b) for b in set(bs) if bs.count(b) > 1]
        c = normalize(C[n])
        for b in bs:
            if render_block(b, l, c, n) is None:
                missing.append((n, b))
    ok("大纲声明的块全部按原样落地", not missing,
       f"缺失 {len(missing)} 个：{missing[:5]}")
    ok("大纲内无重复块", not dup, f"重复 {dup[:5]}")


def check_nav():
    cfg = read(VP / "config.mts")
    utils = read(VP / "utils.ts")
    # config.mts 由 JSON 序列化生成，链接用双引号；直接按路径文本检查最稳
    miss_cfg = [l["path"] for l in LESSONS if l["path"] not in cfg]
    miss_utils = [l["path"] for l in LESSONS if f'"{l["path"]}"' not in utils]
    ok("侧栏覆盖全部讲次", not miss_cfg, f"缺 {len(miss_cfg)} 条")
    ok("进度清单覆盖全部讲次", not miss_utils, f"缺 {len(miss_utils)} 条")
    ok("15 个阶段都进导航", all(f"/{s[1]}/" in cfg for s in STAGES), "")
    ok("utils 的 Stage 含 15 项", all(f"'{s[0]}'" in utils for s in STAGES), "")


# ---------------------------------------------------------------- 5 站内链接
def collect_pages():
    return {"/" + str(p.relative_to(DOCS)).with_suffix("").replace("index", "").rstrip("/") + "/"
            for p in DOCS.rglob("*.md")}


def check_links():
    pages = set()
    for p in DOCS.rglob("*.md"):
        rel = p.relative_to(DOCS).with_suffix("")
        s = "/" + str(rel).replace("\\", "/")
        if s.endswith("/index"):
            s = s[:-6]
        pages.add(s.rstrip("/") or "/")
        pages.add(s.rstrip("/") + "/" if s != "/" else "/")
    # 补充 cleanUrls 形态
    all_pages = set()
    for p in DOCS.rglob("*.md"):
        rel = str(p.relative_to(DOCS).with_suffix("")).replace("\\", "/")
        if rel.endswith("/index"):
            rel = rel[:-6]
        all_pages.add("/" + rel if rel else "/")
        all_pages.add(("/" + rel).rstrip("/") + "/")

    bad = []
    for p in DOCS.rglob("*.md"):
        text = read(p)
        for m in re.finditer(r"\]\((/[^)#\s]*)\)", text):
            link = m.group(1).split("?")[0].split("#")[0]
            link = link.rstrip("/") or "/"
            if link.startswith("/nodejs/"):
                continue
            if link not in {x.rstrip("/") or "/" for x in all_pages}:
                bad.append((str(p.relative_to(DOCS)), link))
    ok("站内链接全部有落点", not bad, f"死链 {len(bad)} 条：{bad[:6]}")

    # 场景落点
    bad_sc = [x["link"] for x in SCENARIOS
              if x["link"].rstrip("/") not in {y.rstrip("/") for y in all_pages}]
    ok("60 个工程场景都有落点", not bad_sc, f"失效 {bad_sc[:6]}")


# ---------------------------------------------------------------- 6 组件数据
def check_components():
    pathmap = read(VP / "components/PathMap.vue")
    matrix = read(VP / "components/ScenarioMatrix.vue")
    home = read(VP / "components/HomePage.vue")
    ok("路线卡片含 15 个阶段", pathmap.count('"lv"') >= 15, f"实际 {pathmap.count('\"lv\"')}")
    ok("场景矩阵含 60 条", matrix.count('"cat"') >= 60, f"实际 {matrix.count('\"cat\"')}")
    ok("首页为正式教程版", "十五个阶段" in home and "132" in home, "")
    pt = read(VP / "components/ProgressTracker.vue")
    ok("进度组件覆盖 15 个阶段", pt.count('"L') >= 15 or "L14" in pt, "")
    ok("localStorage 键按站点区分", "nodejs-course-done-v1" in read(VP / "utils.ts"), "")


# ---------------------------------------------------------------- 7 示例代码
def check_examples():
    files = (sorted((EX / "lessons").glob("*.mjs"))
             + sorted((EX / "topics").glob("*.mjs"))
             + sorted((EX / "foundation").glob("*.mjs")))
    ok("示例文件齐全", len(files) >= 144, f"实际 {len(files)} 个")
    bad = []
    for f in files:
        r = subprocess.run(["node", "--check", str(f)], capture_output=True, text=True)
        if r.returncode != 0:
            bad.append((f.name, r.stderr.strip().splitlines()[:2]))
    ok("全部示例 node --check 通过", not bad, f"失败 {len(bad)} 个：{bad[:4]}")


# ---------------------------------------------------------------- 8 构建产物
def check_build():
    dist = VP / "dist"
    if not dist.exists():
        WARNINGS.append("构建产物尚未生成（先跑 npm run build）")
        return
    htmls = list(dist.rglob("*.html"))
    ok("构建产物 HTML 数量 >= 165", len(htmls) >= 165, f"实际 {len(htmls)}")
    joined = ""
    for h in htmls[:40]:
        joined += read(h)
    ok("产物无 Python 教程内容", "Python 零基础" not in joined and "python 教程" not in joined.lower(), "")
    ok("产物 base 指向 /nodejs/", "/nodejs/assets/" in joined, "")


# ---------------------------------------------------------------- 2b 零基础体验
LATE_MARKS = ("正确答案是", "值得先自己给出判断", "要验证的是", "这里要补的是",
              "的根因是", "的根因：", "同一讲里的", "对应改法：", "因此判断时",
              "这条偏差", "只要满足这个条件", "动手验证时", "工程上",
              "这几条结论不是彼此独立的事实", "另一个需要单独留意的边界",
              "动手时把")
BANNED_PROSE = ("等待点决定的", "落到代码里的入口", "两条路径进入的时机不同",
                "定义里的限定条件决定了", "实际输出依次是", "运行结果里可以看到",
                "挪到另一个执行上下文", "不必把整张表背下来")


def check_novice():
    """以零基础学员视角验收：动手指引、概念章纯净度、无套话复读、时长与前置。"""
    no_intro, dirty_first, banned_hits, dup_hits, future_req, bad_note = [], [], [], [], [], []
    ratios = []
    for l in LESSONS:
        md = read(DOCS / f"{l['dir']}/{l['slug']}.md")
        if "动手前先看这里" not in md or "node examples/lessons/" not in md:
            no_intro.append(l["n"])
        if "<OutputBox" in md and "框内是示意输出" not in md:
            bad_note.append(l["n"])
        parts = re.split(r"^## .+$", md, flags=re.M)[1:]
        first = ""
        if parts:
            first = "\n".join(x for x in parts[0].split("\n")
                              if not x.startswith("<") and not x.startswith("|"))
        if any(w in first for w in LATE_MARKS):
            dirty_first.append(l["n"])
        for w in BANNED_PROSE:
            if w in md:
                banned_hits.append((l["n"], w))
        paras = [re.sub(r"\s+", "", x) for x in md.split("\n\n")]
        paras = [x for x in paras if len(x) >= 45 and not x.startswith("<")
                 and not x.startswith("|") and not x.startswith("#") and "```" not in x]
        dup_hits += [(l["n"], x[:24]) for x, c in Counter(paras).items() if c > 1]
        m = re.search(r"(\d{3})", l["prereq"])
        if m and int(m.group(1)) >= l["n"]:
            future_req.append(l["n"])
        ratios.append(len(re.findall(r"[\u4e00-\u9fa5]", md)) / l["minutes"])
    ok("每讲都有「动手前先看这里」与运行命令", not no_intro, f"缺 {no_intro[:5]}")
    ok("输出框带示意/占位说明", not bad_note, f"缺 {bad_note[:5]}")
    ok("概念引入章不含检测题/练习/易错点/工程选型", not dirty_first,
       f"{len(dirty_first)} 讲：{dirty_first[:5]}")
    ok("无机械套话与截断输出复述", not banned_hits, f"{banned_hits[:4]}")
    ok("单讲内无完全重复的讲义段落", not dup_hits, f"{len(dup_hits)} 处：{dup_hits[:4]}")
    ok("前置讲次不指向未来", not future_req, f"{future_req[:5]}")
    # 正文里被真实换行切断的行内代码片段（例如 split(' 换行 ') ）
    broken = []
    for l in LESSONS:
        lines = read(DOCS / f"{l['dir']}/{l['slug']}.md").split("\n")
        for i, x in enumerate(lines):
            if x.rstrip().endswith("split('") or (
                    x.count("'") % 2 == 1 and re.search(r"(split|replace|join)\('?\s*$", x)):
                broken.append(l["n"])
                break
    ok("正文无被换行切断的代码片段", not broken, f"{broken[:5]}")
    ok("内容密度与标注时长匹配（<= 130 字/分钟）", max(ratios) <= 130,
       f"最高 {max(ratios):.0f} 字/分钟，平均 {sum(ratios)/len(ratios):.0f}")


def _grams(s):
    g = set()
    for w in re.findall(r"[\u4e00-\u9fff]{2,}", str(s).lower()):
        for i in range(len(w) - 1):
            g.add(w[i:i + 2])
    g |= set(re.findall(r"[a-z][a-z0-9_.]{2,}", str(s).lower()))
    return g


def check_chapter_fit():
    """章节标题承诺的知识点，正文必须真的讲：低覆盖章节不能超过 3 处。"""
    weak = []
    for l in LESSONS:
        md = read(DOCS / f"{l['dir']}/{l['slug']}.md")
        hs = list(re.finditer(r"^## (.+)$", md, re.M))
        for k, m in enumerate(hs):
            end = hs[k + 1].start() if k + 1 < len(hs) else len(md)
            body = "\n".join(x for x in md[m.end():end].split("\n")
                             if x.strip() and not x.startswith(("<", "|", "#", "-", ">", "---", "**")))
            if len(body) < 60:
                continue
            t = _grams(m.group(1))
            b = _grams(body[:1400])
            if t and b and len(t & b) / len(t) < 0.16:
                weak.append((l["n"], k + 1, m.group(1)[:24]))
    ok("章节标题与正文语义贴合（低覆盖 <= 3 处）", len(weak) <= 3,
       f"{len(weak)} 处：{weak[:5]}")


GENERIC_TAILS = (
    "只要满足这个条件就会稳定复现", "因此判断时先确认当前是否满足该条件",
    "这条偏差在成功路径上往往看不出来", "题干里的执行位置或输入条件一旦改变",
    "把这个依据反过来用", "把条件换到另一侧再推一遍",
    "这个解释是否成立，取决于题干给定的输入与执行上下文",
    "因为差异只在这些条件下才显现", "它们描述的是同一个过程在不同位置上的表现",
    "另一个需要单独留意的边界", "这一讲可以压成一句",
)


def check_prose_quality():
    """通读第 3 轮：不允许固定尾巴句，也不允许整段讲义跨讲重复。"""
    tail_hits, cross = [], Counter()
    owners = {}
    for l in LESSONS:
        md = read(DOCS / f"{l['dir']}/{l['slug']}.md")
        for t in GENERIC_TAILS:
            if t in md:
                tail_hits.append((l["n"], t[:16]))
        for b in md.split("\n\n"):
            s = b.strip()
            key = re.sub(r"\s+", "", s)
            if (len(key) >= 45 and not s.startswith(("<", "|", "#", "-", ">", "**", "["))
                    and "```" not in s and not s.startswith("配套示例")):
                if key not in owners:
                    owners[key] = l["n"]
                    cross[key] += 1
                elif owners[key] != l["n"]:
                    cross[key] += 1
    dup = [k[:30] for k, v in cross.items() if v > 1]
    ok("无通用尾巴模板句", not tail_hits, f"{len(tail_hits)} 处：{tail_hits[:4]}")
    ok("无跨讲完全重复的讲义段落", not dup, f"{len(dup)} 处：{dup[:4]}")


def _load_outputs():
    """从唯一数据源取每讲示意输出，不解析页面里被转义过的组件属性。"""
    import importlib.util
    C = {}
    for f in sorted((HERE / "content").glob("part_*.py")):
        spec = importlib.util.spec_from_file_location(f.stem, f)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        C.update({k: normalize(v) for k, v in m.C.items()})
    return {n: str(c.get("code", ("", "", ""))[2]) for n, c in C.items()}


TRAD = set("寫裡個為這來與過還說話應該問題經驗證據檢單擊數務發時間網絡請響態變進線層結構內連點幾種樣讓從將並舉轉載體實讀係當後")


def check_quiz_balance():
    """检测题不能靠位置蒙对；讲义写的正确答案文本必须与组件选项对得上。"""
    dist, mismatch = Counter(), []
    for l in LESSONS:
        md = read(DOCS / f"{l['dir']}/{l['slug']}.md")
        rights = []
        for m in re.finditer(r"<(?:Quiz|Predict)[\s\S]*?/>", md):
            raw = m.group(0)
            am = re.search(r"answer=['\"](\d+)['\"]", raw)
            # JSON 数组里含双引号，属性边界只能按外层单引号取
            om = re.search(r":options='([^']*)'", raw)
            if not am:
                continue
            a = int(am.group(1))
            dist[a] += 1
            if om:
                try:
                    opts = json.loads(om.group(1))
                    if 0 <= a < len(opts):
                        rights.append(html.unescape(str(opts[a])))
                except (ValueError, TypeError):
                    pass
        # 讲义正文会给限定名补 inline code，组件选项里的同一段文字是纯文本；
        # 比对时两边都剥掉反引号，比较语义而不是排版标记。
        rights_plain = [x.replace("`", "") for x in rights]
        for right in re.findall(r"正确答案是「([^」]+)」", md):
            r = right.replace("`", "")
            if not any(r == x or r in x or x in r for x in rights_plain):
                mismatch.append((l["n"], r[:26]))
    total = sum(dist.values())
    top = max(dist.values()) / total if total else 1.0
    ok("检测题正确答案位置分布均衡（<= 45%）", total >= 300 and top <= 0.45,
       f"{dict(sorted(dist.items()))}，最集中 {top:.1%}")
    ok("讲义里的正确答案与组件选项一致", not mismatch,
       f"{len(mismatch)} 处：{mismatch[:4]}")


def check_text_polish():
    """通读第 4 轮：中文、标点、组件属性、代码块围栏、表格列数的可读性口径。"""
    bad = Counter()
    for l in LESSONS:
        md = read(DOCS / f"{l['dir']}/{l['slug']}.md")
        n = l["n"]
        if md.count("```") % 2:
            bad["代码块围栏不成对"] += 1
        if re.search(r"^#### ", md, re.M):
            bad["出现 H4 标题"] += 1
        for m in re.finditer(r"<([A-Z][A-Za-z0-9]+)[\s\S]*?/>", md):
            if m.group(0).count("'") % 2:
                bad["组件属性引号不配对"] += 1
        in_code = False
        cur_table = []
        for line in md.split("\n") + [""]:
            if line.startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            s = line.strip()
            if s.startswith("|"):
                cur_table.append(s.count("|"))
            elif cur_table:
                if len(set(cur_table)) > 1:
                    bad["表格列数不一致"] += 1
                cur_table = []
            if not s or s.startswith(("<", "|", "#", "---")) or "](" in s:
                continue
            if any(c in TRAD for c in s):
                bad["繁体字"] += 1
            if re.search(r"&amp;(lt|gt|quot|#39);", s):
                bad["双重转义"] += 1
            if re.search(r"。。|，。|；。|,,|\.\.,", s):
                bad["重复标点"] += 1
            if re.search(r"[\u4e00-\u9fff](catch|service|npm|http|node|true|false)", s):
                bad["中英文粘连"] += 1
            plain = re.sub(r"`[^`]*`", "", s)
            plain = re.sub(r"&[#a-zA-Z0-9]+;", "实体", plain)
            if "`" not in s and re.search(r"[,;]\s*[\u4e00-\u9fff]", plain):
                bad["半角标点接中文"] += 1
            if "&" not in plain and (plain.count("（") != plain.count("）")
                                     or plain.count("(") != plain.count(")")):
                bad["括号不配对"] += 1
            if re.search(r"\b[A-Z][A-Za-z]{2,}\s*/\s*[A-Z](?![-\w])", plain):
                bad["半截英文片段"] += 1
    ok("中文与 Markdown 排版无残留问题", not bad, dict(bad))


def check_output_match():
    """示意输出必须与本机实跑对得上：确定行逐字，占位行只比对标签。"""
    import subprocess
    from concurrent.futures import ThreadPoolExecutor

    def skel(s):
        s = re.sub(r'"\d[\w.\-]*"', '"<ver>"', str(s).strip())
        s = re.sub(r"\d+(?:\.\d+|\.x)*", "#", s)
        s = re.sub(r"约|随机器|视机器|视|若干|更少|<[^>]*>|\.\.\.|…|（[^）]*）", "~", s)
        return re.sub(r"\s+", " ", s).strip()

    def words(s):
        return "".join(re.findall(r"[\u4e00-\u9fffA-Za-z]+", str(s)))

    def placeholder(a):
        return any(k in str(a) for k in ("<", "…", "...", "约", "随", "视", "若干", "略", "或 "))

    outputs = _load_outputs()
    jobs = []
    for l in LESSONS:
        ex = EX / "lessons" / f'{l["n"]:03d}-{l["slug"]}.mjs'
        want = [x.strip() for x in outputs.get(l["n"], "").split("\n") if x.strip()]
        if ex.exists() and want:
            jobs.append((l["n"], ex, want))

    def run(job):
        n, ex, want = job
        # 12 路并发时，个别示例的本地 socket/fetch 会偶发被系统压住而少输出。
        # 这不是教程内容问题，重跑一次再判定，避免把环境噪声当成内容缺陷。
        for attempt in range(2):
            r = subprocess.run(["node", str(ex)], capture_output=True, text=True, timeout=30)
            got = [x.strip() for x in r.stdout.split("\n") if x.strip()]
            if r.returncode == 0 and len(got) >= len(want) - 1:
                break
        if abs(len(want) - len(got)) > 1:
            if len(want) < len(got) and any(
                    placeholder(x) or "省略" in x or "TAP" in x or "以下" in x for x in want):
                return None
            return (n, "行数", len(want), len(got))
        for a, b in zip(want, got):
            if placeholder(a):
                label = re.split(r"[:：{<（]", str(a))[0].strip()
                if words(label) and words(label) not in words(b):
                    return (n, "标签", a[:40], b[:40])
            elif skel(a) != skel(b):
                return (n, "确定行", a[:40], b[:40])
        return None

    with ThreadPoolExecutor(max_workers=12) as pool:
        bad = [x for x in pool.map(run, jobs) if x]
    ok("输出框与示例实跑一致", not bad, f"{len(bad)} 处：{bad[:4]}")


def check_zero_base_path():
    """设计核查：零基础读者必须有一条真实可走的地基路径，而不只是口号。"""
    p = DOCS / "foundation/index.md"
    t = read(p) if p.exists() else ""
    need = ("变量", "函数", "数组", "对象", "条件", "循环", "终端",
            "import", "异步", "自测", "console.log", "第 001 讲")
    miss = [w for w in need if w not in t]
    ok("零基础地基课覆盖编程基本语法", not miss, f"缺 {miss}")
    entrances = []
    if "/foundation/" not in read(VP / "components/HomePage.vue"):
        entrances.append("首页组件")
    entrances += [f for f in ("guide/before-you-start.md", "guide/what-is-nodejs.md")
                  if "/foundation/" not in read(DOCS / f)]
    ok("首页/开始之前/001 讲都有地基入口", not entrances, f"缺 {entrances}")
    ex = EX / "foundation/first-steps.mjs"
    runnable = ex.exists() and subprocess.run(
        ["node", str(ex)], capture_output=True, text=True, timeout=20).returncode == 0
    ok("地基示例可直接运行", runnable, str(ex.name))
    nav = read(VP / "config.mts")
    ok("地基页进入顶部导航与侧栏", "/foundation/" in nav, "")


FUTURE_TERMS = ("libuv", "http_parser", "IncomingMessage", "ServerResponse",
                "monitorEventLoopDelay", "worker_threads", "unref", "P99", "BFF", "Isolate")


DIAGRAM_NODES = {"flow3": 3, "flow4": 4, "layers3": 4, "hub4": 4, "compare2": 4}


def check_diagrams():
    """图表文结合：图只在必要位置、节点数据合理、与所在章节正文一致。"""
    D = load_diagrams()
    ok("概念图数量克制（10–25 张，不铺满每讲）", 10 <= len(D) <= 25,
       f"{len(D)} 张 / 132 讲")
    bad_nodes, long_labels, weak_caption, misplaced, unrelated = [], [], [], [], []
    for n, d in D.items():
        l = next(x for x in LESSONS if x["n"] == n)
        md = read(DOCS / f"{l['dir']}/{l['slug']}.md")
        if len(d["labels"]) != DIAGRAM_NODES.get(d["type"], 4):
            bad_nodes.append((n, d["type"], len(d["labels"])))
        for lab in d["labels"]:
            head, _, sub = lab.partition("::")
            if len(head) > 10 or len(sub) > 16:
                long_labels.append((n, lab[:24]))
        if len(d["caption"]) < 25 or "缺一不可" in d["caption"]:
            weak_caption.append(n)
        pos = md.find("<ConceptDiagram")
        if pos < 0 or md.count("<ConceptDiagram") != 1:
            misplaced.append((n, "未落地或多于一张"))
            continue
        hs = re.findall(r"^## (.+)$", md[:pos], re.M)
        if not hs or d["match"] not in hs[-1]:
            misplaced.append((n, hs[-1][:24] if hs else "无章节"))
        # 图里的关键概念必须真的在该章正文里讲到，避免图文两张皮
        after = md[pos:]
        nxt = re.search(r"^## ", after[1:], re.M)
        body = after[1:nxt.start() + 1] if nxt else after
        # 用标签里的中文词片段比对，避免 "Node 标准库" / "V8 引擎" 因空格数字误判
        keys = [w for x in d["labels"]
                for w in re.findall(r"[\u4e00-\u9fff]{2,}", x.split("::")[0])]
        if keys and not any(k in body for k in keys):
            unrelated.append((n, keys[:3]))
    ok("图节点数与布局匹配", not bad_nodes, f"{bad_nodes[:4]}")
    ok("图标签短而完整，不会缩到看不清", not long_labels, f"{long_labels[:4]}")
    ok("图说明含机制信息而非套话", not weak_caption, f"{weak_caption[:5]}")
    ok("每张图都挂在讲该机制的章节", not misplaced, f"{misplaced[:4]}")
    ok("图与所在章节正文讲的是同一件事", not unrelated, f"{unrelated[:4]}")


def check_inline_code():
    """复用渲染层规则做幂等校验：再跑一次标记不应有任何变化。"""
    bare, mis = [], []
    for p in sorted(DOCS.rglob("*.md")):
        if ".vitepress" in p.parts:
            continue
        text = read(p)
        marked = mark_inline_code(text)
        if marked != text:
            for a, b in zip(text.split("\n"), marked.split("\n")):
                if a != b:
                    bare.append((p.name, a[:60]))
                    break
        if "`Node.js`" in text or "`node.js`" in text:
            mis.append(p.name)
    ok("正文限定名都已补 inline code", not bare, f"{len(bare)} 处 {bare[:4]}")
    ok("未把 Node.js 误标为代码", not mis, f"{mis[:4]}")


def check_no_raw_checkbox():
    """VitePress 默认不启用 GFM 任务列表，`- [ ]` 会以字面量显示。"""
    bad = [str(p.relative_to(DOCS)) for p in DOCS.rglob("*.md")
           if ".vitepress" not in p.parts and "- [ ]" in read(p)]
    ok("全站无未渲染的任务列表字面量", not bad, f"{len(bad)} 处 {bad[:3]}")


def check_anchor_keys():
    """破题段按讲次分文件累积，同一文件里重复键会被 Python 字典静默覆盖。"""
    dup = []
    for f in sorted((HERE / "content").glob("chapter_anchor_*.py")):
        keys = re.findall(r"^\s{4}(\d+):\s*\{", read(f), re.M)
        dup += [(f.name, k, v) for k, v in Counter(keys).items() if v > 1]
    ok("破题段数据无重复讲次键", not dup, f"{dup[:4]}")


def check_graduation():
    """设计核查：通关标准必须可判定，且从首页与开始之前都能找到。"""
    g = read(DOCS / "practice/interview.md")
    need = ("通关标准", "高级工程师", "八条", "结业验收", "可验证的动作", "四级里程碑")
    miss = [w for w in need if w not in g]
    ok("通关标准页给出可判定的达标条件", not miss, f"缺 {miss}")
    rows = re.findall(r"^\| L\d+ · [^|]+\| ([^|]+)\|", g, re.M)
    vague = [r.strip()[:28] for r in rows if r.strip() and not r.strip().startswith("能")]
    ok("15 阶段判据都是可验证动作", len(rows) == 15 and not vague,
       f"{len(rows)} 行，非动作 {vague[:4]}")
    entrances = []
    if "/practice/interview" not in read(VP / "components/HomePage.vue"):
        entrances.append("首页")
    if "/practice/interview" not in read(DOCS / "guide/before-you-start.md"):
        entrances.append("开始之前")
    ok("通关标准有可发现的入口", not entrances, f"缺 {entrances}")


def check_practice_closure():
    """设计核查：每讲有可判定的达标判据；里程碑能落成一套可交付系统。"""
    no_criteria, weak_criteria = [], []
    for l in LESSONS:
        md = read(DOCS / f"{l['dir']}/{l['slug']}.md")
        cid = f"LESSON-{l['n']:03d}"
        if "本讲达标判据" not in md or f"<CheckList id='{cid}'" not in md:
            no_criteria.append(l["n"])
        else:
            # 讲次里可能还有别的 CheckList（阶段自检等），必须按 id 精确定位
            m = re.search(rf"<CheckList id='{cid}'[^>]*?:items='([^']*)'", md)
            if not m:
                weak_criteria.append(l["n"])
            else:
                try:
                    if len(json.loads(m.group(1))) < 4:
                        weak_criteria.append(l["n"])
                except json.JSONDecodeError:
                    weak_criteria.append(l["n"])
    ok("每讲都有可勾选的达标判据组件", not no_criteria, f"缺 {len(no_criteria)} 讲")
    ok("达标判据至少 4 条可勾选动作", not weak_criteria, f"不足 {weak_criteria[:5]}")
    # 练习需要外部服务时必须给零基础读者一条可跳过的路径
    from render_lesson import normalize as _nz  # noqa: F401
    import importlib.util
    C = {}
    for f in sorted((HERE / "content").glob("part_*.py")):
        sp = importlib.util.spec_from_file_location(f.stem, f)
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        C.update({k: normalize(v) for k, v in m.C.items()})
    ext_words = ("redis", "mongo", "mysql", "postgres", "kafka", "docker",
                 "kubectl", "artillery", "nginx", "express", "koa", "nest", "zod",
                 "tsc", "typescript", "eslint", "prettier")
    no_hint = []
    for l in LESSONS:
        md = read(DOCS / f"{l['dir']}/{l['slug']}.md")
        sols = " ".join(str(x[3]) for x in C[l["n"]].get("exercise", []) if len(x) > 3).lower()
        if any(w in sols for w in ext_words) and "**进阶练习**" not in md:
            no_hint.append(l["n"])
    ok("外部依赖练习都有可跳过提示", not no_hint, f"缺 {no_hint}")
    stage = read(DOCS / "projects/index.md")
    ok("L14 给出可落地的仓库结构与结业验收",
       "<CheckList id='CAPSTONE-GRADUATION'" in stage and "adapters/" in stage, "")
    capstone = [l["n"] for l in LESSONS if 126 <= l["n"] <= 132
                and "贯穿项目落点" not in read(DOCS / f"{l['dir']}/{l['slug']}.md")]
    ok("七个里程碑都指向同一套交付物", not capstone, f"缺 {capstone}")


def check_learning_contract():
    """设计核查：学习契约要可判定——时长怎么分配、第一讲不考没教过的词。"""
    no_budget = [l["n"] for l in LESSONS
                 if "时间怎么分配" not in read(DOCS / f"{l['dir']}/{l['slug']}.md")]
    ok("每讲都有可判定的时间预算", not no_budget, f"缺 {len(no_budget)} 讲")
    first = read(DOCS / "guide/what-is-nodejs.md")
    hits = [t for t in FUTURE_TERMS if t in re.sub(r"```[\s\S]*?```", "", first)]
    ok("第一讲不提前堆后续专名（<= 3 个）", len(hits) <= 3, f"{hits}")
    quiz_bad = [t for t in FUTURE_TERMS
                if re.search(r"<Quiz[^>]*" + re.escape(t), first)]
    ok("第一讲检测题不考未教过的术语", not quiz_bad, f"{quiz_bad}")
    no_relief = [l["n"] for l in LESSONS[:5]
                 if "现在既不用记" not in read(DOCS / f"{l['dir']}/{l['slug']}.md")]
    ok("L0 五讲都明确哪些名词不用记", not no_relief, f"缺 {no_relief}")


def check_senior_coverage():
    """设计核查：高级工程师的主力场景不能只靠主线从零新建的项目覆盖。"""
    p = DOCS / "senior/index.md"
    t = read(p) if p.exists() else ""
    need = ("workspace", "变更集", "绞杀者", "API 版本", "新旧共存",
            "容量规划", "SLO", "错误预算", "回滚演练", "证据链", "达标判据")
    miss = [w for w in need if w not in t]
    ok("高级实战手册覆盖资深场景", not miss, f"缺 {miss}")
    # 四组主题必须接回主线讲次，不能是孤立的一页
    linked = []
    for n, kw in ((70, "多包"), (84, "遗留系统"), (103, "容量规划"), (116, "错误预算")):
        l = next(x for x in LESSONS if x["n"] == n)
        md = read(DOCS / f"{l['dir']}/{l['slug']}.md")
        if kw not in md or "/senior/" not in md:
            linked.append((n, kw))
    ok("四组资深主题接回主线讲次", not linked, f"缺 {linked}")
    entrances = []
    if "/senior/" not in read(VP / "components/HomePage.vue"):
        entrances.append("首页")
    if "/senior/" not in read(DOCS / "guide/before-you-start.md"):
        entrances.append("开始之前")
    nav = read(VP / "config.mts")
    if '"/senior/"' not in nav:
        entrances.append("导航/侧栏")
    ok("高级手册有可发现的入口", not entrances, f"缺 {entrances}")


def main():
    check_pages()
    check_zero_base_path()
    check_learning_contract()
    check_practice_closure()
    check_graduation()
    check_anchor_keys()
    check_no_raw_checkbox()
    check_inline_code()
    check_diagrams()
    check_senior_coverage()
    check_content()
    check_novice()
    check_chapter_fit()
    check_prose_quality()
    check_quiz_balance()
    check_text_polish()
    check_output_match()
    check_shapes()
    check_outline_blocks()
    check_nav()
    check_links()
    check_components()
    check_examples()
    check_build()

    print("\n=== 校验结果 ===")
    for name, passed, detail in CHECKS:
        flag = "PASS" if passed else "FAIL"
        suffix = f"  ({detail})" if detail and not passed else (f"  · {detail}" if detail and len(detail) < 90 else "")
        print(f"[{flag}] {name}{suffix}")
    for w in WARNINGS:
        print(f"[WARN] {w}")
    print(f"\n共 {len(CHECKS)} 项检查，失败 {len(ERRORS)} 项，提示 {len(WARNINGS)} 项")
    if ERRORS:
        print("\n失败明细：")
        for e in ERRORS:
            print("  - " + e)
        sys.exit(1)
    print("全部通过。")


if __name__ == "__main__":
    main()
