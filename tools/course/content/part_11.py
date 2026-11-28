# -*- coding: utf-8 -*-
"""第 101–110 讲：可观测体系、故障复盘、Linux 运行时与 Nginx。"""

C = {}

C[101] = dict(
    o="日志的价值不在「打了多少」，而在「出问题时能不能十分钟内定位」。这一讲把结构化日志、级别、traceId 关联与输出目标讲成一套可检索的约定，并说明为什么 console.log 在生产里不够用。",
    l="为什么一行文本日志很难做聚合？为什么每条日志都要带 traceId？为什么日志打太多反而会拖垮服务？",
    s=[
        ("结构化与级别", "JSON 一行一条，字段固定（ts、level、msg、traceId、service、path、duration、err），便于检索与聚合。error/warn/info/debug 按「是否需要人立即行动」划分；debug 默认关闭，按需采样开启。"),
        ("关联与输出", "用 AsyncLocalStorage 在请求入口注入 traceId，日志库自动带上；错误要记 code、cause 链与堆栈，但脱敏 token、密码与身份证。日志写 stdout 由平台收集，而不是应用自己轮转文件；同步写会阻塞事件循环。"),
    ],
    c=("结构化日志与 trace 关联", r"""import { AsyncLocalStorage } from 'node:async_hooks'
const als = new AsyncLocalStorage()

const REDACT = [/token=[^&\s]+/gi, /password":"[^"]+/gi]
function log(level, msg, extra = {}) {
  const line = JSON.stringify({
    ts: new Date().toISOString(),
    level, msg,
    traceId: als.getStore()?.traceId ?? '-',
    ...extra,
  })
  console.log(REDACT.reduce((s, r) => s.replace(r, '***'), line))
}
await als.run({ traceId: 'tr-42' }, async () => {
  log('info', 'request start', { path: '/orders', durationMs: 0 })
  const t = Date.now()
  await new Promise(r => setTimeout(r, 5))
  log('info', 'request done', { path: '/orders', durationMs: Date.now() - t })
  log('error', 'upstream failed', { code: 'ETIMEDOUT', token: 'token=secret' })
})
console.log('经验: 一行一 JSON、traceId 贯穿、敏感字段脱敏、stdout 交给平台收集')""", "{\"ts\":\"...\",\"level\":\"info\",\"msg\":\"request start\",\"traceId\":\"tr-42\",...}\n{\"ts\":\"...\",\"level\":\"info\",\"msg\":\"request done\",\"traceId\":\"tr-42\",...}\n{\"ts\":\"...\",\"level\":\"error\",\"msg\":\"upstream failed\",\"traceId\":\"tr-42\",\"code\":\"ETIMEDOUT\",\"token\":\"***\"}\n经验: 一行一 JSON、traceId 贯穿、敏感字段脱敏、stdout 交给平台收集"),
    t=[("日志字段", ["字段", "作用", "缺失后果"], [
        ["traceId", "串起一次请求的所有日志", "无法跨服务定位"],
        ["level", "决定告警与采样", "错误被噪声淹没"],
        ["code / cause", "错误分类与根因", "只能靠 message 猜"],
        ["durationMs", "识别慢请求", "性能问题无证据"],
    ])],
    p="结构化日志把「给人读的文本」变成「给机器检索的数据」：固定字段让聚合、过滤与告警规则稳定，traceId 把分散在多个服务里的记录串成一条链路。反过来说，日志量必须与采样和级别策略一起设计，否则高并发下写日志本身就会成为瓶颈。",
    pf=[
        ("用字符串拼接日志", "字段难以解析，正则脆弱", "一行一 JSON，字段固定"),
        ("在日志里打印完整请求体", "泄露敏感信息且放大 IO", "只记必要字段并脱敏"),
        ("应用内同步写文件并轮转", "阻塞事件循环、容器里易丢", "写 stdout 交给平台收集"),
    ],
    q=[
        ("结构化日志相对文本日志的核心优势是？", ["体积更小", "字段固定，可被检索、聚合与告警", "不需要级别", "自动加密"], 1,
         "机器可读是后续所有可观测能力的基础。"),
        ("traceId 应该由谁注入？", ["每个函数自己生成", "请求入口统一生成并通过 ALS 透传", "数据库生成", "前端每次随机构造"], 1,
         "入口统一生成，才能保证同一请求的所有日志一致。"),
    ],
    pr=("示例中 error 日志里的 token 会？", ["原样输出", "被替换成 ***", "导致报错", "被截断"], 1,
        "被替换成 ***", "REDACT 正则在输出前对敏感模式做脱敏。"),
    f=("const line = JSON.stringify({ ts, level, msg, ___: als.getStore()?.traceId })", ["traceId"], "把链路标识写进每条日志。",
       "它由 AsyncLocalStorage 在请求入口注入，业务代码无需层层传参。"),
    e=[
        ("基础：补字段与脱敏", "给日志加上 service、path、durationMs 与 err.code，并扩展脱敏规则覆盖手机号与身份证。", ["脱敏在序列化之后", "避免误伤普通数字"], "REDACT.push(/1[3-9]\\d{9}/g)", "脱敏规则要可测试，避免把订单号也打码。"),
        ("进阶：加采样与限流", "让 debug 日志默认关闭、按 traceId 哈希采样 1%，并在日志量突增时自动降级。", ["采样保持同一请求一致", "error 永不采样丢弃"], "if (level === 'debug' && hash(traceId) % 100 !== 0) return", "采样要按请求而不是按行，否则链路会断。"),
    ],
    c4=["一行一 JSON、固定字段、级别按「是否要行动」划分", "traceId 由入口注入、ALS 透传，贯穿所有服务", "敏感字段脱敏，错误带 code 与 cause", "写 stdout 交给平台收集，日志量要配采样与降级"],
    sm="日志能被检索了，下一讲决定「该看哪些指标」。",
)

