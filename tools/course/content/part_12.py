# -*- coding: utf-8 -*-
"""第 111–120 讲：TLS、负载均衡、发布策略、容器与 K8s、CI/CD、部署综合、源码。"""

C = {}

C[111] = dict(
    o="HTTPS 不只是「加个证书」：握手开销、证书链、SNI、HSTS 与自动续期都会影响可用性与安全。这一讲把 TLS 放在完整链路里看，并说明为什么证书过期是可预防的故障。",
    l="为什么 TLS 握手会增加延迟？为什么证书链配错在部分客户端上才报错？为什么证书快过期要提前告警而不是等用户投诉？",
    s=[
        ("握手与证书链", "TLS 1.3 把握手压缩到 1-RTT，会话恢复可到 0-RTT；服务端要提供完整证书链（叶证书 + 中间证书），SNI 让同一 IP 承载多个域名。链不完整时，部分客户端因本地缓存了中间证书而正常，另一些直接报错——这是最难排查的一类配置问题。"),
        ("策略与运维", "HTTP 重定向到 HTTPS、HSTS 强制浏览器走加密（先小 max-age 再逐步放大）、Cookie 加 Secure；证书自动化续期（ACME）并监控到期时间，续期失败要告警。TLS 终止放在网关，内部链路是否再加密取决于合规与威胁模型。"),
    ],
    c=("检查证书信息与到期时间", r"""import { X509Certificate } from 'node:crypto'
import { readFileSync, existsSync } from 'node:fs'

// 用自带能力演示证书字段读取；无证书文件时给出自检清单
const demoCert = new URL('../../docs/public/cert-demo.pem', import.meta.url)
console.log('证书解析 API 可用:', typeof X509Certificate === 'function')
if (existsSync(demoCert)) {
  const x = new X509Certificate(readFileSync(demoCert))
  console.log('主题:', x.subject, '签发者:', x.issuer)
  console.log('有效期至:', x.validTo)
  const days = Math.round((new Date(x.validTo) - Date.now()) / 86400000)
  console.log('剩余天数:', days, days < 30 ? '⚠ 需要续期' : '正常')
} else {
  console.log('未提供示例证书，生产自检项:')
  for (const item of ['证书链完整（含中间证书）', 'SNI 多域名匹配', 'HSTS max-age 渐进放大',
                      'Cookie Secure + SameSite', '到期前 30/14/7 天告警', '续期失败告警'])
    console.log(' -', item)
}
console.log('TLS1.3 1-RTT / 会话恢复 0-RTT；用 SSL Labs 之类工具验证链完整性')""", "证书解析 API 可用: true\n未提供示例证书，生产自检项:\n - 证书链完整（含中间证书）\n - SNI 多域名匹配\n - HSTS max-age 渐进放大\n - Cookie Secure + SameSite\n - 到期前 30/14/7 天告警\n - 续期失败告警\nTLS1.3 1-RTT / 会话恢复 0-RTT；用 SSL Labs 之类工具验证链完整性"),
    t=[("TLS 运维", ["项", "作用", "风险"], [
        ["完整证书链", "客户端可验证信任链", "部分客户端报错"],
        ["SNI", "同 IP 多域名", "配错返回默认证书"],
        ["HSTS", "强制 HTTPS", "设置过大后难回退"],
        ["自动续期 + 告警", "防过期", "只续期不监控失败"],
    ])],
    p="TLS 的性能成本主要在握手与证书验证，连接复用与会话恢复能把它摊薄；安全成本则集中在「信任链是否完整」与「私钥是否安全」。证书过期是典型的完全可预防故障——到期时间是确定值，只需要监控与自动化。",
    pf=[
        ("只部署叶证书", "部分客户端因缺中间证书报错", "拼接完整链并用外部工具验证"),
        ("一上来设 HSTS max-age=一年", "证书出问题时无法临时回退 HTTP", "从几分钟逐步放大"),
        ("只配自动续期不监控", "续期任务静默失败直到过期", "对到期时间与续期结果双告警"),
    ],
    q=[
        ("证书链不完整为什么难排查？", ["报错信息太短", "部分客户端缓存了中间证书，表现不一致", "Node 不支持", "只在 HTTP/2 出现"], 1,
         "同一配置在不同客户端表现不同，容易误判为客户端问题。"),
        ("HSTS 更稳妥的启用方式是？", ["一开始设一年", "小 max-age 起步，验证后逐步放大", "只对首页设置", "不需要 preload"], 1,
         "保留回退空间，避免策略把自己锁死。"),
    ],
    pr=("TLS 1.3 完整握手通常是？", ["0-RTT", "1-RTT", "3-RTT", "固定 100ms"], 1,
        "1-RTT", "会话恢复场景可达到 0-RTT，但首次握手仍是 1-RTT。"),
    f=("const x = new ___(pem)\nconsole.log(x.validTo)", ["X509Certificate"], "解析 X.509 证书并读取字段。",
       "它可用于在应用或运维脚本里做证书到期自检。"),
    e=[
        ("基础：写证书自检脚本", "读取证书文件，输出主题、签发者、剩余天数，并在少于 30 天时返回非零退出码。", ["用 X509Certificate", "集成到巡检任务"], "if (days < 30) process.exitCode = 1", "把「可预防故障」变成自动检查。"),
        ("进阶：设计续期演练", "模拟证书即将过期与续期失败两种场景，验证告警链路与回滚方案。", ["告警要能被触发", "记录值班动作"], "// 用测试证书 + 人为改短有效期", "演练比上线后手忙脚乱便宜得多。"),
    ],
    c4=["TLS1.3 握手 1-RTT，复用与会话恢复摊薄成本", "证书链必须完整，SNI 决定多域名匹配", "HSTS 渐进启用，Cookie 加 Secure", "证书到期与续期失败都要告警"],
    sm="加密链路配好了，下一讲把流量分发到多个实例。",
)

