# -*- coding: utf-8 -*-
"""逐讲讲义渲染器：以连贯讲解为主体，交互组件只在有价值处出现。

第七轮重构。学员读到的是「讲义」，不是组件标签流：
1. 不再从标题机械截取生成图/表内容，不再输出「第一层拆解」「对应正文第
   一个精讲小节」这类元描述，不再有硬截断导致的半个英文单词。
2. 内容按认知层次递进：概念铺垫 → 直观示例 → 逐层拆解 → 原理深挖 →
   工程应用 → 易错辨析 → 检测练习 → 收束。
3. 逐讲大纲仍决定章节标题、层级与数量（132 种互不相同）；
   content/lesson_text_*.py 提供该讲专属的分层讲解段落。
4. 全部真实素材按「章节标题语义 + 认知层次」分配到各章，章内按
   现象 → 机制 → 边界 → 工程 → 收束 排序，同一段全篇只出现一次。
"""
import importlib.util as _ilu
import json
import re
from pathlib import Path as _Path

from course_data import STAGES, LESSONS

STAGE_NAME = {s[0]: s[2] for s in STAGES}
CONTENT_DIR = _Path(__file__).resolve().parent / "content"


# ---------------------------------------------------------------- 转义
_ENTITY = re.compile(r"&(?:lt|gt|quot|amp|#39|#\d+);")


def _escape_amp(s):
    """转义裸 &，但保留内容里已有的 HTML 实体，避免 &lt; 变成 &amp;lt;。"""
    parts, last = [], 0
    for m in _ENTITY.finditer(s):
        parts.append(s[last:m.start()].replace("&", "&amp;"))
        parts.append(m.group(0))
        last = m.end()
    parts.append(s[last:].replace("&", "&amp;"))
    return "".join(parts)


def esc(s):
    s = "" if s is None else str(s)
    s = _escape_amp(s).replace("'", "&#39;").replace('"', "&quot;")
    s = s.replace("<", "&lt;").replace(">", "&gt;")
    return s.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "\\n")


def jarr(v):
    raw = json.dumps(v, ensure_ascii=False, separators=(",", ":"))
    return _escape_amp(raw).replace("'", "&#39;")


def md_text(s):
    return ("" if s is None else str(s)).replace("<", "&lt;").replace(">", "&gt;").strip()


def md_cell(s):
    s = ("" if s is None else str(s)).replace("\n", " ").replace("|", "\\|")
    s = s.replace("<", "&lt;").replace(">", "&gt;")
    if s.lstrip().startswith("{") and "`" not in s:
        s = s.replace("{", "&#123;", 1)
    return s.strip()


# ---------------------------------------------------------------- 正文内联代码标记
# 正文里出现 ``http.IncomingMessage`` / ``fs.createReadStream`` / ``node:fs``
# 这类限定名时，若不包反引号就会渲染成普通文字，读者分不清哪些是 API。
# 这里只认「带点号的标识符链」「node: 模块名」「ASCII 函数调用」三种确定形态，
# 单个类名（Readable / Buffer）不标，避免满屏 code 反而难读。
_INLINE_SKIP = {
    "Node.js", "node.js", "e.g", "i.e", "vs", "etc", "a.b", "x.y",
    "github.com", "example.com", "nodejs.org", "localhost", "npmjs.com",
    "docs.qq.com", "work.weixin.qq.com", "git.woa.com", "vuejs.org",
    "chrome://inspect", "127.0.0.1",
}
_INLINE_API = re.compile(
    # 前后都排除圆括号：嵌套调用 resolve(fn(...)) 不应被拆成
    # resolve(`fn(...)`) —— 宁可整体不标，也不能把一段调用截断。
    r"(?<![\w`./@()\-])"
    r"(?:node:[a-z_][\w/.-]*"
    r"|[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)+(?:\(\))?"
    r"|[A-Za-z_$][\w$]*\([^()\n]{0,48}\))"
    r"(?![\w`/)])"
)
# 这些片段原样保留，不能被反引号包裹（组件属性、链接、已有 code、URL）
_INLINE_HOLD = re.compile(r"`[^`\n]*`|\[[^\]\n]*\]\([^)\n]*\)|https?://[^\s)]+|<[^>\n]+>")


def mark_inline_code(md):
    """给正文里的限定名/模块名/函数调用补 inline code；不动代码块与组件属性。"""
    out, saved = [], []
    in_fence = in_front = False
    for i, line in enumerate(md.split("\n")):
        if i == 0 and line.strip() == "---":
            in_front = True
            out.append(line)
            continue
        if in_front:
            out.append(line)
            if line.strip() == "---":
                in_front = False
            continue
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            out.append(line)
            continue
        if in_fence or not line.strip() or line.lstrip().startswith(("<", "#", "<!--")):
            out.append(line)
            continue

        def hold(m):
            saved.append(m.group(0))
            return f"\x01{len(saved) - 1}\x02"

        def repl(m):
            t = m.group(0)
            return t if t in _INLINE_SKIP else f"`{t}`"

        work = _INLINE_HOLD.sub(hold, line)
        work = _INLINE_API.sub(repl, work)
        out.append(re.sub(r"\x01(\d+)\x02", lambda m: saved[int(m.group(1))], work))
    return "\n".join(out)


def tag(name, props):
    buf = []
    for key, value, kind in props:
        if value is None or value == "":
            continue
        if kind == "j":
            buf.append(f":{key}='{jarr(value)}'")
        elif kind == "r":
            buf.append(f"{key}='{value}'")
        else:
            buf.append(f"{key}='{esc(value)}'")
    return f"<{name} " + " ".join(buf) + " />"


def fence(src, lang="js"):
    return f"```{lang}\n{src.rstrip()}\n```"


def clip(s, n):
    """安全截断：不切英文单词/标识符，不留半个词。"""
    s = ("" if s is None else str(s)).strip()
    if len(s) <= n:
        return s
    cut = s[:n]
    tail = re.search(r"[A-Za-z0-9_/.-]+$", cut)
    if tail and tail.start() > n * 0.55:
        cut = cut[:tail.start()]
    return cut.rstrip("，,、；;:：·- ") + "…"


def topic_of(meta):
    return meta["title"].split("：")[-1].strip()


# ---------------------------------------------------------------- 大纲
_OUTLINES = None


def load_outlines():
    global _OUTLINES
    if _OUTLINES is not None:
        return _OUTLINES
    out = {}
    for f in sorted(CONTENT_DIR.glob("outline_part_*.py")):
        spec = _ilu.spec_from_file_location(f.stem, f)
        mod = _ilu.module_from_spec(spec)
        spec.loader.exec_module(mod)
        out.update(mod.O)
    for name, func in (("outline_tuning", "apply_tuning"),
                       ("block_fit", "apply_block_fit"),
                       ("block_placement", "apply_placement")):
        f = CONTENT_DIR / f"{name}.py"
        if f.exists():
            spec = _ilu.spec_from_file_location(name, f)
            m = _ilu.module_from_spec(spec)
            spec.loader.exec_module(m)
            out = getattr(m, func)(out)
    _OUTLINES = out
    return out


def parse_outline(text):
    out = []
    for raw in str(text).strip().splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        kind, val = line.split("|", 1) if "|" in line else (line, "")
        kind = kind.strip().upper()
        if kind in ("H2", "H3", "B"):
            out.append((kind, val.strip()))
    return out


# ---------------------------------------------------------------- 分层讲解素材
_LESSON_TEXT = None


def load_lesson_text():
    global _LESSON_TEXT
    if _LESSON_TEXT is not None:
        return _LESSON_TEXT
    t = {}
    for f in sorted(CONTENT_DIR.glob("lesson_text_*.py")):
        spec = _ilu.spec_from_file_location(f.stem, f)
        m = _ilu.module_from_spec(spec)
        spec.loader.exec_module(m)
        t.update(m.T)
    _LESSON_TEXT = t
    return t


