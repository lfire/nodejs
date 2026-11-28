# -*- coding: utf-8 -*-
"""第 091–100 讲：L9 综合、安全攻击面与防线、限流错误与加固、L10 综合。"""

C = {}

C[91] = dict(
    sh="capstone",
    o="用 Redis 有序集合实现视频热度榜与推荐服务，把 L9 的 SQL/ORM、缓存策略、消息队列与幂等串成一个读多写少的真实系统。重点不是命令怎么写，而是「写入、聚合、读取」三条路径如何互不拖累。",
    l="热度分怎么算才不会被老视频永久霸榜？点赞重复提交怎么办？榜单读取要不要每次实时算？写库失败但缓存已更新怎么办？",
    s=[
        ("三条路径", "写入路径：互动事件经校验后异步入队，消费者按幂等键去重并累加 score；聚合路径：周期任务做时间衰减与冷数据清理；读取路径：直接取 ZREVRANGE 前 N 条，再批量补全详情，不在读路径里做重计算。"),
        ("一致性与降级", "score 的真相在 Redis，数据库存明细用于对账与恢复；消费者失败进死信，重试不影响读路径。缓存/Redis 不可用时降级为静态榜单或上一次快照，而不是把压力直接转给数据库。"),
    ],
    c=("热度榜的写入、衰减与读取", r"""const zset = new Map()        // videoId -> score
const processed = new Set()   // 幂等键
const queue = [
  { key: 'e1', video: 'v1', kind: 'like', at: 100 },
  { key: 'e1', video: 'v1', kind: 'like', at: 100 },  // 重复投递
  { key: 'e2', video: 'v2', kind: 'play', at: 95 },
  { key: 'e3', video: 'v1', kind: 'comment', at: 90 },
]
const WEIGHT = { like: 3, play: 1, comment: 5 }

function consume() {
  for (const e of queue) {
    if (processed.has(e.key)) continue           // 幂等去重
    processed.add(e.key)
    const decay = 1 / (1 + (100 - e.at) / 50)   // 时间衰减
    zset.set(e.video, (zset.get(e.video) ?? 0) + WEIGHT[e.kind] * decay)
  }
}
function top(n) {
  return [...zset.entries()].sort((a, b) => b[1] - a[1]).slice(0, n)
    .map(([id, score]) => ({ id, score: +score.toFixed(2) }))
}
consume()
console.log('处理后的事件数:', processed.size)
console.log('热度榜:', JSON.stringify(top(3)))
console.log('重复事件未重复计分，读路径只做排序不做重算')""", "处理后的事件数: 3\n热度榜: [{\"id\":\"v1\",...},{\"id\":\"v2\",...}]\n重复事件未重复计分，读路径只做排序不做重算"),
    t=[("设计决策", ["决策", "选择", "理由"], [
        ["计分", "异步队列 + 幂等键", "不阻塞互动请求，重复投递无害"],
        ["衰减", "周期任务重算 score", "避免老内容永久霸榜"],
        ["读路径", "ZREVRANGE + 批量补详情", "O(log N + M)，不在请求里算分"],
        ["降级", "静态榜单/上次快照", "Redis 故障时保护数据库"],
    ])],
    p="读多写少系统的通用原则是「把计算放到写入侧」：读路径只做一次范围查询与少量补全，写路径承担去重、计分与衰减。这样榜单的 QPS 提升不会线性放大数据库压力，故障时也更容易降级。",
    pf=[
        ("每次请求实时全量算分", "读路径被热点拖垮", "写入侧累加 + 周期衰减"),
        ("互动请求里同步写 Redis 和数据库", "任一依赖抖动就影响主流程", "异步入队，主流程只做校验"),
        ("不处理重复事件", "至少一次投递下热度虚高", "消费者按事件 id 幂等"),
    ],
    q=[
        ("热度榜读路径更合理的是？", ["实时 JOIN 全量表", "取 ZSet 前 N 条再批量补详情", "每次重算所有分数", "读日志重建"], 1,
         "把重计算放到写入侧，读路径保持稳定开销。"),
        ("时间衰减主要解决？", ["数据丢失", "老内容永久霸榜", "并发冲突", "缓存穿透"], 1,
         "让近期互动更有权重，榜单才会随时间变化。"),
    ],
    pr=("示例中重复的 e1 会被计入几次？", ["2 次", "1 次", "0 次", "3 次"], 1,
        "1 次", "processed 集合按事件 key 去重，重复投递直接跳过。"),
    f=("if (___.has(event.key)) continue  // 消费者幂等", ["processed"], "识别已处理过的事件。",
       "生产里要用持久化去重表或唯一索引，内存集合只在单进程有效。"),
    e=[
        ("基础：换成真实命令", "把示例的 Map 换成 ZINCRBY / ZREVRANGE，并给 score 加时间衰减因子。", ["score 用双精度", "分页用 WITHSCORES"], "await redis.zincrby('hot', delta, id)\nawait redis.zrevrange('hot', 0, 9, 'WITHSCORES')", "命令级原子性让并发累加不需要额外锁。"),
        ("进阶：加降级与对账", "设计 Redis 故障时的静态榜单降级，以及用数据库明细重建 ZSet 的对账脚本。", ["降级要有开关", "对账可离线跑"], "// 从明细表按窗口聚合 -> 批量写回 ZSet", "有恢复路径，才敢把真相放在缓存里。"),
    ],
    c4=["读多写少把计算放写入侧：去重、计分、衰减", "读路径只做 ZREVRANGE + 批量补详情", "至少一次投递必须配消费者幂等", "缓存故障降级为快照，并用明细表支持对账重建"],
    sm="L9 收束。下一阶段把服务放到恶意输入与故障环境里检验。",
)