C[112] = dict(
    o="负载均衡不是「随便挑一台」，算法、健康检查、会话保持与连接模型共同决定容量与故障表现。这一讲把四层/七层、常见算法与它们各自的代价讲清。",
    l="轮询为什么在请求耗时差异大时会失衡？最少连接和加权轮询分别适合什么？会话保持为什么会让扩容不均匀？",
    s=[
        ("四层与七层", "LVS/IPVS 在传输层按 IP+端口转发，性能高、不解析 HTTP；Nginx/网关在应用层可按路径、Header、Cookie 路由，能做灰度与重写，但多一次解析。DNS 轮询是最外层粗粒度分发，受缓存影响，不能作为实例级摘流手段。"),
        ("算法与代价", "轮询简单但忽略实际负载；加权轮询按机器能力分配；最少连接更适合耗时差异大的请求；一致性哈希适合缓存亲和。会话保持（sticky）能救依赖本地状态的旧系统，却会造成热点与扩缩容不均，正确做法是把状态外置。"),
    ],
    c=("对比四种分发算法", r"""const backends = [
  { name: 'a', weight: 1, active: 0 },
  { name: 'b', weight: 2, active: 0 },
  { name: 'c', weight: 1, active: 0 },
]
function roundRobin(n) { return Array.from({ length: n }, (_, i) => backends[i % 3].name) }
function weighted(n) {
  const pool = backends.flatMap(b => Array(b.weight).fill(b.name))
  return Array.from({ length: n }, (_, i) => pool[i % pool.length])
}
function leastConn(n) {
  return Array.from({ length: n }, () => {
    const b = backends.reduce((x, y) => y.active < x.active ? y : x)
    b.active++
    return b.name
  })
}
console.log('轮询:', roundRobin(6).join(' '))
console.log('加权:', weighted(6).join(' '))
console.log('最少连接(未释放):', leastConn(4).join(' '))
console.log('一致性哈希适合缓存亲和，sticky 会造成热点，状态应外置到 Redis')""", "轮询: a b c a b c\n加权: a b b c a b\n最少连接(未释放): a b c a\n一致性哈希适合缓存亲和，sticky 会造成热点，状态应外置到 Redis"),
    t=[("算法对照", ["算法", "依据", "风险"], [
        ["轮询", "顺序", "耗时差异大时失衡"],
        ["加权轮询", "机器能力", "权重需随规格调整"],
        ["最少连接", "当前在途数", "需要准确计数"],
        ["一致性哈希", "key 哈希", "节点变化时的迁移量"],
        ["sticky", "会话标识", "热点与扩缩容不均"],
    ])],
    p="负载均衡的目标不是「平均分请求数」，而是「让各实例的资源利用率接近且故障实例被及时摘除」。请求耗时差异大时，按连接数比按次数更接近真实负载；而任何依赖本地会话的方案，都会让调度失去自由度。",
    pf=[
        ("用 DNS 轮询做实例摘流", "客户端与递归 DNS 缓存导致摘除不生效", "实例级用四层/七层 LB + 健康检查"),
        ("靠 sticky 兜本地会话", "热点实例、扩容不均、重启丢会话", "会话外置到共享存储"),
        ("权重长期不更新", "异构机型下有的先饱和", "按压测结果定期校准"),
    ],
    q=[
        ("请求耗时差异很大时更合适的是？", ["轮询", "最少连接", "随机", "DNS 轮询"], 1,
         "它按当前在途负载而非请求次数分配。"),
        ("一致性哈希的主要优势是？", ["绝对均匀", "节点变化时只迁移少量 key", "零配置", "自动扩容"], 1,
         "缓存亲和场景能显著减少重建成本。"),
    ],
    pr=("示例中加权轮询前 6 次分发是？", ["a b c a b c", "a b b c a b", "a a b b c c", "b b b a a a"], 1,
        "a b b c a b", "权重 1:2:1 展开成 [a,b,b,c] 后循环。"),
    f=("upstream app { server a weight=1; server b ___=2; }", ["weight"], "按机器能力调整分发比例。",
       "权重应来自压测与规格，而不是拍脑袋的默认值。"),
    e=[
        ("基础：模拟失衡", "让三台后端处理耗时不同，对比轮询与最少连接的完成时间分布。", ["记录每台在途数", "模拟慢请求"], "// 给 b 设置更长处理时间", "数据会直观显示「平均分请求数」不等于「平均负载」。"),
        ("进阶：实现一致性哈希环", "给缓存节点建哈希环，加入/移除一个节点时统计需要迁移的 key 比例。", ["用虚拟节点削偏", "对比取模哈希"], "const ring = nodes.flatMap(n => vnodeKeys(n))", "迁移比例是评估哈希方案最直接的指标。"),
    ],
    c4=["四层转发性能高，七层可按路径/Header 路由与灰度", "DNS 轮询不能做实例级摘流", "耗时差异大用最少连接，缓存亲和用一致性哈希", "sticky 造成热点，状态应外置"],
    sm="流量分发讲完，下一讲把负载均衡放进服务内部：RPC 与服务发现。",
)

C[113] = dict(
    o="服务间调用的负载均衡与入口流量不同：客户端自己选实例、实例动态上下线、还要处理健康摘除与权重更新。这一讲把服务发现、客户端负载均衡与注册心跳串成闭环。",
    l="为什么微服务里常见「客户端负载均衡」？实例刚上线为什么不能立刻给它满流量？为什么权重更新会有延迟放大的风险？",
    s=[
        ("服务发现模型", "服务端发现由网关/注册中心代理选实例；客户端发现由调用方从注册表拿列表并自己选。后者少一跳、策略更灵活，但每个语言栈都要实现同样的逻辑，且注册表的一致性直接影响调用。"),
        ("健康摘除与预热", "实例通过心跳注册，连续失败被摘除；新实例要预热（连接池、JIT、本地缓存）并逐步加权重，避免冷启动被流量打垮。权重变更要平滑，并对失败请求做局部熔断，避免把故障实例反复选中。"),
    ],
    c=("带权重与失败摘除的客户端选路", r"""const registry = [
  { id: 'a', weight: 1, fails: 0, healthy: true },
  { id: 'b', weight: 3, fails: 0, healthy: true },
  { id: 'c', weight: 1, fails: 0, healthy: true },
]
function pick() {
  const alive = registry.filter(x => x.healthy)
  const pool = alive.flatMap(x => Array(x.weight).fill(x))
  return pool[Math.floor(Math.random() * pool.length)]
}
function report(inst, ok) {
  if (ok) { inst.fails = 0; return }
  if (++inst.fails >= 3) { inst.healthy = false; console.log('摘除实例:', inst.id) }
}
for (let i = 0; i < 3; i++) report(registry[1], false)
console.log('剩余实例:', registry.filter(x => x.healthy).map(x => x.id).join(','))
console.log('10 次选路:', Array.from({ length: 10 }, () => pick().id).join(' '))
console.log('新实例先小权重预热，再逐步提升到目标权重')""", "摘除实例: b\n剩余实例: a,c\n10 次选路: <随机序列，每次运行不同>\n新实例先小权重预热，再逐步提升到目标权重"),
    t=[("发现机制", ["机制", "作用", "失效表现"], [
        ["注册 + 心跳", "维护可用实例列表", "心跳中断后仍被选中"],
        ["健康摘除", "连续失败即剔除", "阈值太敏感会误摘"],
        ["权重预热", "新实例渐进接流", "冷启动被打垮"],
        ["局部熔断", "避开故障实例", "反复选中同一坏节点"],
    ])],
    p="客户端负载均衡把「选谁」的决策放到调用方，好处是少一跳、可按调用特征定制策略；代价是注册表的一致性与 SDK 的统一维护。实例上下线不是瞬时事件，注册表传播、连接池复用与在途请求都要一起考虑。",
    pf=[
        ("新实例上线立即给满权重", "冷启动、JIT 与连接池未就绪导致超时", "小权重预热并逐步提升"),
        ("心跳失败立刻删除实例", "网络抖动造成全表震荡", "连续失败阈值 + 冷却窗口"),
        ("只对入口做健康检查", "内部调用仍打到坏实例", "调用侧也做局部摘除"),
    ],
    q=[
        ("客户端负载均衡相对网关转发的优势是？", ["零配置", "少一跳、策略可按调用定制", "自动加密", "不需要注册表"], 1,
         "代价是各语言栈都要维护 SDK 与一致性。"),
        ("新实例为什么要预热权重？", ["节省带宽", "让连接池、JIT 与本地缓存逐步就绪", "方便计费", "避免 DNS 缓存"], 1,
         "冷启动阶段吞吐未达稳态。"),
    ],
    pr=("示例中 b 连续失败 3 次后会？", ["权重加倍", "被标记为不健康并从候选移除", "重启", "无变化"], 1,
        "被标记为不健康并从候选移除", "report 累计失败达到阈值即摘除。"),
    f=("const alive = registry.filter(x => x.___)  // 只从健康实例选路", ["healthy"], "健康状态由心跳与失败计数共同维护。",
       "它是客户端负载均衡最基础的过滤条件。"),
    e=[
        ("基础：实现平滑权重", "给新实例写一个从 1 到目标权重逐步提升的逻辑，并验证前 100 次选路的分布变化。", ["按时间或成功数提升", "记录分布"], "inst.weight = Math.min(target, 1 + successes / 20)", "平滑预热比阶跃切换更不容易造成抖动。"),
        ("进阶：对比两种发现模型", "列出服务端发现与客户端发现在延迟、一致性、多语言维护上的差异，给出选型建议。", ["考虑团队语言栈", "考虑注册中心可用性"], "// 单语言栈 + 低延迟诉求 -> 客户端发现", "结论要落到团队约束，而不是通用优劣。"),
    ],
    c4=["服务发现分服务端代理与客户端选路两种模型", "注册心跳 + 连续失败摘除，避免网络抖动造成震荡", "新实例小权重预热，逐步加流", "调用侧局部熔断，防止反复选中故障实例"],
    sm="内部选路讲完，下一讲把发布策略做成可控的风险管理。",
)

