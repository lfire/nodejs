# -*- coding: utf-8 -*-
"""第 081–090 讲：实时通信、L8 综合、SQL/ORM/Mongo/Redis、消息与一致性。"""

C = {}

C[81] = dict(
    o="实时推送有三种常见形态：WebSocket 双向全双工、SSE 单向服务端推送、长轮询兼容兜底。这一讲按「方向、协议、断线成本」给出选型，并把心跳、重连与跨实例广播这几件工程事讲透。",
    l="聊天室需要双向，用 SSE 行不行？只要进度条为什么 WebSocket 太重？多台实例部署时，连在 A 机器的用户怎么收到 B 机器产生的消息？",
    s=[
        ("三种方案", "WebSocket 基于一次 HTTP Upgrade 建立长连接，双向、低延迟，但要自己处理心跳、重连与连接状态；SSE 基于普通 HTTP 与 text/event-stream，单向、自动重连、天然穿透代理，适合进度与通知；长轮询兼容最好但延迟与开销最高。"),
        ("连接生命周期", "服务端要维护连接注册表、用心跳检测半开连接、在 close 时清理；客户端要指数退避重连并避免惊群。多实例部署时连接是分散的，必须靠 Redis Pub/Sub 或消息总线做跨实例广播，并给消息带 id 以便去重。"),
    ],
    c=("用原生 HTTP 实现 SSE 推送", r"""import http from 'node:http'

const server = http.createServer((req, res) => {
  if (req.url !== '/events') { res.writeHead(404); return res.end() }
  res.writeHead(200, {
    'content-type': 'text/event-stream',
    'cache-control': 'no-cache, no-transform',
    connection: 'keep-alive',
  })
  let i = 0
  const timer = setInterval(() => {
    res.write(`id: ${++i}\nevent: tick\ndata: ${JSON.stringify({ at: i })}\n\n`)
  }, 20)
  req.on('close', () => { clearInterval(timer); console.log('客户端断开，已清理') })
})
await new Promise(r => server.listen(0, '127.0.0.1', r))
const url = `http://127.0.0.1:${server.address().port}/events`

const controller = new AbortController()
const resp = await fetch(url, { signal: controller.signal })
const reader = resp.body.getReader()
const decoder = new TextDecoder()
let text = ''
for (let k = 0; k < 3; k++) {
  const { value } = await reader.read()
  text += decoder.decode(value, { stream: true })
}
controller.abort()
server.close()
console.log('收到事件片段:', text.trim().split('\n').slice(0, 3).join(' | '))
console.log('SSE 自带 Last-Event-ID 续传，WebSocket 需要自己实现心跳与重连')""", "收到事件片段: id: 1 | event: tick | data: {\"at\":1}\nSSE 自带 Last-Event-ID 续传，WebSocket 需要自己实现心跳与重连\n客户端断开，已清理"),
    t=[("推送方案选型", ["方案", "方向", "适合", "成本"], [
        ["WebSocket", "双向", "聊天、协同、游戏", "心跳、重连、粘性/广播"],
        ["SSE", "服务端→客户端", "进度、通知、日志流", "单向，代理配置"],
        ["长轮询", "近似双向", "兼容旧环境", "延迟高、请求多"],
        ["Webhook", "服务端→服务端", "集成回调", "需重试与签名"],
    ])],
    p="实时能力的难点不在建立连接，而在「连接不是永远可靠」：NAT 超时、代理断连、移动网络切换都会造成半开连接。心跳用于发现，退避重连用于恢复，消息 id 用于去重，跨实例广播用于让状态不依赖某台机器。",
    pf=[
        ("不清理 close 事件的定时器", "每个断开连接都留下一个活跃句柄", "close 里 clearInterval 并移除注册表"),
        ("心跳只由客户端发", "半开连接服务端无法感知", "双向 ping/pong 或服务端主动探测"),
        ("多实例直接内存广播", "只有同实例用户能收到", "接 Redis Pub/Sub 或消息总线"),
    ],
    q=[
        ("只需服务端向浏览器推进度，更合适的是？", ["WebSocket", "SSE", "长轮询", "轮询数据库"], 1,
         "SSE 单向、自动重连、基于普通 HTTP，成本最低。"),
        ("多实例部署下实时消息需要？", ["粘性会话即可", "跨实例广播（如 Redis Pub/Sub）", "更大内存", "HTTP/2"], 1,
         "连接分散在不同进程，内存广播无法跨进程。"),
    ],
    pr=("示例中客户端 abort 后服务端会？", ["继续推送", "触发 close 清理定时器", "报错退出", "重连"], 1,
        "触发 close 清理定时器", "req.on('close') 是 SSE 释放资源的标准位置。"),
    f=("req.on('___', () => clearInterval(timer))  // SSE 释放资源", ["close"], "客户端断开时触发。",
       "与 WebSocket 的 close 事件对应，都是连接生命周期的收尾点。"),
    e=[
        ("基础：实现 Last-Event-ID 续传", "让 SSE 在重连时从上次 id 继续推送，而不是从头开始。", ["读 Last-Event-ID 请求头", "从存储补发"], "const last = Number(req.headers['last-event-id'] || 0)", "续传能力是 SSE 相比手写 WebSocket 的现成优势之一。"),
        ("进阶：加心跳与退避重连", "给 WebSocket 客户端加指数退避重连与心跳超时检测，服务端加 pong 超时剔除。", ["退避加抖动", "超时未 pong 则 terminate"], "ws.on('pong', () => alive = true)\nif (!alive) return ws.terminate()", "心跳与退避一起做，才能避免重连风暴与僵尸连接。"),
    ],
    c4=["WebSocket 双向、SSE 单向自动重连、长轮询是兼容兜底", "连接要注册表 + 心跳 + close 清理 + 退避重连", "多实例靠 Redis Pub/Sub 等做跨实例广播", "消息带 id 以便去重与断点续传"],
    sm="实时能力补齐，L8 用一个生产级短链服务收束。",
)

