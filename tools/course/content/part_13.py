# -*- coding: utf-8 -*-
"""第 121–132 讲：V8 嵌入、极致优化、运行时取舍、架构选型与七个贯穿实战里程碑。"""

C = {}

C[121] = dict(
    o="一个 Node 进程通常只有一个 V8 Isolate，而 worker_threads 会各建一个。理解 Isolate、Context 与堆限制的关系，才能解释内存上限、跨线程隔离与嵌入场景里的边界。",
    l="为什么 worker 之间不能直接共享普通对象？为什么 --max-old-space-size 只约束一部分内存？Isolate 和 Context 到底谁包含谁？",
    s=[
        ("Isolate 与 Context", "Isolate 是相互隔离的 V8 实例，拥有独立的堆、GC 与编译缓存；Context 是 Isolate 内的一个全局环境（一套全局对象与内置对象）。同一 Isolate 可以有多个 Context，但 Node 进程基本只用一个主 Context。"),
        ("堆限制与隔离边界", "heap_size_limit 约束的是 V8 托管的堆；Buffer、原生插件与线程栈在堆外。跨 Isolate 不能直接传对象引用，只能结构化克隆或共享 SAB。嵌入 V8 的宿主（Node 本身、Electron、边缘运行时）负责注入 API 与驱动事件循环。"),
    ],
    c=("读取 Isolate 相关指标", r"""import { getHeapStatistics, getHeapSpaceStatistics } from 'node:v8'
import { availableParallelism } from 'node:os'
import { isMainThread } from 'node:worker_threads'

const h = getHeapStatistics()
console.log('是否主线程:', isMainThread, '可用并行度:', availableParallelism())
console.log('堆上限 MB:', +(h.heap_size_limit / 1e6).toFixed(0))
console.log('已用 / 总堆 MB:', +(h.used_heap_size / 1e6).toFixed(1), '/', +(h.total_heap_size / 1e6).toFixed(1))
console.log('堆外内存不计入该上限：Buffer、ArrayBuffer 外部存储、原生插件')
for (const s of getHeapSpaceStatistics().slice(0, 3))
  console.log(' 空间:', s.space_name, +(s.space_used_size / 1e6).toFixed(1), 'MB')
console.log('worker_threads 各建一个 Isolate，因此不能共享普通对象引用')""", "是否主线程: true 可用并行度: <核数>\n堆上限 MB: <数值>\n已用 / 总堆 MB: ...\n堆外内存不计入该上限：Buffer、ArrayBuffer 外部存储、原生插件\n 空间: new_space ... / old_space ... / code_space ...\nworker_threads 各建一个 Isolate，因此不能共享普通对象引用"),
    t=[("隔离层级", ["概念", "拥有什么", "能否共享"], [
        ["进程", "完整地址空间", "需 IPC"],
        ["Isolate", "堆、GC、编译缓存", "需克隆或 SAB"],
        ["Context", "全局对象与内置对象", "同一 Isolate 内可切换"],
        ["Agent", "事件循环与微任务队列", "规范级概念"],
    ])],
    p="V8 的隔离单位决定内存与并发模型：同一 Isolate 内的对象可以互相引用，跨 Isolate 则不行。Node 的 worker_threads 之所以需要 postMessage、transferList 与 SharedArrayBuffer，正是因为它们处在不同的 Isolate 里。",
    pf=[
        ("把 heap_size_limit 当进程总内存上限", "堆外内存可能让 rss 远超它", "同时监控 rss 与 cgroup 限额"),
        ("以为 worker 能共享对象引用", "跨 Isolate 不能直接引用", "用克隆、转移或 SAB"),
        ("把 Context 与 Isolate 混为一谈", "难以理解多上下文嵌入模型", "Isolate 管堆，Context 管全局环境"),
    ],
    q=[
        ("worker_threads 之间不能直接共享普通对象，是因为？", ["内存不够", "各自有独立 Isolate 与堆", "V8 禁止对象", "用了 JSON"], 1,
         "跨 Isolate 只能传递可序列化数据或显式共享内存。"),
        ("--max-old-space-size 约束的是？", ["进程总内存", "V8 老生代堆上限", "Buffer 总量", "线程池大小"], 1,
         "堆外内存不受它约束。"),
    ],
    pr=("同一 Isolate 内可以有多个 Context 吗？", ["可以", "不可以", "只有浏览器可以", "取决于 Node 版本"], 0,
        "可以", "Context 是 Isolate 内的全局环境，可创建多个；Node 主流程通常只用一个。"),
    f=("import { get___Statistics } from 'node:v8'", ["Heap"], "读取 V8 堆统计信息。",
       "它与 process.memoryUsage().rss 互补：一个看 V8 堆，一个看进程常驻内存。"),
    e=[
        ("基础：对比 rss 与堆", "分配大量 Buffer 与大量普通对象，分别观察 used_heap_size 与 rss 的变化。", ["分两组实验", "记录差值"], "const arr = Array.from({length: 1e6}, () => ({ x: 1 }))", "差值就是堆外内存与运行时开销的直观证据。"),
        ("进阶：验证跨 Isolate 隔离", "在主线程与 worker 里各创建一个同名全局，验证互不影响，并说明 SAB 为何例外。", ["各建一个 worker", "打印两边的值"], "globalThis.tag = 'main'", "SAB 是显式共享的一段线性内存，不属于普通对象引用。"),
    ],
    c4=["Isolate 拥有独立堆与 GC，Context 是其内的全局环境", "worker_threads 各建 Isolate，普通对象不能直接共享", "heap_size_limit 只约束 V8 堆，堆外内存另算", "嵌入宿主负责注入 API 与驱动事件循环"],
    sm="隔离模型清楚了，下一讲做一次有数据支撑的热路径优化。",
)

C[122] = dict(
    o="极致优化不是把代码写得更短，而是走完「建立基线 → 剖析 → 找到热点 → 只改热点 → 用同一基线验证」的闭环。这一讲用一个真实可测的例子把这个流程走一遍。",
    l="为什么「感觉上更快」的写法经常没变快？为什么优化完 P99 反而变差？为什么必须保留优化前的基线数据？",
    s=[
        ("闭环五步", "① 用固定输入与足够迭代建立基线；② 用 CPU profile / 事件循环延迟直方图定位瓶颈；③ 提出可证伪的假设（是计算、分配还是 IO）；④ 只改热点路径，保持接口与结果不变；⑤ 同一脚本重跑，对比耗时、分配与 P99，并记录回归阈值。"),
        ("常见有效手段", "减少热路径上的对象分配与形状变化、把重复计算提到循环外、用流代替全量载入、批量 IO 代替逐条 IO、把 CPU 密集段搬到 worker。微语法调整通常收益最小，先查数据结构与 IO 次数。"),
    ],
    c=("一次可验证的热路径优化", r"""import { performance } from 'node:perf_hooks'

const N = 2e5
const rows = Array.from({ length: N }, (_, i) => ({ id: i, score: i % 100, tag: 'x' }))

function baseline(list) {
  let sum = 0
  for (const r of list) {
    const o = { ...r, weighted: r.score * 1.5 }   // 每条都新建对象
    sum += o.weighted
  }
  return sum
}
function optimized(list) {
  let sum = 0
  for (let i = 0; i < list.length; i++) sum += list[i].score * 1.5  // 不分配中间对象
  return sum
}
function bench(label, fn) {
  fn(rows)                                        // 预热
  const t = performance.now()
  const v = fn(rows)
  const ms = performance.now() - t                // 在打印之前取时间，别把 console.log 算进耗时
  console.log(label, +ms.toFixed(2), 'ms', '结果一致:', v > 0)
  return { ms, value: v }
}
const a = bench('基线  ', baseline)
const b = bench('优化后', optimized)
console.log('结果相等:', Math.abs(a.value - b.value) < 1e-6)
console.log('提速比:', (a.ms / Math.max(0.001, b.ms)).toFixed(2) + 'x（多跑几轮取中位数）')
console.log('闭环: 基线 -> 剖析 -> 假设 -> 只改热点 -> 同脚本验证')""", "基线   <若干 ms> 结果一致: true\n优化后 <更少 ms> 结果一致: true\n结果相等: true\n提速比: 视机器与 V8 版本而定\n闭环: 基线 -> 剖析 -> 假设 -> 只改热点 -> 同脚本验证"),
    t=[("优化收益排序", ["手段", "收益", "风险"], [
        ["减少 IO 次数", "通常最大", "需批处理与一致性设计"],
        ["流式/批处理", "大", "实现复杂度上升"],
        ["减少热路径分配", "中", "可读性下降"],
        ["形状稳定", "中", "约束构造方式"],
        ["微语法调整", "小", "容易被 JIT 抹平"],
    ])],
    p="性能优化的可靠性来自「控制变量」：输入、预热、迭代次数、运行规格都要一致，且优化后必须验证结果不变。很多看似聪明的改写会被 JIT 抹平，真正的大头往往是 IO 次数、全量载入与不必要的对象分配。",
    pf=[
        ("没有基线就改代码", "无法证明改善，也无法发现回退", "先固化基线脚本与阈值"),
        ("同时改五处", "无法归因，出现回退也难定位", "一次只改一个假设"),
        ("只看平均耗时", "P99 可能因 GC 压力变差", "同时看分位数与分配量"),
    ],
    q=[
        ("优化闭环中最容易被跳过、却最关键的是？", ["写注释", "用同一基线验证结果不变与耗时", "换语言", "加缓存"], 1,
         "没有验证就无法区分「优化」与「改写」。"),
        ("热路径里每条记录都新建临时对象，主要代价是？", ["语法复杂度", "分配与 GC 压力", "网络延迟", "磁盘 IO"], 1,
         "短命对象虽便宜，但数量极大时会抬高 GC 频率。"),
    ],
    pr=("示例中优化版相比基线主要省掉了？", ["循环", "每条记录的中间对象分配", "数组访问", "加法"], 1,
        "每条记录的中间对象分配", "直接累加字段，避免在热路径上创建对象。"),
    f=("// 闭环第一步\nconst base = ___(label, fn)  // 固化可重复的基线", ["bench"], "用固定输入测量耗时。",
       "基线脚本要能反复运行，才能支撑优化前后的对比。"),
    e=[
        ("基础：补 P99 与分配量", "给 bench 增加多轮采样、P95 与内存增量记录，重新评估优化收益。", ["多轮取中位数", "记录 heapUsed delta"], "const runs = Array.from({length: 7}, () => measure(fn))", "平均值改善但长尾变差，仍可能是负优化。"),
        ("进阶：做一次回归门禁", "把基线写进 JSON，CI 中对比当前结果，退化超 15% 或结果不一致即失败。", ["固定运行规格", "结果正确性优先"], "if (now > base * 1.15 || !equal) process.exit(1)", "性能门禁必须同时校验正确性。"),
    ],
    c4=["优化闭环：基线 → 剖析 → 假设 → 只改热点 → 同脚本验证", "控制变量与结果一致性是结论可信的前提", "大头通常是 IO 次数、全量载入与热路径分配", "同时看分位数与分配量，别只看平均值"],
    sm="优化方法论有了，下一讲评估扩展方案与运行时迁移。",
)