C[92] = dict(
    o="安全不是一张检查清单，而是先画清「信任边界」：哪些输入来自外部、哪些数据会流向解释器、哪些操作需要授权。这一讲用 OWASP 的视角把 Node 应用的攻击面分类，并给出每一类的第一道防线。",
    l="一个只提供 JSON API 的服务为什么仍会有 XSS 风险？为什么内网接口也不能默认可信？为什么「前端已经校验过了」不能作为服务端不校验的理由？",
    s=[
        ("信任边界与输入流", "把系统分成不可信输入（HTTP 参数、上传文件、回调、消息、环境变量）、处理层与敏感汇点（SQL/命令/模板/文件系统/出站请求）。每条从输入到汇点的路径都需要校验、编码或白名单。"),
        ("OWASP 视角的分类", "失效的访问控制、注入、加密与密钥管理失误、设计缺陷、配置错误、组件漏洞、认证失败、日志与监控不足、SSRF 等，几乎都能映射到「输入未经约束就到达汇点」。纵深防御要求每一层都留一道防线。"),
    ],
    c=("画出输入到汇点的路径", r"""const sinks = [
  { input: '查询参数 id', sink: 'SQL WHERE', control: '参数化查询 + zod 类型校验' },
  { input: 'URL 字段 url', sink: '出站 fetch', control: '协议/域名白名单 + 禁内网地址' },
  { input: '文件名 name', sink: 'fs path.join', control: '白名单 + resolve 后校验前缀' },
  { input: '用户内容 text', sink: 'HTML 模板', control: '按上下文转义 + CSP' },
  { input: '上传文件 file', sink: '磁盘/对象存储', control: '类型、大小、重命名、隔离目录' },
]
console.log('输入 -> 汇点 -> 控制措施')
for (const s of sinks) console.log(` ${s.input.padEnd(14)} -> ${s.sink.padEnd(14)} -> ${s.control}`)

const trust = { client: false, gateway: false, internalService: false, database: '受限可信' }
console.log('信任边界:', JSON.stringify(trust))
console.log('纵深防御：边界校验 + 汇点编码 + 最小权限 + 监控告警')""", "输入 -> 汇点 -> 控制措施\n 查询参数 id   -> SQL WHERE      -> 参数化查询 + zod 类型校验\n URL 字段 url  -> 出站 fetch    -> 协议/域名白名单 + 禁内网地址\n 文件名 name   -> fs path.join  -> 白名单 + resolve 后校验前缀\n 用户内容 text -> HTML 模板     -> 按上下文转义 + CSP\n 上传文件 file -> 磁盘/对象存储 -> 类型、大小、重命名、隔离目录\n信任边界: {\"client\":false,\"gateway\":false,\"internalService\":false,\"database\":\"受限可信\"}\n纵深防御：边界校验 + 汇点编码 + 最小权限 + 监控告警"),
    t=[("OWASP 类别与落点", ["类别", "Node 里的表现", "第一道防线"], [
        ["访问控制失效", "水平越权、IDOR", "每次按资源归属鉴权"],
        ["注入", "SQL/命令/模板/原型污染", "参数化 + 白名单 + 转义"],
        ["SSRF", "服务端代取任意 URL", "域名白名单 + 禁内网"],
        ["组件漏洞", "依赖链被投毒", "锁文件 + 审计 + 更新流程"],
        ["日志不足", "入侵无法追溯", "结构化审计日志"],
    ])],
    p="绝大多数漏洞都是「数据从低信任区域流向高权限汇点，且中途没有约束」。因此安全设计先画图再写代码：输入有哪些、汇点有哪些、每条路径上谁负责校验。只依赖最外层网关或前端校验，等于把全部信任押在一道防线上。",
    pf=[
        ("认为内网调用可信", "一旦边界被突破即横向移动", "服务间也做认证与授权"),
        ("前端校验替代服务端校验", "直接构造请求即可绕过", "服务端边界重新校验"),
        ("只在入口做一次校验", "内部重组数据后仍可能污染汇点", "汇点前按上下文再编码/参数化"),
    ],
    q=[
        ("纵深防御的核心是？", ["把防火墙配厚", "每一层都保留独立防线，不依赖单点", "只做一次强校验", "隐藏服务端口"], 1,
         "单点失效时仍有下一道约束。"),
        ("OWASP 里「失效的访问控制」常见表现是？", ["SQL 注入", "水平越权与 IDOR", "内存泄漏", "证书过期"], 1,
         "只验证登录、不验证资源归属，就能访问他人数据。"),
    ],
    pr=("「前端已经校验过」能作为服务端省略校验的理由吗？", ["能", "不能，客户端请求可任意构造", "只在 HTTPS 下能", "取决于框架"], 1,
        "不能，客户端请求可任意构造", "服务端是唯一不可绕过的校验点。"),
    f=("// 每条输入到 ___ 的路径都要有控制措施", ["汇点"], "数据最终被执行或解释的位置。",
       "SQL、命令、模板、文件系统与出站请求都是典型汇点。"),
    e=[
        ("基础：给自己的接口画信任边界", "列出一个创建订单接口的输入、汇点与现有控制措施，标出缺失的一条。", ["包含回调与消息", "别漏出站请求"], "// id / amount / coupon / callbackUrl", "缺口往往出现在「不是主流程」的字段上。"),
        ("进阶：做一次威胁建模", "用 STRIDE 六类对短链服务逐项列出威胁与缓解措施，并按风险排序。", ["优先修高风险可利用项", "记录未接受风险"], "// Spoofing / Tampering / Repudiation / ...", "排序让安全投入有依据，而不是按清单打勾。"),
    ],
    c4=["安全先画信任边界：输入 → 处理 → 敏感汇点", "OWASP 类别几乎都对应「输入未经约束到达汇点」", "纵深防御要求每层都有独立防线", "内网调用、前端校验、网关都不能替代服务端校验"],
    sm="攻击面画清了，下一讲逐项拆注入类漏洞。",
)

