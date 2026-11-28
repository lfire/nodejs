# -*- coding: utf-8 -*-
"""全站生成器：唯一数据源 -> 全部 Markdown / 组件数据 / 配置 / 示例代码。

运行：python3 tools/course/gen_course.py
之后执行 npm run build 与 python3 tools/course/verify.py。
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

from course_data import (STAGES, LESSONS, SCENARIOS, SCENARIO_CATS, TOPICS,
                         APPENDIX, VALID_DIRS)
from render_lesson import (render_lesson, normalize, count_components, esc, tag,
                           md_cell, spread_options, mark_inline_code)
import site_templates as T
from foundation_page import PAGE as FOUNDATION_PAGE
from senior_page import PAGE as SENIOR_PAGE

DOCS = ROOT / "docs"
VP = DOCS / ".vitepress"
CONTENT_DIR = HERE / "content"
TOPIC_SRC = HERE / "topics"

STAGE_BY_KEY = {s[0]: s for s in STAGES}
LESSON_BY_N = {l["n"]: l for l in LESSONS}

# 专题 -> 关联讲次（专题页的实质内容由这些讲次聚合，不会与正文脱节）
TOPIC_RELATED = {
    "web-security": [92, 93, 94, 95, 96, 97, 99, 100],
    "apm": [101, 102, 103, 106, 108],
    "elk-sentry": [101, 104, 105, 108],
    "graceful-exit": [59, 60, 107, 114, 118],
    "load-balancing": [110, 112, 113, 114, 118],
    "memory-leak": [47, 48, 49, 53, 103],
    "testing-deep": [66, 67, 68, 69, 71],
    "cli-scaffold": [22, 25, 28, 126],
    "framework-compare": [74, 75, 76, 77, 78, 131],
    "ts-nodejs": [63, 64, 65, 70, 77],
    "interview": [7, 8, 12, 13, 26, 27, 28, 30],
    "reference-map": [1, 2, 3, 4, 5],
}

TOPIC_INTRO = {
    "web-security": "这一专题把散落在安全阶段与 Web 阶段的攻击面整理成一条完整防线：先画清信任边界，再逐项给出服务端可落地的校验代码，最后用安全网关把校验、限流、鉴权与审计串起来。",
    "apm": "监控不是把图表堆满屏幕，而是让「这个服务是不是快不行了」有一个可判定的答案。这里从指标口径讲到火焰图采样，再到看板与告警联动。",
    "elk-sentry": "日志回答「发生了什么」，错误聚合回答「哪一类问题在变多」。两者建模方式不同：一个按字段检索，一个按指纹去重。",
    "graceful-exit": "发布事故大多不是新版本有 bug，而是旧连接在切换瞬间被硬切断。这一专题把信号、连接排空、健康探针与灰度策略放在同一条时间线上解释。",
    "load-balancing": "从四层转发到七层路由，再到 RPC 侧的服务发现，负载均衡的难点从来不是算法本身，而是会话保持、健康摘除与权重更新带来的副作用。",
    "memory-leak": "内存泄漏排查的关键不是会用工具，而是知道该在什么时间点取两次快照、对比哪一类对象、沿着哪条引用链往回追。",
    "testing-deep": "测试的价值不在覆盖率数字，而在于它能否在改动之后给出可信的失败信号。这里把用例组织、替身隔离、压测基线与有效性评估放在一起看。",
    "cli-scaffold": "脚手架是很多人第一个真正发布的 Node 包：参数解析、交互式问答、远程模板下载、进度反馈、全局指令注册，每一步都会踩到运行时知识。",
    "framework-compare": "同一个业务用五种框架各写一遍，比读五份文档更能看清设计哲学：中间件模型、上下文封装、schema 序列化、依赖注入与约定式目录各自解决了什么。",
    "ts-nodejs": "TypeScript 接入 Node 工程的难点在配置矩阵与边界：模块系统、编译目标、声明文件、运行时校验如何共存，而不只是把 .js 改成 .ts。",
    "interview": "异步执行顺序、Promise 链、闭包与 this 是面试里最高频也最容易背错答案的四组题。这里不背结论，全部用可运行代码推一遍。",
    "reference-map": "把两门参考课程的每一章映射到本站讲次，标出哪些主题被展开、哪些被合并、哪些补了参考课没有的底层章节，并给出三条选路建议。",
}

# 概念图节点文字一律手写短标签。此前用「标题[:12]」自动截断，会切出
# 「LVS / N」「TypeScri」「worker_threa」这半个单词，零基础读者根本读不通；
# 节点框宽只有约 158px，长标题本来也不该整段塞进去。
# 结构：(四个节点文字, 图片说明)
STAGE_DIAGRAM = {
    "guide":        (["建立地图", "Node 是什么", "环境与工具", "一次请求链路"], "先看整体位置，再装好环境，最后读懂一次请求"),
    "basics":       (["语言地基", "作用域与闭包", "异步与迭代", "原型与 this"], "语言语义是后面所有运行时机制的共同前提"),
    "runtime":      (["运行时与包", "V8 / libuv", "CommonJS / ESM", "CLI 与发布"], "从架构分层到模块系统，再到可发布的包"),
    "async":        (["一次 tick", "六阶段顺序", "微任务与 nextTick", "定时器与取消"], "调度顺序决定输出顺序，边界决定什么时候该停"),
    "stream":       (["流与字节", "四种流", "背压与水位", "TCP / HTTP 边界"], "大数据不靠一次性读入，靠流与背压逐段处理"),
    "core":         (["底层机制", "编译与隐藏类", "GC 与堆布局", "句柄生命周期"], "性能问题最终要落到编译、内存与句柄这三层"),
    "concurrency":  (["多核与隔离", "cluster 主从", "worker_threads", "进程守护"], "先分清进程与线程，再决定状态怎么共享"),
    "engineering":  (["工程化", "项目结构", "类型设计", "测试与发布"], "把个人写法变成团队可复现的交付流程"),
    "web":          (["Web 服务", "原生 http", "中间件与路由", "框架横向对照"], "先自己实现一遍，才看得清框架替你做了什么"),
    "data":         (["数据层", "SQL 与连接池", "MongoDB / Redis", "消息队列与一致性"], "每一类存储都有自己的事务与一致性边界"),
    "security":     (["安全与稳定", "OWASP 攻击面", "注入与越权", "限流与兜底"], "信任边界画清楚，校验放在服务端，失败要有兜底"),
    "observability":(["可观测", "结构化日志", "指标与火焰图", "追踪与复盘"], "日志看发生了什么，指标看是否变坏，追踪看慢在哪"),
    "deploy":       (["部署与高可用", "Nginx / TLS", "负载均衡 / 灰度", "容器与 GitOps"], "发布链路每一层都要能回滚，故障实例要能被摘除"),
    "advanced":     (["资深进阶", "源码与启动", "V8 Isolate", "优化与运行时"], "从能写服务，到能解释并改造运行时本身"),
    "projects":     (["贯穿实战", "脚手架", "原生服务与重构", "集群化收束"], "七个里程碑把前面所有阶段拼成一套可上线系统"),
}

TOPIC_DIAGRAM = {
    "web-security":      (["盘点攻击面", "注入与越权", "会话与令牌", "校验与兜底"], "按攻击面逐层收窄，每一层都要有服务端校验"),
    "apm":               (["定义指标口径", "采集与采样", "火焰图定位", "看板与告警"], "先让指标可判定，再让定位有证据"),
    "elk-sentry":        (["日志结构化", "索引与检索", "错误指纹聚合", "告警降噪"], "日志按字段查，错误按指纹聚合，两条链路互补"),
    "graceful-exit":     (["SIGTERM 信号", "连接排空", "健康探针", "灰度与回滚"], "发布不断连的关键，是把摘流窗口排在所有超时之前"),
    "load-balancing":    (["四层转发", "七层路由", "算法与健康摘除", "RPC 侧均衡"], "从传输层到应用层，越往上可用来路由的信息越多"),
    "memory-leak":       (["建立基线", "两次堆快照", "retaining path", "验证修复"], "泄漏排查靠对比，不靠一次快照的绝对数值"),
    "testing-deep":      (["用例组织", "替身与隔离", "压测基线", "有效性评估"], "测试能给出可信的失败信号，才算真的有用"),
    "cli-scaffold":      (["参数解析", "交互式问答", "模板下载", "发布到 npm"], "一个可发布的 CLI 要覆盖从输入到分发的完整闭环"),
    "framework-compare": (["中间件模型", "上下文封装", "schema 序列化", "依赖注入与约定"], "同一业务换几种适配层，差异集中在控制流与目录约定"),
    "ts-nodejs":         (["配置矩阵", "类型设计", "声明文件", "发布与边界"], "类型只在编译期生效，运行时校验仍要自己做"),
    "interview":         (["执行顺序", "Promise 链", "闭包与 this", "手写验证"], "不背结论，用可运行代码把每一题推一遍"),
    "reference-map":     (["课程章节映射", "已展开主题", "补遗落点", "三条选路"], "把参考课程的结构对齐到本站的递进路线"),
}


def clip_text(s, limit):
    """摘要截断到词/句边界：不切英文单词，不留悬空连词，末尾补省略号。"""
    s = re.sub(r"\s+", " ", str(s)).strip()
    if len(s) <= limit:
        return s
    cut = s[:limit]
    if (re.search(r"[A-Za-z0-9_./-]$", cut)
            and re.match(r"[A-Za-z0-9_./-]", s[limit:limit + 1])):
        marks = list(re.finditer(r"[\s、，,；;/：:（）()]", cut))
        cut = cut[:marks[-1].start()] if marks else re.sub(r"[A-Za-z0-9_./-]+$", "", cut)
    cut = re.sub(r"[、，,；;/：:与和及的]$", "", cut).strip()
    return cut + "…" if cut else s[:limit]


def load_content():
    C = {}
    for f in sorted(CONTENT_DIR.glob("part_*.py")):
        spec = importlib.util.spec_from_file_location(f.stem, f)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        C.update(mod.C)
    missing = [l["n"] for l in LESSONS if l["n"] not in C]
    if missing:
        raise SystemExit(f"缺少 {len(missing)} 讲的正文数据：{missing[:20]} ...")
    return {k: normalize(v) for k, v in C.items()}


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    # 所有生成页面统一在落盘前补正文内联代码标记，保证 132 讲与导览/专题/附录一致。
    if path.suffix == ".md":
        text = mark_inline_code(text)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


# ---------------------------------------------------------------- 132 讲
def gen_lessons(C):
    stats = {}
    for meta in LESSONS:
        n = meta["n"]
        md = render_lesson(meta, C[n])
        write(DOCS / f"{meta['dir']}/{meta['slug']}.md", md)
        stats[n] = count_components(md)
    return stats


# 每阶段的「能独立交付」必须是可判定的动作，不能用阶段内容概要冒充判据
PASS_CRITERIA = {
    "L0": "能跑通任意一个 `.mjs` 示例，并用一句话说清语言、引擎、运行时、框架各自负责什么",
    "L1": "能不运行代码就推导闭包、this、类型转换的输出，并解释为什么",
    "L2": "能独立建一个可发布的包，说清 CommonJS / ESM 的差别与锁文件的作用",
    "L3": "能预测含微任务、定时器与 IO 回调的输出顺序，并用 AbortSignal 取消一次等待",
    "L4": "能用流处理超过内存大小的文件，并解释背压怎么一路传回源流",
    "L5": "能用两次堆快照对比定位一处泄漏，并说出火焰图与堆快照各自回答什么问题",
    "L6": "能判断一个 CPU 密集任务该进 worker_threads 还是子进程，并说清状态怎么传",
    "L7": "能把 lint / typecheck / test 串成一条命令，并写出带边界断言的单测",
    "L8": "能用原生 http 搭出路由与请求体限制，再说清框架替你承担了哪几层",
    "L9": "能为注册接口设计唯一索引兜底、加盐哈希与幂等键，并说明事务边界在哪",
    "L10": "能对一个接口列出注入、越权、CSRF 的具体防线，并配好限流与统一错误响应",
    "L11": "能用结构化日志、指标与火焰图定位一次 P99 恶化，并写出带证据链的复盘",
    "L12": "能配出 Nginx 超时预算、灰度阈值与就绪探针，并说明什么条件触发回滚",
    "L13": "能读一次 CPU profile 指出热路径，并写出带代价与重评条件的架构决策",
    "L14": "能把七个里程碑落成同一个仓库，换框架不改 service，并跑通结业验收四条",
}

GRADUATION = """## 通关标准：什么时候算「达到高级工程师」