C[123] = dict(
    o="当 JS 层优化到头，还有原生插件、WASM 沙箱与换运行时三条路。这一讲把它们放在同一张评估表里，按性能、隔离、可移植性与运维成本做取舍。",
    l="为什么一个热点函数不值得引入 C++ 插件？WASM 什么时候真的比 JS 快？换 Bun/Deno 的成本主要在哪些地方？",
    s=[
        ("插件与沙箱", "N-API 提供稳定 ABI 与接近原生的性能，但要维护编译链、跨平台产物，且原生崩溃会带走进程；WASM 线性内存 + 导入白名单提供隔离，适合不可信插件与计算密集批处理，代价是跨边界拷贝与有限的 IO 能力。"),
        ("运行时取舍", "Bun/Deno 在启动速度、内置工具与 Web 标准兼容上有优势，但 node: 模块覆盖度、npm 生态细节、监控体系与团队经验都是迁移成本。评估要按「依赖兼容性 → 测试覆盖率 → 可观测与运维 → 回滚方案」逐项验证，而不是跑一个 benchmark 就下结论。"),
    ],
    c=("一份可执行的选型评分表", r"""const options = [
  { name: '纯 JS + worker', perf: 3, isolation: 4, portable: 5, ops: 5 },
  { name: 'WASM 模块',      perf: 4, isolation: 5, portable: 4, ops: 3 },
  { name: 'N-API 插件',     perf: 5, isolation: 1, portable: 2, ops: 2 },
  { name: '换运行时',       perf: 4, isolation: 3, portable: 2, ops: 2 },
]
const weights = { perf: 0.3, isolation: 0.25, portable: 0.25, ops: 0.2 }
console.log('方案 / 加权得分（满分 5）')
for (const o of options) {
  const score = Object.entries(weights).reduce((s, [k, w]) => s + o[k] * w, 0)
  console.log(` ${o.name.padEnd(14)} ${score.toFixed(2)}`)
}
console.log('评分只是结构化讨论的起点，必须用真实负载基准验证')
console.log('迁移检查: 依赖兼容 -> 测试覆盖 -> 可观测 -> 回滚方案')""", "方案 / 加权得分（满分 5）\n 纯 JS + worker  4.15\n WASM 模块        4.05\n N-API 插件       2.65\n 换运行时         2.85\n评分只是结构化讨论的起点，必须用真实负载基准验证\n迁移检查: 依赖兼容 -> 测试覆盖 -> 可观测 -> 回滚方案"),
    t=[("方案评估", ["维度", "N-API", "WASM", "换运行时"], [
        ["性能上限", "最高", "中高", "视场景"],
        ["崩溃隔离", "差", "好", "中"],
        ["构建/运维", "重", "中", "重"],
        ["生态兼容", "好", "中", "需验证"],
    ])],
    p="技术选型要先列约束再评分：如果崩溃隔离是硬要求，N-API 直接出局；如果团队没有 C++ 构建链，运维成本会被严重低估。加权表的作用不是给出唯一答案，而是让分歧落到具体维度上，再由真实负载基准做最终验证。",
    pf=[
        ("只看 toy benchmark 就换运行时", "忽略依赖兼容与运维体系", "按迁移检查逐项验证"),
        ("为小热点引入原生插件", "构建与崩溃风险远超收益", "先剖析确认热点成立"),
        ("把 WASM 当万能加速器", "跨边界拷贝可能吃掉收益", "批量数据进、批量结果出才评估"),
    ],
    q=[
        ("原生插件最需要警惕的是？", ["启动慢", "崩溃会带走整个进程、ABI 与构建链成本", "不能访问网络", "类型不安全"], 1,
         "隔离性差是它相对 WASM 最大的代价。"),
        ("评估换运行时时最不该跳过的是？", ["语法对比", "依赖兼容性、测试覆盖与可观测/回滚", "包体积", "官网评分"], 1,
         "生产迁移的成本大多在生态与运维，而非语言本身。"),
    ],
    pr=("示例加权表里得分最高的方案是？", ["N-API 插件", "纯 JS + worker", "WASM", "换运行时"], 1,
        "纯 JS + worker", "它在可移植性与运维上得分高，综合分略胜 WASM。"),
    f=("const score = Object.entries(___).reduce(...)  // 按维度加权", ["weights"], "把各维度的重视程度显式化。",
       "权重来自业务约束，不同团队应给出不同数值。"),
    e=[
        ("基础：改权重看结论变化", "把「崩溃隔离」权重调到 0.5，重新评分并解释排序为何变化。", ["讨论权重来源", "记录结论"], "weights.isolation = 0.5", "权重变化导致结论变化，正说明评分表在暴露取舍。"),
        ("进阶：写迁移验证清单", "为一个 Express 服务列出迁移到另一个运行时的 10 项验证，按阻塞程度排序。", ["含 node: 模块与 npm 包", "含监控与回滚"], "// 1 依赖兼容 2 测试全绿 3 指标对齐 ...", "清单能变成 go/no-go 决策依据，而不是投票。"),
    ],
    c4=["N-API 性能最高但隔离差、运维重；WASM 隔离好但有跨边界成本", "换运行时的成本主要在生态兼容与运维，而非语法", "加权评分表让分歧落到具体维度，再用真实基准验证", "迁移检查顺序：依赖 → 测试 → 可观测 → 回滚"],
    sm="选型方法论齐了，L13 用一份架构设计文档收束。",
)