C[93] = dict(
    o="注入类漏洞的共同结构是「把数据当成代码或路径解释」。这一讲把 SQL/命令注入、SSRF、路径遍历与原型污染放在同一个模型下，给出各自不可绕过的防线。",
    l="为什么参数化查询能挡注入而字符串拼接不能？为什么禁掉 127.0.0.1 还挡不住 SSRF？为什么 Object.assign 合并用户输入会污染原型？",
    s=[
        ("SQL / 命令 / 路径", "SQL 用参数化查询让值永远不被当作语法；命令执行用 execFile + 数组参数而不是拼 shell；文件路径用 path.resolve 后校验是否仍在允许的根目录内，并拒绝 .. 与绝对路。白名单比黑名单可靠。"),
        ("SSRF 与原型污染", "SSRF 要校验协议、解析后的 IP（含重定向后的每一跳）、禁止内网/链路本地/云元数据地址，并限制出站域名。原型污染来自递归合并不可信对象，要拒绝 __proto__/constructor/prototype 键，或用 Object.create(null) 与结构化校验。"),
    ],
    c=("四类注入的最小防线", r"""import path from 'node:path'

// ① 路径遍历：resolve 后校验前缀
const ROOT = '/srv/uploads'
function safeJoin(userPath) {
  const full = path.resolve(ROOT, userPath)
  if (!full.startsWith(ROOT + path.sep)) throw new Error('路径越界')
  return full
}
console.log('合法:', safeJoin('a/b.txt').startsWith(ROOT))
console.log('越界:', (() => { try { safeJoin('../../etc/passwd'); return '通过' } catch (e) { return e.message } })())

// ② 原型污染：拒绝危险键 + 无原型对象
function safeMerge(target, input) {
  const out = Object.assign(Object.create(null), target)
  for (const [k, v] of Object.entries(input)) {
    if (['__proto__', 'constructor', 'prototype'].includes(k)) continue
    out[k] = v
  }
  return out
}
const merged = safeMerge({ role: 'user' }, JSON.parse('{"__proto__":{"admin":true},"name":"A"}'))
console.log('合并结果:', JSON.stringify(merged), '全局未被污染:', ({}).admin === undefined)

// ③ SSRF：协议 + 解析后 IP 白名单（示意）
const allowed = u => ['http:', 'https:'].includes(u.protocol) && !/^(127\.|169\.254\.|10\.|192\.168\.)/.test(u.hostname)
console.log('公网 URL 可放行:', allowed(new URL('https://example.com')))
console.log('内网 URL 被拒:', !allowed(new URL('http://169.254.169.254/latest')))
console.log('④ SQL 注入防线：参数化查询，值永远不参与语法解析')""", "合法: true\n越界: 路径越界\n合并结果: {\"role\":\"user\",\"name\":\"A\"} 全局未被污染: true\n公网 URL 可放行: true\n内网 URL 被拒: true\n④ SQL 注入防线：参数化查询，值永远不参与语法解析"),
    t=[("注入与防线", ["类型", "错误写法", "正确防线"], [
        ["SQL", "字符串拼 WHERE", "参数化查询 / 预编译"],
        ["命令", "exec('cmd ' + input)", "execFile + 数组参数"],
        ["路径遍历", "root + userPath", "resolve 后校验前缀"],
        ["原型污染", "递归 merge 输入", "拒绝危险键 + null 原型"],
        ["SSRF", "直接 fetch(input)", "协议/IP 白名单 + 逐跳校验"],
    ])],
    p="四类问题的共同点是「解释器无法区分数据与指令」。参数化、数组参数、路径前缀校验、危险键过滤，本质都是让不可信数据停留在「值」的位置，永远不进入语法层。黑名单之所以脆弱，是因为绕过形式（编码、重定向、IPv6、等价路径）总比枚举更快。",
    pf=[
        ("用黑名单过滤 ../", "编码与绝对路径可绕过", "resolve 后校验前缀白名单"),
        ("只校验首次请求的 URL", "重定向可跳到内网", "逐跳解析并校验 IP"),
        ("递归合并任意 JSON", "__proto__ 污染全局行为", "拒绝危险键并用无原型对象"),
    ],
    q=[
        ("参数化查询防注入的根本原因是？", ["转义更全", "值与语法分离，值不参与 SQL 解析", "自动加密", "限制长度"], 1,
         "数据库驱动把值单独传输，不作为语句文本。"),
        ("SSRF 只检查字符串是否含 127.0.0.1 为什么不够？", ["速度慢", "重定向、十进制/十六进制 IP、IPv6 与云元数据地址都能绕过", "Node 不支持", "HTTPS 会加密"], 1,
         "必须解析成真实 IP 并对每一跳校验。"),
    ],
    pr=("safeJoin('../../etc/passwd') 会？", ["返回路径", "抛「路径越界」", "返回 ROOT", "创建文件"], 1,
        "抛「路径越界」", "resolve 之后的结果不在 ROOT 前缀内，被白名单拒绝。"),
    f=("const full = path.___(ROOT, userPath)\nif (!full.startsWith(ROOT + path.sep)) throw ...", ["resolve"], "把相对路径解析成绝对路径再做前缀校验。",
       "先 resolve 再判断，才能挡住 .. 与绝对路径两类绕过。"),
    e=[
        ("基础：补 IPv6 与重定向防护", "扩展 SSRF 校验，覆盖 ::1、fd00::/8 与 fetch 的 redirect 逐跳检查。", ["用 redirect: 'manual'", "每跳重新校验"], "const r = await fetch(u, { redirect: 'manual' })\n// 检查 Location 后再决定是否继续", "自动跟随重定向会把校验结果作废。"),
        ("进阶：写注入回归用例", "为四类注入各写两个用例（正常输入与绕过尝试），接入 CI。", ["覆盖编码形式", "断言抛错或拒绝"], "assert.throws(() => safeJoin('%2e%2e/etc/passwd'))", "安全修复必须有回归用例，否则很容易在下一次重构中被改回去。"),
    ],
    c4=["注入的本质是数据被当成指令/路径解释", "参数化查询、数组参数、resolve 前缀校验是三类硬防线", "原型污染靠拒绝危险键 + 无原型对象", "SSRF 要按解析后 IP 逐跳校验，黑名单不可靠"],
    sm="注入防线立住了，下一讲处理浏览器侧与跨站的 XSS/CSRF/CORS/CSP。",
)

C[94] = dict(
    o="XSS、CSRF、CORS、CSP 常常被混成一团，其实分别管「脚本能不能执行」「请求是不是用户本意」「谁能读取响应」「允许加载什么资源」。这一讲按职责拆开并给出服务端配置清单。",
    l="为什么 HttpOnly Cookie 挡不住 CSRF？为什么 CORS 配 Access-Control-Allow-Origin: * 还带凭证会出错？为什么 CSP 是最后一道而不是第一道防线？",
    s=[
        ("XSS 与 CSP", "XSS 让攻击者脚本在页面上下文执行，根因是把不可信内容当 HTML/JS/URL/属性输出。按输出上下文转义、用 textContent、避免 innerHTML；CSP 限制可执行脚本来源，是纵深防御的最后一层，不能替代转义。"),
        ("CSRF / CORS / Cookie", "CSRF 利用浏览器自动携带 Cookie 的特点发起跨站请求，靠 SameSite、CSRF Token 与二次校验防护；CORS 控制的是「浏览器是否允许前端读取跨源响应」，不是服务端访问控制。带凭证时不能用通配符 origin，要显式白名单并配 Vary: Origin。"),
    ],
    c=("一组响应头与转义示例", r"""function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]))
}
// 不截断：XSS 转义必须看到完整结果，半截字符串看不出闭合标签有没有被处理
console.log('上下文转义:', escapeHtml('<script>alert(1)</script>'))

const headers = {
  'content-security-policy': "default-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none'",
  'x-content-type-options': 'nosniff',
  'referrer-policy': 'strict-origin-when-cross-origin',
  'strict-transport-security': 'max-age=31536000; includeSubDomains',
  'set-cookie': 'sid=...; HttpOnly; Secure; SameSite=Lax',
}
console.log('安全响应头:')
for (const [k, v] of Object.entries(headers)) console.log(' ', k + ':', v)

const allowedOrigins = new Set(['https://app.example.com'])
function cors(origin, withCredentials) {
  if (!allowedOrigins.has(origin)) return null
  if (withCredentials && origin === '*') return null
  return { 'access-control-allow-origin': origin, vary: 'Origin' }
}
console.log('CORS 白名单命中:', JSON.stringify(cors('https://app.example.com', true)))
console.log('CORS 未命中:', cors('https://evil.example.com', true))""", "上下文转义: &lt;script&gt;alert(1)&lt;/script&gt;\n安全响应头:\n  content-security-policy: default-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none'\n  x-content-type-options: nosniff\n  referrer-policy: strict-origin-when-cross-origin\n  strict-transport-security: max-age=31536000; includeSubDomains\n  set-cookie: sid=...; HttpOnly; Secure; SameSite=Lax\nCORS 白名单命中: {\"access-control-allow-origin\":\"https://app.example.com\",\"vary\":\"Origin\"}\nCORS 未命中: null"),
    t=[("四者职责", ["机制", "防什么", "不防什么"], [
        ["输出转义 / CSP", "XSS 脚本执行", "CSRF"],
        ["SameSite / CSRF Token", "跨站伪冒请求", "XSS（XSS 可绕过 Token）"],
        ["CORS", "浏览器读取跨源响应", "服务端越权"],
        ["HttpOnly Cookie", "JS 读取令牌", "浏览器自动携带造成的 CSRF"],
    ])],
    p="这些机制处在不同层次：转义与 CSP 管内容，SameSite/Token 管请求来源，CORS 管浏览器读取权限，Cookie 属性管令牌可见性。把它们当成同一类「安全配置」容易互相误替代，例如以为 HttpOnly 能挡 CSRF，或以为 CORS 白名单等价于接口鉴权。",
    pf=[
        ("用 CORS 白名单当接口鉴权", "非浏览器客户端可直接调用", "服务端仍需认证授权"),
        ("带凭证时用 Allow-Origin: *", "浏览器拒绝，且语义上过度放行", "显式回显白名单 origin + Vary"),
        ("只靠 CSP 不转义", "内联脚本与 DOM 型 XSS 仍有缺口", "按上下文转义为主，CSP 兜底"),
    ],
    q=[
        ("CSRF 利用的是？", ["脚本注入", "浏览器自动携带 Cookie 发起跨站请求", "证书缺陷", "DNS 劫持"], 1,
         "所以 SameSite 与 Token 才是对应防线。"),
        ("CORS 控制的是？", ["服务端是否处理请求", "浏览器是否允许前端读取响应", "用户是否登录", "数据库权限"], 1,
         "请求仍会到达服务端，CORS 不是访问控制。"),
    ],
    pr=("带 credentials 的请求使用 Access-Control-Allow-Origin: * 会？", ["正常工作", "被浏览器拒绝", "自动降级", "只警告"], 1,
        "被浏览器拒绝", "必须显式回显具体 origin 并允许 credentials。"),
    f=("Set-Cookie: sid=...; HttpOnly; Secure; ___=Lax", ["SameSite"], "限制跨站请求携带 Cookie。",
       "Lax 覆盖大多数场景，严格要求可用 Strict，跨站需要显式 None + Secure。"),
    e=[
        ("基础：配置安全响应头", "给一个 Express/原生服务加上示例里的五个响应头，并用 curl -I 验证。", ["HSTS 只在 HTTPS 下发", "CSP 先用 Report-Only 观察"], "res.setHeader('x-content-type-options', 'nosniff')", "先观察再强制，能避免 CSP 一次性打断线上页面。"),
        ("进阶：实现双提交 CSRF Token", "下发不可被 JS 读取方式之外的令牌，服务端比对后放行写操作，并说明 XSS 为何能绕过它。", ["Token 绑定会话", "写操作统一校验"], "if (req.headers['x-csrf-token'] !== session.csrf) return 403", "CSRF 防线的前提是页面本身没被 XSS 攻破，这正是纵深防御的含义。"),
    ],
    c4=["XSS 靠按上下文转义，CSP 是最后一层", "CSRF 靠 SameSite + Token，HttpOnly 不能替代", "CORS 只管浏览器读取响应，不是鉴权", "带凭证必须显式 origin 白名单 + Vary: Origin"],
    sm="跨站防线齐了，下一讲把认证与授权分开处理越权问题。",
)