C[82] = dict(
    sh="capstone",
    o="把原生 HTTP、路由、校验、鉴权、存储、缓存与限流拼成一个短链服务。这个项目的价值在于「每个决策都有约束」：短码如何生成、重定向用 301 还是 302、缓存怎么失效、被刷流量怎么办。",
    l="短码冲突怎么办？301 会被浏览器永久缓存，统计还准吗？热点短链要不要缓存？如何防止有人拿它当开放重定向？",
    s=[
        ("核心链路", "创建接口接收 URL 并做协议/域名白名单校验，生成唯一短码（Base62 + 唯一索引兜底）后入库；访问接口查缓存→查库→写回缓存→302 重定向并异步记一次点击。301 适合永久不变的场景，但要统计点击就应优先 302。"),
        ("工程约束", "创建接口加鉴权与限流；短码作唯一索引防并发冲突；点击计数用异步队列而不是阻塞重定向；缓存设置 TTL 并支持删除时主动失效；日志带 traceId 便于追链路。"),
    ],
    c=("短链服务核心链路", r"""import { createHash } from 'node:crypto'

const store = new Map()        // 真实项目里换成带唯一索引的数据库
const cache = new Map()        // 真实项目里换成 Redis
const clicks = []
const ALPHABET = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'

function base62(n) {
  let s = ''
  do { s = ALPHABET[n % 62] + s; n = Math.floor(n / 62) } while (n > 0)
  return s
}
function codeFor(url) {
  const h = createHash('sha256').update(url).digest()
  return base62(h.readUInt32BE(0)).padStart(6, '0').slice(0, 6)
}
function validate(url) {
  let u
  try { u = new URL(url) } catch { throw new Error('非法 URL') }
  if (!['http:', 'https:'].includes(u.protocol)) throw new Error('协议不允许')
  return u.toString()
}
function create(url) {
  const safe = validate(url)
  let code = codeFor(safe), i = 0
  while (store.has(code)) code = codeFor(safe + '#' + ++i)   // 冲突线性探测
  store.set(code, safe)
  return code
}
function resolve(code) {
  let target = cache.get(code)
  if (!target) { target = store.get(code); if (target) cache.set(code, target) }
  if (target) clicks.push({ code, at: 1 })                  // 异步记点击
  return target
}
const code = create('https://example.com/a?b=1')
console.log('短码:', code)
console.log('缓存未命中后解析:', resolve(code))
console.log('缓存命中:', cache.has(code))
console.log('404 场景:', resolve('nope') ?? 'not found')
console.log('点击记录数:', clicks.length)""", "短码: <6 位 Base62 字符串，每次运行不同>\n缓存未命中后解析: https://example.com/a?b=1\n缓存命中: true\n404 场景: not found\n点击记录数: 1"),
    t=[("设计决策", ["决策", "选择", "理由"], [
        ["重定向", "302 而非 301", "保留点击统计与后续改目标的能力"],
        ["短码", "哈希 + 唯一索引 + 冲突探测", "并发下不重复"],
        ["URL 校验", "协议白名单", "防开放重定向与 javascript: 协议"],
        ["计数", "异步队列", "不阻塞重定向路径"],
    ])],
    p="短链服务是「读多写少 + 热点集中」的典型：缓存命中率决定吞吐，唯一索引决定正确性，异步计数决定响应延迟。把同步链路压到最短（查缓存 → 重定向），把统计、审计等副作用异步化，是这类系统的通用套路。",
    pf=[
        ("用 301 做需要统计的重定向", "浏览器永久缓存，后续点击不到服务端", "改 302 并设缓存策略"),
        ("不做 URL 协议白名单", "开放重定向与 javascript: 风险", "只放行 http/https 并校验域名"),
        ("在重定向路径里同步写统计库", "数据库抖动直接拖慢跳转", "异步队列 + 批量落库"),
    ],
    q=[
        ("短链需要统计点击时优先用？", ["301", "302", "307", "308"], 1,
         "301 会被浏览器长期缓存，服务端收不到后续请求。"),
        ("短码并发冲突最终要靠什么兜底？", ["更长哈希", "数据库唯一索引", "加锁整个服务", "随机数"], 1,
         "应用层探测只能降低概率，唯一索引才是正确性的最后防线。"),
    ],
    pr=("示例中第二次 resolve(code) 会？", ["查库", "命中缓存", "返回 404", "重新生成短码"], 1,
        "命中缓存", "首次解析已把目标写进 cache。"),
    f=("if (!['http:', '___:'].includes(u.protocol)) throw new Error('协议不允许')", ["https"], "协议白名单只允许常见 Web 协议。",
       "放行 javascript:/data: 会直接造成开放重定向与 XSS 风险。"),
    e=[
        ("基础：补鉴权与限流", "给创建接口加令牌校验与每分钟 10 次的限流，说明为什么只读的重定向路径不该被同一限流挡住。", ["按接口分开限流", "限流键用 clientId"], "if (rate.exceeded(clientId)) return res.status(429).end()", "读写路径的容量与风险不同，策略要分开。"),
        ("进阶：接 Redis 与异步计数", "把 cache 换成 Redis、clicks 换成队列，并设计缓存失效与批量落库。", ["删除短链时主动 del", "计数批量写"], "await redis.set(code, target, { EX: 3600 })\nqueue.push({ code, at: Date.now() })", "缓存一致性与异步副作用是这个项目最后两道坎。"),
    ],
    c4=["短链 = 读多写少 + 热点集中，同步路径越短越好", "302 保留统计能力，301 只用于永久不变目标", "短码靠哈希 + 唯一索引兜底并发冲突", "URL 白名单防开放重定向，计数走异步队列"],
    sm="L8 收束。从这里开始进入数据层：SQL、ORM、文档库、Redis 与消息中间件。",
)