C[102] = dict(
    o="指标不是把能采的数都采上，而是选出「能预判用户是否受影响」的少数几个。这一讲用 RED/USE 与三类指标（Counter/Gauge/Histogram）搭出最小看板，并说明为什么平均值会骗人。",
    l="CPU 30% 但用户说很慢，问题在哪？QPS 上升就是好事吗？为什么延迟一定要看 P99 而不是平均？",
    s=[
        ("三类指标", "Counter 只增（请求数、错误数），Gauge 可增可减（在途连接、队列长度），Histogram 记录分布（延迟分桶）。率与分位数由查询层计算，不要在应用里预先算好平均值——那会丢失分布信息。"),
        ("RED 与 USE", "服务视角看 Rate（请求速率）、Errors（错误率）、Duration（延迟分布）；资源视角看 Utilization、Saturation、Errors。四个黄金信号通常足以覆盖大部分线上故障，且每个信号都要配一个明确的告警条件。"),
    ],
    c=("用直方图算 P50/P95/P99", r"""// 模拟延迟直方图分桶（毫秒）
const buckets = [10, 25, 50, 100, 250, 500, 1000, Infinity]
const counts = [120, 300, 400, 140, 30, 8, 2, 0]
const total = counts.reduce((a, b) => a + b, 0)
function percentile(p) {
  const target = Math.ceil(total * p)
  let acc = 0
  for (let i = 0; i < counts.length; i++) {
    acc += counts[i]
    if (acc >= target) return buckets[i]
  }
  return buckets.at(-1)
}
console.log('样本数:', total)
console.log('P50/P95/P99:', percentile(0.5), percentile(0.95), percentile(0.99))
console.log('平均延迟会被长尾掩盖，分位数才能反映真实体验')
console.log('最小看板: Rate / Errors / Duration(P95,P99) + 饱和度(队列长度)')""", "样本数: 1000\nP50/P95/P99: 50 250 500\n平均延迟会被长尾掩盖，分位数才能反映真实体验\n最小看板: Rate / Errors / Duration(P95,P99) + 饱和度(队列长度)"),
    t=[("指标选型", ["指标", "类型", "告警条件示例"], [
        ["请求速率", "Counter", "突降 50% 持续 5 分钟"],
        ["错误率", "Counter 比值", "5xx 比例 > 1%"],
        ["延迟", "Histogram", "P99 > 500ms"],
        ["队列长度", "Gauge", "持续 > 1000"],
        ["事件循环延迟", "Histogram", "P99 > 100ms"],
    ])],
    p="平均值对长尾不敏感：1% 的请求慢 100 倍，平均只涨约一倍，但那 1% 的用户已经完全不可用。Histogram 保留分布，让 P95/P99 可计算；告警条件应尽量贴近用户感知（错误率、长尾延迟），而不是资源使用率这种间接信号。",
    pf=[
        ("只监控 CPU 与内存", "无法发现下游变慢与队列积压", "补齐 RED 四个信号"),
        ("应用里预先算平均延迟", "丢失分布，无法回算分位数", "上报直方图分桶"),
        ("每个指标都配告警", "告警疲劳，真正故障被淹没", "按用户影响设少数关键告警"),
    ],
    q=[
        ("延迟指标更推荐用？", ["平均值", "Histogram 分桶，查 P95/P99", "最大值", "总和"], 1,
         "分桶保留分布，才能反映长尾体验。"),
        ("RED 分别指？", ["Rate/Errors/Duration", "Read/Execute/Delete", "Retry/Error/Delay", "Resource/Event/Disk"], 0,
         "服务视角的三个核心信号。"),
    ],
    pr=("示例中 P99 落在哪个分桶？", ["50ms", "250ms", "500ms", "1000ms"], 2,
        "500ms", "第 990 个样本累计落在 500ms 桶内。"),
    f=("const h = new ___( { buckets: [10, 50, 100, 500, 1000] })", ["Histogram"], "记录观测值的分布而非单个数字。",
       "分位数在查询层计算，应用只负责累加各桶计数。"),
    e=[
        ("基础：定义四个告警", "为 Rate/Errors/Duration/饱和度各写一条告警条件，说明为什么它对应真实用户影响。", ["避免资源类间接信号", "写清持续时间窗口"], "5xx 比例 > 1% 持续 5 分钟", "告警要能触发行动，否则就是噪声。"),
        ("进阶：算 SLO 与错误预算", "定义 30 天可用性 99.9%，计算错误预算，并说明它如何决定发布节奏。", ["预算消耗速度", "超预算冻结发布"], "0.1% * 30天 ≈ 43 分钟不可用额度", "SLO 把「要不要发版」从主观争论变成数据判断。"),
    ],
    c4=["Counter/Gauge/Histogram 三类，延迟用分桶保留分布", "看 P95/P99，不看平均值", "RED + USE 覆盖服务与资源视角", "告警贴近用户影响，SLO 与错误预算驱动发布决策"],
    sm="指标能预警了，下一讲用 APM 与火焰图回答「慢在哪一行」。",
)

C[103] = dict(
    o="指标告诉你「变慢了」，火焰图告诉你「慢在哪个函数」。这一讲把 CPU 采样、火焰图读法、事件循环延迟与内存剖析串成一条从现象到热点的路径。",
    l="火焰图里宽的函数一定有问题吗？为什么自己写的函数在最上层、库函数在下面？为什么 CPU 不高但请求很慢？",
    s=[
        ("采样与读图", "Profiler 按固定频率抓调用栈，把相同栈合并；横轴宽度表示采样占比（不是时间顺序），纵轴是调用深度。找「宽且平」的顶层平台，那才是自消耗的热点；库函数宽往往只是被调用得多。"),
        ("不同瓶颈不同工具", "CPU 高用 CPU profile / 0x 火焰图；CPU 不高但延迟高，多半是 IO 等待、锁、事件循环被长任务占住，要看事件循环延迟直方图与异步资源；内存持续增长用堆快照；三者不能互相替代。"),
    ],
    c=("用 Inspector 做一次 CPU 采样", r"""import inspector from 'node:inspector'
import { writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const session = new inspector.Session()
session.connect()
await new Promise((res, rej) => session.post('Profiler.enable', (e) => e ? rej(e) : res()))
await new Promise((res, rej) => session.post('Profiler.start', (e) => e ? rej(e) : res()))

// 制造一个明显的 CPU 热点
let sum = 0
for (let i = 0; i < 3e6; i++) sum += Math.sqrt(i) % 2

const { profile } = await new Promise((res, rej) =>
  session.post('Profiler.stop', (e, r) => e ? rej(e) : res(r)))
const file = join(tmpdir(), 'nodejs-cpu.cpuprofile')
writeFileSync(file, JSON.stringify(profile))
console.log('采样节点数:', profile.nodes?.length ?? 0, 'sum>0:', sum > 0)
console.log('已写入:', file)
console.log('DevTools → Performance → Load profile；找宽且平的自消耗栈顶')
console.log('CPU 不高却慢时改看事件循环延迟与异步资源')
session.disconnect()""", "采样节点数: 若干 sum>0: true\n已写入: /var/folders/.../T/nodejs-cpu.cpuprofile\nDevTools → Performance → Load profile；找宽且平的自消耗栈顶\nCPU 不高却慢时改看事件循环延迟与异步资源"),
    t=[("工具选型", ["现象", "工具", "读出什么"], [
        ["CPU 高", "CPU profile / 0x", "热点函数与调用栈"],
        ["CPU 低但延迟高", "eventLoopDelay / async_hooks", "长任务、IO 等待"],
        ["内存持续涨", "堆快照对比", "retaining path"],
        ["偶发卡顿", "延迟直方图 P99", "长尾分布"],
    ])],
    p="采样剖析的本质是统计「程序计数器落在哪个栈帧上」。宽度代表占比，所以优化要先确认那一层是「自己消耗 CPU」还是「只是调用了很多下层」；后者应该继续往下钻。若 CPU 根本不高，说明瓶颈不在计算，火焰图自然给不出答案。",
    pf=[
        ("按宽度直接优化最宽的库函数", "可能只是被调用频繁", "找宽且平的自消耗栈顶"),
        ("CPU 不高还一直看火焰图", "瓶颈在 IO 或事件循环", "改看延迟直方图与异步资源"),
        ("在线上全量开 profiler", "采样本身带来开销", "复现环境或短时采样"),
    ],
    q=[
        ("火焰图横轴表示？", ["时间顺序", "采样占比，越宽越常出现在栈上", "内存大小", "线程数"], 1,
         "它是合并后的统计视图，不是时间线。"),
        ("CPU 使用率不高但 P99 很高，优先查？", ["更细的火焰图", "事件循环延迟与 IO 等待", "磁盘容量", "包版本"], 1,
         "说明主线程被等待或偶发长任务拖住，而非算力不足。"),
    ],
    pr=("示例中 Profiler.stop 回调返回？", ["立即退出", "一个可导入 DevTools 的 profile 对象", "堆快照", "错误码"], 1,
        "一个可导入 DevTools 的 profile 对象", "序列化成 .cpuprofile 后可在 Performance 面板查看。"),
    f=("session.post('Profiler.___', cb)  // 开始 CPU 采样", ["start"], "启动采样器。",
       "结束后用 stop 取回 profile，注意只在复现环境或短时窗口开启。"),
    e=[
        ("基础：读一份火焰图", "打开示例生成的 .cpuprofile，找出自消耗最宽的三个节点并解释它们的调用关系。", ["区分 self time 与 total time", "看调用链而非单个宽度"], "// DevTools → Performance → Load profile", "能说清「谁调用了热点」，优化才有落点。"),
        ("进阶：对比优化前后", "把 Math.sqrt 循环改成查表或分块，重跑采样并对比热点占比与总耗时。", ["保持输入一致", "多轮取中位数"], "// 优化前/后各存一份 cpuprofile", "优化结论要由同一套测量结果支撑。"),
    ],
    c4=["火焰图横轴是采样占比，纵轴是调用深度", "找宽且平的自消耗栈顶，别被库函数宽度误导", "CPU 不高但延迟高要改看事件循环与 IO 等待", "剖析只在复现环境或短时窗口开启"],
    sm="热点会定位了，下一讲把日志集中成可检索的平台。",
)