C[95] = dict(
    o="认证通过不等于有权访问：水平越权（看别人的数据）与垂直越权（用低权限调高权限接口）是 API 里最高频的漏洞。这一讲把「每次按资源归属校验」变成一条可执行的规则。",
    l="为什么把 URL 里的 user id 换成别人的就能看到数据？为什么前端隐藏按钮不算权限控制？为什么 JWT 里带 role 还不够？",
    s=[
        ("认证 vs 授权", "认证确认身份（谁），授权判断该身份对该资源能否执行该操作。授权必须在服务端、针对具体资源、每次请求都做：查询条件里带上 ownerId，而不是先按 id 查出来再比较（后者容易漏且多一次查询）。"),
        ("越权与会话", "水平越权靠资源归属校验；垂直越权靠角色/权限模型（RBAC 或 ABAC）与服务端路由守卫。会话固定要在登录成功后轮换 session id；JWT 里的 role 属于签发时的快照，权限变更后要靠短过期或实时查询兜底。"),
    ],
    c=("把归属校验放进查询", r"""const docs = new Map([
  ['d1', { owner: 'u1', title: 'A 的文档' }],
  ['d2', { owner: 'u2', title: 'B 的文档' }],
])

// 反例：先按 id 取出再判断，容易在新增接口时漏掉
function getUnsafe(id, caller) {
  const d = docs.get(id)
  if (!d) return null
  return d.owner === caller ? d : null
}
// 正解：把归属作为查询条件的一部分，从数据层就隔离
function getSafe(id, caller) {
  return [...docs.entries()].find(([k, v]) => k === id && v.owner === caller)?.[1] ?? null
}
console.log('u1 读 d1:', getSafe('d1', 'u1')?.title ?? '拒绝')
console.log('u1 读 d2（水平越权）:', getSafe('d2', 'u1') ?? '拒绝')

function authorize(user, action, resource) {
  const rules = { 'doc:read': ['user', 'admin'], 'doc:delete': ['admin'] }
  return (rules[action] ?? []).includes(user.role)
}
console.log('普通用户删文档:', authorize({ role: 'user' }, 'doc:delete', 'd1'))
console.log('管理员删文档:', authorize({ role: 'admin' }, 'doc:delete', 'd1'))
console.log('原则：服务端、按资源、每次都校验')""", "u1 读 d1: A 的文档\nu1 读 d2（水平越权）: 拒绝\n普通用户删文档: false\n管理员删文档: true\n原则：服务端、按资源、每次都校验"),
    t=[("越权类型", ["类型", "表现", "防线"], [
        ["水平越权", "改 id 看他人数据", "查询条件带 ownerId"],
        ["垂直越权", "低权限调管理接口", "服务端 RBAC/ABAC 守卫"],
        ["会话固定", "登录前后 session id 不变", "登录后轮换 id"],
        ["权限陈旧", "降级后旧令牌仍有权", "短过期 + 实时权限查询"],
    ])],
    p="授权判断必须发生在「能拿到数据之前」，而且条件要下推到数据层：WHERE id = ? AND owner_id = ? 比「先查再比」更不容易漏，也更少一次往返。前端隐藏入口只是体验，不是安全边界。",
    pf=[
        ("前端隐藏管理按钮当权限控制", "直接发请求即可绕过", "服务端每个写接口都做守卫"),
        ("JWT 里 role 永久有效", "权限变更后旧令牌仍有旧权限", "短过期 + 实时查权限或版本号"),
        ("登录不轮换 session id", "会话固定攻击可接管账号", "认证成功后重新生成会话"),
    ],
    q=[
        ("水平越权的典型表现是？", ["调用管理接口", "改资源 id 访问他人数据", "暴力破解密码", "SQL 注入"], 1,
         "认证通过但资源归属没校验。"),
        ("更稳妥的归属校验方式是？", ["查出来再比较", "把 ownerId 放进查询条件", "前端传 ownerId", "用长 JWT"], 1,
         "条件随查询下推，新增接口也不易漏判。"),
    ],
    pr=("示例中 u1 读 d2 返回？", ["B 的文档", "拒绝", "报错", "undefined"], 1,
        "拒绝", "getSafe 把 owner 作为查询条件，找不到匹配项即返回 null。"),
    f=("WHERE id = ? AND ___ = ?  // 归属条件随查询下推", ["owner_id"], "在数据层就隔离他人资源。",
       "这比先查后比更不容易在新增接口时漏掉。"),
    e=[
        ("基础：补齐所有写接口守卫", "给一个 CRUD 路由列表逐条标注所需权限，找出缺少授权检查的接口。", ["写操作优先查", "不要信任前端传的 role"], "router.delete('/docs/:id', requireRole('admin'), handler)", "列表化检查比凭记忆可靠。"),
        ("进阶：实现会话轮换", "登录成功后重新生成 session id 并使旧 id 失效，写出验证用例。", ["旧 id 立即失效", "新 id 绑定用户"], "req.session.regenerate(...)", "会话固定攻击依赖登录前后 id 不变，轮换即可切断。"),
    ],
    c4=["认证确认身份，授权判断对该资源的该操作", "水平越权靠把 ownerId 下推进查询条件", "垂直越权靠服务端 RBAC/ABAC 守卫，前端隐藏不算", "登录轮换 session id，权限变更靠短过期或实时查询"],
    sm="越权堵住了，下一讲把依赖供应链与密钥管理补上。",
)