读完全部 132 讲、把所有检测题答对，都**不等于通关**。这套教程的通关判据是下面八条可验证的动作——它们按工程师的实际职责组织，而不是按知识点罗列。每条都能对应到具体讲次或[高级实战手册](/senior/)。

| # | 通关判据（要能真的做出来） | 主要出处 |
| --- | --- | --- |
| 1 | 在一个空仓库里，从脚手架一路搭到可灰度、可观测、可容灾的集群，给出目录结构与启动命令，并通过[L14 结业验收四条](/projects/) | L14 · 126–132 |
| 2 | 写出一份有约束、非目标、被否决方案、代价与重评条件的设计文档，并据此做一次技术选型 | [125 讲](/advanced/capstone) |
| 3 | 对一次线上 P99 恶化，给出「建立基线 → 剖析 → 只改热点 → 同基线验证」的闭环与前后数据 | [103 讲](/observability/apm-flame) · [122 讲](/advanced/optimization) |
| 4 | 接手一个没有测试的遗留服务，给出不停机、新旧共存、每步可回退的渐进改造计划 | [084 讲](/data/orm) · [114 讲](/deploy/release-strategy) · [高级实战手册](/senior/) |
| 5 | 用峰值 QPS、耗时分布、连接池上限与 SLO 算出实例数，指出瓶颈层，并说明预算减半时先牺牲哪个指标 | [103 讲](/observability/apm-flame) · [116 讲](/deploy/k8s) · [高级实战手册](/senior/) |
| 6 | 在多包仓库里改一行底层代码后，判断要发布哪几个包、按什么顺序、如何验证外部安装，并说明整组回滚怎么做 | [070 讲](/engineering/release) · [117 讲](/deploy/cicd) · [高级实战手册](/senior/) |
| 7 | 设计灰度阈值与自动回滚，并在预发完成一次「发布 → 注入故障 → 自动回滚 → 复盘」演练，交出四段时间点与证据 | [114 讲](/deploy/release-strategy) · [116 讲](/deploy/k8s) · [132 讲](/projects/high-availability) |
| 8 | 能把一个机制讲给没学过的人听，并设计出能诊断误区（而不是考记忆）的检测题 | 全站教学结构 |

### 四级里程碑