C[83] = dict(
    o="关系型数据库的核心不是会写 SELECT，而是理解索引、事务边界与连接池。这一讲把「为什么这个接口慢」「为什么并发下出现超卖」「为什么连接数会耗尽」归因到这三件事上。",
    l="加了索引就一定会快吗？事务应该包住网络请求吗？为什么每个请求开一个连接会把数据库拖垮？",
    s=[
        ("索引与查询", "索引让查找从全表扫描变成有序结构定位，但组合索引受最左前缀约束，函数/隐式转换会让索引失效。用 EXPLAIN 看真实执行计划，关注扫描行数与是否回表；写多读少的表上过多索引反而拖慢写入。"),
        ("事务与连接池", "事务边界应尽量短：只包住必须原子的一组数据库操作，不要把 HTTP 调用、文件 IO 放进事务里。连接池复用物理连接，大小要与数据库承载能力匹配；用完必须释放（finally 或 withConnection），否则连接泄漏。"),
    ],
    c=("用事务与连接池的思路写伪代码", r"""// 用最小模型演示「短事务 + 必定释放连接」的结构
class Pool {
  constructor(n) { this.free = Array.from({ length: n }, (_, i) => ({ id: i })); this.used = 0 }
  async acquire() {
    if (!this.free.length) throw new Error('连接池耗尽')
    this.used++
    return this.free.pop()
  }
  release(c) { this.free.push(c); this.used-- }
}
async function withConnection(pool, fn) {
  const conn = await pool.acquire()
  try { return await fn(conn) } finally { pool.release(conn) }
}
const pool = new Pool(2)
const rows = new Map([['sku-1', 10]])

async function placeOrder(sku, qty) {
  return withConnection(pool, async (conn) => {
    // BEGIN -> 读取与扣减 -> COMMIT，边界内不调用任何外部服务
    const stock = rows.get(sku)
    if (stock < qty) throw new Error('库存不足')
    rows.set(sku, stock - qty)
    console.log('连接', conn.id, '事务提交，剩余', rows.get(sku))
    return { ok: true }
  })
}
await Promise.all([placeOrder('sku-1', 3), placeOrder('sku-1', 2)])
console.log('最终库存:', rows.get('sku-1'), '在途连接:', pool.used)""", "连接 1 事务提交，剩余 7\n连接 0 事务提交，剩余 5\n最终库存: 5 在途连接: 0"),
    t=[("常见问题归因", ["现象", "常见根因", "排查"], [
        ["接口偶发很慢", "缺索引/索引失效、锁等待", "EXPLAIN + 慢查询日志"],
        ["超卖/重复", "事务边界或隔离级别不对", "行锁 + 唯一约束"],
        ["连接耗尽", "未释放连接、池过大", "finally 释放、监控池水位"],
        ["写入变慢", "索引过多、长事务", "删冗余索引、缩短事务"],
    ])],
    p="连接池把昂贵的连接建立成本摊薄，但它也把「连接」变成了需要显式归还的资源。事务则是数据库提供的原子与隔离边界——边界越长，持锁时间越久，并发冲突概率越高。所以数据库层的性能问题，常常是应用层的边界设计问题。",
    pf=[
        ("事务里调用第三方 HTTP", "外部延迟变成数据库持锁时间", "把外部调用移出事务"),
        ("每个请求新建连接", "握手开销与连接数打满", "用连接池并复用"),
        ("catch 里忘记释放连接", "连接泄漏最终耗尽池", "finally 统一归还"),
    ],
    q=[
        ("组合索引 (a, b) 上只按 b 查询，通常？", ["仍能高效命中", "无法利用最左前缀，可能全表扫描", "自动重建索引", "报错"], 1,
         "最左前缀原则决定组合索引的可用范围。"),
        ("事务边界应该？", ["越长越安全", "只包含必须原子的数据库操作", "包住整个请求", "由 ORM 自动决定"], 1,
         "边界越短，持锁与冲突越少。"),
    ],
    pr=("示例中两个并发下单后，在途连接数是？", ["2", "1", "0", "不确定"], 2,
        "0", "withConnection 的 finally 保证每次都归还连接。"),
    f=("try { return await fn(conn) } ___ { pool.release(conn) }", ["finally"], "无论成功失败都归还连接。",
       "把归还放在 finally 是连接池使用的铁律。"),
    e=[
        ("基础：画事务边界", "给「创建订单 + 扣库存 + 发通知」标注哪些该在事务内、哪些该在事务后，并说明理由。", ["通知是外部副作用", "失败补偿策略"], "// 事务内：insert order + update stock\n// 事务后：队列发通知", "把外部 IO 放进事务，等于让数据库为网络延迟买单。"),
        ("进阶：设计幂等下单", "用唯一索引 + 事务实现幂等键去重，模拟并发重复请求只产生一条订单。", ["唯一索引兜底", "冲突时返回首次结果"], "CREATE UNIQUE INDEX ON orders(idempotency_key)", "应用层判断挡不住并发，唯一约束才是最后防线。"),
    ],
    c4=["索引用 EXPLAIN 验证，注意最左前缀与失效写法", "事务只包含必须原子的数据库操作，不包外部 IO", "连接必须 finally 归还，池大小按数据库承载设置", "并发正确性靠唯一约束与行锁，不靠应用层判断"],
    sm="关系型基础打好了，下一讲比较三种 ORM 的抽象代价与迁移管理。",
)

C[84] = dict(
    o="ORM 把表映射成对象，换来开发效率，也带来查询不可见、N+1 与迁移管理的问题。这一讲把 Prisma、TypeORM、Sequelize 的取舍讲清，并给出「什么时候该写原生 SQL」的判据。",
    l="为什么一个列表接口会发出上百条 SQL？为什么生成的迁移在灰度发布时会出事？为什么类型很漂亮的 ORM 有时反而更难调优？",
    s=[
        ("三种取向", "Prisma 用独立 schema 生成客户端，类型强、迁移工具完善，但查询能力受其 API 约束；TypeORM 贴近传统 ORM/ActiveRecord，装饰器与实体直观，灵活但容易写出隐式查询；Sequelize 历史悠久、生态成熟，类型体验相对弱。"),
        ("抽象代价与迁移", "关联加载稍不注意就变成 N+1；要显式声明 include/select 并查看生成的 SQL。迁移必须可前后兼容：加列先允许空、分两次发布（先加字段再启用读写）、避免破坏性重命名，让新旧版本能同时运行。"),
    ],
    c=("识别并修复 N+1 的思路", r"""// 用内存数据模拟 ORM 的两种加载策略
const users = [{ id: 1 }, { id: 2 }, { id: 3 }]
const orders = [{ userId: 1 }, { userId: 1 }, { userId: 2 }]
let queries = 0

// 反例：逐条查（N+1）
for (const u of users) { queries++; u.orders = orders.filter(o => o.userId === u.id) }
console.log('N+1 查询次数:', queries)

// 正解：一次取出后用 Map 分组
queries = 1
const grouped = new Map()
for (const o of orders) {
  if (!grouped.has(o.userId)) grouped.set(o.userId, [])
  grouped.get(o.userId).push(o)
}
const result = users.map(u => ({ ...u, orders: grouped.get(u.id) ?? [] }))
console.log('批量查询次数:', queries, '结果数:', result.length)
console.log('迁移原则：加可空列 -> 双写 -> 回填 -> 切读 -> 收紧约束')""", "N+1 查询次数: 3\n批量查询次数: 1 结果数: 3\n迁移原则：加可空列 -> 双写 -> 回填 -> 切读 -> 收紧约束"),
    t=[("ORM 取舍", ["维度", "收益", "代价"], [
        ["类型安全", "编译期约束字段", "生成步骤与 schema 同步成本"],
        ["关联加载", "少写 JOIN", "隐式 N+1"],
        ["迁移", "版本化变更", "需考虑灰度期新旧共存"],
        ["复杂查询", "可回退原生 SQL", "抽象泄漏"],
    ])],
    p="ORM 是「把关系模型翻译成对象模型」的折中：常见 CRUD 很省事，但复杂报表、窗口函数、批量更新往往超出它的表达力。判断是否该写原生 SQL，看的是查询复杂度与是否需要精确控制执行计划，而不是对工具的偏好。",
    pf=[
        ("默认加载全部关联", "N+1 与过量字段", "显式 select/include"),
        ("迁移里直接重命名列", "灰度期新旧版本同时运行会崩", "分阶段：加列→双写→切读→删旧列"),
        ("从不看生成的 SQL", "性能问题无从定位", "开启查询日志并抽查"),
    ],
    q=[
        ("N+1 查询的典型成因是？", ["索引缺失", "逐条加载关联数据", "连接池太小", "事务过长"], 1,
         "列表每条记录再发一次查询，总数随记录数增长。"),
        ("灰度发布期间迁移的正确做法是？", ["一次性重命名", "分阶段兼容，让新旧版本能同时运行", "停机变更", "忽略迁移"], 1,
         "滚动发布时新旧实例会同时访问同一张表。"),
    ],
    pr=("示例中批量方案的查询次数是？", ["3", "1", "0", "4"], 1,
        "1", "一次取出全部关联后按 userId 在内存分组。"),
    f=("// 避免 N+1：先批量取，再用 ___ 分组", ["Map"], "把关联数据按外键聚成映射。",
       "它把 N 次查询压成一次，是 ORM 调优里最常用的一招。"),
    e=[
        ("基础：抽查生成的 SQL", "开启 ORM 查询日志，找出一个列表接口实际发出的语句数，并改成显式关联加载。", ["对比改前后", "注意分页与关联组合"], "logging: ['query']", "能看到 SQL，才谈得上调优。"),
        ("进阶：设计一次兼容迁移", "为「用户表新增 phone 字段」写出四步迁移与回滚方案，说明每步新旧版本是否可用。", ["先加可空列", "双写与回填分开"], "-- 1 ALTER TABLE ADD COLUMN phone NULL\n-- 2 应用双写\n-- 3 回填历史数据", "迁移顺序决定灰度期能不能不停机。"),
    ],
    c4=["ORM 换效率，代价是查询不可见与迁移复杂度", "Prisma 类型强、TypeORM 灵活、Sequelize 生态老", "显式 select/include 防 N+1，开启查询日志抽查", "灰度期迁移要分阶段兼容，复杂查询回退原生 SQL"],
    sm="关系型讲完，下一讲看文档建模与 Mongoose 的取舍。",
)