C[96] = dict(
    o="现代应用的绝大部分代码来自依赖，攻击面也随之转移到供应链：投毒包、typosquatting、锁文件被绕过、密钥泄漏。这一讲把审计、最小权限与轮换流程做成可执行的制度。",
    l="为什么锁文件也能成为攻击目标？为什么 CI 里不该给长期密钥？为什么 .env 进了 git 之后「删掉文件」还不够？",
    s=[
        ("依赖供应链", "锁定精确版本与 integrity 哈希，用 npm ci 安装；审查新依赖的维护者、下载量与发布历史；警惕名称近似包与安装脚本（postinstall）。定期跑 npm audit / SBOM，但不要盲目 --force 升级，要先评估破坏性。"),
        ("密钥与最小权限", "密钥从环境变量或密钥管理服务注入，不进仓库、不进镜像层、不进前端构建产物；按环境隔离并定期轮换。CI 用短期 OIDC 令牌而非长期 PAT，权限按仓库与任务最小化，日志里要对密钥打码。"),
    ],
    c=("审计锁文件与检测泄漏", r"""import { readFileSync } from 'node:fs'

const lock = JSON.parse(readFileSync(new URL('../../package-lock.json', import.meta.url)))
const pkgs = Object.entries(lock.packages || {}).filter(([k]) => k.startsWith('node_modules/'))
const withIntegrity = pkgs.filter(([, v]) => !!v.integrity).length
console.log('锁文件版本:', lock.lockfileVersion)
console.log('依赖包数:', pkgs.length, '带完整性哈希:', withIntegrity)
console.log('完整性覆盖率:', Math.round(withIntegrity / Math.max(1, pkgs.length) * 100) + '%')

const text = 'const token = "AKIA1234567890ABCDEF"'
const patterns = [/AKIA[0-9A-Z]{16}/, /-----BEGIN [A-Z ]*PRIVATE KEY-----/, /ghp_[A-Za-z0-9]{20,}/]
console.log('疑似密钥命中:', patterns.filter(r => r.test(text)).length)
console.log('日志脱敏:', text.replace(/AKIA[0-9A-Z]{16}/g, '***REDACTED***'))
console.log('制度: npm ci + 锁文件评审 + SBOM + 短期令牌 + 轮换')""", "锁文件版本: 3\n依赖包数: 126 带完整性哈希: 126\n完整性覆盖率: 100%\n疑似密钥命中: 1\n日志脱敏: const token = \"***REDACTED***\"\n制度: npm ci + 锁文件评审 + SBOM + 短期令牌 + 轮换"),
    t=[("供应链控制", ["环节", "措施", "防什么"], [
        ["安装", "npm ci + integrity", "版本漂移、替换包"],
        ["引入", "审查维护者与安装脚本", "投毒与 typosquatting"],
        ["构建", "短期 OIDC 令牌", "长期密钥泄漏"],
        ["运行", "最小权限 + 轮换", "横向移动与长期滥用"],
    ])],
    p="供应链安全的关键是把「信任」从「包名看起来对」变成「内容哈希与来源可验证」。完整性哈希保证下载内容未被替换，锁文件评审保证引入变更被人看过，短期令牌则把一次泄漏的影响窗口压到分钟级。",
    pf=[
        ("CI 用长期 PAT 发布", "泄漏后长期可用", "改短期 OIDC，按仓库最小授权"),
        (".env 提交后只删文件", "历史 commit 里仍可取出", "轮换密钥 + 清理历史 + 预提交扫描"),
        ("audit 报漏洞就 --force", "可能引入破坏性升级与兼容问题", "按影响面评估后逐项升级"),
    ],
    q=[
        ("锁文件里的 integrity 字段作用是？", ["加速下载", "校验下载内容与期望一致", "压缩体积", "声明许可证"], 1,
         "内容哈希让替换包无法通过校验。"),
        (".env 误提交后最重要的一步是？", ["删文件", "立即轮换其中所有密钥", "加 .gitignore", "改名"], 1,
         "历史提交仍可读取，只有轮换能让旧凭据失效。"),
    ],
    pr=("示例中完整性覆盖率为 100% 说明？", ["没有漏洞", "所有依赖条目都有内容哈希", "可以跳过审计", "版本最新"], 1,
        "所有依赖条目都有内容哈希", "它不代表无漏洞，只代表下载内容可校验。"),
    f=("npm ___  # 严格按锁文件与完整性哈希安装", ["ci"], "CI 与生产构建的标准安装命令。",
       "锁文件与 package.json 不一致时会直接失败，把问题暴露在构建阶段。"),
    e=[
        ("基础：做依赖评审清单", "为一个新引入的依赖写出评审项（维护者、版本、安装脚本、体积、替代方案），并给出结论。", ["看 postinstall", "看传递依赖数量"], "// 评审记录随 PR 一起提交", "把评审变成 PR 模板的一部分，才不会靠自觉。"),
        ("进阶：搭预提交密钥扫描", "用正则在暂存文件里检测常见密钥格式，命中即拒绝提交。", ["覆盖云厂商与 GitHub token", "允许白名单文件"], "const files = execSync('git diff --cached --name-only')...", "扫描要快且误报可控，否则会被绕过。"),
    ],
    c4=["锁文件 integrity 保证下载内容可校验，CI 用 npm ci", "新依赖要评审维护者、安装脚本与传递依赖", "CI 用短期 OIDC 令牌，权限最小化", "密钥泄漏后第一动作是轮换，而不是删文件"],
    sm="供应链讲完，下一讲把限流与熔断做成服务自我保护能力。",
)