class Materials:
    """该讲专属的分层讲解素材；按认知阶段取用，取过的不再复用。"""

    def __init__(self, meta, c):
        self.meta, self.c = meta, c
        t = load_lesson_text().get(meta["n"], {})
        self.pools = {
            "concept": [x for x in (t.get("concept", ""), t.get("opening_more", "")) if x.strip()],
            "mechanism": [x for x in (t.get("mechanism", ""),) if x.strip()],
            "practice": [x for x in (t.get("practice", ""),) if x.strip()],
            "code_walk": [x for x in (t.get("code_walk", ""),) if x.strip()],
        }
        self.fallback = self._fallback(meta, c)
        self.fb_used = 0
        self.final_used = False

    def _fallback(self, meta, c):
        out = []
        cards = [str(x).strip() for x in c.get("card", []) if str(x).strip()]
        if cards:
            out.append("本讲的核心结论：" + "；".join(cards) + "。")
        pf = c.get("pitfalls", [])
        if pf:
            out.append("落地时最容易出问题的地方往往不在主流程：" +
                       "；".join("「" + str(x[0]).strip() + "」源于" + str(x[1]).strip() for x in pf[:3]) +
                       "。先判断现象属于输入、调度还是资源释放，再决定改哪一层，比直接调参数更省时间。")
        goal = str(meta.get("goal", "")).strip().rstrip("。")
        if goal:
            out.append("学完这一讲，你应该能够" + goal +
                       "。判断是否真掌握，可以看能否不查资料把主示例的执行顺序讲一遍，并说出其中一处换写法后会在什么条件下失效。")
        tables = c.get("tables", [])
        if tables:
            cap, head, rows = tables[0]
            out.append("「" + str(cap) + "」这张表建议横着读：先用「" + str(head[0]) +
                       "」把情形分清，再逐行对照最后一列的差异。表格里的每一格都对应正文里的一次具体取舍，"
                       "遇到记不住的条目，回到相应段落看它成立的约束，比背结论更有效。")
        src = str((c.get("code") or ("", "", ""))[1])
        fns = re.findall(r"(?:function|const)\s+([A-Za-z_$][\w$]*)", src)[:3]
        if fns:
            out.append("读上面的主示例时，先盯住 " + "、".join(fns) +
                       " 这几处定义，顺着调用顺序往下走，最后用运行结果核对自己的推断。"
                       "如果输出和预期不一致，优先检查输入边界与执行顺序，而不是急着改算法。")
        ex = c.get("exercise", [])
        if ex:
            out.append("动手环节按「先复现、再改一处、最后解释差异」推进：" + str(ex[0][0]) +
                       " 先把基线跑通，再只改一个条件观察输出变化，这样更容易把理解偏差定位到具体环节。")
        return out

    def _extend(self, text, stage):
        """段落过短时拼上该讲另一认知层的专属讲解，避免章节只有一句话。"""
        if len(text) >= 130:
            return text
        for other in ("practice", "mechanism", "concept"):
            if other == stage:
                continue
            p = self.pools.get(other)
            if p:
                text = text + "\n\n" + p.pop(0)
                break
        if len(text) < 130 and self.fb_used < len(self.fallback):
            text = text + "\n\n" + self.fallback[self.fb_used]
            self.fb_used += 1
        return text

    def take(self, stage):
        pool = self.pools.get(stage)
        if pool:
            return self._extend(pool.pop(0), stage)
        # 该阶段的专属段落用尽时，尝试其它认知阶段（code_walk 只服务于代码导读）
        for other in ("concept", "mechanism", "practice"):
            if other == stage:
                continue
            p = self.pools.get(other)
            if p:
                return self._extend(p.pop(0), stage)
        if self.fb_used < len(self.fallback):
            x = self.fallback[self.fb_used]
            self.fb_used += 1
            return self._extend(x, stage)
        # 素材用尽：换一个「进阶验证」角度，每讲只用一次且不复述已有段落
        if not self.final_used:
            self.final_used = True
            pf, ex = self.c.get("pitfalls", []), self.c.get("exercise", [])
            bits = []
            if len(pf) > 1:
                bits.append("另一个容易忽略的情形是「" + str(pf[1][0]) + "」，它往往不是主流程写错，而是" + str(pf[1][1]) + "。")
            if len(ex) > 1:
                bits.append("进阶练习「" + str(ex[1][0]) + "」就是把这条边界单独拿出来验证，动手时留意输出与基线的差异。")
            if bits:
                return "".join(bits)
        return ""


# ---------------------------------------------------------------- 逐行讲解
_API_HINT = {
    "createServer": "创建 HTTP 服务器，请求到来时调用传入的回调。",
    "res.writeHead": "定下这次响应的状态码与响应头。",
    "res.end": "把响应体写完并结束这次响应。",
    "server.listen": "开始监听端口，监听就绪后执行后面的回调。",
    "server.address": "取回内核实际分配的地址与端口。",
    "server.close": "停止接收新连接，等已有请求处理完再收尾。",
    "JSON.stringify": "把对象转成 JSON 字符串，便于通过网络发送。",
    "JSON.parse": "把 JSON 字符串还原成对象。",
    "fetch": "向指定地址发一次 HTTP 请求，拿到响应。",
    "setTimeout": "安排一个在未来某个时刻执行的回调。",
    "setImmediate": "把回调排到事件循环的 check 阶段。",
    "Promise.resolve": "立刻得到一个已完成的 Promise。",
    "getHeapStatistics": "读取 V8 堆当前的统计信息。",
    "writeFile": "把内容写进文件。",
    "readFile": "读取文件内容。",
}


def align_notes(src, notes):
    """与含空行的真实行数对齐；说明带上本行真实标识符，不编造套话。"""
    lines = src.replace("\r\n", "\n").split("\n")
    notes = [str(x).strip() for x in (notes or [])]
    out = []
    for i, line in enumerate(lines):
        if i < len(notes) and notes[i]:
            out.append(notes[i])
            continue
        t = line.strip()
        if not t:
            out.append("空行，把前后两段逻辑分开。")
        elif t.startswith("//") or t.startswith("#"):
            body = t.lstrip("/# ").strip()
            out.append("注释：" + (body if body else "说明这一段代码的意图") + "。")
        elif t.startswith("import ") or "require(" in t:
            m = re.search(r"from\s+['\"]([^'\"]+)", t) or re.search(r"require\(['\"]([^'\"]+)", t)
            mod = m.group(1) if m else "所需模块"
            out.append(f"从 {mod} 取到后面要用的能力；这是宿主提供的模块，不是语言内置。")
        elif re.match(r"^(export\s+)?(async\s+)?function\b", t) or re.match(r"^(const|let|var)\s+\w+\s*=\s*(async\s*)?\(", t):
            m = re.search(r"function\s+([A-Za-z_$][\w$]*)|^(?:const|let|var)\s+([A-Za-z_$][\w$]*)", t)
            name = (m.group(1) or m.group(2)) if m else "这个函数"
            out.append(f"定义 {name}，后面调用它完成这一讲要演示的动作。")
        elif "await " in t:
            m = re.search(r"await\s+([A-Za-z_$][\w$.]*)", t)
            what = m.group(1) if m else "异步结果"
            out.append(f"等待 {what} 完成；等待期间主线程可以去处理别的回调。")
        elif t.startswith("return "):
            out.append("把 " + t[7:].strip().rstrip(";")[:28] + " 交回调用方。")
        elif "console." in t:
            m = re.search(r"console\.\w+\((.{0,28})", t)
            what = m.group(1).strip() if m else "结果"
            out.append(f"把 {what} 打印到终端，用来核对这一步是否符合预期。")
        elif t in ("}", "});", ")", "]", "];", "})", "}))", "});", "});;"):
            out.append("闭合上一段结构。")
        elif re.match(r"^(export\s+)?(default\s+)?class\s", t):
            m = re.search(r"class\s+([A-Za-z_$][\w$]*)", t)
            out.append(f"定义 {m.group(1) if m else '一个'} 类，下面的方法都挂在它上面。")
        elif re.match(r"^(const|let|var)\s*\{", t):
            m = re.search(r"\{\s*([^}]+)\}", t)
            names = m.group(1).strip() if m else "其中的字段"
            out.append(f"从右边的结果里解构出 {names}，后面可以直接用这个名字，不必再写一层取值。")
        elif re.match(r"^(const|let|var)\s", t):
            m = re.match(r"^(?:const|let|var)\s+([A-Za-z_$][\w$]*)", t)
            name = m.group(1) if m else "这个变量"
            out.append(f"声明 {name}，保存后面步骤要用的值。")
        else:
            field = re.match(r"^([A-Za-z_$][\w$]*|'[^']+'|\"[^\"]+\")\s*:\s*(.+)", t)
            m = re.search(r"\b([A-Za-z_$][\w$.]*)\s*\(", t)
            if field:
                out.append(f"给对象填上 {field.group(1)} 这个字段，"
                           f"值来自 {field.group(2).strip().rstrip(',;')[:24]}。")
            elif m:
                call = m.group(1)
                kw = {
                    "for": "开始一轮循环，循环体里的代码会重复执行。",
                    "while": "条件成立时反复执行循环体。",
                    "if": "判断条件，决定是否进入这个分支。",
                    "switch": "按表达式的值选择其中一个分支。",
                    "function": "定义一个内联函数，供这里立即使用。",
                    "catch": "捕获上一段抛出的异常。",
                }.get(call)
                hint = _API_HINT.get(call) or next(
                    (v for k, v in _API_HINT.items() if call.endswith("." + k)), None)
                if kw:
                    out.append(kw)
                elif hint:
                    out.append(f"调用 {call}：{hint}")
                else:
                    out.append(f"调用 {call}，完成这一行要做的动作。")
            elif "=" in t:
                out.append("给前面声明过的变量写入新值。")
            elif t.startswith(("[", "'", '"')) or t.endswith(","):
                out.append("给数组或对象填上这一项数据。")
            else:
                out.append("推进当前这一步的处理。")
    return out