C[124] = dict(
    o="Bun 与 Deno 提供了不同的默认能力集：内置打包/测试、Web 标准优先、权限模型。这一讲不做阵营站队，而是给出「什么情况下值得迁移、什么情况下留在 Node」的判断框架。",
    l="为什么同一个包在 Bun 里能装但在 Node 里报错（或反过来）？Deno 的权限模型解决什么问题？迁移时最容易被忽略的是什么？",
    s=[
        ("差异来源", "三者都执行 JS，但宿主 API、模块解析、包管理、权限模型与工具链不同。Bun 强调兼容 Node 与内置工具、启动快；Deno 坚持 Web 标准与显式权限；Node 的优势是生态覆盖、长期 LTS 与成熟的生产运维体系。"),
        ("迁移判断", "先做依赖与 node: API 兼容性盘点，再跑全量测试与集成环境；重点核对定时任务、原生插件、流与 TLS 行为、监控 SDK 与 APM 探针。没有可观测对齐与回滚方案之前，不建议把生产主链路整体切换。"),
    ],
    c=("运行时能力探测", r"""// node:test 不能靠 process.versions 猜，动态 import + try/catch 才是真探测
// 静态 import 在不支持该模块的运行时里会直接让整个文件加载失败
let nodeTest = false
try { await import('node:test'); nodeTest = true } catch {}
const caps = {
  node: typeof process !== 'undefined' && !!process.versions?.node,
  bun: typeof process !== 'undefined' && !!process.versions?.bun,
  deno: typeof globalThis.Deno !== 'undefined',
  fetch: typeof globalThis.fetch === 'function',
  webStreams: typeof globalThis.ReadableStream === 'function',
  nodeTest,
}
console.log('能力矩阵:', JSON.stringify(caps, null, 2))
console.log('迁移核对清单:')
for (const x of ['node: 内置模块覆盖', '原生插件 / N-API', '流与 TLS 行为', '测试与覆盖率',
                 'APM 探针与日志 SDK', '定时与信号处理', '回滚方案']) console.log(' -', x)""", "能力矩阵: {\n  \"node\": true,\n  \"bun\": false,\n  \"deno\": false,\n  \"fetch\": true,\n  \"webStreams\": true,\n  \"nodeTest\": true\n}\n迁移核对清单:\n - node: 内置模块覆盖\n - 原生插件 / N-API\n - 流与 TLS 行为\n - 测试与覆盖率\n - APM 探针与日志 SDK\n - 定时与信号处理\n - 回滚方案"),
    t=[("运行时对照", ["维度", "Node", "Bun", "Deno"], [
        ["生态覆盖", "最广", "高兼容", "需适配"],
        ["权限模型", "无显式", "无显式", "显式授权"],
        ["内置工具", "逐步补齐", "打包/测试内置", "内置较全"],
        ["生产运维", "最成熟", "较新", "较新"],
    ])],
    p="运行时差异不在语言，而在「宿主默认给了什么」。越是依赖 node: 专有 API、原生插件与既有 APM 探针的项目，迁移成本越高；越是纯 Web 标准、无状态、可快速回滚的边缘服务，越适合先试。",
    pf=[
        ("用一个 hello world 基准决定迁移", "忽略依赖与运维差异", "做兼容性盘点与集成验证"),
        ("忽略监控 SDK", "迁移后线上成为盲区", "把可观测对齐列为阻塞项"),
        ("没有回滚方案就整体切换", "出问题时无法快速恢复", "保留双运行时可切换路径"),
    ],
    q=[
        ("Deno 的显式权限模型主要带来？", ["更快启动", "默认最小权限，文件/网络访问需授权", "自动扩容", "更强类型"], 1,
         "它把能力边界从隐式变成显式。"),
        ("迁移评估里最容易低估的是？", ["语法差异", "监控/APM 探针与运维体系对齐", "文件大小", "包名"], 1,
         "线上盲区比语法差异危险得多。"),
    ],
    pr=("示例中 caps.node 为 true 且 bun/deno 为 false 说明？", ["运行在 Bun", "当前运行在 Node.js", "无法判断", "运行在浏览器"], 1,
        "当前运行在 Node.js", "process.versions.node 是 Node 特有的版本信息。"),
    f=("const isDeno = typeof globalThis.___ !== 'undefined'", ["Deno"], "探测 Deno 全局对象。",
       "能力探测比假设运行时更适合写多目标兼容代码。"),
    e=[
        ("基础：写兼容性盘点", "列出项目用到的所有 node: 模块与第三方包，逐项标注在目标运行时的支持情况。", ["标出阻塞项", "给出替代方案"], "node:fs, node:crypto, node:worker_threads, ...", "盘点表能直接变成迁移工作量估算。"),
        ("进阶：设计双运行时验证", "让同一套测试在 Node 与目标运行时都跑，并对比关键指标与日志格式。", ["用同一份测试文件", "差异要记录"], "node --test test/*.mjs\nbun test test/*.mjs", "测试全绿只是起点，指标对齐才算可上线。"),
    ],
    c4=["三者差异在宿主 API、权限模型与工具链，不在 JS 语言", "Bun 兼容导向、Deno Web 标准与显式权限、Node 生态与运维最成熟", "迁移先盘点依赖与 node: API，再验证可观测与回滚", "纯 Web 标准、无状态、可回滚的服务适合先试"],
    sm="L13 收束：会用一份架构设计文档表达取舍。",
)

C[125] = dict(
    sh="capstone",
    o="资深能力最终体现在「能写出有约束、有取舍、有演进路径的设计文档」，而不是记住更多 API。这一讲给出一份可直接复用的架构文档骨架，并用它评估一个真实需求。",
    l="为什么设计文档里要先写约束与不做什么？为什么每个决策要记录被否决的方案？为什么演进路径比最终架构图更重要？",
    s=[
        ("文档骨架", "背景与目标 → 约束（流量、延迟、一致性、合规、团队）→ 非目标 → 架构与数据流 → 关键决策及被否决方案 → 风险与降级 → 可观测与验收指标 → 分阶段演进路径 → 回滚与迁移。每一节都要能回答「如果不这么做会怎样」。"),
        ("取舍的表达", "决策不是列优点，而是写清「为了解决什么、付出什么代价、什么条件下要重新评估」。把触发重评的阈值写进文档（如 QPS 超过某值、P99 超某值、团队规模变化），架构才能随业务演进而不是一次性定死。"),
    ],
    c=("把决策写成可评估的结构", r"""const decisions = [
  { id: 'D1', choice: '旁路 Redis 缓存', because: '读多写少，P99 目标 150ms', cost: '缓存一致性需延迟双删', revisit: '命中率 < 80% 或写比例 > 30%' },
  { id: 'D2', choice: '点击计数异步入队', because: '重定向路径不应被数据库拖慢', cost: '统计有秒级延迟', revisit: '业务要求实时对账' },
  { id: 'D3', choice: '302 而非 301', because: '保留统计与改目标能力', cost: '每次请求都到服务端', revisit: '不再需要点击统计' },
]
console.log('决策 / 选择 / 动机 / 代价 / 重评条件')
for (const d of decisions) console.log(` ${d.id} ${d.choice.padEnd(16)} 代价=${d.cost}`)
console.log('\n被否决方案也要记录：')
console.log(' - 全量实时算榜单：读路径成本随数据量增长，P99 不可控')
console.log(' - 301 永久缓存：无法满足统计与后续改目标需求')

const acceptance = { p99: '<=150ms', errorRate: '<0.1%', availability: '99.95%' }
console.log('\n验收指标:', JSON.stringify(acceptance))
console.log('演进路径: 单库单实例 -> 读写分离 -> 多副本+缓存 -> 多区域')""", "决策 / 选择 / 动机 / 代价 / 重评条件\n D1 旁路 Redis 缓存     代价=缓存一致性需延迟双删\n D2 点击计数异步入队    代价=统计有秒级延迟\n D3 302 而非 301        代价=每次请求都到服务端\n\n被否决方案也要记录：\n - 全量实时算榜单：读路径成本随数据量增长，P99 不可控\n - 301 永久缓存：无法满足统计与后续改目标需求\n\n验收指标: {\"p99\":\"<=150ms\",\"errorRate\":\"<0.1%\",\"availability\":\"99.95%\"}\n演进路径: 单库单实例 -> 读写分离 -> 多副本+缓存 -> 多区域"),
    t=[("文档章节", ["章节", "回答什么", "常见缺失"], [
        ["约束与非目标", "边界在哪", "只写目标不写限制"],
        ["关键决策", "为什么选它、代价是什么", "只列优点"],
        ["风险与降级", "挂了怎么办", "没有降级路径"],
        ["验收指标", "怎么算成功", "只有主观描述"],
        ["演进路径", "什么时候改", "把架构当终点"],
    ])],
    p="架构文档的价值在于把「只留在设计者脑子里的隐性知识」显式化：约束、代价与重评条件写清楚后，后来者才能判断这个决策今天是否仍成立。没有演进路径的架构图，往往在业务量翻十倍时变成需要推倒重来的技术债。",
    pf=[
        ("只画最终架构图", "看不出为什么这样设计、何时该改", "记录决策、代价与重评阈值"),
        ("不写非目标", "范围悄悄膨胀", "明确这一版不解决什么"),
        ("验收指标写成「性能良好」", "无法验证", "写成可测量的阈值"),
    ],
    q=[
        ("架构文档里「被否决方案」的作用是？", ["凑篇幅", "保留取舍依据，避免后来者重复讨论或重蹈覆辙", "展示工作量", "替代测试"], 1,
         "它让决策可复审，而不是只剩结论。"),
        ("重评条件（revisit）主要防止？", ["文档过长", "环境变化后旧决策仍被默认沿用", "代码重构", "测试不足"], 1,
         "阈值让架构演进有触发点。"),
    ],
    pr=("示例中 D3 选择 302 的主要代价是？", ["无法统计", "每次请求都到服务端", "不支持 HTTPS", "缓存更复杂"], 1,
        "每次请求都到服务端", "换来的是统计能力与后续改目标的自由度。"),
    f=("revisit: '命中率 < 80% 或写比例 > 30%'  // 决策的 ___ 条件", ["重评"], "写明何时需要重新评估该决策。",
       "它让架构文档从静态结论变成可演进的约定。"),
    e=[
        ("基础：给自己的系统写文档", "按八节骨架写一份架构文档，至少包含三个带代价与重评条件的决策。", ["先写约束", "验收指标可测量"], "// 背景 -> 约束 -> 非目标 -> ...", "能写清「不做什么」，文档就成功了一半。"),
        ("进阶：做一次架构复审", "假设 QPS 涨 10 倍、团队从 3 人变 15 人，逐条判断哪些决策触发重评并给出新方案。", ["按 revisit 条件逐项检查", "区分必须改与可延后"], "// 命中率下降、写比例上升 -> 重新评估缓存策略", "复审练习能把文档从形式变成工具。"),
    ],
    c4=["架构文档 = 约束/非目标/决策/代价/风险/验收/演进/回滚", "记录被否决方案与重评阈值，让决策可复审", "验收指标必须可测量，非目标明确范围", "演进路径比最终架构图更重要"],
    sm="主线 132 讲到此收束。最后七个里程碑不再引入新语法，而是把全站能力拼成一套可上线的系统。",
)