C[114] = dict(
    o="发布是变更风险最集中的时刻。金丝雀、蓝绿、滚动各有不同的回滚速度与资源成本，而回滚条件必须事先定义好，不能等线上出问题再讨论。",
    l="为什么「先放 1% 流量」比「全量但盯紧点」安全？蓝绿为什么要两套环境？回滚到底该由什么信号自动触发？",
    s=[
        ("三种策略", "滚动发布逐批替换实例，资源省但新旧版本长期共存，要求前后兼容；蓝绿准备两套完整环境，切换快、回滚快，资源翻倍；金丝雀先给少量流量，按指标逐步放大，风险控制最细，需要流量染色与指标联动。"),
        ("回滚与兼容", "回滚条件要量化（5xx 比例、P99、业务错误率）并配自动触发；数据库变更必须与发布解耦，采用可前后兼容的迁移，否则「代码回滚了但表结构回不去」。灰度期间日志与指标要带版本标签，才能对比新旧。"),
    ],
    c=("金丝雀流量与自动回滚判定", r"""const versions = { v1: '稳定版', v2: '候选版' }
let canaryPercent = 1
const metrics = { v1: { err: 0.002, p99: 120 }, v2: { err: 0.002, p99: 125 } }

function route(i) { return i % 100 < canaryPercent ? 'v2' : 'v1' }
function shouldRollback() {
  const m = metrics.v2
  return m.err > 0.01 || m.p99 > 300
}
function step() {
  if (shouldRollback()) { canaryPercent = 0; return '触发回滚' }
  canaryPercent = Math.min(100, canaryPercent * 5)
  return `放大到 ${canaryPercent}%`
}
console.log('初始流量:', canaryPercent + '%', versions.v2)
console.log('第 1 步:', step())
metrics.v2.err = 0.04
console.log('第 2 步:', step(), '最终比例:', canaryPercent + '%')
console.log('策略对照: 滚动省资源 / 蓝绿回滚快 / 金丝雀风险最细')""", "初始流量: 1% 候选版\n第 1 步: 放大到 5%\n第 2 步: 触发回滚 最终比例: 0%\n策略对照: 滚动省资源 / 蓝绿回滚快 / 金丝雀风险最细"),
    t=[("策略对照", ["策略", "回滚速度", "资源成本"], [
        ["滚动", "较慢，需逐批回滚", "最低"],
        ["蓝绿", "最快，切回即可", "翻倍"],
        ["金丝雀", "最快（直接摘流）", "中，需流量控制"],
        ["重建部署", "慢", "低"],
    ])],
    p="发布策略本质是在「暴露面」与「资源成本」之间取舍。金丝雀的价值不只是少放流量，而是让新版本与稳定版在同一时间窗内可对比：只有带版本标签的指标，才能判断差异来自版本还是流量本身。",
    pf=[
        ("回滚条件临时讨论", "犹豫期间影响面持续扩大", "发布前量化阈值并自动触发"),
        ("代码与数据库变更绑在一次发布里", "代码回滚后表结构不兼容", "迁移分阶段、保持前后兼容"),
        ("指标不带版本标签", "无法区分新旧版本表现", "日志/指标统一带 release"),
    ],
    q=[
        ("蓝绿发布的主要优势是？", ["最省资源", "切换与回滚快", "不需要健康检查", "兼容数据库变更"], 1,
         "代价是需要两套完整环境。"),
        ("金丝雀发布的前提是？", ["更大内存", "能按流量比例路由并有带版本标签的指标", "关闭监控", "只用滚动"], 1,
         "没有可对比的指标，灰度就失去意义。"),
    ],
    pr=("示例中 v2 错误率升到 4% 后会？", ["继续放大", "触发回滚并把比例置 0", "保持 5%", "切换到蓝绿"], 1,
        "触发回滚并把比例置 0", "shouldRollback 的阈值是 1% 错误率或 P99 > 300ms。"),
    f=("if (m.err > 0.01 || m.p99 > 300) ___()  // 自动回滚", ["rollback"], "量化条件触发的回滚动作。",
       "阈值必须在发布前约定，并与 SLO 对齐。"),
    e=[
        ("基础：写回滚阈值表", "为一个 API 服务列出 5xx、P99、业务错误率与队列长度的回滚阈值及观察窗口。", ["区分致命与可观察", "写明持续时间"], "5xx > 1% 持续 3 分钟 -> 自动回滚", "有观察窗口才能过滤偶发抖动。"),
        ("进阶：设计兼容迁移", "为「新增非空字段」写出分阶段发布与回滚方案，说明哪一步之后就不能简单回滚代码。", ["先加可空列", "双写回填后再收紧"], "-- 阶段 3 之后旧版本无法写入新结构", "明确「不可逆点」，是发布方案里最重要的一行。"),
    ],
    c4=["滚动省资源、蓝绿回滚快、金丝雀风险最细", "回滚阈值要量化并自动触发", "指标与日志必须带 release 标签才能对比新旧", "数据库迁移分阶段兼容，明确不可逆点"],
    sm="发布可控了，下一讲把运行环境固化成镜像。",
)