C[104] = dict(
    o="单机日志能被 tail，集群日志必须被检索。ELK 的核心不是装三个组件，而是「字段建模 + 索引生命周期」：哪些字段可过滤、保留多久、如何防止日志量把存储打爆。",
    l="为什么把整条 message 当 text 建索引还不够？为什么日志索引按天切分？为什么写进去查不出来常常是时间字段或时区问题？",
    s=[
        ("采集与建模", "应用输出 JSON → 采集器（Filebeat/Fluent Bit）解析字段 → Elasticsearch 索引。traceId、level、service、code 设成 keyword 便于精确过滤，message 设 text 做全文；时间字段必须统一时区与格式，否则检索窗口会错位。"),
        ("索引生命周期", "按天/按大小滚动索引，热节点保近期、温节点保历史、超期删除；限制单条日志大小与字段数量防止 mapping 爆炸。检索从 traceId 入手先定位一条链路，再按时间与 level 收窄，而不是全表全文搜。"),
    ],
    c=("把日志整理成可检索的文档", r"""const raw = [
  { ts: '2026-11-27T10:00:00.000Z', level: 'info', msg: 'request start', traceId: 'tr-1', service: 'api', durationMs: 0 },
  { ts: '2026-11-27T10:00:00.020Z', level: 'error', msg: 'upstream failed', traceId: 'tr-1', service: 'api', code: 'ETIMEDOUT', durationMs: 20 },
  { ts: '2026-11-27T10:00:01.000Z', level: 'info', msg: 'request done', traceId: 'tr-2', service: 'web', durationMs: 8 },
]
const index = new Map()
for (const doc of raw) {
  const day = doc.ts.slice(0, 10)
  const key = `logs-${day}`
  if (!index.has(key)) index.set(key, [])
  index.get(key).push(doc)
}
function search({ traceId, level, since }) {
  return raw.filter(d => (!traceId || d.traceId === traceId)
    && (!level || d.level === level)
    && (!since || d.ts >= since))
}
console.log('按天索引:', [...index.keys()].join(', '))
console.log('traceId=tr-1 命中:', search({ traceId: 'tr-1' }).length)
console.log('仅 error:', search({ level: 'error' }).map(d => d.code).join(','))
console.log('字段设计: traceId/level/service/code=keyword, msg=text, ts=date')""", "按天索引: logs-2026-11-27\ntraceId=tr-1 命中: 2\n仅 error: ETIMEDOUT\n字段设计: traceId/level/service/code=keyword, msg=text, ts=date"),
    t=[("索引设计", ["字段", "类型", "用途"], [
        ["traceId", "keyword", "精确串起一条链路"],
        ["level / service / code", "keyword", "过滤与聚合"],
        ["msg", "text", "全文检索"],
        ["ts", "date", "时间范围与按天滚动"],
    ])],
    p="日志平台的性能由「写入量 × 索引字段数 × 保留时长」共同决定。把高基数但很少用于过滤的字段建索引，会让 mapping 膨胀、写入变慢；按天滚动 + 生命周期策略，则让近期日志查得快、历史日志不无限占存储。",
    pf=[
        ("所有字段都建索引", "mapping 爆炸、写入变慢", "只给过滤字段 keyword"),
        ("时间字段格式/时区不统一", "按时间检索查不到", "统一 ISO8601 UTC"),
        ("日志无限期保留", "存储成本失控", "设 ILM 热/温/删策略"),
    ],
    q=[
        ("traceId 在 ES 里更适合？", ["text", "keyword 精确过滤", "nested", "object"], 1,
         "链路查询是精确匹配，不需要分词。"),
        ("按天滚动索引的主要收益是？", ["日志更准确", "便于按保留期整批删除与冷热分层", "压缩率更高", "自动去重"], 1,
         "生命周期管理以索引为单位，成本可控。"),
    ],
    pr=("示例中按 traceId=tr-1 检索命中几条？", ["1", "2", "3", "0"], 1,
        "2", "start 与 error 两条日志共享同一个 traceId。"),
    f=("const key = `logs-${___}`  // 按天滚动索引", ["day"], "把日期作为索引名的一部分。",
       "这样生命周期策略可以直接按索引整批滚动或删除。"),
    e=[
        ("基础：设计一份 mapping", "为示例日志写 index mapping，标注每个字段的类型与是否索引。", ["高基数字段谨慎", "ts 明确 format"], "traceId: { type: 'keyword' }, msg: { type: 'text' }", "mapping 一旦定错，回填成本很高。"),
        ("进阶：写一条排障查询", "给出「查某 traceId 的全部日志 → 按时间排序 → 找第一条 error」的查询步骤与等价 DSL。", ["先精确过滤再排序", "限制返回条数"], "GET logs-*/_search { \"query\": { \"term\": { \"traceId\": \"tr-1\" } } }", "从链路入手比全库全文搜索快几个量级。"),
    ],
    c4=["结构化日志经采集器进 ES，字段类型决定检索能力", "traceId/level/service/code 用 keyword，msg 用 text，ts 用 date", "按天滚动 + ILM 控制存储成本", "排障先按 traceId 精确过滤，再收窄时间与级别"],
    sm="日志平台讲完，下一讲把错误从日志里按「类」聚合出来。",
)