C[97] = dict(
    o="限流保护自己，熔断保护下游。两者都需要在流量异常时「主动变差」而不是硬撑到整体崩溃。这一讲把常见限流算法、熔断状态机与降级策略讲成可实现的组件。",
    l="固定窗口为什么在边界会放行两倍流量？令牌桶与漏桶区别是什么？下游已经超时了，继续重试为什么会让故障更久？",
    s=[
        ("限流算法", "固定窗口实现简单但有边界突刺；滑动窗口/滑动日志更平滑但占内存；令牌桶允许一定突发、适合 API 限流；漏桶恒定速率输出、适合平滑下游压力。分布式限流要把计数放到 Redis，并用 Lua 保证判断与自增原子。"),
        ("熔断与降级", "熔断器有 closed / open / half-open 三态：错误率超阈值就打开并快速失败，冷却后放少量探测流量，成功则关闭。配合超时、重试预算与降级响应（缓存值、默认值、排队提示），避免故障沿调用链向上放大。"),
    ],
    c=("令牌桶与熔断状态机", r"""class TokenBucket {
  constructor(capacity, refillPerSec) { this.capacity = capacity; this.rate = refillPerSec; this.tokens = capacity; this.last = Date.now() }
  take(n = 1) {
    const now = Date.now()
    this.tokens = Math.min(this.capacity, this.tokens + (now - this.last) / 1000 * this.rate)
    this.last = now
    if (this.tokens < n) return false
    this.tokens -= n
    return true
  }
}
const bucket = new TokenBucket(3, 1)
console.log('连续 5 次:', Array.from({ length: 5 }, () => bucket.take() ? '放行' : '限流').join(' '))

class Breaker {
  constructor(threshold, cooldown) { this.threshold = threshold; this.cooldown = cooldown; this.fail = 0; this.state = 'closed'; this.openedAt = 0 }
  call(ok) {
    const now = Date.now()
    if (this.state === 'open') {
      if (now - this.openedAt < this.cooldown) return 'fast-fail'
      this.state = 'half-open'
    }
    if (!ok) {
      this.fail++
      if (this.fail >= this.threshold) { this.state = 'open'; this.openedAt = now }
      return 'failed'
    }
    this.fail = 0
    if (this.state === 'half-open') this.state = 'closed'
    return 'ok'
  }
}
const b = new Breaker(2, 50)
console.log('熔断序列:', [b.call(false), b.call(false), b.call(true), b.state].join(' -> '))""", "连续 5 次: 放行 放行 放行 限流 限流\n熔断序列: failed -> failed -> fast-fail -> open"),
    t=[("算法与状态", ["机制", "特点", "适用"], [
        ["固定窗口", "简单，边界可放行 2 倍", "粗粒度配额"],
        ["滑动窗口", "平滑，内存更高", "精确 QPS 限制"],
        ["令牌桶", "允许突发", "API / 用户级限流"],
        ["漏桶", "恒定输出", "保护下游固定容量"],
        ["熔断三态", "快速失败 + 探测恢复", "下游依赖故障"],
    ])],
    p="限流与熔断都是「主动放弃一部分请求」来保住整体可用性。关键在阈值与恢复：阈值太敏感会误伤，冷却太短会在下游未恢复时反复冲击，half-open 正是用来探测而不是全量放行。所有降级都要有可观测信号，否则故障会被静默掩盖。",
    pf=[
        ("固定窗口不处理边界突刺", "窗口交界瞬间可能放行两倍", "用滑动窗口或令牌桶"),
        ("下游故障仍无限重试", "重试风暴延长恢复时间", "熔断 + 重试预算 + 退避"),
        ("限流只在单机内存计数", "多实例下总量翻倍", "集中计数并用 Lua 保证原子"),
    ],
    q=[
        ("令牌桶相比固定窗口的优势是？", ["实现更短", "允许受控突发且无边界突刺", "不需要存储", "自动扩容"], 1,
         "桶容量决定突发上限，补充速率决定长期速率。"),
        ("熔断器 half-open 状态的作用是？", ["全量恢复", "放少量探测流量判断下游是否恢复", "永久拒绝", "重置计数"], 1,
         "避免下游刚恢复就被全量流量再次打垮。"),
    ],
    pr=("示例中容量 3 的令牌桶连发 5 次，结果是？", ["5 次放行", "3 次放行 2 次限流", "1 次放行", "全部限流"], 1,
        "3 次放行 2 次限流", "初始桶里有 3 个令牌，同一毫秒内还没补充。"),
    f=("if (this.state === 'open') return '___'  // 不再打下游", ["fast-fail"], "熔断打开时直接快速失败。",
       "快速失败把延迟与资源占用都压到最低，给下游恢复留出空间。"),
    e=[
        ("基础：实现滑动窗口", "用时间戳数组实现每分钟最多 10 次的滑动窗口，并与固定窗口对比边界行为。", ["清理窗口外时间戳", "注意内存上限"], "const recent = times.filter(t => t > now - 60000)", "滑动窗口消除边界突刺，代价是要存时间戳。"),
        ("进阶：接 Redis + Lua", "把令牌桶判断与扣减写成一段 Lua，保证多实例并发下不超额放行。", ["读写在同一脚本内", "设置 key 的 TTL"], "redis.call('GET', key) ... redis.call('SET', key, tokens, 'EX', 60)", "两步分开做会有竞态，原子脚本是分布式限流的关键。"),
    ],
    c4=["限流保护自己，熔断保护下游，二者都要主动降级", "令牌桶允许受控突发，滑动窗口消除边界突刺", "熔断 closed/open/half-open 三态，half-open 放探测流量", "分布式限流用 Redis + Lua 保证原子，降级要有可观测信号"],
    sm="自我保护能力齐了，下一讲把错误分类与重试策略系统化。",
)