# ---------------------------------------------------------------- 字段与块分类
ALIAS = {
    "o": "opening", "l": "lead", "s": "secs", "c": "code", "t": "tables",
    "p": "principle", "pf": "pitfalls", "q": "quiz", "pr": "predict",
    "f": "fill", "e": "exercise", "c4": "card", "sm": "summary",
    "cm": "compare", "cs": "case", "pb": "probe", "tm": "term",
    "dg": "diagram", "fl": "flow", "bp": "blueprint", "sq": "sequence",
    "ck": "checklist", "st": "steps", "cd": "cmd", "sh": "shape", "lg": "lang",
}


def normalize(c):
    out = {ALIAS.get(k, k): v for k, v in c.items()}
    if "code" in out:
        out["code"] = tuple((list(out["code"]) + [[], [], []])[:4])
    return out


def spread_options(n, opts, ans, salt=0):
    """把正确答案按讲次与题号确定性分散到各个选项位置。

    手写素材里 93% 的题都把正确项放在索引 1，学员不读题也能选对，检测题
    就失去了诊断价值。这里只在渲染组件时交换选项位置：讲义正文引用的仍是
    正确答案的**文本**，不受位置影响；散列是确定性的，重复生成结果不变。
    """
    out = list(opts)
    k = len(out)
    if k < 2 or not isinstance(ans, int) or not 0 <= ans < k:
        return out, ans
    target = (n * 7 + salt * 5 + 2) % k
    if target != ans:
        out[ans], out[target] = out[target], out[ans]
    return out, target


# 已证实与教学无关的机械拼装块：统一改写成实质讲解段落
EXPLAIN_BLOCKS = {
    "blueprint", "sequence", "diagram2", "flow", "timeline", "lab",
    "faq", "glossary", "callout_note", "term", "table2", "intro",
    "case", "probe",
}


def is_explain(name):
    return name in EXPLAIN_BLOCKS or name.startswith("intro_")


# ---------------------------------------------------------------- 块渲染
def render_block(name, meta, c, no, ctx=None):
    n = meta["n"]
    topic = topic_of(meta)
    secs = c.get("secs", [])
    code = c.get("code") or ("主示例", "// 示例见配套文件", "", [])
    ctitle, csrc, coutput, cnotes = (list(code) + [None] * 4)[:4]
    csrc = csrc or ""
    coutput = coutput or ""

    if is_explain(name):
        # 校验器不带 ctx 调用时也能渲染出内容，保证「大纲块全部落地」可验证
        pool = ctx["materials"] if ctx else Materials(meta, c)
        key = "code_walk" if name == "linebyline" else (ctx.get("stage", "concept") if ctx else "concept")
        text = pool.take(key)
        return md_text(text) if text else None

    if name == "lead":
        return md_text(c.get("lead", ""))
    if name == "intro_callout":
        first = md_text(c.get("lead", meta["goal"])).split("。")[0]
        return tag("Callout", [("type", "idea", "s"),
                               ("title", "先想清楚这一讲要回答什么", "s"),
                               ("text", first + "。", "s")])
    if name.startswith("sec"):
        i = int(name[3:])
        if i >= len(secs):
            return None
        title, text = secs[i]
        return "\n".join([f"**{md_text(title)}**", "", md_text(text)])
    if name == "code":
        return "\n\n".join([f"**{md_text(ctitle)}**", fence(csrc, c.get("lang", "js"))])
    if name == "linebyline":
        return tag("LineByLine", [
            ("title", f"逐行拆解 · {ctitle}", "s"),
            ("code", csrc, "s"),
            ("notes", align_notes(csrc, cnotes), "j"),
        ])
    if name == "output":
        return tag("OutputBox", [
            ("title", f"{ctitle} · 运行结果", "s"),
            ("output", coutput, "s"),
            ("note", "框内是示意输出：带「约」「随机器」「<…>」或省略号的是说明与占位，不是程序真会打印的内容；"
                     "若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。"
                     "版本、进程号、耗时等数值一律以你本机执行结果为准。", "s"),
            ("guess", "true", "r"),
        ])
    if name == "diagram":
        d = c.get("diagram")
        if not d:
            # 没有真实图数据就不硬凑「标题：从触发到收尾」的伪示意，改给讲解文字
            return render_block("faq", meta, c, no, ctx)
        t, labels, caption = d
        return tag("ConceptDiagram", [
            ("type", t, "s"), ("title", f"第 {n:03d} 讲 · {clip(topic, 22)}", "s"),
            ("labels", labels, "s"), ("caption", caption, "s"),
        ])
    if name == "compare":
        cmp_ = c.get("compare")
        if not cmp_:
            # 没有真实对照素材时不硬凑组件，改写一段本讲专属讲解
            return render_block("faq", meta, c, no, ctx)
        title, panels = cmp_
        shaped = [{"label": p[0], "code": p[1], "note": (p[2] if len(p) > 2 else "")} for p in panels]
        if n % 2 == 0:
            return tag("CodeTabs", [("title", title, "s"), ("tabs", shaped, "j")])
        return tag("Compare", [("title", title, "s"), ("panels", shaped, "j"),
                               ("note", "两种写法在成功路径上可能等价，差别通常出现在边界与失败时。", "s")])
    if name.startswith("table"):
        i = int(name[5:]) if name[5:].isdigit() else 0
        tables = c.get("tables", [])
        if i >= len(tables):
            return None
        caption, head, rows = tables[i]
        out = [f"**{md_text(caption)}**", "",
               "| " + " | ".join(md_cell(x) for x in head) + " |",
               "| " + " | ".join("---" for _ in head) + " |"]
        for r in rows:
            out.append("| " + " | ".join(md_cell(x) for x in r) + " |")
        return "\n".join(out)
    if name == "principle":
        return md_text(c.get("principle", ""))
    if name == "pitfalls":
        p = c.get("pitfalls", [])
        if not p:
            return None
        out = ["**常见错因与修正**", "", "| 现象 | 真正的原因 | 怎么改 |", "| --- | --- | --- |"]
        for row in p[:4]:
            out.append("| " + " | ".join(md_cell(x) for x in row) + " |")
        return "\n".join(out)
    if name == "checklist":
        items = c.get("checklist")
        if not items:
            # 没有手写清单时，用本讲的易错点与练习派生具体自检项，不用通用模板
            items = [f"验证「{str(r[0])}」不会复现：{str(r[2])}"
                     for r in list(c.get("pitfalls", []))[:2]]
            items += [f"完成练习「{str(e[0])}」"
                      for e in list(c.get("exercise", []))[:1]]
        return tag("CheckList", [("id", f"L{n:03d}", "s"),
                                 ("title", f"第 {n:03d} 讲 · 落地自检", "s"),
                                 ("items", items, "j")])
    if name == "steps":
        steps = [{"title": "排查：" + str(p[0]),
                  "body": "根因：" + str(p[1]) + "。修正：" + str(p[2]) + "。"}
                 for p in c.get("pitfalls", [])[:3]]
        if not steps:
            return None
        return tag("StepBox", [("title", f"{clip(topic, 20)} · 排查顺序", "s"),
                               ("steps", steps, "j"), ("startLabel", "从第一步开始", "s")])
    if name == "callout_warn":
        pf = c.get("pitfalls", [])
        if not pf:
            return None
        row = pf[0]
        return tag("Callout", [("type", "warn", "s"),
                               ("title", "当心：" + clip(row[0], 24), "s"),
                               ("text", str(row[1]) + "。修正：" + str(row[2]) + "。", "s")])
    if name == "cmd":
        path = f"examples/lessons/{n:03d}-{meta['slug']}.mjs"
        return "\n\n".join(["**在本机复现这一讲**", "", "```bash", f"node {path}", "```", "",
                            md_text(f"这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。"
                                    f"`{path}` 里的输入规模、超时、阈值等常量都可以直接改，"
                                    "改完再跑一次，就能看到讲义中边界条件对应的输出变化。")])
    if name == "predict":
        p = c.get("predict")
        if not p:
            return None
        q, opts, ans, output, explain = (list(p) + [None] * 5)[:5]
        opts, ans = spread_options(n, opts, ans, salt=0)
        return tag("Predict", [("no", f"{n:03d}-1", "s"), ("q", q, "s"),
                               ("options", opts, "j"), ("answer", str(ans), "r"),
                               ("output", output or "", "s"), ("explain", explain or "", "s")])
    if name == "fill":
        f = c.get("fill")
        if not f:
            return None
        tpl, answers, hint, explain = (list(f) + [None] * 4)[:4]
        return tag("FillBlank", [("no", f"{n:03d}-2", "s"), ("tpl", tpl, "s"),
                                 ("answers", answers, "j"), ("hint", hint or "", "s"),
                                 ("explain", explain or "", "s")])
    if name.startswith("quiz"):
        i = int(name[4:])
        qs = c.get("quiz", [])
        if i >= len(qs):
            return None
        q, opts, ans, explain = qs[i]
        opts, ans = spread_options(n, opts, ans, salt=i + 1)
        return tag("Quiz", [("no", f"{n:03d}-{i + 3}", "s"), ("q", q, "s"),
                            ("options", opts, "j"), ("answer", str(ans), "r"),
                            ("explain", explain, "s")])
    if name.startswith("exercise"):
        i = int(name[8:])
        ex = c.get("exercise", [])
        if i >= len(ex):
            return None
        title, task, hints, solution, explain = (list(ex[i]) + [None] * 5)[:5]
        return tag("Exercise", [("title", title, "s"), ("task", task, "s"),
                                ("hints", hints or [], "j"),
                                ("solution", solution or "", "s"),
                                ("explain", explain or "", "s")])
    if name == "card":
        return tag("KnowledgeCard", [("title", f"第 {n:03d} 讲 · 一页纸速记", "s"),
                                     ("points", c.get("card", []), "j"),
                                     ("pitfalls", [p[0] for p in c.get("pitfalls", [])][:4], "j"),
                                     ("summary", c.get("summary", ""), "s")])
    if name == "summary":
        return md_text(c.get("summary", ""))
    return None