C[105] = dict(
    o="一万条错误日志可能只是同一个 bug。Sentry 的价值在于按指纹把错误聚成「问题」，再关联版本、用户影响与 source map，让告警按类而不是按条数触发。",
    l="为什么错误条数不能直接当告警条件？为什么压缩后的 JS 堆栈看不懂？为什么修复后问题还一直出现？",
    s=[
        ("指纹与聚合", "错误按类型、栈顶、消息模板与调用路径生成 fingerprint；相同根因聚合为一个 issue，统计影响用户数、首次/最近出现与趋势。发布版本（release）关联后，能判断「是不是这个版本引入的」。"),
        ("source map 与告警", "构建产物要上传 source map 并在生产隐藏它，Sentry 才能把压缩栈还原到源码行列。告警按「新问题、突增、回归」触发，并做去重与速率限制；错误里要带 traceId、用户标识（脱敏）与上下文标签。"),
    ],
    c=("按指纹聚合错误", r"""function fingerprint(err) {
  const top = (err.stack || '').split('\n')[1]?.trim().replace(/:\d+:\d+/g, '') ?? 'no-stack'
  return `${err.name}|${top}|${err.code ?? ''}`
}
const events = Array.from({ length: 6 }, (_, i) => ({
  name: 'TypeError', code: 'BAD_INPUT',
  stack: `TypeError: cannot read x\n    at parseOrder (app.js:10:${i})`,
  userId: 'u' + i,
}))
const issues = new Map()
for (const e of events) {
  const fp = fingerprint(e)
  if (!issues.has(fp)) issues.set(fp, { count: 0, users: new Set(), first: 'v1.2.0' })
  const issue = issues.get(fp)
  issue.count++
  issue.users.add(e.userId)
}
for (const [fp, issue] of issues)
  console.log('issue:', fp, '次数:', issue.count, '影响用户:', issue.users.size, '引入版本:', issue.first)
console.log('6 条事件 ->', issues.size, '个问题；告警按问题而非条数')
console.log('生产上传 source map 但要隐藏文件，才能还原压缩栈')""", "issue: TypeError|at parseOrder (app.js)|BAD_INPUT 次数: 6 影响用户: 6 引入版本: v1.2.0\n6 条事件 -> 1 个问题；告警按问题而非条数\n生产上传 source map 但要隐藏文件，才能还原压缩栈"),
    t=[("聚合维度", ["维度", "用途", "注意"], [
        ["fingerprint", "把同根因归为一个问题", "消息里别带随机 id"],
        ["release", "定位引入版本", "发布流程要上报版本号"],
        ["影响用户数", "评估严重度", "用户标识要脱敏"],
        ["traceId", "关联日志链路", "与日志平台用同一套 id"],
    ])],
    p="错误聚合的关键是把「可变的实例信息」（用户 id、时间、请求参数）从指纹里排除，只保留「稳定的根因特征」（错误类型、栈顶、错误码）。否则同一个 bug 会被拆成几千个 issue，告警也就失去意义。",
    pf=[
        ("错误消息里拼随机 id", "指纹发散，同 bug 被拆成无数问题", "模板化消息，实例信息放上下文"),
        ("不上传 source map 或把它公开", "堆栈不可读或泄露源码", "上传给平台、生产隐藏文件"),
        ("按错误条数告警", "一次刷屏就淹没其它问题", "按新问题/突增/回归触发"),
    ],
    q=[
        ("Sentry 里 fingerprint 的作用是？", ["加密错误", "把同一根因的错误聚成一个问题", "压缩堆栈", "自动修复"], 1,
         "聚合是错误平台区别于日志检索的核心能力。"),
        ("source map 在生产应该？", ["与 JS 一起公开", "上传给错误平台但对外隐藏", "完全不生成", "放进 HTML"], 1,
         "既能还原堆栈，又不公开源码。"),
    ],
    pr=("示例中 6 条错误事件聚成几个 issue？", ["6", "1", "3", "0"], 1,
        "1", "栈顶与错误码一致，行号被归一化，指纹相同。"),
    f=("return `${err.name}|${___}|${err.code ?? ''}`  // 稳定根因特征", ["top"], "用栈顶作为指纹的一部分。",
       "要去掉行列号与随机参数，否则同一个 bug 会被拆散。"),
    e=[
        ("基础：设计指纹规则", "给三类错误（校验失败、上游超时、编程错误）写指纹规则，验证同类聚合、异类分开。", ["排除用户 id", "保留错误码"], "fp = `${name}|${normalize(stack)}|${code}`", "指纹规则决定告警质量，值得单独测试。"),
        ("进阶：接发布关联", "给错误事件加 release 与 traceId，写出「判断某版本是否引入回归」的查询思路。", ["发布时上报版本", "对比前后版本趋势"], "Sentry.init({ release: process.env.GIT_SHA })", "版本关联能把「最近错误变多」变成「哪个提交引入的」。"),
    ],
    c4=["错误平台按 fingerprint 把同根因聚成问题", "指纹要排除实例信息，保留类型/栈顶/错误码", "release 关联定位引入版本，影响用户数评估严重度", "source map 上传给平台但生产隐藏，告警按问题趋势触发"],
    sm="错误能归类了，下一讲把跨服务的调用链串起来。",
)