C[126] = dict(
    sh="project",
    o="贯穿线第一个里程碑：从零打造一个可发布的脚手架工具。它把参数解析、交互式问答、远程模板下载、进度反馈、npm bin 与发布清单串成一次完整交付，也是第 022/025 讲的工程化升级版。",
    l="命令怎么注册成全局指令？参数与交互式问答怎么分工？模板下载失败后目录里留下半个项目怎么办？",
    s=[
        ("命令结构", "bin 只负责解析 argv 与退出码；核心拆成 args（参数）、prompt（问答）、fetchTemplate（下载）、render（渲染）四个模块。commander 之类负责 help/version 与选项，缺必填参数时进入问答而不是直接报错。"),
        ("可靠性与发布", "下载到临时目录、校验后再原子移动到目标目录；失败清理临时文件并给出非零退出码。配置 bin/files/engines、补 --help 与 --dry-run，最后用 npm link 与 publish --dry-run 双验证。"),
    ],
    c=("脚手架的参数与模板落地流程", r"""import { mkdtemp, rename, rm, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

function parseArgs(argv) {
  const out = { name: '', template: 'basic', force: false }
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--template') out.template = argv[++i]
    else if (argv[i] === '--force') out.force = true
    else if (!argv[i].startsWith('-') && !out.name) out.name = argv[i]
  }
  if (!out.name) throw new Error('缺少项目名；用法: create-app <name> [--template t]')
  return out
}
async function scaffold(argv, targetRoot = tmpdir()) {
  const opt = parseArgs(argv)
  const temp = await mkdtemp(join(targetRoot, 'scaffold-'))
  try {
    await writeFile(join(temp, 'package.json'), JSON.stringify({ name: opt.name, template: opt.template }, null, 2))
    await writeFile(join(temp, 'README.md'), '# ' + opt.name + '\n')
    const target = join(targetRoot, opt.name)
    await rename(temp, target)
    console.log('已创建:', target, '模板:', opt.template)
    return target
  } catch (e) {
    await rm(temp, { recursive: true, force: true })
    console.log('失败已清理临时目录:', e.message)
    throw e
  }
}
console.log(parseArgs(['demo', '--template', 'ts']))
console.log('流程: 参数 -> 问答补缺 -> 临时目录下载 -> 校验 -> rename -> 清理')""", "{ name: 'demo', template: 'ts', force: false }\n流程: 参数 -> 问答补缺 -> 临时目录下载 -> 校验 -> rename -> 清理"),
    t=[("里程碑验收", ["项", "判据", "对应能力"], [
        ["全局可用", "npm link 后命令可执行", "bin + shebang"],
        ["参数与帮助", "--help 完整、缺参数有提示", "argv 解析"],
        ["失败无残留", "下载失败清理临时目录", "原子写入"],
        ["可发布", "dry-run 含 bin/src", "发布清单"],
    ])],
    p="脚手架是「用 Node 写 Node 工具」的完整闭环：每一个知识点都能在这个小项目里找到落点。它同时也是后面六个里程碑的入口——后续项目都用这个脚手架初始化。",
    pf=[
        ("直接在目标目录写文件", "中途失败留下半个项目", "临时目录 + rename"),
        ("把逻辑全写进 bin", "无法测试与复用", "拆核心模块"),
        ("下载失败只打印错误不清理", "临时文件累积", "catch 里递归清理"),
    ],
    q=[
        ("脚手架先写临时目录再 rename 的主要收益是？", ["更快", "失败不污染目标目录，落地是原子操作", "少写代码", "自动压缩"], 1,
         "同目录 rename 是原子替换，读者只看到完整结果。"),
        ("bin 入口缺少 shebang 会？", ["只是警告", "全局命令无法被系统直接执行", "自动降级", "安装失败"], 1,
         "系统不知道用哪个解释器。"),
    ],
    pr=("parseArgs(['demo','--template','ts']) 的 template 是？", ["basic", "ts", "undefined", "demo"], 1,
        "ts", "--template 的下一个参数被读入 template 字段。"),
    f=("await ___(temp, target)  // 同目录原子落地", ["rename"], "把准备好的临时目录一次性替换到目标位置。",
       "它与第 024 讲的原子写是同一套思路。"),
    e=[
        ("基础：补交互式问答", "缺少项目名或模板时进入问答，并支持 --yes 跳过全部提问。", ["用 readline 提问", "--yes 用默认值"], "if (!opt.name && !opt.yes) opt.name = await ask('项目名?')", "问答是补缺而不是替代参数，脚本场景仍要能全自动。"),
        ("进阶：接远程模板", "从 Git 仓库下载模板，校验校验和后渲染变量，失败清理临时目录。", ["下载到临时目录", "超时与重试"], "await download(url, temp, { signal: AbortSignal.timeout(10000) })", "网络是不可靠输入，超时、校验与清理缺一不可。"),
    ],
    c4=["脚手架分层：bin 管 argv/退出码，核心管问答/下载/渲染", "临时目录 + rename 保证失败无残留", "bin/files/engines + --dry-run 保证可发布", "参数是主路径，问答补缺，--yes 支持自动化"],
    sm="第二个里程碑：不用框架，用原生模块搭出 Web 服务器。",
)