| 层级 | 覆盖阶段 | 达标记号 |
| --- | --- | --- |
| 入门通关 | L0–L2 | 能独立运行示例、改一处看输出变化、建出可发布的包 |
| 进阶通关 | L3–L7 | 能推导异步输出顺序、用流处理大数据、给项目配上测试与类型 |
| 高阶通关 | L8–L12 | 能独立交付一个分层清晰、有鉴权、可观测、能灰度回滚的服务 |
| **通关（高级工程师）** | L13–L14 + 高级实战手册 | 上表八条全部能做到，且结业项目能真的跑起来 |

**怎么自测**：找一位同事（或对着录音）逐条讲这八件事，每讲一条都要能拿出可运行的代码、配置或文档作为证据。八条里有三条以上讲不清，就回到对应阶段补，而不是继续往后翻——高级工程师的差距通常不在「没读过」，而在「没独立做过一遍」。

零基础读者的额外前提：先完成[编程地基](/foundation/)页尾六道自测，再按[开始之前](/guide/before-you-start)的路线推进；每讲末尾都有「本讲达标判据」，四条做不到就不要点「标记学完」。

"""

CAPSTONE_DELIVERY = """## 把七个里程碑落成同一个仓库

第 126–132 讲各有一个可直接运行的 `.mjs` 示例。它们不是七个互不相干的小脚本，而是**同一套系统的七次快照**：每讲都在上一讲的产物上换掉或加厚一层。如果只把示例跑一遍就翻页，学完手里还是空的；要真正通关，请在自己的仓库里按下面的约定把它一层层长出来。

| 目录 / 文件 | 来自里程碑 | 这一层负责什么 |
| --- | --- | --- |
| `bin/cli.mjs`、`src/args`、`src/prompt`、`src/template` | 126 脚手架 | 命令入口、参数解析、模板下载与原子落地 |
| `src/server`、`src/router`、`src/body`、`src/static`、`src/handlers` | 127 原生服务 | 不依赖框架的 HTTP 基线，五层单向依赖 |
| `src/controllers`、`src/service`、`src/repository` | 128 框架重构 | 业务规则与数据访问分离，HTTP 适配层可替换 |
| `src/validation`、`src/auth`、`src/repository/mongo` | 129 持久化 | 边界校验、加盐慢哈希、JWT 与唯一索引 |
| `src/media`、`src/cache`、`src/events` | 130 内容平台 | 预签名上传、游标分页、幂等事件与热度 |
| `adapters/koa`、`adapters/egg`、`adapters/nest` | 131 框架对照 | 三种适配层共用同一套 service/repository |
| `deploy/`、`config/`、`src/health` | 132 集群化 | 探针、灰度阈值、优雅退出与容灾降级 |

具体做法：每读完一讲，把示例里的函数搬进对应文件，然后跑**同一组黑盒契约测试**断言行为没变；断言一个字都不改、全绿，才算这一层重构成功。这也是第 127 讲先要求你写契约测试的原因——没有它，后面六次替换都无法证明是重构而不是改写。

教程里的 `.mjs` 刻意做成零依赖最小复现片段，是为了让你在任何一台装了 Node 的机器上都能跑通；真实项目按上表落地时才会引入框架、数据库与对象存储，那部分在对应讲次里都给了替换路径与配置要点。[开始之前](/guide/before-you-start)说的「不需要装任何东西」指的是跑通示例，不是指最终交付不能是一套完整系统。