C[115] = dict(
    o="容器把「在我机器上能跑」变成可复现的交付物。多阶段构建、层数、非 root 与锁文件，决定了镜像是否小、是否安全、是否可复现。这一讲给出一份能直接用的 Dockerfile 思路。",
    l="为什么把 node_modules 整个 COPY 进镜像会很糟？为什么多阶段构建能显著减小体积？为什么 npm ci 必须和锁文件一起复制？",
    s=[
        ("多阶段与层缓存", "builder 阶段装全部依赖并构建产物；runtime 阶段只复制 dist、package.json 与生产依赖，用 npm ci --omit=dev。把变动少的层（锁文件、依赖安装）放在前面，利用构建缓存；.dockerignore 排除 node_modules、.git、日志与本地产物。"),
        ("可复现与安全", "基础镜像固定到具体版本（别用 latest），固定平台与 Node 版本；用非 root 用户运行、只读根文件系统、只暴露必要端口；构建产物与运行时镜像都带版本标签，便于回滚与审计。"),
    ],
    c=("解析一份多阶段 Dockerfile", r"""const dockerfile = `# ---------- builder ----------
FROM node:20.18.0-alpine AS builder
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY tsconfig.json ./
COPY src ./src
RUN npm run build

# ---------- runtime ----------
FROM node:20.18.0-alpine AS runtime
WORKDIR /app
ENV NODE_ENV=production
COPY package.json package-lock.json ./
RUN npm ci --omit=dev && npm cache clean --force
COPY --from=builder /app/dist ./dist
USER node
EXPOSE 3000
CMD ["node", "dist/index.js"]`
const lines = dockerfile.split('\n')
console.log('构建阶段数:', (dockerfile.match(/^FROM /gm) || []).length)
console.log('关键指令:')
for (const l of lines.filter(x => /^(FROM|RUN npm|COPY|USER|CMD)/.test(x))) console.log(' ', l)
console.log('.dockerignore 至少要排除 node_modules .git dist 日志与本地 .env')""", "构建阶段数: 2\n关键指令:\n  FROM node:20.18.0-alpine AS builder\n  COPY package.json package-lock.json ./\n  RUN npm ci\n  COPY tsconfig.json ./\n  COPY src ./src\n  RUN npm run build\n  FROM node:20.18.0-alpine AS runtime\n  COPY package.json package-lock.json ./\n  RUN npm ci --omit=dev && npm cache clean --force\n  COPY --from=builder /app/dist ./dist\n  USER node\n  CMD [\"node\", \"dist/index.js\"]\n.dockerignore 至少要排除 node_modules .git dist 日志与本地 .env"),
    t=[("镜像要点", ["项", "做法", "收益"], [
        ["多阶段", "builder 构建、runtime 只带产物", "体积小、攻击面小"],
        ["层缓存", "先 COPY 锁文件再装依赖", "源码改动不触发重装"],
        ["npm ci --omit=dev", "只装生产依赖", "减少体积与漏洞面"],
        ["USER node", "非 root 运行", "限制被攻破后权限"],
    ])],
    p="镜像层是有序的只读快照：任一层变化会让其后的所有层失效。把锁文件与依赖安装放在源码之前，能把高频的源码改动与低频的依赖安装解耦。runtime 阶段重新 npm ci --omit=dev，则避免把编译工具链带进生产镜像。",
    pf=[
        ("基础镜像用 latest", "构建随时间漂移，无法复现", "固定到具体 Node 版本与 digest"),
        ("把本地 node_modules COPY 进去", "平台差异与体积膨胀", "用 .dockerignore 排除并在镜像内安装"),
        ("runtime 里保留全部 devDependencies", "镜像变大、漏洞面变广", "--omit=dev 安装生产依赖"),
    ],
    q=[
        ("多阶段构建最直接的收益是？", ["构建更快", "运行镜像不含编译工具链与开发依赖", "自动扩容", "免写 Dockerfile"], 1,
         "体积与攻击面同时下降。"),
        ("为什么先 COPY package-lock.json 再 RUN npm ci？", ["顺序无所谓", "利用层缓存，源码改动不触发依赖重装", "npm 要求", "减小锁文件"], 1,
         "层缓存按层失效，顺序决定命中率。"),
    ],
    pr=("示例中 runtime 阶段安装依赖用了？", ["npm install", "npm ci --omit=dev", "yarn", "不安装"], 1,
        "npm ci --omit=dev", "严格按锁文件只装生产依赖。"),
    f=("RUN npm ci --___=dev  # 运行镜像只装生产依赖", ["omit"], "跳过 devDependencies。",
       "它同时减小镜像体积与潜在漏洞面。"),
    e=[
        ("基础：补 .dockerignore", "写一份 .dockerignore，并说明每一项排除了什么、为什么会影响缓存或安全。", ["排除 .env", "排除本地 node_modules"], "node_modules\n.git\n.env\ndist\ncoverage", "漏掉 .env 会直接把本地密钥打进镜像层。"),
        ("进阶：对比镜像体积", "分别构建单阶段与多阶段镜像，记录层数、体积与启动时间。", ["用 docker image ls", "固定同一基础镜像"], "docker build -t app:one . && docker build -t app:multi .", "数字比原则更有说服力。"),
    ],
    c4=["多阶段构建：builder 编译、runtime 只带产物与生产依赖", "层顺序决定缓存命中率，先锁文件后源码", "固定基础镜像版本、非 root、只读根、最小端口", ".dockerignore 排除 node_modules/.git/.env，避免密钥进镜像"],
    sm="镜像固化了，下一讲把多个副本编排起来。",
)