C[85] = dict(
    o="MongoDB 用文档把一次读取需要的数据尽量放在一起，但「嵌入还是引用」不是偏好题，而是由读写比例、数据增长与一致性边界决定的。这一讲把建模决策讲成可判断的条件。",
    l="为什么把评论全嵌进文章文档会出问题？为什么 Mongoose 的中间件方便却容易藏查询？为什么唯一索引要在上线前建好？",
    s=[
        ("嵌入与引用", "嵌入适合「一起读、不独立增长、总量有界」的数据（如配置、地址）；引用适合「会无限增长、需独立查询、多方共享」的数据（如评论、订单）。文档有 16MB 上限，无限数组是典型反模式。"),
        ("索引与 Mongoose", "按查询模式建索引，用 explain() 看是否 COLLSCAN；唯一索引要在写入前建立，否则脏数据先进去就建不上。Mongoose 的 schema 与中间件提供校验与钩子，但隐式查询与 populate 容易制造 N+1，要显式控制。"),
    ],
    c=("用内存文档对比两种建模", r"""// 方案 A：评论嵌入（读快，但会无限增长）
const postA = { _id: 'p1', title: 'Node 入门', comments: [] }
for (let i = 0; i < 5; i++) postA.comments.push({ id: i, text: 'c' + i })
console.log('嵌入读取一次拿到:', postA.comments.length, '条评论')

// 方案 B：评论独立集合 + 按 postId 查询（可分页、可无限增长）
const comments = Array.from({ length: 5 }, (_, i) => ({ postId: 'p1', id: i, text: 'c' + i }))
const page1 = comments.filter(c => c.postId === 'p1').slice(0, 2)
console.log('引用分页:', page1.length, '条')
console.log('索引建议: 评论集合建 { postId: 1, createdAt: -1 }')

// 唯一约束要在写入前建立
const users = new Set(['a@x.com'])
function insert(email) {
  if (users.has(email)) throw new Error('E11000 duplicate key')
  users.add(email)
}
console.log('重复写入:', (() => { try { insert('a@x.com'); return '成功' } catch (e) { return e.code || 'E11000' } })())""", "嵌入读取一次拿到: 5 条评论\n引用分页: 2 条\n索引建议: 评论集合建 { postId: 1, createdAt: -1 }\n重复写入: E11000"),
    t=[("建模判据", ["条件", "倾向", "原因"], [
        ["一起读、总量有界", "嵌入", "一次 IO 拿全"],
        ["无限增长/需分页", "引用", "避免文档膨胀与 16MB 上限"],
        ["多方共享、独立更新", "引用", "避免多处副本不一致"],
        ["高频写同一文档", "拆分", "减少文档级锁竞争"],
    ])],
    p="文档模型的优化目标是「让一次业务读取尽量少跨集合」，但代价是写入放大与一致性边界变模糊。判断标准始终是读写模式：读多且数据有界就嵌，写多或会无限增长就拆，并用索引保证拆分后的查询不退化成全表扫描。",
    pf=[
        ("把评论/日志无限嵌进数组", "文档膨胀、超过 16MB 上限", "拆成独立集合并分页"),
        ("上线后才补唯一索引", "已有重复数据导致建索引失败", "写入前建索引并做数据清洗"),
        ("populate 不加约束", "隐式 N+1 与过量字段", "显式投影与批量查询"),
    ],
    q=[
        ("评论这类会持续增长的数据更适合？", ["嵌入主文档", "独立集合 + 引用", "存进数组并不分页", "存到内存"], 1,
         "独立集合才能分页、限流与独立索引。"),
        ("唯一索引应该在什么时候建立？", ["出现重复数据之后", "开放写入之前", "每次写入时", "不需要"], 1,
         "已有脏数据会让唯一索引创建失败。"),
    ],
    pr=("示例中方案 B 的 page1 有？", ["5 条", "2 条", "0 条", "全部"], 1,
        "2 条", "slice(0, 2) 只取第一页，这正是引用模型支持分页的体现。"),
    f=("db.comments.createIndex({ ___: 1, createdAt: -1 })", ["postId"], "按查询条件与排序方向建复合索引。",
       "索引字段顺序要与实际查询的过滤与排序一致。"),
    e=[
        ("基础：给查询建索引", "为「按 postId 分页取最新评论」设计索引并用 explain 验证不是 COLLSCAN。", ["注意排序方向", "用 limit 分页"], "db.comments.find({ postId: 'p1' }).sort({ createdAt: -1 }).limit(20).explain()", "执行计划比「感觉上应该走索引」可靠。"),
        ("进阶：改造无限数组", "把一个嵌入评论数组的文章文档拆成两个集合，写出迁移步骤与一致性考虑。", ["先双写再切读", "处理历史数据"], "// 1 新建 comments 集合\n// 2 回填 + 双写\n// 3 切读并移除嵌入数组", "迁移期间要允许两种结构共存。"),
    ],
    c4=["嵌入 vs 引用由读写模式、增长性与一致性边界决定", "无限增长的数据必须拆集合并分页，文档有 16MB 上限", "索引按查询模式建，用 explain 验证", "唯一索引要在写入前建，populate 要防隐式 N+1"],
    sm="文档库讲完，下一讲用 Redis 处理计数、排行与去重。",
)