# ---------------------------------------------------------------- 章节纵深
_DEPTH = None


def load_depth():
    """逐讲逐章手写的内容纵深，按章节序号取用；不生成任何套话式解读。"""
    global _DEPTH
    if _DEPTH is not None:
        return _DEPTH
    d = {}
    for f in sorted(CONTENT_DIR.glob("section_depth_*.py")):
        spec = _ilu.spec_from_file_location(f.stem, f)
        m = _ilu.module_from_spec(spec)
        spec.loader.exec_module(m)
        for n, rows in m.D.items():
            d.setdefault(n, []).extend(rows)
    _DEPTH = d
    return d


def chapter_depth(n, h2_index):
    rows = load_depth().get(n, [])
    return rows[h2_index] if h2_index < len(rows) else ""


# ---------------------------------------------------------------- 章节破题段
_ANCHOR = None


def load_anchor():
    """逐讲逐章手写的破题段：紧跟 H2 标题，兑现标题承诺的那一个知识点。

    素材按语义打分分配时，个别章节会只剩题目与收束句，标题写着「设退化门禁」
    正文却不讲门禁。这里不靠算法再搬一次段落，而是补一段真正讲该标题的内容。
    """
    global _ANCHOR
    if _ANCHOR is not None:
        return _ANCHOR
    d = {}
    for f in sorted(CONTENT_DIR.glob("chapter_anchor_*.py")):
        spec = _ilu.spec_from_file_location(f.stem, f)
        m = _ilu.module_from_spec(spec)
        spec.loader.exec_module(m)
        for n, rows in m.ANCHOR.items():
            d.setdefault(n, {}).update(rows)
    _ANCHOR = d
    return d


# ---------------------------------------------------------------- 必要位置的概念图
_DIAGRAMS = None


def load_diagrams():
    """逐讲手写、只在必要位置插入的概念图；按章节标题定位，避免章号漂移。"""
    global _DIAGRAMS
    if _DIAGRAMS is not None:
        return _DIAGRAMS
    d = {}
    for f in sorted(CONTENT_DIR.glob("lesson_diagrams*.py")):
        spec = _ilu.spec_from_file_location(f.stem, f)
        m = _ilu.module_from_spec(spec)
        spec.loader.exec_module(m)
        d.update(m.DIAGRAMS)
    _DIAGRAMS = d
    return d


# ---------------------------------------------------------------- 逐讲知识展开
ROLE_ORDER = {"intro": 0, "mechanism": 1, "boundary": 2, "practice": 3, "outro": 4}

_PRACTICE_KW = ("验证", "实验", "动手", "采样", "生产", "告警", "排查", "落地", "监控", "压测")
_BOUNDARY_KW = ("边界", "失效", "不确定", "前提", "误差", "混淆", "误以为", "取决于")
_OUTRO_KW = ("收束", "连起来", "坐标", "下一讲", "全站", "整条线")


def _guess_role(text, default="mechanism"):
    s = str(text)
    for kw in _OUTRO_KW:
        if kw in s:
            return "outro"
    for kw in _PRACTICE_KW:
        if kw in s:
            return "practice"
    for kw in _BOUNDARY_KW:
        if kw in s:
            return "boundary"
    return default


def knowledge_expansions(meta, c):
    """把逐讲手写的具体条目展开成讲义段落。

    只讲知识本身：现象、根因、修正、表头分类、选项依据、练习要验证的机制。
    不写「怎么读这张表」「学完你应该能够」这类元讲解，也不生成与主题无关的
    通用方法论。返回 [(段落, 认知角色, 主题关键词)]。
    """
    n = meta["n"]
    out = []

    def end(x):
        """素材自带的句末标点去掉，避免拼出「。；」「。。」。"""
        return str(x).strip().rstrip("。；;，,. ")

    def add(text, role, focus):
        t = str(text).strip()
        if len(t) >= 30:
            out.append((t, role, str(focus)))

    # 本讲的引子：先抛出现象，不给结论
    lead = str(c.get("lead", "")).strip()
    if lead:
        add(lead, "intro", lead[:30])

    # 对照写法：讲清两条路径在机制上的分叉
    cmp_ = c.get("compare")
    if cmp_:
        title, panels = cmp_[0], cmp_[1]
        if len(panels) >= 2:
            a, b = panels[0], panels[1]
            # 组件标题里常自带「」，外层再套一层就成了「「…」」；内层改用『』
            cited = str(title).replace("「", "『").replace("」", "』")
            add(f"「{cited}」不是两种可以互换的写法：{a[0]}这一侧，{end(a[2] if len(a) > 2 else '')}；"
                f"{b[0]}这一侧，{end(b[2] if len(b) > 2 else '')}。",
                "mechanism", str(title) + " " + str(a[0]) + " " + str(b[0]) +
                             " " + str(a[2] if len(a) > 2 else "") + " " + str(b[2] if len(b) > 2 else ""))
        elif panels:
            a = panels[0]
            add(f"「{title}」这一路的约束是：{end(a[2] if len(a) > 2 else '')}。"
                f"满足这个约束时行为确定，约束一旦被打破，结论就要重算。",
                "mechanism", str(title))

    # 表格：讲分类逻辑与列之间的对应，不逐行复述表格
    for cap, head, rows in list(c.get("tables", []))[:2]:
        rows = list(rows)
        if not rows:
            continue
        vals2 = [str(r[1]) for r in rows[:3] if len(r) >= 2]
        col2 = str(head[1]) if len(head) > 1 else "取值"
        short = bool(vals2) and any(
            v and v[0] in set("是否有无不会真假tfTF—-") for v in vals2)
        if short:
            # 第二列是「是/否」这类布尔短值时，「X 对应 是」读不通，改列取值
            body = (f"「{cap}」按「{head[0] if head else '情形'}」列出 {len(rows)} 项；"
                    f"「{col2}」一列依次是 {end('、'.join(vals2))}，"
                    f"对应的「{head[0] if head else '各项'}」是 "
                    f"{end('、'.join(str(r[0]) for r in rows[:3]))}。")
        else:
            details = "；".join(f"{r[0]} 对应 {r[1]}" for r in rows[:3] if len(r) >= 2)
            more = "；".join(f"{r[0]} 对应 {r[1]}" for r in rows[3:6] if len(r) >= 2)
            extra = f"后面几项同样落在这套划分里：{end(more)}。" if more else ""
            body = f"「{cap}」按「{head[0] if head else '情形'}」划分：{details}。{extra}"
        # 末列说明只用于三列及以上的表：两列表里末列就是第二列，复述会重复。
        # 用「；」连接整格取值，避免把「多人协作、追求一致性」这类一格内的顿号
        # 拆成两个看似独立的表项。
        tail = ""
        if not short and len(head) >= 3 and rows and len(rows[0]) >= 3:
            last = str(head[-1])
            lastvals = [str(r[-1]).strip() for r in rows[:4] if len(r) >= 3]
            if lastvals:
                tail = f"最后一列「{last}」依次是 {end('；'.join(lastvals))}。"
        add(body + tail,
            "mechanism", str(cap) + " " + " ".join(str(h) for h in head) +
                         " " + " ".join(str(r[0]) for r in rows[:3]))

    # 易错点：只讲根因与修正。旧版给每条都拼一句「只要满足…就会复现」之类的
    # 通用尾巴，132 讲重复上千次，零基础学员读到第 3 讲就已经在跳读了。
    pf = list(c.get("pitfalls", []))
    for row in pf[:3]:
        ph, reason, fix = str(row[0]), str(row[1]), str(row[2])
        add(f"「{ph}」的根因：{end(reason)}。{end(fix)}。",
            "boundary", ph + " " + reason)

    # 检测题：讲正确选项背后的依据，不复述选项列表，也不加通用尾巴
    qz = list(c.get("quiz", []))
    for q in qz[:2]:
        stem, opts, ans, explain = q[0], q[1], q[2], q[3]
        right = str(opts[ans]) if isinstance(ans, int) and ans < len(opts) else ""
        add(f"「{stem}」的正确答案是「{right}」：{end(explain)}。",
            "boundary", str(stem) + " " + str(explain))

    pr = c.get("predict")
    if pr:
        add(f"关于「{pr[0]}」，先自己给出判断再往下看：{end(pr[4] if len(pr) > 4 else '')}。",
            "boundary", str(pr[0]) + " " + str(pr[4] if len(pr) > 4 else ""))

    fl = c.get("fill")
    if fl:
        blanks = fl[1]
        blanks = "、".join(str(x) for x in blanks) if isinstance(blanks, (list, tuple)) else str(blanks)
        add(f"填空处要补的是 `{blanks}`。{end(fl[2] if len(fl) > 2 else '')}。"
            f"{end(fl[3] if len(fl) > 3 else '')}。",
            "mechanism", " ".join(str(x) for x in fl[:3]))

    # 练习：讲清要验证的机制与观察点，不写「差异只在这些条件下才显现」
    for ex in list(c.get("exercise", []))[:2]:
        title, desc, hints = ex[0], ex[1], (ex[2] if len(ex) > 2 else [])
        hs = "、".join(f"「{h}」" for h in list(hints))
        note = str(ex[4]) if len(ex) > 4 else ""
        add(f"「{title}」要验证的是：{end(desc)}。动手时把 {hs} 作为观察点。"
            + (f"{end(note)}。" if note else ""),
            "practice", str(title) + " " + str(desc) + " " + hs)

    # 速记卡：直接给结论清单，不再补「它们描述的是同一个过程」这类元讲解
    cards = [str(x) for x in c.get("card", []) if str(x).strip()]
    if cards:
        add("本讲的核心结论：" + "；".join(cards[:4]) + "。",
            "outro", " ".join(cards[:4]))

    tm = c.get("term")
    if tm:
        add(f"先把「{tm[0]}」的范围划清楚：{end(tm[1])}。"
            f"后面凡是用到这个词的判断，都以此处定义为准。",
            "mechanism", str(tm[0]) + " " + str(tm[1]))

    # 主示例不再生成「围绕 X、Y、Z 展开」这类自动摘要：它只是把代码里的
    # 标识符列一遍（连 Array.from 都会被截成 from），对零基础学员没有讲解价值，
    # 而且 132 讲一字不差地重复。读代码的方法统一放在「动手前先看这里」，
    # 每讲正文只保留与本讲主题真正相关的知识段落。

    sm = str(c.get("summary", "")).strip()
    if sm:
        add(sm, "outro", sm[:30])
    return out