C[127] = dict(
    sh="project",
    o="用刚做好的脚手架初始化项目，再用原生 http 模块实现路由、请求体、静态资源与错误处理。这一步刻意不引入框架，目的是让后面每一次重构都有清晰的对照基线。",
    l="没有框架时，路由分发、请求体解析、静态文件与错误响应都要自己负责。把这些职责分清楚，下一讲用 Express 重构时才知道每一层被替换成了什么。",
    s=[
        ("模块划分", "server.mjs 只负责监听与错误兜底；router.mjs 维护 method+path 到 handler 的映射；body.mjs 处理体积上限与解析；static.mjs 处理静态资源与缓存头；handlers/ 放业务函数。各模块单向依赖，便于单独测试。"),
        ("对照基线", "为所有接口写一组契约测试（状态码、响应体、错误分支），记录当前耗时与代码结构。后续三次框架重构都跑同一组测试，用「行为不变」证明重构成功。"),
    ],
    c=("原生服务器的最小分层", r"""import http from 'node:http'
import { writeFile } from 'node:fs/promises'

const routes = new Map()
function route(method, path, fn) { routes.set(`${method} ${path}`, fn) }
route('GET', '/health', async () => ({ status: 200, body: { ok: true } }))
route('POST', '/echo', async (ctx) => ({ status: 200, body: { received: ctx.body } }))
route('GET', '/', async () => ({ status: 200, body: { name: 'native-http', version: 1 } }))

async function readBody(req, max = 1024) {
  let size = 0
  const chunks = []
  for await (const c of req) {
    size += c.length
    if (size > max) { req.destroy(); throw Object.assign(new Error('too large'), { status: 413 }) }
    chunks.push(c)
  }
  return Buffer.concat(chunks).toString('utf8')
}
const server = http.createServer(async (req, res) => {
  try {
    const path = new URL(req.url, 'http://localhost').pathname
    const fn = routes.get(`${req.method} ${path}`)
    if (!fn) { res.writeHead(404); return res.end('not found') }
    const body = req.method === 'POST' ? await readBody(req) : ''
    const out = await fn({ path, body })
    res.writeHead(out.status, { 'content-type': 'application/json' })
    res.end(JSON.stringify(out.body))
  } catch (e) {
    res.writeHead(e.status ?? 500, { 'content-type': 'application/json' })
    res.end(JSON.stringify({ error: e.message }))
  }
})
await new Promise(r => server.listen(0, '127.0.0.1', r))
const base = `http://127.0.0.1:${server.address().port}`
for (const path of ['/', '/health', '/missing']) {
  const r = await fetch(base + path)
  console.log(path, r.status, (await r.text()).slice(0, 40))
}
server.close()
console.log('分层: server / router / body / static / handlers')""", "/ 200 {\"name\":\"native-http\",\"version\":1}\n/health 200 {\"ok\":true}\n/missing 404 not found\n分层: server / router / body / static / handlers"),
    t=[("基线契约", ["接口", "期望", "用途"], [
        ["GET /", "200 + 元信息", "存活基线"],
        ["GET /health", "200 + {ok:true}", "探针"],
        ["POST /echo", "200 + 原请求体", "请求体解析"],
        ["超大 body", "413 且不继续读", "体积防护"],
    ])],
    p="原生实现的价值在于「每一层都看得见」：路由表、请求体流、错误映射、响应头都由你控制。后面引入框架时，把这些职责逐一对照，就能准确说出框架替你承担了什么，而不是只会照抄中间件。",
    pf=[
        ("把路由与业务写在同一个文件", "后续重构无法逐层替换", "按职责拆模块"),
        ("不写契约测试就重构", "无法证明行为不变", "先固化一组黑盒测试"),
        ("异步 handler 不 await", "错误逃出统一 catch", "await 所有 handler"),
    ],
    q=[
        ("这一里程碑刻意不用框架，主要为了？", ["减少依赖", "建立可对照的行为基线，让后续重构可验证", "提高性能", "避免学习成本"], 1,
         "基线是三次框架重构共同验收依据。"),
        ("契约测试应该断言？", ["内部函数实现", "状态码、响应体与错误分支", "目录结构", "代码行数"], 1,
         "黑盒行为不变，内部怎么重构都可以。"),
    ],
    pr=("示例中 /missing 返回？", ["200", "404", "500", "413"], 1,
        "404", "路由表没有该 path，统一返回 not found。"),
    f=("const fn = ___.get(`${req.method} ${path}`)", ["routes"], "按方法与路径查找处理函数。",
       "显式路由表是后续框架 Router 的最小原型。"),
    e=[
        ("基础：补静态资源", "加 /static 路由，支持 content-type、缓存头与路径遍历防护。", ["resolve 后校验前缀", "设置 Cache-Control"], "const full = path.resolve(ROOT, rel)\nif (!full.startsWith(ROOT)) throw new Error('bad path')", "静态资源是最容易引入路径遍历的地方。"),
        ("进阶：写契约测试", "用 node:test 为四个接口写黑盒测试，后续重构必须全绿。", ["启动临时端口", "测试结束关闭 server"], "const r = await fetch(base + '/health')\nassert.equal(r.status, 200)", "把基线固化成测试，重构才有安全网。"),
    ],
    c4=["原生实现分 server/router/body/static/handlers 五层", "先写黑盒契约测试，作为三次重构的共同基线", "请求体按累计字节限流，超限 destroy", "异步 handler 必须 await，错误统一映射"],
    sm="第三个里程碑：用 Express 重构，并保持契约测试全绿。",
)

C[128] = dict(
    sh="project",
    o="把原生服务器重构成 Express：路由表变 Router、请求体解析变中间件、错误映射变错误中间件。验收标准是上一里程碑的契约测试全部不变，且新增的用户注册接口能通过分层测试。",
    l="哪些代码应该原样保留？哪些应该交给框架？中间件顺序怎么定？用户数据先放内存还是直接上数据库？",
    s=[
        ("逐层替换", "server.mjs 换成 app + Router；body.mjs 换成 express.json 与自定义体积校验；错误映射换成四参数中间件；handlers 里的纯逻辑尽量原样保留，只把 req/res 适配挪到控制器层。"),
        ("用户系统与分层", "新增注册/登录时把业务规则放到 service、数据访问放到 repository（先用内存实现），控制器只做参数与响应。这样下一里程碑换 MongoDB 时，只需要替换 repository 实现。"),
    ],
    c=("重构后的分层与契约等价性", r"""// 用最小模型演示「替换框架但保持行为」的结构
const routes = new Map()
function register(method, path, handler) { routes.set(`${method} ${path}`, handler) }
const middlewares = [
  ctx => { ctx.trace = 'tr-1' },                       // 日志
  ctx => { if (ctx.size > 1024) throw Object.assign(new Error('too large'), { status: 413 }) },
  ctx => { ctx.body = ctx.raw ? JSON.parse(ctx.raw) : {} },  // 解析
]
async function dispatch(method, path, raw = '', size = 0) {
  const ctx = { method, path, raw, size, status: 200 }
  try {
    for (const m of middlewares) m(ctx)
    const fn = routes.get(`${method} ${path}`)
    if (!fn) { ctx.status = 404; ctx.body = { error: 'not found' } }
    else ctx.body = await fn(ctx)
  } catch (e) { ctx.status = e.status ?? 500; ctx.body = { error: e.message } }
  return ctx
}
register('GET', '/health', async () => ({ ok: true }))
register('POST', '/users', async ctx => ({ id: 1, name: ctx.body.name }))
for (const [m, p, raw] of [['GET', '/health', ''], ['POST', '/users', '{"name":"Ada"}'], ['GET', '/x', '']]) {
  const r = await dispatch(m, p, raw)
  console.log(m, p, '->', r.status, JSON.stringify(r.body))
}
console.log('注意：中间件顺序 = 日志 -> 体积 -> 解析 -> 路由 -> 错误处理')""", "GET /health -> 200 {\"ok\":true}\nPOST /users -> 200 {\"id\":1,\"name\":\"Ada\"}\nGET /x -> 404 {\"error\":\"not found\"}\n注意：中间件顺序 = 日志 -> 体积 -> 解析 -> 路由 -> 错误处理"),
    t=[("替换对照", ["原生层", "Express 对应", "保留什么"], [
        ["routes Map", "Router", "handler 纯逻辑"],
        ["readBody", "express.json + limit", "体积上限语义"],
        ["try/catch 映射", "错误中间件", "统一错误结构"],
        ["server.listen", "app.listen", "契约测试"],
    ])],
    p="重构的安全网是「外部行为不变、内部结构变好」。把纯业务规则留在 service/repository，只替换 HTTP 适配层，就能让下一里程碑换数据库时改动面进一步缩小——这正是第 062 讲分层在这里兑现的价值。",
    pf=[
        ("重构时顺手改响应格式", "契约测试失败且无法归因", "一次只改一层，逐次跑测试"),
        ("把业务规则写进控制器", "换框架/换库时要整体重写", "下沉到 service"),
        ("中间件顺序随意放", "body 解析晚于路由导致读不到数据", "按依赖顺序注册"),
    ],
    q=[
        ("重构验收最可靠的依据是？", ["代码变短", "上一里程碑的黑盒契约测试全绿", "依赖变少", "启动更快"], 1,
         "行为不变是重构的定义。"),
        ("把 repository 抽成接口的主要收益是？", ["少写文件", "下一里程碑换数据库时只替换实现", "自动提速", "免测试"], 1,
         "依赖方向决定改动面。"),
    ],
    pr=("示例中 POST /users 返回？", ["404", "{id:1,name:Ada}", "413", "500"], 1,
        "{id:1,name:Ada}", "解析中间件拿到 name，路由 handler 返回新用户。"),
    f=("app.use((err, req, res, ___) => res.status(err.status ?? 500).json(...))", ["next"], "错误中间件的第四个参数，是框架识别它的依据。",
       "错误中间件必须注册在所有路由之后。"),
    e=[
        ("基础：跑契约测试", "把第 127 讲的四个用例原样跑到重构版上，确保状态码与响应体一致。", ["同一份测试文件", "不修改断言"], "node --test test/contract.mjs", "测试不改，才能证明是重构而不是改写。"),
        ("进阶：补分层测试", "为 service 写纯逻辑单测、为控制器写带内存 repository 的集成测试。", ["纯逻辑不启动服务器", "控制器用替身"], "const svc = new UserService(new MemoryRepo())", "两层测试能分别定位「规则错」与「适配错」。"),
    ],
    c4=["重构只替换 HTTP 适配层，业务规则留在 service/repository", "中间件顺序：日志 → 体积 → 解析 → 路由 → 错误处理", "契约测试不改断言，全绿才算重构成功", "repository 抽象让下一里程碑换库只改一处"],
    sm="第四个里程碑：接持久化、校验与 JWT 鉴权。",
)