C[86] = dict(
    o="Redis 常被当成「更快的 Map」，但它的价值在数据结构：String、Hash、List、Set、Sorted Set 各自对应一类问题。这一讲按场景选型，并说明原子性与过期策略为什么决定正确性。",
    l="热度榜该用 List 还是 ZSet？去重/签到用什么？为什么计数器要用 INCR 而不是「读出来加一再写回」？",
    s=[
        ("数据结构选型", "String 做计数与分布式锁基础值；Hash 存对象字段（用户资料）；List 做简单队列与最新列表；Set 做去重与集合运算；Sorted Set 按 score 排序，天然适合排行榜与延迟队列。选错结构往往会导致业务层自己做低效排序。"),
        ("原子性与过期", "INCR、HINCRBY、ZINCRBY、SET NX EX 都是原子操作，避免读改写竞态；所有键都要设 TTL 并打散过期时间，防止同时失效造成缓存雪崩。大 key 与无界集合会让单次操作变慢，需要拆分。"),
    ],
    c=("用内存结构模拟 Redis 语义", r"""// 模拟原子计数、去重集合与有序集合排行榜
class MiniRedis {
  constructor() { this.kv = new Map(); this.sets = new Map(); this.zsets = new Map() }
  incr(k, by = 1) { const v = (this.kv.get(k) ?? 0) + by; this.kv.set(k, v); return v } // 原子
  sadd(k, v) {
    if (!this.sets.has(k)) this.sets.set(k, new Set())
    const before = this.sets.get(k).size
    this.sets.get(k).add(v)
    return this.sets.get(k).size - before          // 1 表示新增，0 表示重复
  }
  zincrby(k, by, member) {
    if (!this.zsets.has(k)) this.zsets.set(k, new Map())
    const m = this.zsets.get(k)
    m.set(member, (m.get(member) ?? 0) + by)
  }
  top(k, n = 3) {
    return [...this.zsets.get(k).entries()].sort((a, b) => b[1] - a[1]).slice(0, n)
  }
}
const r = new MiniRedis()
console.log('计数:', r.incr('views'), r.incr('views'))
console.log('去重:', r.sadd('seen:u1', 'v1'), r.sadd('seen:u1', 'v1'))
for (const [v, s] of [['a', 3], ['b', 9], ['c', 5], ['a', 4]]) r.zincrby('hot', s, v)
console.log('热度榜:', JSON.stringify(r.top('hot')))
console.log('真实命令: INCR / SADD / ZINCRBY / ZREVRANGE / EXPIRE')""", "计数: 1 2\n去重: 1 0\n热度榜: [[\"b\",9],[\"a\",7],[\"c\",5]]\n真实命令: INCR / SADD / ZINCRBY / ZREVRANGE / EXPIRE"),
    t=[("结构选型", ["场景", "结构", "命令"], [
        ["计数/限流", "String", "INCR / EXPIRE"],
        ["对象字段", "Hash", "HSET / HGETALL"],
        ["去重/签到", "Set / Bitmap", "SADD / SETBIT"],
        ["排行榜/延迟队列", "Sorted Set", "ZINCRBY / ZRANGEBYSCORE"],
        ["简单队列", "List / Stream", "LPUSH / BRPOP / XADD"],
    ])],
    p="Redis 单线程执行命令，因此单条命令具备原子性；但「读 + 改 + 写」三步组合在并发下仍会丢失更新，需要用 INCR 或 Lua 脚本把逻辑合并成一次执行。TTL 则是内存有界的前提，所有缓存键都要有明确生命周期。",
    pf=[
        ("GET 后加一再 SET 做计数", "并发下丢失更新", "用 INCR/HINCRBY"),
        ("缓存键不设 TTL", "内存单调增长", "设过期并打散"),
        ("把大对象塞进单个 String", "大 key 阻塞与网络放大", "拆 Hash 或分片"),
    ],
    q=[
        ("排行榜最适合？", ["List", "Sorted Set", "String", "Hash"], 1,
         "按 score 排序与范围查询都是 ZSet 的原生能力。"),
        ("为什么 INCR 比读改写安全？", ["更快", "单条命令原子执行，不会被并发交错", "占用更少内存", "自动持久化"], 1,
         "原子性来自 Redis 单线程执行命令的模型。"),
    ],
    pr=("示例中 r.sadd('seen:u1','v1') 第二次返回？", ["1", "0", "2", "报错"], 1,
        "0", "成员已存在，Set 不新增，返回新增数量为 0。"),
    f=("await redis.___('views')  // 原子自增，避免读改写竞态", ["incr"], "把计数逻辑压进一条原子命令。",
       "并发场景下，GET + 加一 + SET 会互相覆盖。"),
    e=[
        ("基础：实现滑动窗口限流", "用 Sorted Set 存时间戳，去掉窗口外的成员后按数量判断是否放行。", ["score 用时间戳", "ZREMRANGEBYSCORE 清理"], "await zadd(key, now, `${now}-${rand}`)\nawait zremrangebyscore(key, 0, now - 60000)", "滑动窗口比固定窗口更平滑，边界不会突然放行两倍流量。"),
        ("进阶：做时间衰减热度榜", "让 score 随时间衰减，设计公式并说明如何避免每次读都重算全榜。", ["用 ZINCRBY 累加 + 周期重算", "对数缩放防头部垄断"], "score = log10(views + 1) + hotness / (ageHours + 2)", "衰减放在写入或定时任务里，读路径保持 O(log N)。"),
    ],
    c4=["Redis 的价值在数据结构：String/Hash/List/Set/ZSet 各对应一类问题", "单条命令原子，读改写组合不安全，用 INCR 或 Lua", "所有键设 TTL 并打散，防止雪崩与内存无界", "排行榜用 ZSet，去重签到用 Set/Bitmap"],
    sm="数据结构清楚了，下一讲处理缓存与数据库之间最容易出事的三种现象。",
)