# ---------------------------------------------------------------- 章节语义编排
def _tokens(s):
    s = str(s).lower()
    grams = set()
    for w in re.findall(r"[\u4e00-\u9fff]{2,}", s):
        for i in range(len(w) - 1):
            grams.add(w[i:i + 2])
    grams |= set(re.findall(r"[a-z][a-z0-9_.]{2,}", s))
    return grams


def _near(a, b, thr=0.52):
    """两段是否在复述同一件事；用于去掉同一知识点的三种写法。"""
    A, B = _tokens(a), _tokens(b)
    return bool(A and B) and len(A & B) / len(A | B) >= thr


def _block_focus(name, c):
    """块名对应的真实主题关键词，用于把讲义素材挂到语义相关的章节。"""
    if name.startswith("sec") and name[3:].isdigit():
        i = int(name[3:])
        secs = c.get("secs", [])
        return str(secs[i][0]) if i < len(secs) else ""
    if name.startswith("table"):
        i = int(name[5:]) if name[5:].isdigit() else 0
        ts = c.get("tables", [])
        return (str(ts[i][0]) + " " + " ".join(str(x) for x in ts[i][1])) if i < len(ts) else ""
    if name.startswith("exercise") and name[8:].isdigit():
        i = int(name[8:])
        ex = c.get("exercise", [])
        return str(ex[i][0]) if i < len(ex) else ""
    if name.startswith("quiz") and name[4:].isdigit():
        i = int(name[4:])
        q = c.get("quiz", [])
        return str(q[i][0]) if i < len(q) else ""
    if name == "pitfalls" or name == "steps":
        return " ".join(str(r[0]) for r in list(c.get("pitfalls", []))[:3])
    if name == "card":
        return " ".join(str(x) for x in list(c.get("card", []))[:3])
    if name == "compare":
        cm_ = c.get("compare")
        if not cm_:
            return ""
        bits = [str(cm_[0])]
        for p in cm_[1]:
            bits += [str(p[0]), str(p[2]) if len(p) > 2 else ""]
        return " ".join(bits)
    if name in ("predict", "fill", "term"):
        v = c.get(name) or ("",)
        return str(v[0])
    if name == "summary":
        return str(c.get("summary", ""))
    if name in ("code", "output", "linebyline"):
        return str((c.get("code") or ("",))[0])
    return ""


def _target_role(idx, total):
    if idx == 0:
        return "intro"
    r = idx / max(1, total - 1)
    if r <= 0.35:
        return "mechanism"
    if r <= 0.62:
        return "boundary"
    if r <= 0.85:
        return "practice"
    return "outro"