C[106] = dict(
    o="一次请求穿过网关、业务服务、数据库与消息队列，单看每个服务的日志都无法还原全貌。分布式追踪用 traceId/spanId 把这条路径显式记录下来，并靠采样把成本控制在可接受范围。",
    l="为什么每个服务都打了日志却还是拼不出调用链？span 之间怎么表达父子关系？全量采集为什么几乎不可行？",
    s=[
        ("trace 与 span", "一次请求是一个 trace，其中每段工作是一个 span，带 traceId、spanId、parentSpanId、开始/结束时间、状态与属性。跨进程时通过 HTTP 头（如 traceparent）或消息头传播上下文，服务端取出后创建子 span。"),
        ("采样与成本", "全量采集在高 QPS 下存储与网络成本极高，常用头部采样（入口决定整条链路采不采）或尾部采样（看完结果再决定保留错误/慢请求）。采样要保证同一 trace 的决策一致，否则链路会断。"),
    ],
    c=("用上下文传播构造一条调用链", r"""import { AsyncLocalStorage } from 'node:async_hooks'
import { randomUUID } from 'node:crypto'

const als = new AsyncLocalStorage()
const spans = []
function startSpan(name) {
  const parent = als.getStore()
  const span = {
    traceId: parent?.traceId ?? randomUUID().slice(0, 16),
    spanId: randomUUID().slice(0, 8),
    parentSpanId: parent?.spanId ?? null,
    name, start: 1,
  }
  spans.push(span)
  return { span, ctx: { traceId: span.traceId, spanId: span.spanId } }
}
async function withSpan(name, fn) {
  const { ctx } = startSpan(name)
  return als.run(ctx, async () => {
    const out = await fn(ctx)
    spans.at(-1).end = 2
    return out
  })
}
await withSpan('gateway', async (ctx) => {
  await withSpan('order-service', async () => {
    await withSpan('db.query', async () => {})
  })
  console.log('跨进程传播头: traceparent=00-' + ctx.traceId + '-' + ctx.spanId + '-01')
})
console.log('span 数:', spans.length)
for (const s of spans) console.log(' ', s.name, 'parent=', s.parentSpanId ?? 'root', 'trace=', s.traceId.slice(0, 6))""", "跨进程传播头: traceparent=00-<traceId>-<spanId>-01\nspan 数: 3\n  gateway parent= root trace= <6 位>\n  order-service parent= <8 位> trace= <6 位>\n  db.query parent= <8 位> trace= <6 位>"),
    t=[("追踪概念", ["概念", "含义", "传播方式"], [
        ["traceId", "整条链路的唯一标识", "HTTP / 消息头"],
        ["spanId", "单段工作的标识", "上下文"],
        ["parentSpanId", "表达调用层级", "ALS 取当前 span"],
        ["采样决策", "是否记录整条链路", "入口头部决策 / 尾部决策"],
    ])],
    p="追踪把「时间都花在哪」从推测变成可测量的树：每个 span 记录起止，父子关系还原调用路径，属性带上状态码与错误。跨进程传播是它成立的前提——任何一段没把 traceparent 传下去，链路就会在那里断成两截。",
    pf=[
        ("只在本进程生成 traceId", "跨服务链路断裂", "按 W3C traceparent 透传"),
        ("每个 span 独立采样", "同一 trace 只剩零星片段", "采样决策随上下文传播"),
        ("把用户隐私写进 span 属性", "追踪数据成为泄露面", "只记必要标签并脱敏"),
    ],
    q=[
        ("traceparent 头的作用是？", ["加密请求", "跨进程传播 trace 与 span 上下文", "限流", "压缩响应"], 1,
         "它让下游能接着同一条链路创建子 span。"),
        ("尾部采样的优势是？", ["实现最简单", "看到结果后优先保留错误与慢请求", "不需要上下文", "零开销"], 1,
         "代价是要先缓冲一段时间的数据。"),
    ],
    pr=("示例中三个 span 的 traceId 是否相同？", ["相同", "各不相同", "只有两个相同", "随机"], 0,
        "相同", "子 span 从 ALS 继承父上下文的 traceId。"),
    f=("traceparent: 00-${___}-${spanId}-01", ["traceId"], "W3C 追踪上下文头的核心字段。",
       "下游解析它后创建子 span，链路才不会断。"),
    e=[
        ("基础：补 span 属性与错误标记", "给 db.query span 加 db.system、duration 与 status=error，并说明慢查询如何被筛选出来。", ["属性名统一", "错误要带 code"], "span.setAttribute('db.system', 'postgres')\nspan.setStatus({ code: 2 })", "结构化属性让「按数据库查慢链路」成为一次查询。"),
        ("进阶：实现采样传播", "在入口按 1% 头部采样，把决策写进上下文，验证同一 trace 的所有服务保持一致。", ["决策随 traceparent 传播", "错误链路强制保留"], "const sampled = hash(traceId) % 100 < 1", "同一链路决策不一致会造成「半条 trace」。"),
    ],
    c4=["trace 由多个 span 组成，父子关系还原调用路径", "跨进程靠 traceparent / 消息头传播上下文", "采样决策要沿链路一致，尾部采样优先保留错误与慢请求", "span 属性只记必要标签并脱敏"],
    sm="链路能串起来了，下一讲把「存活」与「就绪」分开。",
)