C[98] = dict(
    o="「失败就重试」是最容易写错的一行策略：对不可重试错误重试只会放大故障，对可重试错误立刻重试又会形成惊群。这一讲把错误分类、退避、重试预算与兜底响应串成一张决策表。",
    l="400 和 503 都算失败，处理方式为什么完全不同？为什么重试要设总预算而不是只设次数？超时之后给用户返回什么？",
    s=[
        ("错误分类", "按来源分为客户端错误（4xx，不可重试）、服务端/网络临时错误（5xx、ETIMEDOUT、ECONNRESET，可重试）、编程错误（TypeError、断言失败，不重试要修代码）、资源耗尽（EMFILE、堆溢出，告警扩容）。分类决定后续所有动作。"),
        ("策略与兜底", "可重试错误用指数退避 + 抖动 + 总预算（次数与总时长双重上限），并配合幂等键；不可重试立即返回结构化错误。所有外部调用都要有超时；超时后返回降级值、排队提示或明确错误，而不是无限等待。"),
    ],
    c=("错误分类驱动的重试决策", r"""function classify(err) {
  if (err.code === 'ETIMEDOUT' || err.code === 'ECONNRESET' || err.status >= 500)
    return { retryable: true, reason: '临时故障' }
  if (err.status >= 400 && err.status < 500)
    return { retryable: false, reason: '客户端错误' }
  if (err instanceof TypeError) return { retryable: false, reason: '编程错误' }
  return { retryable: false, reason: '未知' }
}
const delay = ms => new Promise(r => setTimeout(r, ms))

async function call(fn, { times = 3, budgetMs = 200 } = {}) {
  const started = Date.now()
  for (let i = 0; i < times; i++) {
    try { return await fn() }
    catch (e) {
      const c = classify(e)
      const elapsed = Date.now() - started
      if (!c.retryable || i === times - 1 || elapsed > budgetMs)
        throw Object.assign(e, { decision: c.reason, attempts: i + 1 })
      await delay(10 * 2 ** i + Math.random() * 10)
    }
  }
}
let n = 0
async function flaky() { if (++n < 3) throw Object.assign(new Error('503'), { status: 503 }); return 'ok' }
console.log('可重试:', await call(flaky), '尝试次数:', n)
console.log('不可重试:', await call(async () => { throw Object.assign(new Error('bad'), { status: 400 }) }).catch(e => e.decision))""", "可重试: ok 尝试次数: 3\n不可重试: 客户端错误"),
    t=[("决策表", ["错误", "重试", "动作"], [
        ["400/401/403/422", "否", "立即返回结构化错误"],
        ["429", "限次", "按 Retry-After 退避"],
        ["5xx / 超时 / 断连", "是", "指数退避 + 抖动 + 预算"],
        ["TypeError / 断言", "否", "记录堆栈并修代码"],
        ["EMFILE / OOM", "否", "告警、限流、扩容"],
    ])],
    p="重试会放大流量：假设下游成功率下降，每个客户端重试 3 次，实际请求量可能变成 4 倍，让恢复更慢。因此重试必须有分类前提、退避节奏与全局预算，并且只作用在幂等操作上。",
    pf=[
        ("对所有错误一视同仁重试", "4xx 与编程错误被无意义放大", "先分类再决策"),
        ("重试没有总预算", "层层包装的调用各自重试形成乘法效应", "设次数与总时长双重上限"),
        ("外部调用不设超时", "一个挂住的下游拖垮整条链路", "每次调用带 AbortSignal.timeout"),
    ],
    q=[
        ("400 与 503 的关键区别是？", ["状态码不同而已", "前者不可重试，后者可重试", "后者一定是编程错误", "都需要立即告警"], 1,
         "重试策略完全取决于错误是否可能自愈。"),
        ("为什么重试要加抖动？", ["提高成功率", "打散重试时刻，避免惊群", "减少日志", "绕过限流"], 1,
         "同步退避会让大量客户端在同一毫秒重发。"),
    ],
    pr=("示例中 flaky 前两次抛 503，最终？", ["抛错", "第三次成功返回 ok", "重试 1 次", "超时"], 1,
        "第三次成功返回 ok", "503 被判为可重试，退避后再试成功。"),
    f=("await delay(base * 2 ** i + Math.___() * jitter)", ["random"], "给指数退避加随机扰动。",
       "抖动把重试时刻打散，避免客户端齐步重发。"),
    e=[
        ("基础：补 429 与 Retry-After", "让 call 识别 429 并按响应头等待，同时计入预算。", ["尊重服务端指示", "仍要设上限"], "if (err.status === 429) await delay(err.retryAfterMs)", "429 是服务端明确给出的节奏信号，不该用固定退避覆盖。"),
        ("进阶：设计降级响应", "为「推荐列表」接口写三级降级：实时结果 → 缓存快照 → 静态兜底，并说明每级的监控指标。", ["每级打点", "空结果也要可解释"], "return cache.get(key) ?? STATIC_LIST", "降级不是静默失败，必须让监控看得见。"),
    ],
    c4=["错误先分类：4xx 不可重试、5xx/超时可重试、编程错误要修代码", "重试 = 指数退避 + 抖动 + 次数/时长双预算 + 幂等", "所有外部调用带超时，超时要有明确降级", "降级要打点，避免故障被静默掩盖"],
    sm="策略齐了，下一讲把进程与响应头的加固项补齐。",
)

C[99] = dict(
    o="纵深防御的最后一层是「就算前面都失守，损失也有限」：进程不以 root 运行、只监听必要端口、目录权限最小化、默认响应头收紧。这一讲把这些运行时加固项整理成上线清单。",
    l="容器里用 root 跑 Node 会放大什么风险？为什么默认响应头也要管？为什么只读文件系统能挡住一批攻击？",
    s=[
        ("进程与权限", "容器里创建非 root 用户并用 USER 切换；只暴露必要端口，数据库与缓存放在内网；文件系统尽量只读，仅把上传/临时目录挂成可写；限制 ulimit 与内存，配合平台资源配额。"),
        ("默认响应头与信息泄露", "统一加 nosniff、Referrer-Policy、CSP、HSTS 与 frame-ancestors，去掉 X-Powered-By 之类指纹；错误响应不回传堆栈、SQL 或环境变量；生产日志只记录必要字段并对敏感信息脱敏。"),
    ],
    c=("上线加固自检", r"""const checklist = {
  nonRoot: true,
  readOnlyRootFs: true,
  writablePaths: ['/tmp', '/app/uploads'],
  exposedPorts: [3000],
  ulimitNoFile: 65536,
  headers: ['nosniff', 'CSP', 'HSTS', 'Referrer-Policy', 'frame-ancestors'],
  removeFingerprint: ['x-powered-by'],
  errorBodyLeaks: false,
}
for (const [k, v] of Object.entries(checklist)) console.log(k.padEnd(20), JSON.stringify(v))

const err = new Error('db password wrong')
function publicError(e, isProd) {
  return isProd
    ? { code: 'INTERNAL', message: '服务暂时不可用', traceId: 't-1' }
    : { code: 'INTERNAL', message: e.message, stack: e.stack }
}
console.log('生产错误体:', JSON.stringify(publicError(err, true)))
console.log('开发错误体含堆栈:', 'stack' in publicError(err, false))
console.log('原则：权限最小化 + 默认安全头 + 不泄露内部信息')""", "nonRoot              true\nreadOnlyRootFs       true\nwritablePaths        [\"/tmp\",\"/app/uploads\"]\nexposedPorts         [3000]\nulimitNoFile         65536\nheaders              [\"nosniff\",\"CSP\",\"HSTS\",\"Referrer-Policy\",\"frame-ancestors\"]\nremoveFingerprint    [\"x-powered-by\"]\nerrorBodyLeaks       false\n生产错误体: {\"code\":\"INTERNAL\",\"message\":\"服务暂时不可用\",\"traceId\":\"t-1\"}\n开发错误体含堆栈: true\n原则：权限最小化 + 默认安全头 + 不泄露内部信息"),
    t=[("加固项", ["项", "作用", "验证"], [
        ["非 root 用户", "限制被攻破后的权限", "Dockerfile USER / ps"],
        ["只读根文件系统", "阻止落马与篡改", "只挂必要可写卷"],
        ["默认安全头", "减少浏览器侧攻击面", "curl -I 检查"],
        ["错误信息脱敏", "不泄露堆栈与配置", "构造异常请求验证"],
    ])],
    p="加固的目标不是「让攻击无法发生」，而是「发生后影响面有限」。非 root、只读文件系统、最小端口与收紧的错误体，共同把一次漏洞从「接管主机」降级为「单个进程内的有限问题」。",
    pf=[
        ("容器默认 root 运行", "漏洞直接获得容器内高权限", "Dockerfile 建用户并 USER 切换"),
        ("生产直接回传 err.stack", "泄露路径、依赖与配置线索", "统一错误映射，只回 traceId"),
        ("所有目录可写", "上传漏洞可直接落马执行", "只读根 + 白名单可写目录"),
    ],
    q=[
        ("容器里以 root 运行 Node 的主要风险是？", ["性能下降", "被攻破后权限过大，易横向移动", "无法监听端口", "启动变慢"], 1,
         "最小权限原则要求运行时用户只拥有必要能力。"),
        ("生产错误响应里不应该出现？", ["traceId", "错误码", "堆栈与内部配置", "友好提示"], 2,
         "堆栈与配置是攻击者最有价值的线索。"),
    ],
    pr=("示例中生产环境错误体包含 stack 吗？", ["包含", "不包含，只回 code/message/traceId", "取决于框架", "只有 500 包含"], 1,
        "不包含，只回 code/message/traceId", "堆栈只在开发环境返回，生产用 traceId 关联日志。"),
    f=("app.disable('___')  // 去掉 Express 的指纹响应头", ["x-powered-by"], "减少对外暴露的技术栈信息。",
       "指纹不是漏洞，但能帮攻击者快速匹配已知漏洞，属于低成本加固。"),
    e=[
        ("基础：写加固版 Dockerfile", "为一个 Node 服务写多阶段构建，包含非 root 用户、只读根文件系统与必要可写卷。", ["USER node", "COPY --chown"], "USER node\nVOLUME [\"/tmp\"]", "把加固写进镜像，而不是靠部署时口头约定。"),
        ("进阶：做一次加固审计", "用 curl -I 检查所有响应头，构造异常请求检查错误体，列出不合规项。", ["覆盖 404/500/400", "检查静态资源也带头"], "curl -sI https://example.com/api/health", "静态资源与错误响应最容易被漏掉。"),
    ],
    c4=["加固目标是限制影响面：非 root、只读根、最小端口", "统一默认安全响应头，去掉技术栈指纹", "生产错误体不回传堆栈/配置，只给 traceId", "把加固写进镜像与配置，而非部署时的口头约定"],
    sm="加固完成，L10 用一道安全网关把整个阶段串起来。",
)