class ChapterPlanner:
    """把本讲全部真实素材按「章节标题语义 + 认知层次」分配到各章。

    取代按章节序号机械取段落的旧做法：那时「poll 是唯一可能停下来的地方」
    这一章会拿到长任务的段落，章节标题和内容互相串台。
    """

    def __init__(self, meta, c, chapters):
        import math
        from collections import Counter
        self.meta, self.c, self.chapters = meta, c, chapters
        self.absorbed = self._absorbed()
        self.reserved = self._reserved_secs()
        items = []
        t = load_lesson_text().get(meta["n"], {})
        for key, role in (("concept", "intro"), ("opening_more", "intro"),
                          ("mechanism", "mechanism"), ("practice", "practice"),
                          ("code_walk", "mechanism")):
            v = str(t.get(key, "")).strip()
            if v:
                items.append((v, role, v[:30]))
        # 逐章纵深是按「概念 → 机制 → 边界 → 工程 → 收束」手写排列的，
        # 位置本身就是认知层次；明确的收束句再单独归位
        depth = [str(x).strip() for x in load_depth().get(meta["n"], []) if str(x).strip()]
        for k, v in enumerate(depth):
            r = k / max(1, len(depth) - 1)
            role = ("mechanism" if r <= 0.35 else
                    "boundary" if r <= 0.62 else
                    "practice" if r <= 0.85 else "outro")
            if _guess_role(v) == "outro":
                role = "outro"
            items.append((v, role, v[:30]))
        # 大纲里挂在 H3 名下的精讲小节留给该 H3 自己讲，不参与章节分配
        for si, (title, body) in enumerate(c.get("secs", [])):
            if si in self.reserved:
                continue
            items.append(("**" + str(title) + "**\n\n" + str(body), "mechanism", str(title)))
        p = str(c.get("principle", "")).strip()
        if p:
            items.append((p, "mechanism", p[:30]))
        items.extend(knowledge_expansions(meta, c))
        self.items = items

        docs = [_tokens(x[0] + " " + x[2]) for x in items]
        df = Counter()
        for d in docs:
            df.update(d)
        N = len(items) + 1
        self.idf = {k: math.log(N / (v + 1)) + 0.25 for k, v in df.items()}
        self.docs = docs
        self.queries = [self._query(ch) for ch in chapters]
        self.titles = [_tokens(ch["title"]) for ch in chapters]
        self.spare = max((md_text(x[0]) for x in items), key=len, default="")
        self.fillers = self._make_fillers()
        self.prose = self._assign(math)

    def _make_fillers(self):
        """给偏短讲义段补足的本讲专属事实，全讲不复用。

        旧版把易错点、速记卡、检测题再各拼一句「另一个需要单独留意的边界…」，
        同一个知识点在一讲里能出现五次。现只保留精讲小节的完整正文、
        结构化表格项与练习观察点，去掉对易错点与结论的三组复述。
        """
        c, out = self.c, []
        # 补足句必须比原素材短：整段搬运 secs 正文会与讲义里的同一段重复
        for ex in list(c.get("exercise", [])):
            out.append(md_text(f"动手验证时，「{ex[0]}」对应的是：{ex[1]}"))
        for title, body in list(c.get("secs", [])):
            # 只取完整的第一句；按字数硬切会把括号和英文词切成半截
            first = re.split(r"(?<=[。！？])", str(body))[0].strip()
            if len(first) >= 20:
                out.append(md_text(f"关于「{title}」：{first}"))
        seen, uniq = set(), []
        for x in out:
            if x and x not in seen:
                seen.add(x)
                uniq.append(x)
        return uniq

    def _reserved_secs(self):
        """H3 小节名下挂着的 secN 编号：这些精讲正文由 H3 直接输出。"""
        s = set()
        for ch in self.chapters:
            under_h3 = False
            for kind, val in ch["items"]:
                if kind == "H3":
                    under_h3 = True
                elif kind == "B" and under_h3 and val.startswith("sec") and val[3:].isdigit():
                    s.add(int(val[3:]))
        return s

    def _absorbed(self):
        """知识已并入讲义、不再以组件/块形式重复输出的块名。"""
        s = {"lead", "principle", "summary"}
        # 逐行拆解是入门阶段最需要的学习支架，L0–L1 保留组件；
        # 之后以讲义里的代码导读文字为主，不再逐行铺开。
        if self.meta["n"] > 15:
            s.add("linebyline")
        for ch in self.chapters:
            for kind, val in ch["items"]:
                if kind != "B":
                    continue
                if val.startswith("sec") and val[3:].isdigit():
                    s.add(val)
                elif is_explain(val):
                    s.add(val)
        return s

    def _query(self, ch):
        bits = [ch["title"]]
        for kind, val in ch["items"]:
            if kind == "H3":
                bits.append(val)
            elif kind == "B":
                f = _block_focus(val, self.c)
                if f:
                    bits.append(str(f)[:50])
        return _tokens(" ".join(str(x) for x in bits))

    def _sim(self, q, d):
        inter = q & d
        if not inter:
            return 0.0
        w = sum(self.idf.get(t, 0.25) for t in inter)
        return w / ((len(q) ** 0.5) * (len(d) ** 0.5) + 1e-6)

    def _assign(self, math):
        from collections import Counter
        K, M = len(self.chapters), len(self.items)
        if not M:
            return [[] for _ in range(K)]
        cap = max(3, math.ceil(M / K) + 1)
        sc = [[0.0] * M for _ in range(K)]
        for j in range(K):
            target = _target_role(j, K)
            for i, (_, role, _) in enumerate(self.items):
                diff = abs(ROLE_ORDER[role] - ROLE_ORDER[target])
                bonus = 0.55 / (1 + 0.5 * diff)
                # 收束句只留在最后一章，引入句优先落在第一章
                if role == "outro":
                    bonus += 0.45 if j == K - 1 else -0.35
                elif role == "intro":
                    bonus += 0.30 if j == 0 else -0.10
                # 章节标题里的实义词单独加权：防止「长回调」章被题目、练习挤占
                tw = self.titles[j]
                title_hit = len(tw & self.docs[i]) / (len(tw) ** 0.5 + 1) if tw else 0.0
                sc[j][i] = (self._sim(self.queries[j], self.docs[i]) + bonus
                            + 0.9 * title_hit)

        # 概念引入章只放概念与最小例子：检测题、练习、易错点、工程选型、
        # 结论汇总都往后放，否则零基础学员第一章就要消化一屏陌生术语。
        late_marks = ("正确答案是", "值得先自己给出判断", "要验证的是", "这里要补的是",
                      "的根因是", "的根因：", "同一讲里的", "对应改法：", "因此判断时",
                      "这条偏差", "只要满足这个条件", "动手验证时", "工程上",
                      "这几条结论不是彼此独立的事实", "另一个需要单独留意的边界",
                      "动手时把")
        # 只用字符串匹配会漏掉「的根因：」这类变体；再按素材的认知角色兜底：
        # 首章只收 intro / mechanism，任何 boundary / practice / outro 都不进。
        self.late_mask = [
            any(w in text for w in late_marks) or role in ("boundary", "practice", "outro")
            for text, role, _ in self.items
        ]
        for i, is_late in enumerate(self.late_mask):
            if is_late:
                sc[0][i] -= 1.7
                if K > 2:
                    sc[1][i] -= 0.55

        def gap(i):
            vals = sorted((sc[j][i] for j in range(K)), reverse=True)
            return vals[0] - (vals[1] if len(vals) > 1 else 0.0)

        # 标题里的稀有专有词先锁定归属。轮询只看「当前谁分最高」，遇到
        # 「QUIC 就是在 UDP 之上补回这一整套」这类专属标题时，讲 QUIC 的那一段
        # 可能先被别的章挑走，导致标题与正文串台。df<=2 的词视为该章独占。
        tdf = Counter()
        for tw in self.titles:
            tdf.update(tw)
        got = [[] for _ in range(K)]
        remaining = set(range(M))
        for j in range(K):
            rare = {g for g in self.titles[j] if tdf[g] <= 2 and len(g) >= 2}
            if not rare:
                continue
            hits = []
            for i in range(M):
                inter = rare & self.docs[i]
                if not inter:
                    continue
                strong = any(len(g) >= 4 and g[0].islower() and g[0].isascii()
                             for g in inter)
                if len(inter) >= 2 or strong:
                    hits.append((len(inter), self._sim(self.queries[j], self.docs[i]), i))
            for _, _, i in sorted(hits, reverse=True)[:1]:
                if j == 0 and self.late_mask[i]:
                    continue
                if i in remaining and len(got[j]) < cap:
                    got[j].append((sc[j][i], i))
                    remaining.discard(i)

        # 按章轮询：每轮各章挑走当前最贴合自己的一段。旧的「素材投给最高分章」
        # 会让共享关键词的素材被某一章赢家通吃，相邻标题的章节反而拿不到内容。
        while remaining:
            moved = False
            for j in range(K):
                if len(got[j]) >= cap or not remaining:
                    continue
                # 首章是概念引入：只收非后段素材，宁可短也不塞工程内容与检测题
                choices = ([x for x in remaining if not self.late_mask[x]]
                           if j == 0 else list(remaining))
                if not choices:
                    continue
                i = max(choices, key=lambda x: (sc[j][x], gap(x)))
                remaining.discard(i)
                got[j].append((sc[j][i], i))
                moved = True
            if not moved:
                break
        # 概念引入章允许「一段讲透」，不强凑第二段（否则会用后段素材填空）；
        # 其余章至少两段且不少于 150 字，从段数富余的章里挪最相关的一段。
        for j in range(K):
            min_seg, min_chars = (1, 100) if j == 0 else (2, 150)
            guard = 0
            while (len(got[j]) < min_seg or
                   sum(len(self.items[i][0]) for _, i in got[j]) < min_chars) and guard < 3:
                guard += 1
                donors = [d for d in range(K) if len(got[d]) > 2]
                if not donors:
                    break
                cand = [(sc[j][i], d, pos, i)
                        for d in donors for pos, (_, i) in enumerate(got[d])]
                if not cand:
                    break
                _, d, pos, i = max(cand, key=lambda x: x[0])
                got[j].append((sc[j][i], i))
                got[d].pop(pos)

        from collections import deque
        fq = deque(self.fillers)          # 全讲共享，取过的补足句不再复用
        opening = md_text(str(self.c.get("opening", "")))
        seen, prose, emitted = set(), [], []
        for j, row in enumerate(got):
            row.sort(key=lambda x: (ROLE_ORDER[self.items[x[1]][1]], -x[0]))
            cur = []
            for _, i in row:
                y = md_text(self.items[i][0])
                if not y:
                    continue
                # 去空白后整段比对：同一段换了加粗标题或空格也算重复
                key = re.sub(r"\s+", "", y)
                if (key in seen or (opening and _near(y, opening, 0.72))
                        or any(_near(y, z) for z in emitted)):
                    continue
                seen.add(key)
                emitted.append(y)
                cur.append(y)
            # 近似复述被剔除后，用本讲未用过的具体事实把章节补足
            while len(cur) < (1 if j == 0 else 2) and fq:
                cand = fq.popleft()
                ck = re.sub(r"\s+", "", cand)
                if ck in seen or any(_near(cand, z) for z in emitted):
                    continue
                seen.add(ck)
                emitted.append(cand)
                cur.append(cand)
            if not cur:
                longest = max((md_text(x[0]) for x in self.items), key=len, default="")
                cur = [longest or md_text(str(self.c.get("lead") or self.meta["goal"]))]
            # 把一句话的碎片并进相邻段，保证每章讲义都是成段的讲解
            merged = []
            for y in cur:
                if merged and len(re.findall(r"[\u4e00-\u9fa5]", merged[-1])) < 90:
                    merged[-1] += "\n\n" + y
                else:
                    merged.append(y)
            # 仍偏短的段各补一条不同的本讲专属事实；概念引入章不补边界句，
            # 否则首章会平白多出「另一个需要单独留意的边界」。
            for k, y in enumerate(merged):
                if j == 0 or len(re.findall(r"[\u4e00-\u9fa5]", y)) >= 90:
                    continue
                while fq:
                    cand = fq.popleft()
                    if cand[:20] not in y:
                        merged[k] = y + "\n\n" + cand
                        break
            prose.append(merged)
        return prose


# ---------------------------------------------------------------- 整篇组装
def cognitive_stage(h2_index, total):
    """按章节在全篇的位置决定这一段承担哪一层认知任务。"""
    r = h2_index / max(1, total - 1)
    if r <= 0.30:
        return "concept"
    if r <= 0.65:
        return "mechanism"
    return "practice"