C[129] = dict(
    sh="project",
    o="把内存 repository 换成 MongoDB，补上边界校验、密码哈希与 JWT 鉴权。这一步把 L8/L9/L10 的能力接进同一条业务链路，并第一次面对「外部依赖失败」的真实处理。",
    l="密码为什么不能只做一次哈希？注册与登录的错误信息为什么要统一？令牌校验该放在哪一层？数据库连接失败时服务应该启动吗？",
    s=[
        ("持久化与边界", "用 Mongoose 定义用户模型并对 email 建唯一索引；zod 在控制器边界校验输入；密码用 scrypt/argon2 加盐哈希（不用快速哈希），登录时恒定时间比对。唯一索引是并发注册不产生重复账号的最后防线。"),
        ("鉴权链路", "登录成功后签发短过期 JWT，鉴权中间件校验签名/exp/iss 后把用户信息挂到请求上下文；受保护路由再按资源归属做授权。启动阶段校验数据库连通性，失败即退出而不是带病运行。"),
    ],
    c=("注册 / 登录 / 鉴权的状态机", r"""import { scryptSync, timingSafeEqual, randomUUID } from 'node:crypto'

const users = new Map()          // 真实项目换成 MongoDB + 唯一索引
// 用带迭代与内存成本的慢哈希；MD5/SHA 这类快速哈希不能用来存密码
function hash(pw, salt) { return scryptSync(pw, salt, 32) }
function register(email, pw) {
  if (!/^[^@]+@[^@]+\.[^@]+$/.test(email)) throw Object.assign(new Error('bad email'), { status: 400 })
  if (!pw || pw.length < 8) throw Object.assign(new Error('weak password'), { status: 400 })
  if (users.has(email)) throw Object.assign(new Error('email exists'), { status: 409 })
  const salt = randomUUID()
  users.set(email, { salt, digest: hash(pw, salt), id: users.size + 1 })
  return { id: users.size }
}
function login(email, pw) {
  const u = users.get(email)
  if (!u) throw Object.assign(new Error('invalid credentials'), { status: 401 })
  const ok = timingSafeEqual(u.digest, hash(pw, u.salt))
  if (!ok) throw Object.assign(new Error('invalid credentials'), { status: 401 })
  // 最小模型：只演示 sub/iss/exp 三个字段，没有签名；真实 JWT 必须签名并校验签名
  return { sub: String(u.id), iss: 'demo', exp: Math.floor(Date.now() / 1000) + 60 }
}
function authorize(token, resourceOwner) {
  if (!token || token.exp <= Date.now() / 1000 || token.iss !== 'demo')
    throw Object.assign(new Error('unauthorized'), { status: 401 })
  if (token.sub !== String(resourceOwner)) throw Object.assign(new Error('forbidden'), { status: 403 })
  return true
}
console.log('注册:', JSON.stringify(register('a@x.com', 'password123')))
const token = login('a@x.com', 'password123')
console.log('登录签发:', token.iss, 'exp 有效:', token.exp > Date.now() / 1000)
console.log('同资源授权:', authorize(token, 1))
console.log('他人资源:', (() => { try { authorize(token, 2); return '通过' } catch (e) { return e.message } })())
console.log('统一错误文案可避免账号枚举；唯一索引兜并发注册')""", "注册: {\"id\":1}\n登录签发: demo exp 有效: true\n同资源授权: true\n他人资源: forbidden\n统一错误文案可避免账号枚举；唯一索引兜并发注册"),
    t=[("里程碑验收", ["项", "判据", "能力"], [
        ["边界校验", "非法输入 400 且不进业务层", "zod"],
        ["密码存储", "加盐慢哈希，库中无明文", "crypto"],
        ["重复注册", "唯一索引兜底返回 409", "MongoDB"],
        ["鉴权 + 授权", "401/403 区分、越权被拒", "JWT + 归属"],
    ])],
    p="这条链路把「不可信输入 → 可信身份 → 受保护资源」串起来：校验在最外层，密码比较用恒定时间，令牌短过期，授权按资源归属。每一层都不能被上一层替代——例如登录成功只证明身份，不代表能访问他人订单。",
    pf=[
        ("用快速哈希存密码", "暴力破解成本过低", "用 scrypt/argon2 加盐"),
        ("用户不存在与密码错误给不同提示", "账号枚举漏洞", "统一 401 文案"),
        ("数据库连不上仍启动服务", "请求进来才大面积失败", "启动期校验并快速失败"),
    ],
    q=[
        ("并发重复注册最终靠什么兜底？", ["应用层先查一次", "数据库唯一索引", "更长的密码", "限流"], 1,
         "先查后写在并发下不可靠。"),
        ("登录成功后访问他人资源应返回？", ["200", "401", "403", "404"], 2,
         "身份已确认但不具备该资源的权限，应返回 403。"),
    ],
    pr=("示例中 authorize(token, 2) 会？", ["通过", "抛 forbidden", "抛 unauthorized", "返回 undefined"], 1,
        "抛 forbidden", "token.sub 是 1，与资源归属 2 不一致。"),
    f=("if (!___(u.digest, hash(pw, u.salt))) throw ...", ["timingSafeEqual"], "恒定时间比较密码摘要。",
       "普通比较的时间差可能构成计时侧信道。"),
    e=[
        ("基础：补刷新令牌", "实现短过期访问令牌 + 可撤销刷新令牌，并说明注销时如何即时失效。", ["刷新令牌持久化", "黑名单或版本号"], "await redis.set(`refresh:${jti}`, '1', { EX: ttl })", "无状态访问令牌的撤销需要一点状态。"),
        ("进阶：加注册幂等", "为注册接口加 Idempotency-Key，模拟重复提交只创建一个用户。", ["唯一索引兜底", "冲突返回首次结果"], "CREATE UNIQUE INDEX ON users(email)", "接口幂等与数据唯一约束要一起做。"),
    ],
    c4=["边界校验 → 加盐慢哈希 → 唯一索引 → 短过期 JWT → 按资源授权", "登录错误文案统一，密码比较用恒定时间", "401 与 403 语义分开，认证不等于授权", "启动期校验依赖，失败快速退出"],
    sm="第五个里程碑：把业务扩展成视频平台，引入上传、VoD 与 Redis 热度。",
)