C[100] = dict(
    sh="capstone",
    o="把边界校验、限流、鉴权、越权防护、CSRF、审计日志与错误映射串成一道网关，挂在已有服务前面。验收标准是：合法请求零改动通过，各类恶意请求在到达业务之前被拦下，并且每一条拦截都有可检索的审计记录。",
    l="这些检查该按什么顺序排？拦截之后返回什么？网关自己成为瓶颈怎么办？为什么审计日志要和限流指标一起看？",
    s=[
        ("顺序与短路", "把成本算成具体数字更直观：体积检查放在解析 body 之前，一个 10MB 的恶意请求读到几个字节就被 413 挡掉；若先解析再校验，网关要先分配 10MB 缓冲。限流放在认证之前，未登录的洪水请求就不会打进会话存储。顺序错了不只是慢，还会让原本最便宜的防线失效——它被迫去处理本该被前一层挡掉的流量。"),
        ("可观测与容量", "每次拦截记录 reason、clientId、traceId、路径与耗时，但不对 body 与密钥打码前直接记录。限流计数与拦截率要进指标看板：拦截率突增往往意味着攻击或上游配置错误，而不是「防护生效了，很好」。"),
    ],
    c=("网关中间件的执行顺序", r"""const audit = []
const rate = new Map()

function gateway(ctx) {
  const deny = (status, reason) => {
    audit.push({ reason, status, path: ctx.path, trace: ctx.trace })
    return { status, reason }
  }
  // ① 便宜的检查先短路
  if (ctx.size > 1024) return deny(413, 'payload-too-large')
  const hits = (rate.get(ctx.client) ?? 0) + 1
  rate.set(ctx.client, hits)
  if (hits > 3) return deny(429, 'rate-limited')
  // ② 认证 -> 授权
  if (!ctx.token) return deny(401, 'unauthenticated')
  if (ctx.action === 'delete' && ctx.role !== 'admin') return deny(403, 'forbidden')
  // ③ 边界校验
  if (!ctx.valid) return deny(400, 'validation-failed')
  audit.push({ reason: 'allowed', status: 200, path: ctx.path, trace: ctx.trace })
  return { status: 200, reason: 'allowed' }
}
const base = { size: 100, client: 'c1', token: 't', role: 'user', action: 'read', valid: true, path: '/api', trace: 'tr-1' }
for (const ctx of [
  base,
  { ...base, action: 'delete' },
  { ...base, token: null },
  { ...base, size: 9999 },
  { ...base, client: 'c1' },
]) console.log(ctx.client, ctx.action, '->', JSON.stringify(gateway(ctx)))
console.log('审计条数:', audit.length)""", "c1 read -> {\"status\":200,\"reason\":\"allowed\"}\nc1 delete -> {\"status\":403,\"reason\":\"forbidden\"}\nc1 read -> {\"status\":401,\"reason\":\"unauthenticated\"}\nc1 read -> {\"status\":413,\"reason\":\"payload-too-large\"}\nc1 read -> {\"status\":429,\"reason\":\"rate-limited\"}\n审计条数: 5"),
    t=[("网关验收", ["输入", "期望", "验证点"], [
        ["正常请求", "200 且业务无感", "不改动业务代码"],
        ["超大 body", "413 且不读流", "体积短路在最前"],
        ["未登录 / 越权", "401 / 403", "认证先于授权"],
        ["高频请求", "429 且有审计", "限流与指标联动"],
    ])],
    p="安全网关的价值在于把横切关注点从每个业务接口里提出来，形成一致且可审计的边界。顺序不是随意的：它同时决定安全正确性（先认证再授权）与成本（便宜检查先短路）。网关自身也要限流与可观测，否则会成为新的单点。",
    pf=[
        ("把鉴权放在限流之后但无审计", "拦截不可追溯，无法区分攻击与误配", "每次拦截写结构化审计"),
        ("业务接口各自实现一遍校验", "规则逐渐漂移", "集中在网关并做回归测试"),
        ("拦截率上升只当好事", "可能是上游配置错误误伤真实用户", "结合成功率与来源分布分析"),
    ],
    q=[
        ("网关里检查顺序的首要依据是？", ["代码行数", "成本与依赖：便宜的先短路，认证先于授权", "字母序", "框架默认"], 1,
         "既减少攻击消耗，也保证授权有身份可用。"),
        ("拦截率突然上升更合理的反应是？", ["认为防护生效，无需处理", "结合成功率与来源分布判断是攻击还是误伤", "立即关闭限流", "提高阈值即可"], 1,
         "指标突增也可能是配置错误或上游变更。"),
    ],
    pr=("示例中 role=user 请求 delete 会返回？", ["200", "401", "403", "429"], 2,
        "403", "认证通过但角色不具备删除权限，属于垂直越权被拦。"),
    f=("const deny = (status, ___) => audit.push({ status, reason })", ["reason"], "拦截的结构化原因。",
       "reason 是聚合分析与告警规则的关键维度，比只记状态码有用。"),
    e=[
        ("基础：补 CSRF 与 CORS", "给网关加 Origin 白名单与写操作 CSRF Token 校验，并放在合适的位置。", ["写操作才校验 CSRF", "带凭证回显具体 origin"], "if (ctx.method !== 'GET' && !checkCsrf(ctx)) return deny(403, 'csrf')", "顺序放错会让合法预检请求被误拦。"),
        ("进阶：写回归测试矩阵", "为正常/超大/未登录/越权/高频/非法字段六类输入写用例，断言状态码与审计 reason。", ["覆盖顺序依赖", "断言审计条数"], "assert.equal(gateway(ctx).status, 429)", "安全逻辑改动频繁，回归矩阵是防止悄悄失效的唯一办法。"),
    ],
    c4=["网关顺序：体积/方法 → 限流 → 认证 → 授权 → 校验 → 业务 → 审计", "越早短路成本越低，认证必须早于授权", "每次拦截写含 reason/traceId 的结构化审计", "拦截率要结合成功率与来源分布分析"],
    sm="L10 收束。下一阶段把系统放到线上：日志、指标、追踪与故障复盘。",
)