_ADVANCED_TERMS = [
    "libuv", "事件循环", "微任务", "P99", "monitorEventLoopDelay", "worker_threads",
    "背压", "BFF", "GC", "Isolate", "句柄", "熔断", "灰度", "traceId", "OWASP",
    "TLS", "Kubernetes", "GitOps", "Sentry", "火焰图", "APM", "Kafka", "Docker",
    "TypeScript", "ORM", "CSP", "JWT", "限流", "幂等", "协程", "AST", "字节码",
    "隐藏类", "Ignition", "TurboFan", "deopt", "TDZ", "retaining path",
    "http_parser", "IncomingMessage", "ServerResponse", "poll 阶段", "正则回溯", "unref",
    "AbortSignal", "AsyncLocalStorage", "粘包", "水位线", "线程池", "活跃句柄",
]
_TERM_WHERE = {
    "libuv": "L3/L5", "事件循环": "L3", "微任务": "L3", "P99": "L11",
    "monitorEventLoopDelay": "L11", "worker_threads": "L6", "背压": "L4",
    "BFF": "L8", "GC": "L5", "Isolate": "L5/L13", "句柄": "L3/L5",
    "活跃句柄": "L3/L5", "熔断": "L10", "灰度": "L12", "traceId": "L3/L11",
    "OWASP": "L10", "TLS": "L12", "Kubernetes": "L12", "GitOps": "L12",
    "Sentry": "L11", "火焰图": "L11", "APM": "L11", "Kafka": "L9",
    "Docker": "L12", "TypeScript": "L7", "ORM": "L9", "CSP": "L10",
    "JWT": "L10", "限流": "L10", "幂等": "L9", "协程": "L5",
    "AST": "L5/L13", "字节码": "L5/L13", "隐藏类": "L5", "Ignition": "L5",
    "TurboFan": "L5", "deopt": "L5", "TDZ": "L2/L3", "retaining path": "L5",
    "http_parser": "L8", "IncomingMessage": "L8", "ServerResponse": "L8",
    "poll 阶段": "L3", "正则回溯": "L5", "unref": "L3",
    "AbortSignal": "L3", "AsyncLocalStorage": "L3", "粘包": "L4",
    "水位线": "L4", "线程池": "L3/L6",
}


def hands_on_intro(meta, ex_path, c):
    """每讲开头的动手指引：命令、依赖、术语减压、结果说明，按认知阶段分档。

    零基础学员最先卡住的往往不是知识点，而是「这段代码我该怎么跑」、
    「跑出来的数怎么和讲义不一样」以及「一堆没学过的名词要不要现在查」。
    """
    n = meta["n"]
    out = [
        "**动手前先看这里**", "",
        f"- **示例**：`{ex_path}`，在仓库根目录执行 `node {ex_path}` 就能跑起来；"
        "只用 Node 内置模块，不需要先建项目或安装依赖。",
    ]
    if n <= 5:
        out.append("- **环境**：先跑一次 `node -v`，输出 `v20` 或更高即可；如果提示找不到命令，"
                   "先按[第 002 讲](/guide/setup)装好环境。这一讲的概念部分可以先读，代码等环境就绪再跑也不迟。")
        out.append("- **零基础提示**：若 `import`、`async`、对象字面量或终端命令看着陌生，"
                   "先花 30 分钟读[编程地基](/foundation/)并做完页尾六道自测，再回来继续；"
                   "主线 132 讲假定你会 JS 基本语法，那一页补的正是这段前提。")
    # 按本讲真实出现的陌生词生成清单，而不是给整阶段套同一句话
    blob = " ".join(str(c.get(k, "")) for k in
                    ("opening", "lead", "principle", "secs", "pitfalls",
                     "tables", "card", "summary", "compare", "term", "code"))
    hits = [w for w in _ADVANCED_TERMS if w in blob][:4]
    if n <= 5 and hits:
        # 第一讲是全景图，最容易把后面十几个阶段的专名一次倒给零基础读者。
        # 明确给出「本讲只需记住三件事」，把认知负荷压到可承受的范围。
        out.append(f"- **陌生名词**：这一讲会先遇到 {'、'.join(hits)} 等名字，它们都是后面阶段的主题，"
                   "现在既不用记、也不用查。L0 只需要记住三件事：语言是 JavaScript、"
                   "执行它的是引擎、给这门语言补上文件与网络能力的是运行时。")
    elif n <= 25 and hits:   # L3 起这些词就是本讲要教的，不能再标成「以后再学」
        majors = {_TERM_WHERE.get(w, "后续阶段").split("/")[0] for w in hits}
        where = "、".join(sorted(majors, key=lambda x: int(x[1:]) if x[1:].isdigit() else 99))
        out.append(f"- **陌生名词**：这一讲会先遇到 {'、'.join(hits)}；它们会在 {where} 展开，"
                   "这里按字面理解即可，不必停下来查资料。")
    if n <= 15:
        out.append("- **怎么练**：先跑通示例，按代码里 `console.log` 的先后顺序对照输出框；"
                   "再按讲义里的小练习只改一处（数值、路径或开关），看是哪一行输出跟着变。")
    else:
        out.append("- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；"
                   "再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。")
    # 时长标注里其实包含动手时间；不说明分配，零基础读者容易只读不练，
    # 那就无法达到「能独立做出来」的通关标准。
    if 74 <= n <= 78:
        # 框架章节用内置模块还原机制，不装框架；不说清楚，零基础者会以为
        # 自己已经「装过并会用」Express/Koa/Nest，直接影响对项目能力的判断。
        out.append("- **框架怎么学**：这一阶段的示例都用 Node 内置模块**还原框架的核心机制**，"
                   "不需要安装 Express / Koa / Fastify / Nest / Egg / Hono；"
                   "目的是先看清框架替你承担了哪一段。真要在项目里用，按练习里的等价写法迁移即可。")
    if 126 <= n <= 132:
        out.append("- **贯穿项目落点**：这一讲是七个里程碑之一，示例是同一套系统的一次快照，"
                   "不是独立小脚本。按[L14 阶段导览](/projects/)的目录约定把它搬进自己的仓库，"
                   "再用同一组契约测试证明行为没变。")
    minutes = int(meta.get("minutes") or 50)
    read_min = round(minutes * 0.3)
    do_min = round(minutes * 0.5)
    review_min = minutes - read_min - do_min
    out.append(f"- **时间怎么分配**：这一讲标注约 {minutes} 分钟，建议 {read_min} 分钟读讲义、"
               f"{do_min} 分钟跑与改示例、{review_min} 分钟做练习和自检；只读不练达不到通关标准。")
    out.append("- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，"
               "版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。")
    # 进阶练习常用到外部服务/框架；零基础读者不该因此卡住或以为必须装一套集群
    ext = " ".join(str(x[3]) for x in c.get("exercise", []) if len(x) > 3).lower()
    needs = [w for w in ("redis", "mongo", "mysql", "postgres", "kafka", "docker",
                         "kubectl", "artillery", "nginx", "express", "koa", "nest", "zod",
                         "tsc", "typescript", "eslint", "prettier")
             if w in ext]
    if needs:
        out.append(f"- **进阶练习**：本讲有练习会用到 {'、'.join(needs)} 等外部服务或框架；"
                   "主示例仍然零依赖可跑。没有环境时先跳过进阶练习，按讲义思路用内置模块做等价推演，"
                   "不必为了这一讲去搭一套集群。")
    code = tuple(c.get("code") or ("", "", "", "")) + ("",) * 4
    if re.search(r"另开终端|手动触发|kill -", str(code[2])):
        out.append("- **交互示例**：本讲示例需要信号或外部请求才能走完整个流程；"
                   "按示例里的提示触发后才会看到后续输出，只跑一次看不到后半段是正常的。")
    return "\n".join(out)


def dedupe_sentences(md, thr=0.62):
    """句子级去重：整段比对抓不到「前半句复述上一段、后半句才是新内容」的情形。

    例如首章连着三段都在说「幂等保证结果不变、锁保证互斥」，只是后半句换了
    角度；按段算相似度不高，按句算就能把重复的那半句去掉，留下新增的信息。
    """
    out, seen = [], []
    for block in md.split("\n\n"):
        s = block.strip()
        if (not s or s.startswith(("<", "|", "#", "```", "-", "[", "**", "---"))
                or "```" in s or s.startswith("配套示例")):
            out.append(block)
            continue
        kept = []
        for sent in re.split(r"(?<=[。！？])", s):
            t = sent.strip()
            g = _tokens(t)
            if len(t) < 14 or not g:
                kept.append(sent)
                continue
            if any(len(g & h) / len(g | h) >= thr for h in seen if h):
                continue
            seen.append(g)
            kept.append(sent)
        text = "".join(kept).strip()
        out.append(text if len(text) >= 20 else block)
    return "\n\n".join(out)


def dedupe_prose(md, spares):
    """最后一道防线：同一段实质讲解全篇只保留一次。

    讲义与组件块来自不同素材源，可能出现同一句话换个位置重复；
    去掉后续副本，若因此让某个小节变空，则用本讲未用过的具体事实补上。
    """
    seen, out, spare = set(), [], list(spares)
    for b in md.split("\n\n"):
        s = b.strip()
        key = re.sub(r"\s+", "", s)
        prose = (s and len(key) >= 45 and not s.startswith("<")
                 and not s.startswith("|") and not s.startswith("#")
                 and not s.startswith("---") and not s.startswith("[")
                 and not s.startswith("配套示例") and not s.startswith("* ")
                 and "```" not in s)
        if prose:
            if key in seen:
                if out and out[-1].strip().startswith("### "):
                    while spare:
                        cand = spare.pop(0)
                        ck = re.sub(r"\s+", "", cand)
                        if ck not in seen:
                            seen.add(ck)
                            out.append(cand)
                            break
                continue
            seen.add(key)
        out.append(b)
    return "\n\n".join(out)