C[116] = dict(
    o="Kubernetes 把副本、健康检查、资源限制与自动扩缩变成声明式配置。对 Node 应用来说，最关键的是探针、资源 request/limit 与优雅退出三者和应用行为对齐。",
    l="为什么 CPU limit 设太小会让 Node 变慢却看不出 CPU 高？为什么 liveness 配错会导致滚动发布一直重启？HPA 该按什么指标扩？",
    s=[
        ("工作负载与探针", "Deployment 管理无状态副本，Service 提供稳定入口；startupProbe 给启动留时间、liveness 判断卡死、readiness 决定能否接流。探针路径、超时与失败阈值要与第 107 讲的应用状态一致，否则会出现「应用没病但被重启」。"),
        ("资源与扩缩", "requests 决定调度、limits 决定上限；CPU limit 过低会被节流，表现为延迟上升但 CPU 使用率不高，Node 这种单主线程应用尤其敏感。内存 limit 要留堆外 Buffer 余量。HPA 按 QPS、P95 或队列长度扩，比按 CPU 更贴近真实压力。"),
    ],
    c=("一份 Deployment 的关键片段", r"""const yaml = `apiVersion: apps/v1
kind: Deployment
metadata: { name: node-api }
spec:
  replicas: 3
  template:
    spec:
      containers:
        - name: api
          image: registry.example.com/node-api:v1.8.0
          ports: [{ containerPort: 3000 }]
          resources:
            requests: { cpu: "200m", memory: "256Mi" }
            limits:   { cpu: "1000m", memory: "512Mi" }
          startupProbe:  { httpGet: { path: /health/live, port: 3000 }, failureThreshold: 30, periodSeconds: 2 }
          livenessProbe: { httpGet: { path: /health/live, port: 3000 }, periodSeconds: 10 }
          readinessProbe:{ httpGet: { path: /health/ready, port: 3000 }, periodSeconds: 5 }
          lifecycle:
            preStop: { exec: { command: ["sh","-c","sleep 5"] } }
  strategy: { type: RollingUpdate, rollingUpdate: { maxSurge: 1, maxUnavailable: 0 } }`
console.log(yaml.split('\n').filter(l => /replicas|image:|limits:|Probe:|preStop|strategy|maxUnavailable/.test(l)).join('\n'))
console.log('terminationGracePeriodSeconds 要大于应用清理超时 + preStop 时间')
console.log('CPU limit 过低会被节流：延迟上升但 CPU 指标不高')""", "  replicas: 3\n          image: registry.example.com/node-api:v1.8.0\n            limits:   { cpu: \"1000m\", memory: \"512Mi\" }\n          startupProbe:  { httpGet: { path: /health/live, port: 3000 }, failureThreshold: 30, periodSeconds: 2 }\n          livenessProbe: { httpGet: { path: /health/live, port: 3000 }, periodSeconds: 10 }\n          readinessProbe:{ httpGet: { path: /health/ready, port: 3000 }, periodSeconds: 5 }\n            preStop: { exec: { command: [\"sh\",\"-c\",\"sleep 5\"] } }\n  strategy: { type: RollingUpdate, rollingUpdate: { maxSurge: 1, maxUnavailable: 0 } }\nterminationGracePeriodSeconds 要大于应用清理超时 + preStop 时间\nCPU limit 过低会被节流：延迟上升但 CPU 指标不高"),
    t=[("K8s 要点", ["配置", "作用", "配错表现"], [
        ["startupProbe", "启动期不误杀", "慢启动被反复重启"],
        ["readinessProbe", "控制接流", "未就绪就收到请求"],
        ["requests / limits", "调度与上限", "CPU 节流、OOMKill"],
        ["preStop + 宽限期", "留出摘流时间", "滚动发布时连接被硬断"],
    ])],
    p="K8s 与 Node 应用之间是一组时间契约：探针周期决定多久发现故障，preStop 决定上游多久摘流，terminationGracePeriodSeconds 决定平台何时强杀。三者与应用自身的清理超时必须互相大于，否则优雅退出形同虚设。",
    pf=[
        ("liveness 里查数据库", "依赖抖动触发全量重启", "liveness 只看进程"),
        ("CPU limit 贴着平均值设", "峰值被节流，长尾延迟上升", "按 P95 用量留余量"),
        ("宽限期小于应用清理时间", "连接排空未完成就被 SIGKILL", "逐层时间预算对齐"),
    ],
    q=[
        ("HPA 对 Node API 更贴近压力的指标是？", ["CPU 使用率", "QPS / P95 延迟 / 队列长度", "磁盘容量", "镜像层数"], 1,
         "IO 密集服务的 CPU 与负载常常不同步。"),
        ("preStop 的主要作用是？", ["加速启动", "在 SIGTERM 前留出摘流传播时间", "清理镜像", "设置环境变量"], 1,
         "上游需要时间感知 readiness 变化。"),
    ],
    pr=("CPU limit 过低时典型表现是？", ["CPU 使用率飙高", "延迟上升但 CPU 指标不高（被节流）", "内存溢出", "进程立即退出"], 1,
        "延迟上升但 CPU 指标不高（被节流）", "cgroup 节流让进程拿不到时间片，指标看起来反而不高。"),
    f=("___: { httpGet: { path: /health/ready } }  // 控制是否接流", ["readinessProbe"], "就绪探针。",
       "它失败时 Pod 仍在运行，只是从 Service 的 Endpoints 中摘除。"),
    e=[
        ("基础：画时间契约", "列出探针周期、preStop、宽限期与应用清理超时，检查是否满足逐层大于关系。", ["写具体秒数", "说明依据"], "// 5s 探针 + 5s preStop + 20s 清理 < 30s 宽限期", "时间不匹配是滚动发布丢连接最常见的根因。"),
        ("进阶：设计 HPA 策略", "为一个 IO 密集 API 选择扩缩指标，设置扩容/缩容冷却时间并说明如何防抖。", ["扩容快、缩容慢", "设稳定窗口"], "behavior.scaleDown.stabilizationWindowSeconds: 300", "缩容太快会在流量回升时反复震荡。"),
    ],
    c4=["Deployment/Service + 三种探针，职责不能混", "CPU limit 过低会被节流，内存要留堆外余量", "preStop、宽限期与应用清理超时必须逐层对齐", "HPA 按 QPS/P95/队列长度比按 CPU 更贴近 Node 负载"],
    sm="编排讲完，下一讲把构建到发布串成可审计的流水线。",
)