C[87] = dict(
    o="缓存穿透、击穿、雪崩是三个不同问题，却常被用同一句「加个缓存」糊过去。这一讲分别给出成因、判据与对应手段，并补上缓存与数据库的一致性边界。",
    l="查一个根本不存在的 key 为什么也会压垮数据库？热点 key 过期的瞬间为什么出现尖峰？大批 key 同一时刻失效又该怎么办？",
    s=[
        ("三兄弟", "穿透是查询不存在的数据，缓存永远不命中 → 空值缓存或布隆过滤器；击穿是单个热点 key 过期瞬间大量请求同时回源 → 互斥重建或逻辑过期；雪崩是大批 key 同时失效或缓存整体不可用 → TTL 打散、多级缓存、限流降级。"),
        ("一致性边界", "旁路缓存的标准顺序是先读缓存、未命中读库、再回填；更新时先更新数据库再删除缓存（而不是更新缓存），并发下仍可能有短暂不一致，需要延迟双删或订阅 binlog。强一致场景不要指望缓存，直接读库或用事务。"),
    ],
    c=("三种防护的最小实现", r"""const db = new Map([['hot', 'value-hot']])
const cache = new Map()
const inflight = new Map()
const NULL = '__NULL__'
let dbHits = 0

async function read(key) {
  const hit = cache.get(key)
  if (hit === NULL) return null                       // 空值缓存：防穿透
  if (hit) return hit
  if (inflight.has(key)) return inflight.get(key)    // 互斥重建：防击穿
  const p = (async () => {
    dbHits++
    const v = db.get(key) ?? null
    const ttl = 100 + Math.floor(Math.random() * 50) // 过期打散：防雪崩
    cache.set(key, v ?? NULL)
    setTimeout(() => cache.delete(key), ttl).unref()
    inflight.delete(key)
    return v
  })()
  inflight.set(key, p)
  return p
}
await Promise.all([read('hot'), read('hot'), read('missing'), read('missing')])
console.log('数据库回源次数:', dbHits)
console.log('热点值:', await read('hot'))
console.log('不存在的值:', await read('missing'))
console.log('三种防护: 空值缓存 / 互斥重建 / TTL 打散')""", "数据库回源次数: 2\n热点值: value-hot\n不存在的值: null\n三种防护: 空值缓存 / 互斥重建 / TTL 打散"),
    t=[("三种现象", ["现象", "成因", "手段"], [
        ["穿透", "查不存在的数据", "空值缓存、布隆过滤、参数校验"],
        ["击穿", "单个热点 key 失效", "互斥重建、逻辑过期、永不过期 + 异步刷新"],
        ["雪崩", "大批 key 同时失效/缓存故障", "TTL 打散、多级缓存、限流降级"],
    ])],
    p="三种现象的区别在「失效的粒度」：一个是永远不命中，一个是单 key 瞬时并发，一个是系统级同时失效。对应手段也因此不同。互斥重建的关键是把「同一个 key 的首次回源」变成共享的 Promise，让并发请求等同一份结果。",
    pf=[
        ("缓存不存在的 key 不回填", "每次都穿透到数据库", "缓存短 TTL 的空值"),
        ("更新时先删缓存再更新库", "并发读写可能把旧值回填", "先更新库再删缓存，必要时延迟双删"),
        ("所有 key 用同一 TTL", "过期时刻集中", "基础 TTL + 随机抖动"),
    ],
    q=[
        ("热点 key 过期瞬间大量回源属于？", ["穿透", "击穿", "雪崩", "脏读"], 1,
         "单个 key 在高并发下失效，用互斥重建或逻辑过期解决。"),
        ("旁路缓存更新时更推荐？", ["先更新缓存再更新库", "先更新数据库再删除缓存", "同时更新两者", "不处理"], 1,
         "删除缓存让下次读按需回填，减少并发写造成脏数据。"),
    ],
    pr=("示例中两个并发 read('hot') 会触发几次数据库回源？", ["2", "1", "0", "不确定"], 1,
        "1", "inflight 把同一 key 的首次回源共享给所有并发请求。"),
    f=("const ttl = base + Math.___() * jitter  // 过期打散", ["random"], "给固定过期时间加随机抖动。",
       "它把大批 key 的失效时刻摊开，是防雪崩成本最低的一招。"),
    e=[
        ("基础：补参数校验", "给 read 加非法 key 的提前拒绝，说明为什么参数校验也是防穿透的一环。", ["格式校验在缓存前", "减少无效回源"], "if (!/^[a-z0-9-]{1,32}$/.test(key)) throw new Error('bad key')", "很多穿透流量来自明显非法的参数，边界校验比缓存更便宜。"),
        ("进阶：实现延迟双删", "写出「删缓存 → 更新库 → 延迟再删」的流程，并说明它解决的是哪种并发交错。", ["延迟要大于读耗时", "配合 binlog 更可靠"], "await redis.del(k); await db.update(...)\nsetTimeout(() => redis.del(k), 500)", "它针对的是「读请求把更新前的旧值回填」这一竞态。"),
    ],
    c4=["穿透查不存在、击穿单 key 失效、雪崩批量失效，三者粒度不同", "空值缓存 / 互斥重建 / TTL 打散分别对应三种现象", "旁路缓存更新先更库再删缓存，必要时延迟双删", "强一致场景直接读库，不要用缓存兜一致性"],
    sm="缓存边界讲完，下一讲把异步任务交给消息队列。",
)

C[88] = dict(
    o="消息队列把「立刻做完」变成「可靠地稍后做完」：削峰、解耦、重试与异步副作用都靠它。这一讲把投递语义、重试/死信与消费者幂等串成一套可落地的设计。",
    l="消息丢了怎么办？重复投递怎么办？消费者处理到一半崩了怎么办？为什么「至少一次」几乎总是默认选择？",
    s=[
        ("投递语义", "最多一次可能丢、至少一次可能重复、恰好一次代价极高且需要端到端配合。工程上默认「至少一次 + 消费者幂等」，用唯一业务键或去重表把重复投递变成无害操作。"),
        ("队列机制", "任务入队后由消费者取走；处理成功才 ACK，失败或超时重新入队；超过重试次数进入死信队列供人工排查。重试要指数退避，队列要有长度监控与积压告警，慢消费者要能独立扩容。"),
    ],
    c=("带重试、幂等与死信的消费者", r"""const queue = [
  { id: 't1', payload: 1 }, { id: 't2', payload: 2 },
  { id: 't1', payload: 1 },   // 模拟重复投递
]
const done = new Set()
const dead = []
const log = []

async function handle(task) {
  if (task.payload === 2 && log.filter(x => x.startsWith('retry t2')).length < 2)
    throw new Error('临时故障')
  return task.payload * 10
}
for (const task of queue) {
  if (done.has(task.id)) { log.push('skip duplicate ' + task.id); continue }
  let ok = false
  for (let attempt = 0; attempt < 3 && !ok; attempt++) {
    try { log.push('result ' + task.id + '=' + await handle(task)); done.add(task.id); ok = true }
    catch { log.push('retry t' + task.payload); await new Promise(r => setTimeout(r, 5 * (attempt + 1))) }
  }
  if (!ok) dead.push(task)
}
console.log('处理日志:', log.join(' | '))
console.log('已完成 id:', [...done].join(','), '死信数:', dead.length)
console.log('结论：至少一次投递 + 消费者幂等，比追求恰好一次更现实')""", "处理日志: result t1=10 | retry t2 | retry t2 | result t2=20 | skip duplicate t1\n已完成 id: t1,t2 死信数: 0\n结论：至少一次投递 + 消费者幂等，比追求恰好一次更现实"),
    t=[("队列能力", ["机制", "解决什么", "代价"], [
        ["削峰", "突发流量不压垮下游", "处理有延迟"],
        ["重试 + 退避", "临时故障自动恢复", "可能重复"],
        ["死信队列", "隔离持续失败任务", "需人工处置流程"],
        ["幂等去重", "重复投递无副作用", "需要唯一业务键"],
    ])],
    p="队列把同步链路里的副作用挪到异步链路，代价是「完成时间」与「正确性」都要重新定义：生产者的成功只代表消息被接收，不代表业务完成；消费者的成功必须建立在处理结果可重放或可去重之上。",
    pf=[
        ("假设消息只会被投递一次", "重试与网络抖动下出现重复副作用", "消费者按业务键幂等"),
        ("失败即无限重试", "毒消息拖垮整个队列", "设次数上限并进死信"),
        ("把长耗时任务直接放请求里", "请求超时且无法恢复", "入队并异步通知结果"),
    ],
    q=[
        ("工程上更常用的投递语义是？", ["最多一次", "至少一次 + 消费者幂等", "恰好一次", "不保证"], 1,
         "恰好一次需要端到端事务配合，成本通常不划算。"),
        ("死信队列的作用是？", ["加速消费", "隔离持续失败的任务供排查", "持久化配置", "替代重试"], 1,
         "它防止毒消息无限占用消费者。"),
    ],
    pr=("示例中重复的 t1 会被？", ["再次处理", "跳过（幂等去重）", "进死信", "报错"], 1,
        "跳过（幂等去重）", "done 集合已记录该业务 id，重复投递被识别为已完成。"),
    f=("if (___.has(task.id)) continue  // 消费者幂等去重", ["done"], "记录已成功处理的业务键。",
       "生产里要用数据库唯一约束或去重表，进程内 Set 只在单实例有效。"),
    e=[
        ("基础：加积压告警", "给队列加长度采样与阈值告警，并说明积压增长时应扩消费者还是限生产者。", ["看消费速率 vs 入队速率", "下游容量是上限"], "if (queue.length > 1000) alert('backlog')", "盲目扩消费者可能把下游数据库压垮。"),
        ("进阶：实现延迟队列与优先级", "用 Sorted Set 的 score 存可执行时间，实现延迟任务并支持高优先级先消费。", ["score 用时间戳", "到期才取出"], "await zadd('delayed', runAt, taskId)", "延迟队列本质是按时间排序的待办集合。"),
    ],
    c4=["队列提供削峰、解耦与异步副作用，代价是完成语义变化", "默认至少一次投递 + 消费者幂等", "重试要退避并设上限，持续失败进死信队列", "生产者成功不等于业务完成，要有结果查询或通知"],
    sm="队列讲完，下一讲把幂等与分布式锁做成可验证的正确性保障。",
)