C[107] = dict(
    o="健康检查最常见的错误，是把「进程还活着」当成「可以接流量」。这一讲把存活探针、就绪探针与优雅摘流分开，并说明它们和负载均衡、发布流程怎么配合。",
    l="进程在跑但数据库连接池满了，该不该继续接流量？/health 里应该做哪些检查、不该做哪些？探针间隔和超时怎么设？",
    s=[
        ("两种探针", "liveness 只回答「进程是否卡死」，检查要极轻、不依赖下游，失败由平台重启；readiness 回答「能否处理请求」，可以检查关键依赖、连接池、缓存与配置版本，失败时从负载均衡摘除但不重启。混用会导致下游抖动引发大规模重启。"),
        ("设计约束", "探针要有超时与缓存（避免每次都打数据库）、不要写日志刷屏、返回结构化状态；启动期未就绪是正常的，要配合 initialDelay/startupProbe。摘流要给上游留出传播时间，再开始优雅退出。"),
    ],
    c=("把存活与就绪分开", r"""let dbReady = true, inFlight = 0, draining = false

function liveness() {
  return { status: 200, body: { alive: true } }   // 只看进程本身
}
function readiness() {
  if (draining) return { status: 503, body: { ready: false, reason: 'draining' } }
  if (!dbReady) return { status: 503, body: { ready: false, reason: 'db-unavailable' } }
  if (inFlight > 1000) return { status: 503, body: { ready: false, reason: 'overloaded' } }
  return { status: 200, body: { ready: true, inFlight } }
}
console.log('正常:', JSON.stringify(readiness()))
dbReady = false
console.log('数据库故障:', JSON.stringify(readiness()), '存活仍为:', liveness().status)
dbReady = true; draining = true
console.log('发布摘流:', JSON.stringify(readiness()))
console.log('顺序: readiness=false -> 等上游摘流 -> SIGTERM -> 排空在途连接')""", "正常: {\"status\":200,\"body\":{\"ready\":true,\"inFlight\":0}}\n数据库故障: {\"status\":503,\"body\":{\"ready\":false,\"reason\":\"db-unavailable\"}} 存活仍为: 200\n发布摘流: {\"status\":503,\"body\":{\"ready\":false,\"reason\":\"draining\"}}\n顺序: readiness=false -> 等上游摘流 -> SIGTERM -> 排空在途连接"),
    t=[("探针对照", ["探针", "检查", "失败动作"], [
        ["liveness", "进程是否卡死、事件循环是否响应", "重启容器"],
        ["readiness", "依赖、连接池、是否 draining", "从负载均衡摘除"],
        ["startup", "启动阶段是否完成初始化", "暂不接流、延长等待"],
    ])],
    p="探针是控制面与应用之间的协议：应用用 readiness 表达「我现在能不能干活」，平台据此调整流量。把下游检查放进 liveness，会让一次数据库抖动变成全集群重启，反而延长故障。",
    pf=[
        ("liveness 里查数据库", "下游抖动触发全量重启", "liveness 只看进程，依赖检查放 readiness"),
        ("readiness 每次同步打多个依赖", "探针本身成为负载", "加短 TTL 缓存与超时"),
        ("readiness=false 立即退出进程", "上游还没摘流，新请求被硬断", "留出传播窗口再优雅退出"),
    ],
    q=[
        ("数据库连接池耗尽时更合理的状态是？", ["liveness 失败重启", "readiness 失败摘流，liveness 仍通过", "两个都失败", "不做处理"], 1,
         "进程本身健康，只是暂时不能服务，重启无助于恢复依赖。"),
        ("发布时正确顺序是？", ["直接 SIGTERM", "readiness=false → 等摘流 → 优雅退出", "先重启再摘流", "关闭探针"], 1,
         "上游需要时间感知状态变化。"),
    ],
    pr=("示例中 dbReady=false 时 liveness 返回？", ["503", "200", "500", "超时"], 1,
        "200", "存活探针不检查下游，进程仍在正常响应。"),
    f=("if (___) return { status: 503, reason: 'draining' }  // 主动摘流", ["draining"], "发布流程里主动置位的标志。",
       "它让实例在开始排空之前先停止接收新流量。"),
    e=[
        ("基础：加探针缓存与超时", "给 readiness 里的依赖检查加 2 秒 TTL 缓存和 200ms 超时，避免探针打爆依赖。", ["缓存失败结果也要生效", "超时视为未就绪"], "if (Date.now() - lastCheck < 2000) return cached", "探针 QPS 随副本数线性增长，必须轻量。"),
        ("进阶：设计发布时序", "写出 readiness=false、等待 N 秒、SIGTERM、排空、退出的完整时序，并给出 N 的取值依据。", ["N 要大于上游刷新间隔", "记录验证方法"], "// 例：上游 5s 刷新一次健康检查 -> N 取 10s", "时序不匹配会出现「已摘流但仍收到新请求」。"),
    ],
    c4=["liveness 只看进程，readiness 判断能否接流量", "下游故障应摘流而不是重启", "readiness=false 后要留传播窗口再优雅退出", "探针要轻量、有超时与缓存，返回结构化状态"],
    sm="探针设计好了，L11 用一次完整故障复盘把工具串成方法论。",
)

C[108] = dict(
    sh="capstone",
    o="把日志、指标、追踪、快照与探针放在同一条时间线上，走完一次线上故障的完整复盘：发现、止血、定位、修复、验证、改进。验收标准是每一步都有可取证的信号，而不是「重启后就好了」。",
    l="凌晨两点 P99 突然升高，你先看哪个面板？什么时候该止血而不是继续查根因？修复之后怎么证明不会复发？",
    s=[
        ("六步流程", "发现（告警来自 SLO 而非 CPU）→ 影响面（哪些接口/用户/区域）→ 止血（回滚、降级、限流、扩容）→ 定位（traceId 串日志、指标看拐点、火焰图/快照找根因）→ 修复 → 验证与改进（回归用例、告警补全、演练）。"),
        ("证据链", "每个结论都要能指向具体信号：某个版本的错误率突增、某条 trace 的慢 span、两次快照之间新增的对象、某个连接池指标饱和。复盘文档按时间线记录，改进项要有负责人与可验证判据。"),
    ],
    c=("从指标拐点定位到具体版本", r"""const timeline = [
  { t: '02:00', event: '发布 v1.8.0', p99: 120, err: 0.002, note: 'baseline' },
  { t: '02:05', event: '流量回升', p99: 130, err: 0.002, note: '' },
  { t: '02:12', event: '依赖超时', p99: 480, err: 0.031, note: '拐点' },
  { t: '02:15', event: '回滚 v1.7.9', p99: 125, err: 0.003, note: '止血' },
]
console.log('时间线:')
for (const x of timeline) console.log(` ${x.t} ${x.event.padEnd(12)} P99=${String(x.p99).padEnd(4)} err=${x.err}`)

const peak = timeline.reduce((a, b) => b.p99 > a.p99 ? b : a)
const fixed = timeline.at(-1)
console.log('拐点事件:', peak.event, 'P99', peak.p99)
console.log('止血后恢复:', fixed.p99 < 150 && fixed.err < 0.01)
console.log('证据链: 指标拐点 -> release -> trace 慢 span -> 连接池配置 -> 回归用例')
console.log('改进项需有负责人与可验证判据，禁止只写「加强监控」')""", "时间线:\n 02:00 发布 v1.8.0   P99=120  err=0.002\n 02:05 流量回升       P99=130  err=0.002\n 02:12 依赖超时       P99=480  err=0.031\n 02:15 回滚 v1.7.9   P99=125  err=0.003\n拐点事件: 依赖超时 P99 480\n止血后恢复: true\n证据链: 指标拐点 -> release -> trace 慢 span -> 连接池配置 -> 回归用例\n改进项需有负责人与可验证判据，禁止只写「加强监控」"),
    t=[("复盘文档", ["段落", "内容", "判据"], [
        ["现象", "时间线、影响面、告警来源", "可复现/可量化"],
        ["止血", "采取的动作与生效时间", "指标回落"],
        ["根因", "证据链指向具体代码/配置", "能指出文件与行"],
        ["改进", "负责人 + 验证方式", "可验证、有截止"],
    ])],
    p="故障处置的顺序是「先恢复服务，再查根因」：止血动作（回滚、降级、限流）不要求先理解原因，因为用户影响在持续扩大。而定位阶段必须靠证据链，把指标拐点、版本、trace、配置变更对上，否则「重启后好了」只会让问题重复出现。",
    pf=[
        ("一边查根因一边让用户继续报错", "影响面持续扩大", "先止血再定位"),
        ("复盘只写「加强监控」", "无负责人无判据，改进不会发生", "写具体动作与验证方式"),
        ("没有 release 关联", "无法把拐点对应到变更", "发布流程上报版本并进指标标签"),
    ],
    q=[
        ("故障处置更合理的顺序是？", ["先查根因再恢复", "先止血恢复服务，再定位根因", "先重启所有机器", "先写复盘"], 1,
         "止血不需要先理解原因，用户影响优先。"),
        ("复盘改进项的有效性取决于？", ["措辞是否正式", "是否有负责人与可验证判据", "篇幅长度", "是否抄模板"], 1,
         "没有判据就无法确认改进真的落地。"),
    ],
    pr=("示例中止血后的判据是？", ["P99 < 150 且 err < 0.01", "CPU < 50%", "日志条数为 0", "版本回退即可"], 0,
        "P99 < 150 且 err < 0.01", "指标回落到基线附近，才说明止血生效。"),
    f=("const peak = timeline.reduce((a, b) => b.p99 > a.p99 ? b : a)  // 找 ___", ["拐点"], "指标突变的时间点。",
       "拐点与发布/配置变更对齐，是定位根因最快的线索。"),
    e=[
        ("基础：写一份复盘", "按「现象/止血/根因/改进」四段写本次故障复盘，每段至少引用一个具体指标或日志证据。", ["时间线精确到分钟", "改进项有判据"], "// 02:12 P99 480ms，5xx 3.1%", "能引用证据，才不是凭印象复盘。"),
        ("进阶：设计防复发验证", "为根因写一条回归用例与一条告警规则，并说明如何验证它们真的生效。", ["用例能复现原问题", "告警可被触发演练"], "assert.ok(p99 < 150) // 回归门禁", "改进必须能被验证，否则只是文档。"),
    ],
    c4=["复盘六步：发现 → 影响面 → 止血 → 定位 → 修复 → 验证改进", "先恢复服务再查根因，止血不要求先理解原因", "证据链把指标拐点、版本、trace 与配置变更对上", "改进项要有负责人与可验证判据"],
    sm="L11 收束。下一阶段把服务真正部署到生产：Linux、Nginx、TLS 与高可用。",
)