""" + "\n" + tag("CheckList", [
    ("id", "CAPSTONE-GRADUATION", "s"),
    ("title", "结业验收 · 四条都做到，才算走完这条线", "s"),
    ("items", [
        "node bin/cli.mjs --help 能打印完整用法；npm test 里契约测试全绿",
        "换掉 adapters/ 里的框架，src/service 与 src/repository 一行都不用改",
        "给进程发 SIGTERM 后连接排空、进程自然退出，就绪探针能正确摘流",
        "deploy/ 的配置能说清副本数、灰度阈值、回滚条件与 RPO/RTO",
    ], "j")]) + "\n"

# ---------------------------------------------------------------- 阶段导览
def gen_stage_pages(C):
    for idx, (key, slug, name, tagline, color, (a, b), intro) in enumerate(STAGES):
        lessons = [l for l in LESSONS if a <= l["n"] <= b]
        prev = STAGES[idx - 1] if idx > 0 else None
        nxt = STAGES[idx + 1] if idx < len(STAGES) - 1 else None
        rows = ["| 讲次 | 标题 | 难度 | 时长 | 这一讲要拿下什么 |", "| --- | --- | --- | --- | --- |"]
        for l in lessons:
            rows.append(f"| {l['n']:03d} | [{l['title']}]({l['path']}) | {l['level']} | {l['minutes']} 分钟 | {md_cell(l['goal'])} |")
        levels = {}
        for l in lessons:
            levels[l["level"]] = levels.get(l["level"], 0) + 1
        level_desc = " / ".join(f"{k} {v} 讲" for k, v in levels.items())
        parts = [
            "---", f"title: 阶段导览 · {name}",
            f"description: {tagline}；{len(lessons)} 讲，{level_desc}。", "---", "",
            f"# 阶段导览 · {name}", "", intro, "",
            tag("StageHeader", [("stage", name, "s"), ("level", "阶段导览", "s"),
                                ("time", f"{len(lessons)} 讲", "s"), ("goal", tagline, "s"),
                                ("prereq", f"无（第 {a:03d} 讲起）" if idx == 0 else STAGES[idx-1][2], "s")]),
            "", "## 本阶段的能力画像", "",
            "| 维度 | 说明 |", "| --- | --- |",
            f"| 讲次范围 | 第 {a:03d} – {b:03d} 讲，共 {len(lessons)} 讲 |",
            f"| 难度分布 | {level_desc} |",
            f"| 起点 | {clip_text(intro, 52)} |",
            f"| 出口能力 | {tagline} |",
            f"| 阶段综合 | [{lessons[-1]['title']}]({lessons[-1]['path']}) |", "",
            tag("Callout", [("type", "idea", "s"), ("title", "怎么读这个阶段", "s"),
                            ("text", "每讲都由问题场景切入，先跑通最小实现，再追原理，最后落到工程约束与自检清单。阶段末的综合讲会把这些散点收成一个可运行项目；时间紧的话可以先读综合讲，再回补不熟的小节。", "s")]),
            "", "## 本阶段讲次", "", "\n".join(rows), "",
            "## 阶段路线图", "",
            tag("ConceptDiagram", [("type", "layers3", "s"), ("title", f"{name} · 分层视角", "s"),
                                   ("labels", "|".join(STAGE_DIAGRAM[slug][0]), "s"),
                                   ("caption", STAGE_DIAGRAM[slug][1], "s")]),
            "", tag("CheckList", [("id", f"STAGE-{key}", "s"), ("title", f"{name} · 阶段自检", "s"),
                                  ("items", [
                                      f"能用自己的话复述本阶段解决的核心问题：{clip_text(tagline, 30)}",
                                      "能独立跑通阶段综合讲里的项目，并解释每个关键决策",
                                      "能说出本阶段至少三个易错点及对应的排查顺序",
                                      "能把本阶段的输出接到下一阶段的入口上",
                                  ], "j")]),
            "", "## 前后衔接", "",
            f"- 上一阶段：{'[' + prev[2] + '](/' + prev[1] + '/)' if prev else '本站起点，先读[开始之前](/guide/before-you-start)'}",
            f"- 下一阶段：{'[' + nxt[2] + '](/' + nxt[1] + '/)' if nxt else '[课程总目录](/guide/curriculum)'}", "",
            (CAPSTONE_DELIVERY if key == "L14" else ""),
            "[返回课程总目录](/guide/curriculum)",
        ]
        write(DOCS / f"{slug}/index.md", "\n".join(parts))


# ---------------------------------------------------------------- 导学页
def gen_guide_pages():
    stage_rows = ["| 阶段 | 主题 | 讲次 | 你会获得什么 |", "| --- | --- | --- | --- |"]
    for key, slug, name, tagline, color, (a, b), intro in STAGES:
        stage_rows.append(f"| [{key} · {name}](/{slug}/) | {md_cell(name.split(' · ')[-1])} | {a:03d}–{b:03d} | {md_cell(tagline)} |")

    before = [
        "---", "title: 开始之前 · 教程使用说明",
        "description: 这套 Node.js 教程写给谁、怎么排的、站点交互怎么用，以及卡住时按什么顺序排查。", "---", "",
        "# 开始之前：先把地图摊开", "",
        "这一页不教语法，只回答三个问题：这套教程是什么、写给谁、你该怎么用。花五分钟读完，后面 132 讲会顺很多。", "",
        "## 教程写给谁", "",
        "| 你是 | 建议路线 | 说明 |", "| --- | --- | --- |",
        "| 完全没写过代码 | 先读[编程地基](/foundation/)，再从第 001 讲顺序读 | 变量、函数、数组、终端这些基本语法不在 132 讲里，地基页补的就是这一段 |",
        "| 会写 JS，没写过服务端 | 从第 001 讲顺序读 | 前五个阶段把运行时与异步补齐，不要跳 |",
        "| 写过前端，想转全栈 | 从 L2 运行时切入，回补 L1 | 你已经熟悉 JS，重点补模块系统、事件循环与 IO |",
        "| 已经在写 Node 服务 | 直接按短板选 L5 / L10 / L11 / L12 | 用[能力自评](/practice/interview)定位缺口 |",
        "| 只想查一个具体问题 | 用顶部搜索或[速查表](/practice/cheatsheet) | 站内全文搜索索引在构建时生成 |", "",
        "**关于「零基础」这件事要说清楚**：L1「JavaScript 语言地基」讲的是作用域、闭包、原型、this 与 Promise 状态机，"
        "属于「已经会写基本代码之后」才需要弄清的语言语义，不是从变量开始教的语法入门。"
        "如果你连 `const`、函数、数组、终端命令都还没用过，请先花 30 分钟读[编程地基](/foundation/)并做完页尾六道自测，"
        "再进第 001 讲。直接跳到 001 会同时撞上 `import`、`createServer`、`async` 和对象字面量——那不是能力问题，是顺序问题。", "",
        "**通关不是「读完了」**：每讲末尾都有四条「本讲达标判据」，全站终点是[通关标准与能力自评](/practice/interview)"
        "里的八条可验证动作——要能拿出可运行的代码、配置或文档作为证据，而不只是答对检测题。"
        "只读不练达不到这个标准，这也是每讲都给出读 / 跑 / 练时间预算的原因。", "",
        "## 十五个阶段的能力地图", "", "\n".join(stage_rows), "",
        "## 最低环境要求", "",
        "- Node.js 20 或更高的 LTS 版本；个别讲次会提到 22 的新行为，但主线不依赖。",
        "- 一个能跑终端的编辑器；调试器与版本管理的用法在[第 002 讲](/guide/setup)一带装好。",
        "- 不需要数据库、云服务或密钥：所有主示例只用 Node 内置模块，重依赖片段会给出跳过提示。", "",
        "## 先确认环境能跑起来", "",
        "打开终端，执行一次：", "",
        "```bash", "node -v", "```", "",
        "输出 `v20.x.x` 或更高就可以开始；若提示找不到命令，先到 Node.js 官网下载 LTS 安装包，"
        "或按[第 002 讲](/guide/setup)用版本管理器安装。"
        "本站所有主示例都是仓库里的 `.mjs` 文件，在仓库根目录执行 `node examples/lessons/编号-名称.mjs` 即可，"
        "不需要先建项目、也不需要 `npm install`。", "",
        "讲义里展示的运行结果只示意**格式**：Node 版本、进程号、内存大小、耗时这些数值随机器而变，"
        "以你自己终端里跑出来的为准，和讲义数字不一样不代表写错了。", "",
        "## 站点交互组件怎么用", "",
        "| 组件 | 你要做什么 | 它解决什么 |", "| --- | --- | --- |",
        "| 逐行拆解（入门讲次） | 点代码里的任意一行 | 看这一行在做什么，不用猜 |",
        "| 运行结果 / 猜输出 | 先自己想，再点揭晓 | 主动回忆比多看一遍有效 |",
        "| 随堂检测 / 代码填空 | 提交后看逐项解析 | 答错会解释错在哪 |",
        "| 概念图 | 点击放大、滚轮缩放、拖拽 | 抽象机制可以看着讲 |",
        "| 上线自检清单 | 逐条勾选，状态存在本地 | 把「知道」变成「做过」 |",
        "| 标记学完 | 每讲顶部点一下 | 按 15 个阶段汇总进度，只在浏览器本地 |", "",
        "## 一讲是怎么组织的", "",
        "每讲都从一段专属引入开始，交代它承接上一讲的哪个问题；紧接着「动手前先看这里」写清示例怎么跑、结果怎么对；随后是可运行的最小实现（L0–L1 入门讲次另配逐行拆解），再往底层追原理，最后落到工程约束、易错点、自检清单与练习。章节数量与顺序按主题决定，不套统一模具；难度越高的讲次，剖析与验证的比重越大。", "",
        tag("Callout", [("type", "tip", "s"), ("title", "卡住时按这个顺序排查", "s"),
                        ("text", "① 先跑本讲的配套示例文件，确认环境与代码一致；② 看「常见错因」表，对照是不是同类问题；③ 回到上一讲的出口能力，确认前置没跳；④ 用[常见坑](/practice/pitfalls)与[FAQ](/practice/faq)查同类现象；⑤ 还不行就看[能力自评](/practice/interview)定位缺口。", "s")]),
        "", "## 入口", "",
        "- [编程地基 · 从没写过代码到能读第 001 讲](/foundation/)（零基础先读这一页）",
        "- [通关标准与能力自评](/practice/interview)：学完到底算不算高级工程师，八条可判定判据",
        "- [第 001 讲 · 开篇](/guide/what-is-nodejs)",
        "- [完整课程总目录](/guide/curriculum)",
        "- [专题补遗](/topics/) · [高级实战手册](/senior/) · [配套示例代码](/examples/) · [练习与速查](/practice/)", "",
        "[关于本站](/about/) · [本地运行与 Pages 部署](/about/deploy)",
    ]
    write(DOCS / "guide/before-you-start.md", "\n".join(before))

    cur = ["---", "title: 课程总目录（132 讲）",
           "description: 15 个阶段、132 讲、12 篇专题与 6 个附录页的完整目录。", "---", "",
           "# 课程总目录", "",
           "本站共 15 个阶段、132 讲。编号连续，前一讲的输出即后一讲的前置；每阶段末尾有一讲综合实战。", "",
           "**先看终点再选路线**：[通关标准与能力自评](/practice/interview)给出从零基础到高级工程师的四级里程碑与八条可判定判据，"
           "每讲末尾还有四条「本讲达标判据」。零基础读者先读[编程地基](/foundation/)并做完页尾六道自测，"
           "再按[开始之前](/guide/before-you-start)选路线；只读不练不算通关。", ""]
    for key, slug, name, tagline, color, (a, b), intro in STAGES:
        cur += [f"## {key} · [{name}](/{slug}/)", "", f"{tagline}", "",
                "| 编号 | 讲次 | 难度 | 时长 |", "| --- | --- | --- | --- |"]
        for l in [x for x in LESSONS if a <= x["n"] <= b]:
            cur.append(f"| {l['n']:03d} | [{l['title']}]({l['path']}) | {l['level']} | {l['minutes']} 分钟 |")
        cur.append("")
    cur += ["## 专题补遗", "", "| 专题 | 主题 | 难度 |", "| --- | --- | --- |"]
    for t in TOPICS:
        cur.append(f"| [{t['title']}]({t['path']}) | {md_cell(t['desc'])} | {t['level']} |")
    cur += ["", "## 附录与工具页", "",
            "| 页面 | 用途 |", "| --- | --- |"]
    for slug, title, _ in APPENDIX:
        cur.append(f"| [{title}](/practice/{slug}) | {md_cell(title)}，按主题检索与自测 |")
    cur += ["| [配套示例代码](/examples/) | 132 个可运行的 .mjs 文件索引 |",
            "| [开始之前](/guide/before-you-start) | 教程定位与站点用法 |",
            "| [关于本站](/about/) | 内容编排与维护说明 |"]
    write(DOCS / "guide/curriculum.md", "\n".join(cur))


# ---------------------------------------------------------------- 专题补遗
def gen_topics(C):
    idx_rows = ["| 专题 | 主题 | 难度 | 内容摘要 |", "| --- | --- | --- | --- |"]
    for t in TOPICS:
        idx_rows.append(f"| [{t['title']}]({t['path']}) | {t['theme']} | {t['level']} | {md_cell(t['desc'])} |")
        related = TOPIC_RELATED[t["slug"]]
        parts = [
            "---", f"title: {t['title']}", f"description: {t['desc']}", "---", "",
            f"# {t['title']}", "", TOPIC_INTRO[t["slug"]], "",
            tag("Callout", [("type", "idea", "s"), ("title", "专题与主线的关系", "s"),
                            ("text", f"本专题把主线里 {len(related)} 讲的相关知识收束到一处，便于按问题查；每节都给出回到主线的链接，不会脱节。", "s")]),
            "", "## 对应的主线讲次", "",
            "| 讲次 | 主题 | 难度 | 在这里补什么 |", "| --- | --- | --- | --- |",
        ]
        for k, n in enumerate(related):
            m = LESSON_BY_N[n]
            parts.append(f"| {n:03d} | [{m['title']}]({m['path']}) | {m['level']} | {md_cell(clip_text(C[n].get('principle', ''), 60))} |")
        parts += ["", "## 关键要点深潜", ""]
        for i, n in enumerate(related[:6], 1):
            m, c = LESSON_BY_N[n], C[n]
            parts += [f"### {i}. {m['title'].split('：')[-1]}", "",
                      md_text_safe(c.get("principle", "")),
                      "", f"这一点的完整推导、可运行示例与边界条件见[第 {n:03d} 讲]({m['path']})。", ""]
        # 综合示例：取关联讲次里最贴近专题的一段主代码
        main = C[related[0]].get("code") or ("", "", "")
        parts += ["## 一个可以直接跑的最小示例", "",
                  f"**{main[0]}**", "", f"```js\n{main[1].rstrip()}\n```", "",
                  tag("OutputBox", [("title", "运行结果", "s"),
                                    ("output", main[2] or "", "s"),
                                    ("note", "示例只用 Node 内置模块，完整文件见配套示例代码索引。", "s")]),
                  "", "## 常见误区汇总", "",
                  "| 现象 | 原因 | 修正 |", "| --- | --- | --- |"]
        seen = set()
        for n in related:
            for row in C[n].get("pitfalls", [])[:2]:
                if row[0] in seen:
                    continue
                seen.add(row[0])
                parts.append("| " + " | ".join(md_cell(x) for x in row[:3]) + " |")
        parts += ["", "## 自检与检测", "",
                  tag("CheckList", [("id", f"TOPIC-{t['slug']}", "s"),
                                    ("title", f"{t['title']} · 自检", "s"),
                                    ("items", [
                                        "能说清本专题覆盖的攻击面 / 机制边界，而不只是记住几个工具名",
                                        "能在自己的项目里复现最小示例并解释输出",
                                        "能把自检项对应到具体的配置或代码位置",
                                    ], "j")])]
        q = C[related[0]].get("quiz", [])
        if q:
            qq, opts, ans, explain = q[0]
            opts, ans = spread_options(related[0], opts, ans, salt=11)
            parts += ["", tag("Quiz", [("no", f"T-{t['slug']}-1", "s"), ("q", qq, "s"),
                                       ("options", opts, "j"), ("answer", str(ans), "r"),
                                       ("explain", explain, "s")])]
        parts += ["", tag("ConceptDiagram", [("type", "flow4", "s"),
                                             ("title", f"{t['title']} · 四个关键点", "s"),
                                             ("labels", "|".join(TOPIC_DIAGRAM[t['slug']][0]), "s"),
                                             ("caption", TOPIC_DIAGRAM[t['slug']][1], "s")]),
                  "", "[返回专题导览](/topics/) · [返回课程总目录](/guide/curriculum)"]
        write(DOCS / f"topics/{t['slug']}.md", "\n".join(parts))

    write(DOCS / "topics/index.md", "\n".join([
        "---", "title: 专题补遗", "description: 12 篇按工程主题组织的深度补遗，全部与主线讲次双向链接。", "---", "",
        "# 专题补遗", "",
        "主线 132 讲按认知顺序递进；专题补遗按「我手上有一个具体问题」组织，把散落在多个阶段的同一主题收束到一页。它们不占讲次编号，按需取用。", "",
        "\n".join(idx_rows), "",
        tag("Callout", [("type", "tip", "s"), ("title", "参考课程对照", "s"),
                        ("text", "两门参考课程的章节如何映射到本站讲次、哪些主题被展开或合并，见[参考课程对照与学习路线](/topics/reference-map)。", "s")]),
        "", "[返回课程总目录](/guide/curriculum)",
    ]))


def md_text_safe(s):
    return (s or "").replace("<", "&lt;").replace(">", "&gt;").strip()


# ---------------------------------------------------------------- 附录
def gen_appendix(C):
    write(DOCS / "practice/index.md", "\n".join([
        "---", "title: 练习与速查", "description: 语法速查、常见坑、FAQ、能力自评与术语表。", "---", "",
        "# 练习与速查", "",
        "这一栏不引入新知识点，只把 132 讲里散落的结论整理成可检索的清单。", "",
        "| 页面 | 用途 |", "| --- | --- |",
    ] + [f"| [{title}](/practice/{slug}) | {md_cell(title)} |" for slug, title, _ in APPENDIX] + [
        "", tag("Callout", [("type", "idea", "s"), ("title", "怎么用这一栏", "s"),
                            ("text", "卡住时先查常见坑与 FAQ；准备面试或做技术选型时用能力自评与生态地图；写文档或做分享时用术语表统一口径。", "s")]),
        "", "[返回课程总目录](/guide/curriculum)",
    ]))

    # 速查表：按阶段汇总核心结论
    out = ["---", "title: 语法与标准库速查表", "description: 按阶段整理的 132 讲核心结论与模块索引。", "---", "",
           "# 语法与标准库速查表", "",
           "下表按阶段列出每讲最该记住的一条结论；点击讲次可回到完整推导。", ""]
    for key, slug, name, tagline, color, (a, b), intro in STAGES:
        out += [f"## {key} · {name}", "", "| 讲次 | 主题 | 速记要点 |", "| --- | --- | --- |"]
        for l in [x for x in LESSONS if a <= x["n"] <= b]:
            card = C[l["n"]].get("card", [])
            out.append(f"| {l['n']:03d} | [{l['title']}]({l['path']}) | {md_cell(card[0] if card else l['goal'])} |")
        out.append("")
    write(DOCS / "practice/cheatsheet.md", "\n".join(out))

    # 常见坑：汇总全部 pitfalls
    out = ["---", "title: 常见坑与反模式", "description: 从 132 讲汇总的高频错因、根因与修正方式。", "---", "",
           "# 常见坑与反模式", "",
           "每一条都来自某一讲的具体推导，不是泛泛的「注意性能」。点讲次链接可回到现场。", ""]
    for key, slug, name, tagline, color, (a, b), intro in STAGES:
        out += [f"## {key} · {name}", "", "| 讲次 | 现象 | 真正的原因 | 怎么改 |", "| --- | --- | --- | --- |"]
        for l in [x for x in LESSONS if a <= x["n"] <= b]:
            for row in C[l["n"]].get("pitfalls", [])[:2]:
                out.append(f"| [{l['n']:03d}]({l['path']}) | " + " | ".join(md_cell(x) for x in row[:3]) + " |")
        out.append("")
    write(DOCS / "practice/pitfalls.md", "\n".join(out))

    # FAQ：从 lead / opening 生成问题，principle 作答
    out = ["---", "title: 零基础常见问题", "description: 从每讲的问题场景整理出的高频疑问与回答。", "---", "",
           "# 零基础常见问题", "", "按阶段排列，回答都指向对应讲次的完整推导。", ""]
    for key, slug, name, tagline, color, (a, b), intro in STAGES:
        picks = [x for x in LESSONS if a <= x["n"] <= b][:3]
        out += [f"## {key} · {name}", ""]
        for l in picks:
            c = C[l["n"]]
            q = clip_text((c.get("lead", "") or l["goal"]).split("。")[0], 60)
            a_ = clip_text((c.get("principle", "") or c.get("summary", "")).split("。")[0], 110)
            out += [f"### {q}？", "", md_text_safe(a_) + "。", "",
                    f"完整说明见[第 {l['n']:03d} 讲 · {l['title']}]({l['path']})。", ""]
    write(DOCS / "practice/faq.md", "\n".join(out))

    # 面试与能力自评：汇总 Quiz 题干 + 能力矩阵
    out = ["---", "title: 通关标准与能力自评",
           "description: 从零基础到高级工程师的四级通关判据、15 阶段可判定能力矩阵与高频检测题索引。",
           "---", "", "# 通关标准与能力自评", "",
           GRADUATION, "## 能力矩阵", "",
           "这一列不是阶段内容概要，而是**做完能验证的动作**；做不到就回到对应讲次重跑示例与练习。", "",
           "| 阶段 | 达到「能独立交付」的判据 | 自检页 |", "| --- | --- | --- |"]
    for key, slug, name, tagline, color, (a, b), intro in STAGES:
        out.append(f"| {key} · {name} | {md_cell(PASS_CRITERIA[key])} | [阶段自检](/{slug}/) |")
    out += ["", "## 高频检测题索引", "",
            "下表题目都能在对应讲次里现场作答并看到逐项解析；完整题干与选项在讲次页面。", ""]
    for key, slug, name, tagline, color, (a, b), intro in STAGES:
        out += [f"### {key} · {name}", ""]
        for l in [x for x in LESSONS if a <= x["n"] <= b][:4]:
            for q in C[l["n"]].get("quiz", [])[:1]:
                out.append(f"- [第 {l['n']:03d} 讲]({l['path']})：{md_text_safe(q[0])}")
        out.append("")
    out += [tag("Callout", [("type", "tip", "s"), ("title", "面试专题", "s"),
                            ("text", "异步执行顺序、Promise 链、闭包与 this 的系统拆解见[高频面试与异步执行逻辑](/topics/interview)。", "s")])]
    write(DOCS / "practice/interview.md", "\n".join(out))

    # 生态地图
    out = ["---", "title: Node.js 生态与选型地图", "description: 60 个工程场景、12 类领域与站点讲次的对照索引。", "---", "",
           "# Node.js 生态与选型地图", "",
           "选型先看约束，再看生态。下表按工程领域列出本站覆盖的场景、难度与落点讲次。", ""]
    for cat in SCENARIO_CATS[1:]:
        out += [f"## {cat}", "", "| 场景 | 你会练到什么 | 难度 | 落点 |", "| --- | --- | --- | --- |"]
        for s in [x for x in SCENARIOS if x["cat"] == cat]:
            out.append(f"| {md_cell(s['name'])} | {md_cell(s['desc'])} | {'★' * s['level']} | [查看]({s['link']}) |")
        out.append("")
    out += ["## 运行时与框架选型", "",
            "| 维度 | 选项 | 本站落点 |", "| --- | --- | --- |",
            "| Web 框架 | Express / Koa / Fastify / Nest / Egg / Hono | [第 074–078 讲](/web/express) · [框架对照专题](/topics/framework-compare) |",
            "| 模块系统 | CommonJS / ESM / 双包 | [第 017–019 讲](/runtime/commonjs) |",
            "| 包管理 | npm / pnpm / yarn | [第 021 讲](/runtime/dependency-tree) |",
            "| 测试 | node:test / Vitest / Artillery | [第 066–069 讲](/engineering/node-test) |",
            "| 运行时 | Node / Bun / Deno | [第 124 讲](/advanced/runtimes) |",
            "| 部署 | PM2 / Docker / K8s / Serverless | [第 115–118 讲](/deploy/docker) |", ""]
    write(DOCS / "practice/ecosystem.md", "\n".join(out))

    # 术语表：从 term 字段 + 讲次标题生成
    out = ["---", "title: 术语表", "description: 全站出现的关键术语与一句话定义。", "---", "",
           "# 术语表", "", "| 术语 | 定义 | 出处 |", "| --- | --- | --- |"]
    seen = set()
    for l in LESSONS:
        c = C[l["n"]]
        tm = c.get("term")
        if tm and tm[0] not in seen:
            seen.add(tm[0])
            out.append(f"| {md_cell(tm[0])} | {md_cell(tm[1])} | [第 {l['n']:03d} 讲]({l['path']}) |")
    for key, slug, name, tagline, color, (a, b), intro in STAGES:
        if key not in seen:
            out.append(f"| {md_cell(name)} | {md_cell(tagline)} | [阶段导览](/{slug}/) |")
    write(DOCS / "practice/glossary.md", "\n".join(out))


# ---------------------------------------------------------------- 示例代码
def gen_examples(C):
    readme = ["# 配套示例代码", "",
              "132 讲各有一个可直接运行的 `.mjs` 文件，专题另有 12 个。所有主示例只依赖 Node.js 20+ 内置模块，不需要数据库或密钥。", "",
              "```bash", "node examples/lessons/001-what-is-nodejs.mjs", "```", "",
              "| 讲次 | 文件 | 课程页 |", "| --- | --- | --- |"]
    for l in LESSONS:
        n, slug = l["n"], l["slug"]
        c = C[n]
        title, src, output = c["code"][0], c["code"][1], c["code"][2]
        note = "\n".join("// " + x for x in (output or "").splitlines())
        body = "\n".join([
            "/**",
            f" * 第 {n:03d} 讲 · {l['title']}",
            f" * 课程页：{l['path']}",
            f" * 运行：node examples/lessons/{n:03d}-{slug}.mjs",
            " *",
            " * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，",
            " * 并各自带逐行讲解与运行结果，便于边读边改。",
            " */",
            "",
            f"// ===== 主示例：{title} =====",
            src.rstrip(),
            "",
            "// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，",
            "// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。",
            note or "// （无标准输出）",
            "",
        ])
        write(ROOT / f"examples/lessons/{n:03d}-{slug}.mjs", body)
        readme.append(f"| {n:03d} | [{n:03d}-{slug}.mjs](lessons/{n:03d}-{slug}.mjs) | [{l['title']}](../docs{l['path']}.md) |")
    for t in TOPICS:
        n = TOPIC_RELATED[t["slug"]][0]
        c = C[n]
        write(ROOT / f"examples/topics/{t['slug']}.mjs", "\n".join([
            "/**", f" * 专题：{t['title']}", f" * 课程页：{t['path']}",
            f" * 运行：node examples/topics/{t['slug']}.mjs", " */", "",
            f"// 取自第 {n:03d} 讲的最小示例，其余片段见专题页", c["code"][1].rstrip(), "",
        ]))
        readme.append(f"| 专题 | [{t['slug']}.mjs](topics/{t['slug']}.mjs) | [{t['title']}](../docs{t['path']}.md) |")
    write(ROOT / "examples/README.md", "\n".join(readme))

    rows = ["| 讲次 | 文件 | 运行命令 |", "| --- | --- | --- |"]
    for l in LESSONS:
        rows.append(f"| {l['n']:03d} [{l['title']}]({l['path']}) | `examples/lessons/{l['n']:03d}-{l['slug']}.mjs` | `node examples/lessons/{l['n']:03d}-{l['slug']}.mjs` |")
    write(DOCS / "examples/index.md", "\n".join([
        "---", "title: 配套示例代码", "description: 132 个可运行的 Node.js 示例文件与 12 个专题示例。", "---", "",
        "# 配套示例代码", "",
        "把仓库克隆到本地后，直接用 Node.js 20+ 运行下面任意文件即可。主示例不依赖第三方包；需要外部服务的片段在课程页里以独立段落展示，并给出最小可复现的替代方案。", "",
        tag("Callout", [("type", "tip", "s"), ("title", "版本要求", "s"),
                        ("text", "示例使用 ESM（.mjs）与 Node 内置模块；若你用的是 Node 18，部分 API（如 node:test 的稳定状态、AbortSignal.timeout）行为会有差异，建议用 20 或更高的 LTS。", "s")]),
        "", "\n".join(rows), "",
        "[返回课程总目录](/guide/curriculum)",
    ]))


# ---------------------------------------------------------------- 站点框架
def gen_site_files(C):
    # --- config.mts
    nav = [
        {"text": "编程地基（零基础）", "link": "/foundation/"},
        {"text": "开始之前", "link": "/guide/before-you-start"},
        {"text": "课程总目录", "link": "/guide/curriculum"},
        {"text": "高级实战手册", "link": "/senior/"},
        {"text": "学习路线", "link": "/guide/"},
        {"text": "阶段课程", "items": [{"text": s[2], "link": f"/{s[1]}/"} for s in STAGES]},
        {"text": "专题补遗", "link": "/topics/"},
        {"text": "工程场景", "link": "/practice/ecosystem"},
        {"text": "示例代码", "link": "/examples/"},
        {"text": "练习与速查", "link": "/practice/"},
        {"text": "关于", "link": "/about/"},
    ]
    sidebar = {}
    sidebar["/foundation/"] = [{"text": "编程地基 · 零基础第一课", "collapsed": False, "items":
                                [{"text": "从没写过代码到能读第 001 讲", "link": "/foundation/"}]}]
    sidebar["/senior/"] = [{"text": "高级工程师实战手册", "collapsed": False, "items":
                            [{"text": "多包 · 遗留系统 · 容量 · 发布治理", "link": "/senior/"}]}]
    for key, slug, name, tagline, color, (a, b), intro in STAGES:
        items = [{"text": f"阶段导览 · {name}", "link": f"/{slug}/"}]
        items += [{"text": f"{l['n']:03d} {l['title']}", "link": l["path"]}
                  for l in LESSONS if a <= l["n"] <= b]
        if slug == "guide":
            items.insert(1, {"text": "开始之前 · 教程使用说明", "link": "/guide/before-you-start"})
            items.insert(2, {"text": "课程总目录（132 讲）", "link": "/guide/curriculum"})
        sidebar[f"/{slug}/"] = [{"text": name, "collapsed": False, "items": items}]
    sidebar["/topics/"] = [{"text": "专题补遗", "collapsed": False, "items":
                            [{"text": "专题导览", "link": "/topics/"}] +
                            [{"text": t["title"], "link": t["path"]} for t in TOPICS]}]
    sidebar["/practice/"] = [{"text": "练习与速查", "collapsed": False, "items":
                              [{"text": "练习与速查", "link": "/practice/"}] +
                              [{"text": title, "link": f"/practice/{slug}"} for slug, title, _ in APPENDIX]}]
    sidebar["/examples/"] = [{"text": "示例代码", "collapsed": False, "items":
                              [{"text": "示例代码索引", "link": "/examples/"}]}]
    sidebar["/about/"] = [{"text": "关于本站", "collapsed": False, "items":
                           [{"text": "关于本站", "link": "/about/"},
                            {"text": "本地运行与 Pages 部署", "link": "/about/deploy"}]}]

    def js(obj, indent=4):
        return json.dumps(obj, ensure_ascii=False, indent=2).replace("\n", "\n" + " " * indent)

    write(VP / "config.mts", T.CONFIG.replace("{NAV}", js(nav)).replace("{SIDEBAR}", js(sidebar)))

    # --- utils.ts
    keys = [s[0] for s in STAGES]
    lessons = []
    for key, slug, name, tagline, color, (a, b), intro in STAGES:
        lessons.append({"path": f"/{slug}/", "title": f"阶段导览 · {name}", "stage": key})
    for l in LESSONS:
        lessons.append({"path": l["path"], "title": f"第 {l['n']:03d} 讲 · {l['title']}", "stage": l["stage"]})
    for t in TOPICS:
        lessons.append({"path": t["path"], "title": t["title"], "stage": "L0"})
    for slug, title, _ in APPENDIX:
        lessons.append({"path": f"/practice/{slug}", "title": title, "stage": "L0"})
    lessons += [
        {"path": "/guide/before-you-start", "title": "开始之前 · 教程使用说明", "stage": "L0"},
        {"path": "/guide/curriculum", "title": "课程总目录（132 讲）", "stage": "L0"},
        {"path": "/topics/", "title": "专题导览", "stage": "L0"},
        {"path": "/practice/", "title": "练习与速查", "stage": "L0"},
        {"path": "/examples/", "title": "示例代码索引", "stage": "L0"},
    ]
    labels = {s[0]: s[2].split(" · ")[0] + " " + s[2].split(" · ")[-1] for s in STAGES}
    colors = {s[0]: s[4] for s in STAGES}
    utils = (T.UTILS
             .replace("{STAGE_UNION}", " | ".join(f"'{k}'" for k in keys))
             .replace("{LESSONS}", json.dumps(lessons, ensure_ascii=False, indent=2))
             .replace("{STAGE_LABEL}", json.dumps(labels, ensure_ascii=False))
             .replace("{STAGE_COLOR}", json.dumps(colors, ensure_ascii=False))
             .replace("{STAGE_ORDER}", json.dumps(keys)))
    write(VP / "utils.ts", utils)

    # ProgressTracker 的阶段列表同步扩展到 15 个
    pt = VP / "components/ProgressTracker.vue"
    s = pt.read_text(encoding="utf-8")
    s = re.sub(r"const stages: Stage\[\] = \[[^\]]*\]",
               "const stages: Stage[] = " + json.dumps(keys), s)
    s = s.replace("localStorage.removeItem('go-course-done-v1')",
                  "localStorage.removeItem('nodejs-course-done-v1')")
    write(pt, s)

    # --- 组件数据
    stages_js = []
    for key, slug, name, tagline, color, (a, b), intro in STAGES:
        stages_js.append({
            "lv": f"{key} · {name.split(' · ')[-1]}", "name": name.split(" · ")[-1],
            "desc": clip_text(tagline, 46), "link": f"/{slug}/", "color": color,
            "meta": f"{b - a + 1} 讲",
        })
    write(VP / "components/PathMap.vue", T.PATHMAP.replace("{STAGES}", json.dumps(stages_js, ensure_ascii=False, indent=2)))

    rows_js = [{"cat": x["cat"], "name": x["name"], "desc": x["desc"],
                "level": x["level"], "prereq": x["prereq"], "link": x["link"]}
               for x in SCENARIOS]
    write(VP / "components/ScenarioMatrix.vue",
          T.MATRIX.replace("{ROWS}", json.dumps(rows_js, ensure_ascii=False, indent=2))
                  .replace("{CATS}", json.dumps(SCENARIO_CATS, ensure_ascii=False)))
    write(VP / "components/HomePage.vue", T.HOMEPAGE)

    # --- 首页 / 关于 / 骨架遗留页
    write(DOCS / "index.md", "\n".join([
        "---", "layout: page", "pageClass: home-page",
        "title: Node.js 零基础通关 · 从零基础到资深的交互式教程",
        "description: 15 个递进阶段、132 讲、60 个工程场景，逐行讲解、猜输出、随堂检测与可放大概念图，边读边练学 Node.js。",
        "---", "", "<HomePage />",
    ]))
    write(DOCS / "about/index.md", "\n".join([
        "---", "title: 关于本站", "description: 内容编排思路、体系设计与维护约定。", "---", "",
        "# 关于本站", "",
        "这是一套从零基础到资深的交互式 Node.js 中文教程。它不按 API 手册的顺序编排，而是按「一次请求会经过哪些层」来铺：先建立语言与运行时的直觉，再拆事件循环、流与 V8，随后进入工程化、服务端、数据、稳定性、可观测与部署架构，最后读源码并用一个贯穿项目把十五个阶段串起来。", "",
        "## 体系设计", "",
        "| 维度 | 设计 |", "| --- | --- |",
        "| 阶段 | 15 个，按认知负担递进，每阶段末尾一个综合实战 |",
        "| 讲次 | 132 讲，编号连续，前置与出口能力逐讲标注 |",
        "| 章节 | 每讲按主题自定义章节结构，不套统一模具 |",
        "| 交互 | 27 个组件：逐行讲解、猜输出、填空、随堂检测、练习、自检、可放大图示 |",
        "| 图示 | 概念图、分层蓝图、时序图、流程时间线，均支持缩放与拖拽 |",
        "| 代码 | 132 个可运行 .mjs 文件，正文里另有对照、验证与工程片段 |",
        "| 场景 | 60 个工程场景，按 12 类领域与 ★–★★★★★ 难度组织 |", "",
        "## 参考与扩展", "",
        "主线参考了《Node.js工程师养成计划》与《构建千万级高可用企业级Node.js应用》两门课程的章节结构，并补齐了它们没有展开的 JS 语言地基、事件循环、Stream / Buffer、V8 与 libuv 源码、TypeScript 工程化与云原生部分。逐章映射见[参考课程对照](/topics/reference-map)。", "",
        "## 维护约定", "",
        "目录、讲次、场景、专题与导航全部由 `tools/course/course_data.py` 驱动，逐讲正文在 `tools/course/content/part_*.py`。改结构后运行 `python3 tools/course/gen_course.py`，再跑 `python3 tools/course/verify.py` 与 `npm run build`；只润色文字可以直接改对应的 `.md`，但下次重跑生成器会覆盖。", "",
        "[本地运行与 Pages 部署](/about/deploy) · [课程总目录](/guide/curriculum)",
    ]))
    # 真正的零基础地基课：主线 132 讲假设读者已会 JS 基本语法，L1 讲的是
    # 闭包/原型/this 等语义进阶。这里补上被跳过的「从没写过代码」这一段。
    write(DOCS / "foundation/index.md", FOUNDATION_PAGE)
    sd = DOCS / "senior"
    sd.mkdir(parents=True, exist_ok=True)
    write(sd / "index.md", SENIOR_PAGE)
    fd = ROOT / "examples" / "foundation"
    fd.mkdir(parents=True, exist_ok=True)
    write(fd / "first-steps.mjs", "\n".join([
        "/**",
        " * 编程地基配套示例：把变量、函数、数组、条件与异步串成一条链路。",
        " * 运行：node examples/foundation/first-steps.mjs",
        " * 课程页：/foundation/",
        " */",
        "const users = [",
        "  { name: 'Ada', score: 92 },",
        "  { name: 'Lin', score: 75 },",
        "]",
        "const level = (s) => s >= 90 ? '优秀' : '继续'",
        "for (const u of users) {",
        "  console.log(`${u.name}: ${level(u.score)}`)",
        "}",
        "await new Promise(r => setTimeout(r, 20))",
        "console.log('异步步骤完成，共', users.length, '人')",
        "",
    ]))


def gen_spec(C, stats):
    spec = {
        "site": "Node.js 零基础通关",
        "stages": len(STAGES), "lessons": len(LESSONS),
        "topics": len(TOPICS), "appendix": len(APPENDIX),
        "scenarios": len(SCENARIOS), "components": 27,
        "avg_components_per_lesson": round(sum(sum(v.values()) for v in stats.values()) / len(stats), 1),
        "stage_ranges": {s[0]: list(s[5]) for s in STAGES},
        "generated_files": "docs/**/*.md + examples/**/*.mjs + .vitepress 配置与组件数据",
    }
    write(ROOT / "course-spec.json", json.dumps(spec, ensure_ascii=False, indent=2))
    return spec


def main():
    C = load_content()
    stats = gen_lessons(C)
    gen_stage_pages(C)
    gen_guide_pages()
    gen_topics(C)
    gen_appendix(C)
    gen_examples(C)
    gen_site_files(C)
    spec = gen_spec(C, stats)
    mds = list(DOCS.rglob("*.md"))
    total_chars = sum(p.stat().st_size for p in mds)
    print(f"[generate] 讲次 {len(LESSONS)} / 阶段 {len(STAGES)} / 专题 {len(TOPICS)} / 场景 {len(SCENARIOS)}")
    print(f"[generate] Markdown {len(mds)} 篇，共 {total_chars/10000:.1f} 万字符")
    print(f"[generate] 每讲平均交互组件 {spec['avg_components_per_lesson']} 个")
    print(f"[generate] 示例文件 {len(list((ROOT/'examples').rglob('*.mjs')))} 个")
    print("[generate] 完成。下一步：python3 tools/course/verify.py && npm run build")


if __name__ == "__main__":
    main()