def strip_dup_heads(md, titles):
    """章节标题与精讲小节自带的加粗标题重复时（如「## X」下又「**X**」），去掉后者。"""
    norm = [re.sub(r"\s+", "", t) for t in titles if t]
    lines = md.split("\n")
    out = []
    for i, line in enumerate(lines):
        m = re.match(r"^\*\*(.+?)\*\*$", line.strip())
        if m:
            # 后面紧跟表头的是表格标题，删了会让表格变成无标题的孤立块
            nxt = [x for x in lines[i + 1:i + 4] if x.strip()]
            if nxt and nxt[0].startswith("|"):
                out.append(line)
                continue
            s = re.sub(r"\s+", "", m.group(1))
            if any(s == t or (len(s) >= 6 and (s in t or t in s)) for t in norm):
                continue
        out.append(line)
    return "\n".join(out)


def render_lesson(meta, c):
    c = normalize(c)
    n = meta["n"]
    outlines = load_outlines()
    if n not in outlines:
        raise ValueError(f"第 {n:03d} 讲缺少逐讲大纲")
    instructions = parse_outline(outlines[n])

    # 先按 H2 分章，再决定每章「讲义 + 辅助材料」
    chapters, cur = [], None
    for kind, val in instructions:
        if kind == "H2":
            cur = {"title": val, "items": []}
            chapters.append(cur)
        elif cur is None:
            continue
        elif kind == "H3":
            cur["items"].append(("H3", val))
        elif kind == "B":
            cur["items"].append(("B", val))

    planner = ChapterPlanner(meta, c, chapters)
    ex_path = f"examples/lessons/{n:03d}-{meta['slug']}.mjs"

    parts = [
        "---",
        f"title: 第 {n:03d} 讲 {meta['title']}",
        f"description: {meta['goal']}；{STAGE_NAME[meta['stage']]} · {meta['level']} · 约 {meta['minutes']} 分钟",
        "---", "", f"# 第 {n:03d} 讲 · {meta['title']}", "",
        md_text(c.get("opening", "")), "",
        tag("StageHeader", [
            ("stage", STAGE_NAME[meta["stage"]], "s"),
            ("level", meta["level"], "s"),
            ("time", f"{meta['minutes']} 分钟", "s"),
            ("goal", meta["goal"], "s"),
            # 阶段综合讲要用到整个阶段的输出，只标一讲会让跳读者漏前置。
            ("prereq", meta["prereq"] + ("；需综合本阶段全部讲次"
                                        if "综合" in meta["title"]
                                        and "本阶段" not in meta["prereq"] else ""), "s"),
        ]),
        "", hands_on_intro(meta, ex_path, c), "",
    ]

    used = set()
    anchors = load_anchor().get(meta["n"], {})
    diagrams = load_diagrams()
    diag_used = False
    for idx, ch in enumerate(chapters):
        parts += ["", "## " + md_text(ch["title"]), ""]
        # 破题段紧跟标题，先兑现标题里的知识点，再展开讲义与小节
        anchor = anchors.get(idx + 1, "")
        if anchor:
            parts += [md_text(anchor), ""]
        # 图只挂在「标题确实在讲这个机制」的那一章，破题段之后、讲义之前；
        # 一张图一讲最多一次，不按阶段模板铺开。
        diag = diagrams.get(n)
        if diag and not diag_used and diag["match"] in ch["title"]:
            parts += [tag("ConceptDiagram", [
                ("type", diag["type"], "s"),
                ("title", diag["title"], "s"),
                ("labels", "|".join(diag["labels"]), "s"),
                ("caption", diag["caption"], "s")]), ""]
            diag_used = True
        # 讲义按 H3 分段：H2 下先讲主体，每个 H3 子节再承接一段，
        # 保证小节不是空目录项，也保持「由浅入深」的阅读顺序。
        paras = list(planner.prose[idx])
        h3s = [val for kind, val in ch["items"] if kind == "H3"]
        # 大纲里每个 H3 原本挂着 secN 精讲小节；优先让 H3 认领自己名下的
        # 那段正文，其次才按小节标题选，避免「版本节奏」小节讲启动参数。
        h3_secs, cur = [], -1
        for kind, val in ch["items"]:
            if kind == "H3":
                cur += 1
                h3_secs.append([])
            elif kind == "B" and cur >= 0 and val.startswith("sec") and val[3:].isdigit():
                h3_secs[cur].append(int(val[3:]))
        secs = c.get("secs", [])
        head = paras[:1]
        pool = paras[1:]
        # 只有「名下没有 secN」的 H3 才需要从讲义池里按标题挑一段
        picked = {}
        for k, h in enumerate(h3s):
            if k < len(h3_secs) and h3_secs[k]:
                continue
            if not pool:
                break
            q = _tokens(h)
            best = max(range(len(pool)),
                       key=lambda pi: len(q & _tokens(pool[pi])) /
                       (len(_tokens(pool[pi])) ** 0.5 + 1))
            picked[k] = pool.pop(best)
        head += pool
        for para in head:
            parts += [para, ""]
        ti = 0
        # 讲义之后才是辅助材料：代码、表格、练习、检测、速记卡
        for kind, val in ch["items"]:
            if kind == "H3":
                parts += ["", "### " + md_text(val), ""]
                si = h3_secs[ti][0] if ti < len(h3_secs) and h3_secs[ti] else None
                if si is not None and si < len(secs):
                    st, sb = secs[si]
                    parts += ["**" + md_text(str(st)) + "**", "", md_text(str(sb)), ""]
                else:
                    parts += [picked.get(ti, planner.spare), ""]
                ti += 1
                continue
            if val in planner.absorbed or val in used:
                continue
            used.add(val)
            rendered = render_block(val, meta, c, n, None)
            if rendered:
                parts += [rendered, ""]

    prev_path = LESSONS[n - 2]["path"] if n > 1 else "/guide/"
    next_path = LESSONS[n]["path"] if n < len(LESSONS) else "/about/"
    # 每讲给出可勾选的达标判据：通关不是「读完了」，而是「能独立做出来」。
    # 四条都从本讲自己的目标、练习与易错点派生，不是通用口号。
    goal = md_text(str(meta.get("goal") or "").strip().rstrip("。"))
    exs = list(c.get("exercise", []))
    pfs = list(c.get("pitfalls", []))
    # 第一条不能是「复述本讲目标」——那是循环判据，零基础者照念一遍就能勾，
    # 却什么能力都没证明。改成合上讲义解释本讲的核心结论并举出实跑证据。
    cards = [str(x).strip() for x in c.get("card", []) if str(x).strip()]
    thesis = str(cards[0]).strip() if cards else str(meta.get("goal") or "").strip()
    # VitePress 默认不启用 GFM 任务列表，`- [ ]` 会以字面量显示；改用站内
    # 已有的 CheckList 组件，得到真正可勾选、可本地保存状态的清单。
    # 组件里是纯文本插值，传入原始文本并去掉 Markdown 反引号，避免出现字面 `。
    raw_items = [
        f"合上讲义，能用自己的话解释「{thesis}」，并举出本讲示例里的一处输出说明它为什么成立。",
        f"能在终端跑通 node {ex_path}，并说出输出里每一行对应代码的哪一句。",
    ]
    if exs:
        raw_items.append(f"能独立完成「{str(exs[0][0]).strip()}」：{str(exs[0][1]).strip()}")
    if pfs:
        raw_items.append(f"遇到「{str(pfs[0][0]).strip()}」时，能说出原因并给出修正："
                         f"{str(pfs[0][2]).strip()}")
    items = [re.sub(r"\s+", " ", x).replace("`", "").strip() for x in raw_items]
    parts += ["", tag("CheckList", [
        ("id", f"LESSON-{n:03d}", "s"),
        ("title", "本讲达标判据 · 四条都能做到，再点顶部「标记学完」", "s"),
        ("items", items, "j")]), ""]
    parts += ["---", "",
              md_text(f"配套示例：`{ex_path}`，运行 `node {ex_path}` 即可复现本讲主示例。"),
              "", f"[上一讲]({prev_path}) · [返回课程总目录](/guide/curriculum) · [下一讲]({next_path})"]
    md = "\n".join(parts).rstrip() + "\n"
    titles = [ch["title"] for ch in chapters]
    titles += [v for ch in chapters for k, v in ch["items"] if k == "H3"]
    return dedupe_prose(strip_dup_heads(md, titles), planner.fillers).rstrip() + "\n"


def count_components(md):
    names = ["StageHeader", "Callout", "LineByLine", "OutputBox", "ConceptDiagram",
             "FlowTimeline", "ArchBlueprint", "SequenceDiagram", "Compare", "CodeTabs",
             "Quiz", "Predict", "FillBlank", "Exercise", "KnowledgeCard", "Term",
             "CheckList", "StepBox", "StepLab"]
    found = {}
    for name in names:
        k = len(re.findall(r"<" + name + r"\s", md))
        if k:
            found[name] = k
    return found