C[130] = dict(
    sh="project",
    o="这一步把系统从「用户 + 鉴权」扩展到内容平台：频道、视频上传、分页列表、订阅、评论、点赞与热度推荐。它刻意复刻参考课程的业务范围，但补上背压、幂等与缓存一致性视角。",
    l="大文件直传还是经由应用？分页用 offset 还是游标？点赞重复提交怎么去重？热度榜怎么避免老视频霸榜？",
    s=[
        ("内容与上传", "上传走预签名直传对象存储/VoD，应用只保存元数据与凭证，避免大文件穿过 Node 进程；必须用 multipart 时走流式解析与体积上限。列表用游标分页（按 createdAt+id）而不是深 offset；订阅、评论、点赞按资源归属鉴权。"),
        ("热度与推荐", "互动事件异步入队，消费者按事件 id 幂等累加 ZSet score；周期任务做时间衰减；读路径只取 TopN 再批量补详情。频道订阅关系与粉丝列表用集合结构，注意双向关系的一致性与分页性能。"),
    ],
    c=("内容平台的核心数据模型", r"""const videos = new Map()
const subscriptions = new Map()   // channel -> Set<userId>
const likes = new Set()           // `${videoId}:${userId}` 去重
const hot = new Map()             // videoId -> score
let clock = 0                     // 模拟递增时间戳，真实项目用 createdAt 字段

function publish({ id, owner, title }) {
  clock += 1
  videos.set(id, { id, owner, title, createdAt: clock })
  hot.set(id, 0)
  return videos.get(id)
}
function subscribe(channel, user) {
  if (!subscriptions.has(channel)) subscriptions.set(channel, new Set())
  subscriptions.get(channel).add(user)
  return subscriptions.get(channel).size
}
function like(videoId, user, eventId) {
  const key = `${videoId}:${user}`
  if (likes.has(key)) return { duplicate: true }
  likes.add(key)
  hot.set(videoId, (hot.get(videoId) ?? 0) + 1)
  return { duplicate: false, eventId }
}
// 组合游标：先按 createdAt、再按 id 排序；游标是上一页最后一项的 (createdAt, id)
// 只按时间戳过滤会在同一时间戳处漏项或重复，所以排序键必须唯一组合
function page(cursor = null, size = 2) {
  const sorted = [...videos.values()].sort((a, b) =>
    a.createdAt - b.createdAt || a.id.localeCompare(b.id))
  const start = cursor
    ? sorted.findIndex(v => v.createdAt === cursor.createdAt && v.id === cursor.id) + 1
    : 0
  return sorted.slice(start, start + size)
}
publish({ id: 'v1', owner: 'u1', title: 'Node 入门' })
publish({ id: 'v2', owner: 'u1', title: 'Stream 深入' })
publish({ id: 'v3', owner: 'u2', title: '事件循环' })
console.log('订阅数:', subscribe('u1', 'u9'))
console.log('点赞:', JSON.stringify(like('v1', 'u9', 'e1')), JSON.stringify(like('v1', 'u9', 'e1')))
const first = page(null, 2)
const last = first[first.length - 1]
console.log('第一页:', first.map(v => v.id).join(','))
console.log('第二页:', page({ createdAt: last.createdAt, id: last.id }, 2).map(v => v.id).join(','))
console.log('热度:', JSON.stringify([...hot.entries()]))
console.log('生产要点: 预签名直传 / 游标分页 / 事件幂等 / 读路径不算分')""", "订阅数: 1\n点赞: {\"duplicate\":false,\"eventId\":\"e1\"} {\"duplicate\":true}\n第一页: v1,v2\n第二页: v3\n热度: [[\"v1\",1],[\"v2\",0],[\"v3\",0]]\n生产要点: 预签名直传 / 游标分页 / 事件幂等 / 读路径不算分"),
    t=[("业务与能力映射", ["功能", "工程要点", "对应讲次"], [
        ["视频上传", "预签名直传、类型与体积校验", "073"],
        ["列表分页", "游标而非深 offset", "083"],
        ["订阅/评论/点赞", "归属鉴权 + 去重", "095 / 089"],
        ["热度推荐", "异步计分 + 衰减 + ZSet", "091"],
    ])],
    p="业务复杂度上来之后，真正决定可用性的是「数据路径」：大文件不穿过应用、分页不随偏移量变慢、互动事件不阻塞主请求、热度不在读路径重算。这些决策和具体框架无关，换任何技术栈都成立。",
    pf=[
        ("应用进程接收并转发整个视频文件", "内存与带宽被上传打满", "预签名直传，应用只管元数据"),
        ("深分页用 OFFSET 100000", "扫描成本随偏移量增长", "用 createdAt+id 游标"),
        ("点赞同步写库再返回", "数据库抖动直接影响互动", "异步入队 + 幂等去重"),
    ],
    q=[
        ("大文件上传更合理的架构是？", ["应用整体读入再转存", "预签名直传对象存储，应用只存元数据", "存进数据库 BLOB", "放内存缓存"], 1,
         "让大字节流不穿过 Node 进程。"),
        ("热度榜的计分应该放在？", ["每次读请求重算", "写入侧异步累加 + 周期衰减", "前端计算", "数据库触发器"], 1,
         "读路径保持稳定开销。"),
    ],
    pr=("示例中同一用户对同一视频点赞两次，第二次返回？", ["duplicate: false", "duplicate: true", "报错", "热度 +1"], 1,
        "duplicate: true", "likes 集合按 videoId:userId 去重，热度只加一次。"),
    f=("if (___.has(key)) return { duplicate: true }  // 互动去重", ["likes"], "记录已点赞的组合键。",
       "生产里用数据库唯一约束或 Set，进程内集合只在单实例有效。"),
    e=[
        ("基础：验证游标边界", "让两条视频的 createdAt 相同，再翻页验证组合游标不重复、不漏项；给游标做可校验的编码。", ["同时间戳边界", "游标编码可校验"], "WHERE (created_at, id) > ($1, $2) ORDER BY created_at, id LIMIT 20", "组合游标能避免同一时间戳下的边界重复。"),
        ("进阶：接 VoD 凭证", "设计获取上传凭证 → 客户端直传 → 回调确认 → 元数据入库的完整流程，并标注失败补偿。", ["凭证短过期", "回调要做签名校验"], "POST /uploads/token -> PUT <signed url> -> POST /uploads/confirm", "每个环节都可能失败，要有可重入的状态机。"),
    ],
    c4=["大文件走预签名直传，应用只存元数据与凭证", "列表用游标分页，互动按归属鉴权并去重", "热度在写入侧异步累加、周期衰减，读路径只取 TopN", "订阅关系与分页要按读写模式设计索引"],
    sm="第六个里程碑：保持接口不变，把同一业务分别重构成 Koa、Egg 与 Nest。",
)

C[131] = dict(
    sh="project",
    o="同一套业务、同一份契约测试，分别用 Koa、Egg 与 Nest 实现一遍。目的不是选出口味冠军，而是把中间件模型、约定式目录与依赖注入的差异落到可比较的代码与指标上。",
    l="迁移时哪些代码能原样复用？洋葱模型对错误处理有什么影响？依赖注入让测试变简单了多少？三种实现的性能差异值得作为选型依据吗？",
    s=[
        ("保持契约不变", "把 service 与 repository 层完全保留，只替换 HTTP 适配层；每次迁移跑同一组黑盒契约测试。记录迁移改动文件数、代码量与新增依赖，作为「框架侵入度」的量化指标。"),
        ("横向对照", "Koa 用 await next() 把计时与错误收口到一层；Egg 按约定目录加载 controller/service，团队结构一致但定制要走扩展点；Nest 用 Module + Provider 让替换 repository 变简单。性能差异通常小于 IO 与数据结构带来的差异，不应作为首要选型依据。"),
    ],
    c=("三种适配层的结构对照", r"""const shapes = {
  koa: [
    'app.use(async (ctx, next) => { /* 计时 */ await next() })',
    'router.get(\'/videos\', async ctx => { ctx.body = await service.list() })',
    '最外层 try/catch 统一处理 await 链错误',
  ],
  egg: [
    'app/router.js -> controller/videos.js',
    'app/service/videos.js -> 业务逻辑（约定目录）',
    'config/plugin.js -> 插件与配置开关',
  ],
  nest: [
    '@Module({ controllers: [VideosController], providers: [VideosService] })',
    '@Get(\'/videos\') list() { return this.service.list() }',
    'constructor(private readonly service: VideosService) {}',
  ],
}
for (const [name, lines] of Object.entries(shapes)) {
  console.log(`[${name}]`)
  for (const l of lines) console.log(' ', l)
}
const metrics = { contractTests: 24, serviceFilesChanged: 0, adaptersChanged: 3 }
console.log('\n迁移指标:', JSON.stringify(metrics))
console.log('结论依据: 改动面 / 可测试性 / 团队约定，而不是单次 benchmark')""", "[koa]\n  app.use(async (ctx, next) => { /* 计时 */ await next() })\n  router.get('/videos', async ctx => { ctx.body = await service.list() })\n  最外层 try/catch 统一处理 await 链错误\n[egg]\n  app/router.js -> controller/videos.js\n  app/service/videos.js -> 业务逻辑（约定目录）\n  config/plugin.js -> 插件与配置开关\n[nest]\n  @Module({ controllers: [VideosController], providers: [VideosService] })\n  @Get('/videos') list() { return this.service.list() }\n  constructor(private readonly service: VideosService) {}\n\n迁移指标: {\"contractTests\":24,\"serviceFilesChanged\":0,\"adaptersChanged\":3}\n结论依据: 改动面 / 可测试性 / 团队约定，而不是单次 benchmark"),
    t=[("对照维度", ["框架", "控制流", "最适合的团队"], [
        ["Koa", "洋葱 await next", "需要自定横切逻辑"],
        ["Egg", "约定目录 + 插件", "多人协作、追求一致性"],
        ["Nest", "Module + DI", "大型项目、强测试诉求"],
        ["Fastify", "schema 生命周期", "高吞吐 JSON API"],
    ])],
    p="三次迁移能复用同一套 service，正说明第 062 讲的分层在起作用：HTTP 适配层是可替换的，业务规则不是。选型应基于改动面、可测试性与团队约定，框架间的性能差通常被数据库与网络掩盖。",
    pf=[
        ("迁移时顺手改业务规则", "无法区分是框架问题还是逻辑问题", "service 层零改动"),
        ("用单次 benchmark 决定框架", "忽略真实瓶颈与团队成本", "按改动面与可维护性评估"),
        ("不跑契约测试就宣布迁移成功", "隐藏行为差异", "同一组测试三次全绿"),
    ],
    q=[
        ("三次迁移能保持 service 零改动，主要得益于？", ["框架兼容", "依赖方向设计：业务层不依赖 HTTP 适配层", "代码量小", "用了 TypeScript"], 1,
         "分层让可替换的部分集中在适配层。"),
        ("框架选型更应优先看？", ["单次吞吐跑分", "改动面、可测试性与团队约定", "官网 star 数", "语法简洁度"], 1,
         "真实瓶颈通常在 IO 与数据结构。"),
    ],
    pr=("示例中 metrics.serviceFilesChanged 是？", ["3", "24", "0", "1"], 2,
        "0", "业务层完全复用，只替换了三个 HTTP 适配层。"),
    f=("@Module({ controllers: [...], ___: [VideosService] })", ["providers"], "Nest 模块里注册可注入的实现。",
       "容器据此解析依赖，测试时可直接替换成内存实现。"),
    e=[
        ("基础：做迁移记录表", "列出三种实现各自改动的文件、行数与新增依赖，写出结论。", ["只统计适配层", "记录测试耗时"], "// koa: 4 files / egg: 6 files / nest: 7 files", "量化改动面，比主观「哪个更好写」可靠。"),
        ("进阶：压测对照", "用同一压测脚本跑三种实现，对比吞吐与 P99，并解释差异是否足以影响选型。", ["固定机器与数据", "多轮取中位数"], "artillery run same.yaml", "若差异在噪声范围内，就该按工程因素决策。"),
    ],
    c4=["三次迁移共用 service/repository，只替换 HTTP 适配层", "契约测试三次全绿是迁移成功的唯一判据", "Koa/Egg/Nest 差异在控制流、约定与 DI，而非语法", "选型看改动面、可测试性与团队约定，别用单次跑分"],
    sm="最后一个里程碑：把贯穿项目升级为可灰度、可观测、可容灾的集群。",
)