C[109] = dict(
    o="应用跑在操作系统上，很多线上怪现象其实来自资源限制：文件描述符耗尽、端口范围、时区、ulimit、OOM Killer。这一讲把 Node 进程与 Linux 资源边界对上。",
    l="为什么并发一上来就报 EMFILE？为什么容器里 process.cpuUsage 与宿主机看到的不一致？为什么时区不对会导致日志检索错位？",
    s=[
        ("进程资源", "每个 TCP 连接、打开的文件、监听套接字都占一个文件描述符，ulimit -n 决定上限；Node 的异步 IO 还会占用线程池。容器里要看 cgroup 的 CPU/内存限额，而不是宿主机的总核数与总内存。"),
        ("系统配置", "时区统一 UTC、NTP 同步；ephemeral port 范围与 TIME_WAIT 会影响高并发出站连接；内核参数（somaxconn、tcp_tw_reuse 等）决定连接队列行为。OOM Killer 杀进程时应用只会看到突然退出，需要结合平台事件排查。"),
    ],
    c=("读取进程与系统资源视图", r"""import os from 'node:os'
import { getHeapStatistics } from 'node:v8'
import { readFileSync, existsSync } from 'node:fs'

console.log('平台:', process.platform, process.arch)
console.log('可用并行度:', os.availableParallelism(), '总内存GB:', +(os.totalmem() / 1024 ** 3).toFixed(1))
console.log('空闲内存GB:', +(os.freemem() / 1024 ** 3).toFixed(1))
console.log('V8 堆上限MB:', +(getHeapStatistics().heap_size_limit / 1e6).toFixed(0))
console.log('负载均值:', os.loadavg().map(x => x.toFixed(2)).join(' '))
console.log('时区偏移(分钟):', new Date().getTimezoneOffset())
const quota = '/sys/fs/cgroup/cpu.max'
console.log('cgroup 限额可读:', existsSync(quota) ? readFileSync(quota, 'utf8').trim() : '(当前环境无 cgroup v2 文件或平台不同)')
console.log('排查 EMFILE 时看: ulimit -n、lsof -p <pid>、连接池大小')""", "平台: darwin/arm64（或 linux/x64）\n可用并行度: <核数> 总内存GB: <数值>\n空闲内存GB: <数值>\nV8 堆上限MB: <数值>\n负载均值: ...\n时区偏移(分钟): ...\ncgroup 限额可读: (当前环境无 cgroup v2 文件或平台不同)\n排查 EMFILE 时看: ulimit -n、lsof -p <pid>、连接池大小"),
    t=[("资源与症状", ["限制", "症状", "排查"], [
        ["ulimit -n", "EMFILE、连接失败", "lsof -p、连接池上限"],
        ["cgroup 内存", "进程突然消失", "平台 OOM 事件、堆外内存"],
        ["cgroup CPU 配额", "CPU 不高但吞吐上不去", "cpu.max / 节流统计"],
        ["时区/NTP", "日志时间错位", "统一 UTC 并校时"],
    ])],
    p="Node 进程的可用资源由三层共同决定：V8 堆上限、进程级 ulimit、容器/内核 cgroup 配额。只看其中一层会误判：例如堆没满却进程消失，往往是被 cgroup 的 OOM Killer 终止；CPU 使用率不高却吞吐受限，可能是 CPU 配额被节流。",
    pf=[
        ("把宿主机核数当容器可用核数", "线程池与并发度配错", "读 cgroup 配额或 availableParallelism"),
        ("只看 V8 堆判断内存", "Buffer 与原生内存在堆外", "同时看 rss 与 cgroup 限额"),
        ("各服务用本地时区写日志", "聚合检索时间线错位", "统一 ISO8601 UTC"),
    ],
    q=[
        ("容器里出现 EMFILE 最可能关联？", ["V8 堆上限", "文件描述符 ulimit 与连接数", "磁盘容量", "DNS"], 1,
         "每个 socket 与文件都占一个 fd。"),
        ("进程突然消失且无异常日志，优先查？", ["未捕获异常", "平台 OOM Killer / cgroup 事件", "代码语法", "npm 版本"], 1,
         "被内核杀掉时应用没有机会写日志。"),
    ],
    pr=("示例中 availableParallelism() 相比 os.cpus().length 更能反映？", ["CPU 主频", "当前进程实际可用的并行度", "内存大小", "磁盘 IO"], 1,
        "当前进程实际可用的并行度", "它会考虑 cgroup 与 CPU 亲和性限制。"),
    f=("ulimit -___  # 查看单进程可打开的文件描述符数", ["n"], "进程级 fd 上限。",
       "高并发服务要把它与连接池、监听套接字数量一起规划。"),
    e=[
        ("基础：做资源清单", "列出你的服务需要的 fd 数、V8 堆、堆外 Buffer 与 CPU 配额，并给出配置建议。", ["按峰值连接估算", "留余量"], "// 峰值连接 5000 -> ulimit -n 至少 10000", "估算比出事后调参更省事。"),
        ("进阶：复现 EMFILE", "在受控环境里调低 ulimit 并打开大量文件，观察错误码与日志，再验证连接池上限能防住它。", ["别在主力机器做", "记录错误传播路径"], "for (...) await fs.promises.open(file)", "能复现并识别错误码，排障时间会大幅缩短。"),
    ],
    c4=["Node 资源边界分三层：V8 堆、进程 ulimit、cgroup 配额", "容器里看 cgroup 而不是宿主机总资源", "EMFILE 对应 fd 上限，进程突然消失先查 OOM Killer", "统一 UTC 时间，避免日志时间线错位"],
    sm="系统边界清楚了，下一讲把 Nginx 放在应用前面。",
)