C[117] = dict(
    o="CI/CD 的目标不是「自动跑命令」，而是让每一次上线都可复现、可审计、可回滚。这一讲把构建、测试、镜像、部署与 GitOps 串成一条流水线，并说明凭据与制品管理为什么是安全边界。",
    l="为什么 CI 里不能用 npm install？为什么镜像 tag 不能用 latest？为什么「谁改了生产」这个问题必须能一句话答出来？",
    s=[
        ("流水线阶段", "check（lint/typecheck/test）→ build → 生成 SBOM 与签名 → 构建镜像并用 commit SHA 打 tag → 推到仓库 → 部署到预发 → 冒烟/契约测试 → 灰度生产。每一步失败即停，制品只构建一次并在各环境复用同一个 digest。"),
        ("GitOps 与凭据", "期望状态写在仓库里，由控制器拉取并对齐，生产变更因此都有 commit 可追溯。CI 用短期 OIDC 凭据，不存长期 PAT；部署权限按环境分离，生产发布保留审批点；部署记录关联 release、SHA 与回滚目标。"),
    ],
    c=("生成一份可审计的发布元数据", r"""import { createHash } from 'node:crypto'

const meta = {
  service: 'node-api',
  sha: 'a1b2c3d4e5f6',
  version: '1.8.0',
  builtAt: new Date().toISOString(),
  checks: ['lint', 'typecheck', 'test', 'build'],
}
const digest = createHash('sha256').update(JSON.stringify(meta)).digest('hex').slice(0, 12)
console.log('镜像 tag:', `${meta.service}:${meta.sha.slice(0, 8)}-${digest}`)
console.log('构建检查项:', meta.checks.join(' -> '))
console.log('发布记录:', JSON.stringify({ ...meta, imageDigest: digest, env: 'production', approver: 'release-bot' }))
console.log('原则: 一次构建多环境复用、制品带 SHA、期望状态入仓、凭据短期化')""", "镜像 tag: node-api:a1b2c3d4-<构建标识>\n构建检查项: lint -> typecheck -> test -> build\n发布记录: {\"service\":\"node-api\",\"sha\":\"a1b2c3d4e5f6\",\"version\":\"1.8.0\",\"builtAt\":\"...\",\"checks\":[...],\"imageDigest\":\"...\",\"env\":\"production\",\"approver\":\"release-bot\"}\n原则: 一次构建多环境复用、制品带 SHA、期望状态入仓、凭据短期化"),
    t=[("流水线阶段", ["阶段", "产物", "门禁"], [
        ["check", "测试与静态检查结果", "任一失败即停"],
        ["build", "dist + 镜像", "可复现、带 SHA"],
        ["预发验证", "冒烟/契约测试结果", "通过后才能进生产"],
        ["灰度生产", "带版本标签的指标", "回滚阈值"],
        ["GitOps 同步", "期望状态 diff", "变更可追溯"],
    ])],
    p="可复现构建的关键是「同一个制品、同一个 digest」贯穿所有环境；任何环境重新构建一次，都引入了新的不确定性。可审计则靠把期望状态与变更记录放进版本库：谁在什么时间把哪个镜像推到生产，必须能直接从 commit 里读出来。",
    pf=[
        ("CI 用 npm install", "锁文件被更新，构建漂移", "统一 npm ci"),
        ("镜像用 latest tag", "回滚时不知道回到哪个版本", "用 SHA/版本打不可变 tag"),
        ("生产长期密钥放 CI 变量", "泄漏影响面大", "短期 OIDC 凭据 + 环境隔离"),
    ],
    q=[
        ("「一次构建、多环境复用」主要防的是？", ["构建慢", "各环境重新构建引入差异", "磁盘占用", "测试用例不足"], 1,
         "同一个 digest 才能保证预发验证的就是上线的那份。"),
        ("GitOps 让生产变更可追溯，是因为？", ["用了 YAML", "期望状态在版本库里，变更都有 commit", "自动合并 PR", "禁止人工操作"], 1,
         "审计问题可以靠 git log 直接回答。"),
    ],
    pr=("示例中镜像 tag 不包含？", ["服务名", "commit SHA 前缀", "内容摘要", "latest"], 3,
        "latest", "可审计的 tag 用 SHA 与摘要，避免浮动引用。"),
    f=("image: registry/node-api:${{ github.___ }}  # 不可变 tag", ["sha"], "用提交哈希作为镜像标签的一部分。",
       "它把制品与具体代码版本绑定，回滚目标明确。"),
    e=[
        ("基础：写流水线配置", "用 YAML 写出 check → build → image → staging → smoke → canary 六步，标出每步失败条件。", ["失败即停", "产物传递用 digest"], "- run: npm run check\n- run: docker build -t app:${{ github.sha }} .", "把门禁写进配置，而不是靠值班同学记流程。"),
        ("进阶：设计回滚记录", "定义发布记录字段（SHA、digest、approver、阈值、回滚目标），并写出一次回滚的完整记录。", ["关联指标快照", "记录回滚原因"], "{ sha, digest, rollbackTo, reason: '5xx>1%' }", "能复盘，才算真的可回滚。"),
    ],
    c4=["流水线 check → build → 镜像 → 预发 → 灰度，失败即停", "同一制品同一 digest 贯穿环境，tag 用 SHA 不用 latest", "GitOps 让生产变更都有 commit 可追溯", "CI 用短期 OIDC 凭据，生产发布保留审批点"],
    sm="流水线齐了，L12 用一张千万级流量拓扑收束。",
)

C[118] = dict(
    sh="capstone",
    o="把 DNS、四层/七层负载均衡、多副本、缓存、数据库、消息队列、可观测与灰度发布拼成一张完整拓扑。重点不是画得多，而是每个箭头都能回答「这一层挂了会怎样、怎么降级」。",
    l="入口该从哪里限流？缓存挂了要不要直接放流量到数据库？跨区域容灾时数据一致性怎么取舍？为什么拓扑图必须标注降级路径？",
    s=[
        ("分层拓扑", "DNS/GSLB → CDN（静态与边缘缓存）→ 四层 LB → 七层网关（鉴权、限流、灰度）→ Node 服务多副本 → 缓存/消息队列 → 数据库主从与读副本。可观测体系横切所有层，配置与发布走独立控制面。"),
        ("故障域与降级", "每层都要标注单点、扩容方式与降级动作：网关限流保护服务，服务熔断保护下游，缓存故障用静态快照而不是直穿数据库，数据库故障时写侧降级为排队、读侧返回旧值。跨区域容灾要明确 RPO/RTO 与数据冲突处理。"),
    ],
    c=("拓扑的故障域与降级表", r"""const topology = [
  { layer: 'DNS / GSLB',   single: '区域级故障', degrade: '切流量到备用区域' },
  { layer: 'CDN',          single: '回源风暴',   degrade: '静态兜底页 + 回源限流' },
  { layer: 'L4 / L7 网关', single: '入口过载',   degrade: '限流 + 熔断非核心接口' },
  { layer: 'Node 副本',    single: '单实例崩溃', degrade: '健康检查摘除 + HPA 扩容' },
  { layer: 'Redis 缓存',   single: '缓存不可用', degrade: '静态快照，禁止直穿 DB' },
  { layer: '消息队列',     single: '积压',       degrade: '暂停非核心消费者 + 告警' },
  { layer: '数据库',       single: '主库故障',   degrade: '读副本只读 + 写侧排队' },
]
console.log('层级 / 单点风险 / 降级动作')
for (const x of topology) console.log(` ${x.layer.padEnd(14)} ${x.single.padEnd(12)} ${x.degrade}`)
const slo = { availability: '99.95%', rto: '5min', rpo: '1min' }
console.log('容灾目标:', JSON.stringify(slo))
console.log('原则: 每一层都写清「挂了会怎样」，否则拓扑只是装饰图')""", "层级 / 单点风险 / 降级动作\n DNS / GSLB     区域级故障     切流量到备用区域\n CDN            回源风暴       静态兜底页 + 回源限流\n L4 / L7 网关   入口过载       限流 + 熔断非核心接口\n Node 副本      单实例崩溃     健康检查摘除 + HPA 扩容\n Redis 缓存     缓存不可用     静态快照，禁止直穿 DB\n 消息队列       积压           暂停非核心消费者 + 告警\n 数据库         主库故障       读副本只读 + 写侧排队\n容灾目标: {\"availability\":\"99.95%\",\"rto\":\"5min\",\"rpo\":\"1min\"}\n原则: 每一层都写清「挂了会怎样」，否则拓扑只是装饰图"),
    t=[("分层职责", ["层", "主要职责", "关键指标"], [
        ["CDN", "静态缓存、边缘拦截", "命中率、回源量"],
        ["网关", "鉴权、限流、灰度", "拦截率、P99"],
        ["服务", "业务逻辑", "错误率、在途数"],
        ["数据层", "持久化与一致性", "复制延迟、连接数"],
    ])],
    p="高可用不是「每一层都不挂」，而是「任何一层挂了，整体仍能以提供降级服务的形式活着」。因此拓扑图的价值在于标注故障域与降级路径：缓存故障若直接放流量到数据库，等于把一个局部故障放大成全站故障。",
    pf=[
        ("缓存故障直穿数据库", "瞬间放大为数据库故障", "静态快照 / 限流 / 熔断"),
        ("拓扑图只画箭头不写降级", "故障时无人知道该切哪里", "每层标注单点与动作"),
        ("跨区域只谈可用性不谈 RPO", "数据丢失与冲突无法评估", "明确 RPO/RTO 与冲突策略"),
    ],
    q=[
        ("Redis 整体不可用时更合理的是？", ["所有请求直接查库", "返回静态快照或旧值并限流", "关闭服务", "无限重试 Redis"], 1,
         "直穿数据库会把局部故障放大成全站故障。"),
        ("拓扑图必须标注的是？", ["服务器图标", "每层故障域与降级动作", "团队组织架构", "代码行数"], 1,
         "图的意义在于故障时能指导动作。"),
    ],
    pr=("示例中数据库主库故障的写侧策略是？", ["继续强写", "写侧排队，读侧走副本", "关闭所有读", "切到缓存写"], 1,
        "写侧排队，读侧走副本", "优先保住读可用，写操作延迟处理并记录补偿。"),
    f=("const slo = { availability: '99.95%', rto: '5min', ___: '1min' }", ["rpo"], "可容忍的数据丢失窗口。",
       "RPO 与 RTO 一起定义容灾能力，不能只谈可用性。"),
    e=[
        ("基础：给你的系统画拓扑", "按七层结构画出当前系统，逐层标注单点、扩容方式与降级动作。", ["别漏控制面", "注明数据流与调用方向"], "// DNS -> CDN -> GW -> Service -> Cache/DB", "缺降级标注的层，就是下次故障的盲区。"),
        ("进阶：做一次故障演练", "选定「缓存不可用」场景，写出演练步骤、观测指标、预期降级表现与回滚条件。", ["先在预发做", "记录实际与预期差异"], "// 注入故障 -> 观察回源量 -> 验证快照生效", "演练能验证拓扑图不是纸上谈兵。"),
    ],
    c4=["高可用 = 每层都有故障域与降级路径，而不是每层都不挂", "缓存故障禁止直穿数据库，用静态快照与限流", "网关限流、服务熔断、数据层读写分离各司其职", "跨区域容灾要明确 RPO/RTO 与数据冲突策略"],
    sm="L12 收束。最后两阶段回到源码与架构，再用七个实战里程碑把全站能力串起来。",
)