C[89] = dict(
    o="幂等和分布式锁都用来对抗「重复」，但层次不同：幂等保证重复请求不产生额外副作用，锁保证同一时刻只有一个执行者。这一讲把两者的适用边界、租约与看门狗机制讲清。",
    l="用户连点两次支付会扣两次吗？定时任务多实例部署会不会重复跑？锁过期了但任务还没做完怎么办？",
    s=[
        ("幂等键", "客户端在发起业务动作前生成唯一键，服务端把「键 + 首次结果」持久化；重复请求直接返回首次结果。并发下靠数据库唯一索引兜底，冲突时查询已有结果返回，而不是报错给客户端。"),
        ("分布式锁", "用 SET key value NX EX 获取带租约的锁，value 是随机令牌，释放时先比对再删除（Lua 保证原子）。锁要设过期防止死锁；任务可能超过租约时需要看门狗续期，或改用可重入/ fencing token 方案。"),
    ],
    c=("幂等去重 + 带租约的锁", r"""import { randomUUID } from 'node:crypto'

const store = new Map()      // 模拟 Redis：key -> { value, expireAt }
const results = new Map()    // 幂等键 -> 首次结果
function now() { return Date.now() }

function setNX(key, value, ttl) {
  const cur = store.get(key)
  if (cur && cur.expireAt > now()) return false
  store.set(key, { value, expireAt: now() + ttl })
  return true
}
function releaseIfOwner(key, token) {
  const cur = store.get(key)
  if (cur?.value === token) store.delete(key)   // 真实环境用 Lua 保证原子
}
async function pay(orderId, idempotencyKey) {
  if (results.has(idempotencyKey)) return { ...results.get(idempotencyKey), replayed: true }
  const token = randomUUID()
  if (!setNX('lock:' + orderId, token, 100)) throw new Error('正在处理中，请稍后重试')
  try {
    const result = { orderId, status: 'paid', at: 1 }
    results.set(idempotencyKey, result)
    return { ...result, replayed: false }
  } finally { releaseIfOwner('lock:' + orderId, token) }
}
console.log('首次:', JSON.stringify(await pay('o1', 'k1')))
console.log('重复:', JSON.stringify(await pay('o1', 'k1')))
console.log('不同键:', JSON.stringify(await pay('o1', 'k2')))""", "首次: {\"orderId\":\"o1\",\"status\":\"paid\",\"at\":1,\"replayed\":false}\n重复: {\"orderId\":\"o1\",\"status\":\"paid\",\"at\":1,\"replayed\":true}\n不同键: {\"orderId\":\"o1\",\"status\":\"paid\",\"at\":1,\"replayed\":false}"),
    t=[("两种手段", ["手段", "保证什么", "不保证什么"], [
        ["幂等键", "重复请求不产生新副作用", "并发互斥"],
        ["分布式锁", "同一时刻一个执行者", "重复请求的结果一致"],
        ["唯一索引", "并发下数据不重复", "业务语义的幂等"],
        ["看门狗", "任务未完时锁不提前过期", "进程被暂停后的绝对安全"],
    ])],
    p="锁是「互斥」，幂等是「结果不变」，两者经常一起用：锁减少并发回源，幂等兜住锁失效、重试与客户端重复提交。锁的 value 必须是随机令牌，否则 A 的锁过期后被 B 拿到，A 的 finally 会把 B 的锁误删。",
    pf=[
        ("释放锁时只 DEL 不比对令牌", "可能删掉别人持有的锁", "比对 value 后删除，用 Lua 保证原子"),
        ("锁不设过期", "持有者崩溃造成死锁", "带租约 TTL + 看门狗"),
        ("只靠锁不做幂等", "锁过期或重试仍会重复执行", "业务层用唯一键兜底"),
    ],
    q=[
        ("幂等键主要防止？", ["并发", "重复请求产生额外副作用", "内存泄漏", "死锁"], 1,
         "它保证「做多次」等价于「做一次」。"),
        ("分布式锁释放时为什么要比对令牌？", ["更快", "防止删掉其它持有者的锁", "节省内存", "Redis 要求"], 1,
         "锁过期后被他人获取，旧持有者的 DEL 会误删。"),
    ],
    pr=("示例中同一个 k1 第二次调用返回？", ["新订单", "首次结果且 replayed=true", "报错", "undefined"], 1,
        "首次结果且 replayed=true", "幂等层在获取锁之前就命中了首次结果。"),
    f=("SET key value ___ EX 30  // 仅当不存在时设值并带租约", ["NX"], "获取互斥锁的原子条件。",
       "NX 保证只有一个客户端成功，EX 保证持有者崩溃后锁能自动释放。"),
    e=[
        ("基础：补唯一索引兜底", "把 results 换成带唯一索引的存储，模拟两个并发请求同时到达，验证只产生一条结果。", ["并发下先查后写不够", "捕获唯一冲突并返回首次结果"], "INSERT ... ON CONFLICT DO NOTHING", "应用层判断挡不住并发，数据库约束才是最后防线。"),
        ("进阶：实现看门狗续期", "给锁加一个后台续期任务，任务完成或进程退出时停止，并说明 GC 停顿带来的风险。", ["续期间隔小于 TTL", "finally 里清理"], "const t = setInterval(() => expire(key, ttl), ttl / 3)", "续期只能缓解，进程长时间暂停仍需 fencing token 兜底。"),
    ],
    c4=["幂等保证结果不变，锁保证互斥，两者常一起用", "幂等键由客户端生成、服务端持久化首次结果，唯一索引兜并发", "锁用 SET NX EX + 随机令牌，释放时比对后删", "锁要有租约与看门狗，但不能替代业务幂等"],
    sm="正确性保障讲完，数据阶段最后一讲把校验集中在系统边界。",
)