C[110] = dict(
    o="Nginx 在应用前面承担反向代理、静态托管、TLS 终止、压缩与缓冲，也悄悄改变了请求头与连接行为。这一讲把最常踩的代理配置与超时、缓冲、真实 IP 传递讲清。",
    l="为什么应用里拿到的 client IP 全是 127.0.0.1？为什么上传大文件在 Nginx 层被 413？为什么 WebSocket 需要额外配置 Upgrade 头？",
    s=[
        ("反向代理与请求头", "proxy_pass 把请求转发到上游，必须用 proxy_set_header Host / X-Real-IP / X-Forwarded-For / X-Forwarded-Proto 把原始信息带过去；应用侧要只信任来自网关的转发头，否则可被伪造。HTTPS 在 Nginx 终止时，应用看到的是 http，需用 X-Forwarded-Proto 还原。"),
        ("缓冲、超时与长连接", "client_max_body_size 决定上传上限；proxy_read_timeout / send_timeout 要与业务最长处理时间匹配；proxy_buffering 对大响应与 SSE 影响很大（SSE 需关闭缓冲）。WebSocket 要显式透传 Upgrade / Connection 头并设置长超时。"),
    ],
    c=("一份可读的反向代理配置片段", r"""const conf = `# /etc/nginx/conf.d/app.conf（节选）
upstream node_app {
  server 127.0.0.1:3000 max_fails=3 fail_timeout=10s;
  keepalive 32;
}
server {
  listen 443 ssl http2;
  server_name app.example.com;
  client_max_body_size 10m;

  location /static/ { root /srv/app/public; expires 7d; }

  location / {
    proxy_pass http://node_app;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_read_timeout 30s;
  }

  location /events {
    proxy_pass http://node_app;
    proxy_buffering off;      # SSE 必须关闭缓冲
    proxy_read_timeout 3600s;
  }
}`
console.log(conf.split('\n').filter(l => l.includes('proxy_') || l.includes('client_max')).join('\n'))
console.log('要点: 透传真实 IP/协议、超时与业务匹配、SSE 关闭缓冲、WS 透传 Upgrade')""", "  client_max_body_size 10m;\n    proxy_pass http://node_app;\n    proxy_http_version 1.1;\n    proxy_set_header Host $host;\n    proxy_set_header X-Real-IP $remote_addr;\n    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\n    proxy_set_header X-Forwarded-Proto $scheme;\n    proxy_read_timeout 30s;\n    proxy_pass http://node_app;\n    proxy_buffering off;      # SSE 必须关闭缓冲\n    proxy_read_timeout 3600s;\n要点: 透传真实 IP/协议、超时与业务匹配、SSE 关闭缓冲、WS 透传 Upgrade"),
    t=[("配置项", ["指令", "作用", "漏配后果"], [
        ["proxy_set_header X-Forwarded-*", "传递原始 IP/协议", "应用拿到网关地址、生成错误 URL"],
        ["client_max_body_size", "限制上传体积", "大请求在网关被 413"],
        ["proxy_read_timeout", "等待上游响应", "长任务被提前断开"],
        ["proxy_buffering off", "流式响应实时下发", "SSE 事件被攒着不发"],
    ])],
    p="反向代理不只是转发字节，它重写了连接的边界：客户端与 Nginx 是一条连接，Nginx 与上游是另一条。原始 IP、协议、超时、缓冲都需要在这一层显式传递或配置，否则应用看到的是一个被「加工过」的请求。",
    pf=[
        ("不透传 X-Forwarded-Proto", "应用生成 http 的重定向与回调 URL", "显式透传并只信任网关来源"),
        ("SSE 开着 proxy_buffering", "事件被缓冲，客户端收不到实时推送", "location 里关闭缓冲"),
        ("Nginx 与应用超时不一致", "长请求被网关先断", "按业务最大耗时统一设置"),
    ],
    q=[
        ("应用里 client IP 全是网关地址，通常缺？", ["keepalive", "X-Real-IP / X-Forwarded-For 透传", "gzip", "HTTP/2"], 1,
         "代理会新建一条到上游的连接，源地址变成网关。"),
        ("SSE 在 Nginx 后不推送，优先检查？", ["client_max_body_size", "proxy_buffering 是否关闭", "CPU 核数", "DNS"], 1,
         "缓冲会把分块响应攒起来，破坏实时性。"),
    ],
    pr=("HTTPS 在 Nginx 终止后，应用如何知道原始协议？", ["看 req.socket", "读 X-Forwarded-Proto", "固定写 https", "读 TLS 证书"], 1,
        "读 X-Forwarded-Proto", "上游连接是 http，协议信息由网关以请求头传递。"),
    f=("proxy_set_header ___ $proxy_add_x_forwarded_for;", ["X-Forwarded-For"], "把客户端 IP 链传给上游。",
       "应用侧只信任来自已知网关的该头，避免客户端伪造。"),
    e=[
        ("基础：给 WS 加 location", "为 /ws 写一段配置，透传 Upgrade/Connection 并设长超时。", ["proxy_http_version 1.1", "map 处理 Connection"], "proxy_set_header Upgrade $http_upgrade;\nproxy_set_header Connection \"upgrade\";", "WebSocket 依赖 Upgrade 握手，头丢了就退化成普通请求。"),
        ("进阶：统一超时预算", "列出客户端、Nginx、应用、下游四层超时，给出一组不自相矛盾的数值。", ["内层小于外层", "留重试余量"], "// 下游 2s、应用 6s（含 2 次重试）、Nginx 10s、客户端 15s；逐层放大", "外层超时必须大于内层，否则会出现「应用还在算，网关已断开」。"),
    ],
    c4=["Nginx 与上游是两条连接，原始信息必须显式透传", "X-Forwarded-* 要透传且应用只信任网关来源", "上传体积、超时与缓冲按业务语义配置", "SSE 关闭 proxy_buffering，WebSocket 透传 Upgrade"],
    sm="代理层配好了，下一讲把 TLS、证书轮换与 HTTPS 策略补齐。",
)