C[119] = dict(
    o="读 Node 源码不是为了改它，而是为了把前面所有「据说」变成可验证的事实：进程怎么启动、内置模块怎么注册、事件循环在哪里进入。这一讲给出一条可跟随的阅读路径。",
    l="执行 node app.mjs 之后，C++ 层先做了什么？node:fs 的 JS 与 C++ 边界在哪？为什么有些全局对象不需要 import？",
    s=[
        ("源码结构", "src/ 放 C++ 实现（node.cc、env.cc、async_wrap 等），lib/ 放 JS 标准库（internal/*），deps/ 放 V8、libuv、openssl 等依赖。启动从 node_main.cc 进入，创建 Isolate、Environment，加载内置模块，再执行入口文件，最后进入 uv_run。"),
        ("内置模块与绑定", "lib/internal/bootstrap 把 process、Buffer、定时器等注入全局；node: 前缀模块由 JS 层封装 + process.binding / internalBinding 调到底层 C++。理解这条边界，就能解释「为什么这个 API 是异步的」以及「哪些行为属于 libuv 而非 V8」。"),
    ],
    c=("观察启动阶段留下的痕迹", r"""import { builtinModules } from 'node:module'
import { getHeapStatistics } from 'node:v8'

console.log('内置模块数:', builtinModules.length)
console.log('前 8 个:', builtinModules.slice(0, 8).join(', '))
console.log('node: 前缀模块数:', builtinModules.filter(m => m.startsWith('node:')).length)
console.log('全局注入:', ['process', 'Buffer', 'setTimeout', 'queueMicrotask'].map(k => `${k}=${typeof globalThis[k]}`).join(' '))
console.log('V8 堆已创建:', getHeapStatistics().total_heap_size > 0)
console.log('阅读路径: src/node_main.cc -> Environment -> lib/internal/bootstrap -> uv_run')
console.log('内置模块边界: lib/*.js (JS) <-> src/*.cc (C++) <-> deps/uv (libuv)')""", "内置模块数: 约 60+\n前 8 个: _http_agent, _http_client, _http_common, ...\nnode: 前缀模块数: 约 60\n全局注入: process=object Buffer=function setTimeout=function queueMicrotask=function\nV8 堆已创建: true\n阅读路径: src/node_main.cc -> Environment -> lib/internal/bootstrap -> uv_run\n内置模块边界: lib/*.js (JS) <-> src/*.cc (C++) <-> deps/uv (libuv)"),
    t=[("源码分层", ["目录", "内容", "关注点"], [
        ["src/", "C++ 启动与绑定", "Environment、async_wrap"],
        ["lib/", "JS 标准库与引导", "bootstrap、internal/*"],
        ["deps/v8", "JS 引擎", "编译、GC"],
        ["deps/uv", "事件循环与线程池", "uv_run、句柄"],
    ])],
    p="Node 的启动过程是「先建引擎与执行环境，再注入宿主能力，最后把控制权交给 libuv」。之前讲的事件循环、句柄、微任务、模块加载，都能在源码里找到对应实现；读源码的价值是把这些概念从名词变成可定位的代码路径。",
    pf=[
        ("从 main 函数逐行读到底", "很快迷失在初始化细节里", "按「启动 → 注入 → 执行 → 循环」分段读"),
        ("把 JS 标准库当成纯 JS 实现", "忽略 internalBinding 边界", "同时看 lib 与 src 的配对文件"),
        ("忽略 deps 目录", "无法解释事件循环行为", "把 libuv 与 V8 一起纳入阅读范围"),
    ],
    q=[
        ("Node 启动时全局对象主要由谁注入？", ["V8 自动创建", "lib/internal/bootstrap 引导脚本", "操作系统", "npm"], 1,
         "process/Buffer/定时器都是宿主在引导阶段挂上去的。"),
        ("lib/ 与 src/ 的分工大致是？", ["都写 C++", "lib 是 JS 标准库，src 是 C++ 实现与绑定", "lib 是文档", "src 是测试"], 1,
         "两者通过 internalBinding 连接。"),
    ],
    pr=("示例中 Buffer 在全局里的类型是？", ["object", "function", "undefined", "string"], 1,
        "function", "Buffer 是注入全局的构造函数，同时也是 Uint8Array 的子类。"),
    f=("import { ___ } from 'node:module'  // 列出所有内置模块", ["builtinModules"], "获取内置模块名清单。",
       "它可以用来判断某个 import 是否属于 Node 内置能力，而不需要查文档。"),
    e=[
        ("基础：跟一次启动路径", "按 node_main.cc → Environment → bootstrap → uv_run 四步，各写一句职责说明。", ["对照源码目录", "标注关键函数名"], "// 例：node::Start -> 创建 Isolate/Environment", "能把四步连起来，就建立了源码地图。"),
        ("进阶：找一个内置模块的边界", "选 node:fs，找出它的 JS 封装文件与对应的 C++ 绑定，说明一次 readFile 跨了哪几层。", ["看 lib/fs.js 与 src/node_file.cc", "标出线程池提交点"], "// lib/fs.js -> internalBinding('fs') -> src/node_file.cc -> uv_fs_*", "把调用链画出来，线程池那一讲就有了源码证据。"),
    ],
    c4=["Node 源码分 src(C++)、lib(JS 标准库)、deps(V8/libuv)", "启动路径：建 Isolate/Environment → 引导注入全局 → 执行入口 → uv_run", "内置模块通过 internalBinding 跨越 JS/C++ 边界", "按分段读源码，别从 main 逐行硬啃"],
    sm="启动链路清楚了，下一讲深入 libuv 的循环与线程池调度。",
)