C[90] = dict(
    o="把所有不可信数据挡在边界上，是安全与稳定性的共同前提。这一讲用 schema 校验把请求、环境变量、消息载荷统一处理，并说明为什么「校验一次」比到处 if 更可靠。",
    l="为什么 TypeScript 不能替代运行时校验？为什么环境变量也要校验？为什么校验失败要返回结构化错误而不是一句 400？",
    s=[
        ("边界与 schema", "HTTP 请求体/查询参数、消息队列载荷、环境变量、第三方回调，都是外部输入。用 zod 之类定义 schema，在入口层一次性 safeParse：成功得到推导类型后的可信数据，失败返回字段级错误，业务层不再重复判断。"),
        ("错误与默认值", "校验错误要指出具体路径（哪个字段、什么规则），便于客户端修正；区分「格式错 400」与「语义冲突 409/422」。默认值、类型转换（coerce）要显式声明，避免把 '0' 静默转成 false 这类意外。"),
    ],
    c=("一次边界校验的完整流程", r"""// 不引入依赖，用最小校验器演示 schema 思路
const rules = {
  name: v => typeof v === 'string' && v.length >= 1 && v.length <= 32,
  age: v => Number.isInteger(v) && v >= 0 && v <= 150,
  email: v => typeof v === 'string' && /^[^@]+@[^@]+\.[^@]+$/.test(v),
}
function validate(input) {
  const errors = []
  const out = {}
  for (const [key, rule] of Object.entries(rules)) {
    if (!rule(input[key])) errors.push({ path: key, message: 'invalid ' + key })
    else out[key] = input[key]
  }
  for (const key of Object.keys(input)) if (!(key in rules)) errors.push({ path: key, message: 'unexpected field' })
  return errors.length ? { ok: false, errors } : { ok: true, data: out }
}
console.log('合法:', JSON.stringify(validate({ name: 'Ada', age: 36, email: 'a@x.com' })))
console.log('非法:', JSON.stringify(validate({ name: '', age: -1, extra: 1 })))
console.log('真实项目用 zod：schema 一处定义，z.infer 推导类型，safeParse 返回字段级错误')""", "合法: {\"ok\":true,\"data\":{\"name\":\"Ada\",\"age\":36,\"email\":\"a@x.com\"}}\n非法: {\"ok\":false,\"errors\":[{\"path\":\"name\",\"message\":\"invalid name\"},{\"path\":\"age\",\"message\":\"invalid age\"},{\"path\":\"email\",\"message\":\"invalid email\"},{\"path\":\"extra\",\"message\":\"unexpected field\"}]}\n真实项目用 zod：schema 一处定义，z.infer 推导类型，safeParse 返回字段级错误"),
    t=[("校验位置", ["边界", "输入", "失败处理"], [
        ["HTTP", "body/query/params", "400 + 字段级错误"],
        ["消息队列", "任务载荷", "进死信并告警"],
        ["配置", "环境变量", "启动即失败，不带病运行"],
        ["第三方回调", "签名 + 载荷", "拒绝并记录"],
    ])],
    p="校验的价值在于把「不可信」转换成「可信」：一旦数据通过 schema，后面的业务代码可以假设字段存在且类型正确，分支与防御性判断大幅减少。环境变量在启动时校验尤其重要——带病启动往往比启动失败更难排查。",
    pf=[
        ("给 req.body 断言类型代替校验", "编译期骗过自己，运行时照样崩", "入口处 safeParse"),
        ("校验散落在各业务函数", "规则不一致且容易漏", "集中在边界一次校验"),
        ("失败只返回 400 无细节", "调用方无法定位问题", "返回字段路径与规则"),
    ],
    q=[
        ("运行时校验无法被 TypeScript 替代，因为？", ["TS 太慢", "类型在运行时消失，外部数据不受编译期约束", "zod 更快", "Node 不支持类型"], 1,
         "外部输入只能运行时判断。"),
        ("环境变量更合理的校验时机是？", ["第一次使用时", "进程启动时，失败即退出", "上线后巡检", "不需要"], 1,
         "带病启动会让错误在很久以后才暴露。"),
    ],
    pr=("示例中带 extra 字段的非法输入会返回？", ["ok: true", "ok: false 且包含 unexpected field", "抛异常", "忽略 extra"], 1,
        "ok: false 且包含 unexpected field", "严格模式拒绝未声明字段，防止多余数据悄悄进入系统。"),
    f=("const parsed = schema.___(input)  // 不抛异常，返回结构化结果", ["safeParse"], "把校验结果作为值返回。",
       "它让错误分支成为正常控制流，便于映射成 400 与字段级提示。"),
    e=[
        ("基础：校验环境变量", "给服务写一份 env schema，启动时校验 PORT、DATABASE_URL 与密钥，失败即退出。", ["PORT 用 coerce.number", "密钥检查最小长度"], "const env = EnvSchema.safeParse(process.env)\nif (!env.success) { console.error(env.error); process.exit(1) }", "启动失败是最小代价，避免运行到一半才发现配置错。"),
        ("进阶：统一错误响应", "把校验错误映射成 { code, message, fields[] }，并让所有入口复用同一个格式化函数。", ["字段路径保留", "不回传内部堆栈"], "res.status(400).json(formatValidationError(parsed.error))", "统一格式让前端与日志聚合都能稳定消费。"),
    ],
    c4=["所有外部输入都要在边界校验：HTTP、消息、环境变量、回调", "schema 一处定义，运行时校验 + z.infer 静态类型", "safeParse 返回字段级错误，映射成结构化响应", "环境变量启动即校验，失败退出而不是带病运行"],
    sm="数据阶段收束。下一阶段进入安全、稳定性与可观测，把服务真正放到线上环境里检验。",
)