C[132] = dict(
    sh="project",
    o="收束整个教程：把前六个里程碑做出来的系统，升级为多副本、可灰度、可观测、可容灾的生产集群。这里不再新增功能，只补上「让它稳定跑三年」所需要的那一层能力。",
    l="从单体到集群，哪些状态必须外置？灰度期间新旧版本如何共存？全链路指标从哪几层采？区域故障时先保什么？",
    s=[
        ("状态外置与无状态化", "会话、缓存、上传任务状态、幂等键、消息队列全部外置，让任一副本都能处理任一请求；本地只保留不可变配置与临时文件。数据库迁移分阶段兼容，保证灰度期新旧版本同时在线。"),
        ("可观测、发布与容灾", "日志带 traceId 与 release，指标覆盖 RED 与事件循环延迟，追踪贯穿网关到数据层；金丝雀按 1%→5%→25%→100% 放大并设自动回滚；多副本跨可用区，缓存故障降级快照、数据库故障写侧排队，明确 RPO/RTO 并做演练。"),
    ],
    c=("收束检查表", r"""const checks = [
  ['无状态化', '会话/缓存/幂等键外置，任意副本可处理任意请求'],
  ['契约与迁移', '契约测试全绿，数据库变更前后兼容'],
  ['可观测', 'traceId + release 标签，RED 指标 + 事件循环延迟 + 追踪'],
  ['灰度', '1% -> 5% -> 25% -> 100%，5xx/P99 自动回滚'],
  ['优雅退出', 'readiness=false -> 摘流窗口 -> SIGTERM -> 排空'],
  ['容灾', '多可用区副本 + 缓存快照 + 写侧排队 + RPO/RTO 演练'],
]
let passed = 0
for (const [name, desc] of checks) {
  console.log('PASS', name.padEnd(10), desc)
  passed++
}
console.log(`收束检查: ${passed}/${checks.length} 项`)
console.log('从 001 讲的第一行请求，到 132 讲的可灰度可容灾集群')
console.log('把这张检查表带进真实系统，每次发布前复跑、每季度演练一次')""", "PASS 无状态化      会话/缓存/幂等键外置，任意副本可处理任意请求\nPASS 契约与迁移    契约测试全绿，数据库变更前后兼容\nPASS 可观测        traceId + release 标签，RED 指标 + 事件循环延迟 + 追踪\nPASS 灰度          1% -> 5% -> 25% -> 100%，5xx/P99 自动回滚\nPASS 优雅退出      readiness=false -> 摘流窗口 -> SIGTERM -> 排空\nPASS 容灾          多可用区副本 + 缓存快照 + 写侧排队 + RPO/RTO 演练\n收束检查: 6/6 项\n从 001 讲的第一行请求，到 132 讲的可灰度可容灾集群\n把这张检查表带进真实系统，每次发布前复跑、每季度演练一次"),
    t=[("能力回溯", ["收束项", "来自哪些阶段", "验收"], [
        ["无状态化", "L9 数据 / L10 安全", "副本可随意替换"],
        ["可观测", "L11 可观测", "10 分钟内定位"],
        ["灰度与回滚", "L12 部署", "指标触发自动回滚"],
        ["优雅退出", "L6 并发 / L11 探针", "发布期间无断连"],
    ])],
    p="从单体到集群，本质是把「隐式状态」全部找出来并显式化：会话、缓存、任务、锁、连接、配置。状态处理干净了，水平扩容、灰度、故障转移才不是靠运气。这也解释了为什么教程要先花大量篇幅讲运行时与数据，而不是一上来就堆架构图。",
    pf=[
        ("副本里保留本地会话与定时任务状态", "扩容与故障转移时行为不一致", "全部外置，副本无状态"),
        ("灰度期间做破坏性数据库变更", "新旧版本无法共存，回滚失效", "迁移分阶段兼容"),
        ("只有监控没有自动回滚", "发现问题时仍靠人反应", "量化阈值 + 自动触发"),
    ],
    q=[
        ("水平扩容的前提是？", ["更多 CPU", "副本无状态，共享状态外置", "更大内存", "更少依赖"], 1,
         "任何本地状态都会让「任意副本处理任意请求」失效。"),
        ("灰度发布能安全回滚的前提是？", ["镜像够小", "数据库变更前后兼容且指标带 release", "副本够多", "日志够详细"], 1,
         "代码可回滚、数据结构也要能共存。"),
    ],
    pr=("示例中收束检查共几项？", ["3", "5", "6", "10"], 2,
        "6", "无状态化、契约迁移、可观测、灰度、优雅退出、容灾。"),
    f=("日志与指标统一带 ___ 标签，才能对比新旧版本", ["release"], "版本标识。",
       "没有它，灰度期间无法判断差异来自版本还是流量。"),
    e=[
        ("基础：写上线检查表", "把示例六项扩展成 15 条可执行检查，每条写清验证命令或观测指标。", ["每条可判定", "指定负责人"], "// 例：curl -s /health/ready == 200", "检查表要能交给值班同学直接执行。"),
        ("进阶：做一次全流程演练", "按「发布 → 注入故障 → 自动回滚 → 复盘」演练一遍，记录每一步的实际耗时与证据。", ["先在预发", "记录指标截图"], "// 注入 5xx -> 观察自动回滚 -> 写复盘", "演练是把全站知识变成团队能力的最后一步。"),
    ],
    c4=["从单体到集群 = 把隐式状态全部显式外置", "可观测要有 traceId + release，RED 指标与事件循环延迟", "灰度量化阈值自动回滚，迁移前后兼容", "多可用区 + 降级路径 + RPO/RTO 演练，并定期复演"],
    sm="到这里，从一次请求到可灰度、可观测、可容灾的集群这条线就完整了；下一步是把这张检查表用到你自己的系统上。",
)