C[120] = dict(
    o="libuv 是 Node「非阻塞」四个字的实际承担者。这一讲读 uv_run 的阶段划分、句柄/请求的调度关系与线程池提交路径，把前面事件循环六阶段与线程池两讲对齐到源码层面。",
    l="uv_run 一次迭代到底做了哪些事？为什么文件 IO 要提交到线程池而 socket 不用？为什么 close 回调要单独一个阶段？",
    s=[
        ("uv_run 的阶段", "每轮先更新时间、跑到期定时器、处理 pending 回调、idle/prepare、进入 uv__io_poll 等待 IO 就绪、执行 check（对应 setImmediate）、最后处理 closing handles。poll 的超时时间由最近的定时器与是否有 idle/check 任务共同决定。"),
        ("句柄、请求与线程池", "uv_handle_t 表示长期资源，uv_req_t 表示一次操作；网络 IO 用各平台的就绪通知机制（epoll/kqueue/IOCP），文件 IO 等无法高效轮询的操作封装成 uv_fs_t 提交到线程池，完成后把结果放回循环，由 JS 回调消费。"),
    ],
    c=("用一次 tick 解释六阶段的来源", r"""const phases = [
  ['timers',          'uv__run_timers：执行到期的 uv_timer_t'],
  ['pending',         'uv__run_pending：处理上轮延后的 IO 回调'],
  ['idle / prepare',  'uv__run_idle / uv__run_prepare：内部钩子'],
  ['poll',            'uv__io_poll：等待就绪事件，可能阻塞'],
  ['check',           'uv__run_check：setImmediate 回调'],
  ['close',           'uv__run_closing_handles：执行 close 回调'],
]
for (const [name, desc] of phases) console.log(name.padEnd(15), desc)

const mapping = [
  ['net / http socket', 'uv_tcp_t / uv__io_poll', '不需要线程池'],
  ['fs.readFile',       'uv_fs_t -> 线程池',      '完成后回调回主线程'],
  ['dns.lookup',        'uv_getaddrinfo_t',       '线程池'],
  ['setTimeout',        'uv_timer_t',             '最小堆按到期时间'],
]
console.log('\nAPI -> libuv 结构')
for (const [api, impl, note] of mapping) console.log(` ${api.padEnd(18)} ${impl.padEnd(24)} ${note}`)""", "timers          uv__run_timers：执行到期的 uv_timer_t\npending         uv__run_pending：处理上轮延后的 IO 回调\nidle / prepare  uv__run_idle / uv__run_prepare：内部钩子\npoll            uv__io_poll：等待就绪事件，可能阻塞\ncheck           uv__run_check：setImmediate 回调\nclose           uv__run_closing_handles：执行 close 回调\n\nAPI -> libuv 结构\n net / http socket   uv_tcp_t / uv__io_poll   不需要线程池\n fs.readFile         uv_fs_t -> 线程池        完成后回调回主线程\n dns.lookup          uv_getaddrinfo_t         线程池\n setTimeout          uv_timer_t               最小堆按到期时间"),
    t=[("源码对照", ["Node 概念", "libuv 结构", "说明"], [
        ["事件循环阶段", "uv_run 各阶段函数", "与第 026 讲一一对应"],
        ["监听套接字", "uv_tcp_t", "引用中的活跃句柄"],
        ["一次读文件", "uv_fs_t", "提交线程池"],
        ["close 回调", "closing_handles", "在途请求结束后执行"],
    ])],
    p="把 Node API 映射到 libuv 结构后，前面的所有现象都能统一解释：进程不退出是因为还有引用中的 uv_handle_t；文件 IO 变慢是线程池排队；setImmediate 在 check 阶段；close 回调单列一阶段是因为要等句柄上的请求全部完成。",
    pf=[
        ("把 libuv 当成线程池", "它主要是事件循环，线程池只是补位", "区分 uv__io_poll 与 threadpool"),
        ("以为所有 IO 都走线程池", "socket 用就绪通知", "按 API 类型分别判断"),
        ("忽略 closing handles 阶段", "无法解释 close 回调的时机", "把它纳入循环图"),
    ],
    q=[
        ("网络 socket 的就绪通知主要由？", ["线程池", "epoll/kqueue/IOCP 等内核机制", "V8 微任务", "DNS"], 1,
         "这是 IO 密集场景能撑住大量连接的原因。"),
        ("uv_run 里唯一可能阻塞等待新事件的是？", ["timers", "poll 阶段", "check 阶段", "close 阶段"], 1,
         "队列为空且没有迫切换阶段的任务时，会在 poll 等待。"),
    ],
    pr=("uv_fs_t 完成后回调在哪个线程执行 JS？", ["线程池工作线程", "回到主线程的 JS 回调", "V8 后台线程", "DNS 线程"], 1,
        "回到主线程的 JS 回调", "线程池只做阻塞操作，结果被放回事件循环由主线程消费。"),
    f=("uv___()  // libuv 事件循环的一轮入口", ["run"], "驱动所有阶段的主函数。",
       "它循环到没有引用中的活跃句柄与请求为止，进程才退出。"),
    e=[
        ("基础：画 uv_run 流程图", "按六个阶段画出 uv_run 一轮，并标出 poll 超时由哪些因素决定。", ["标注最近定时器", "标注是否有 check 任务"], "// timeout = min(nextTimer, hasIdle ? 0 : Infinity)", "能解释超时计算，才算读懂 poll 阶段。"),
        ("进阶：跟踪一次 readFile", "从 fs.readFile 的 JS 封装一路写到 uv_fs_t 提交与回调回主线程，标出每一步所在层。", ["对照 lib/fs.js 与 src/node_file.cc", "标出线程池队列"], "// JS -> binding -> uv_fs_read -> threadpool -> loop", "把调用链画出来，第 029 讲的结论就有了源码落点。"),
    ],
    c4=["uv_run 六阶段与 Node 事件循环一一对应", "socket 走内核就绪通知，文件/DNS 走线程池", "uv_handle_t 长期、uv_req_t 单次，close 单列阶段", "poll 超时由最近定时器与是否有 check/idle 任务决定"],
    sm="循环源码读完，下一讲把视角抬到 V8 Isolate 与嵌入模型。",
)
