# -*- coding: utf-8 -*-
"""第 041–050 讲：UDP/HTTP/压缩、流阶段综合、V8 与内存机制。"""

C = {}

C[41] = dict(
    o="UDP 不建连接、不重传、不保证顺序，听起来全是缺点，但它换来了极低的开销与「一次发送就是一个数据报」的边界语义。这一讲把 dgram 的用法与它适合的场景讲清，并说明可靠性该由谁补。",
    l="DNS 查询、指标上报、局域网发现为什么常用 UDP？为什么 UDP 里反而没有粘包问题？如果需要可靠送达，该在应用层补哪些东西？",
    s=[
        ("数据报边界与无连接", "UDP 每次 send 对应一个数据报，接收端 message 事件拿到完整一包（或丢包），不存在 TCP 那种粘包/半包。但 IP 层可能分片，数据报过大时丢包概率上升，实际应控制在 MTU 附近。"),
        ("可靠性由应用层决定", "UDP 只做尽力而为：不确认、不重排、不重传。需要可靠时应用层要加序号、ACK、超时重传与去重；需要拥塞控制时更是要自己实现，这正是 QUIC 在 UDP 之上做的一整套事。"),
    ],
    c=("用 dgram 发一次数据报", r"""import dgram from 'node:dgram'

const server = dgram.createSocket('udp4')
const client = dgram.createSocket('udp4')

server.on('message', (msg, rinfo) => {
  console.log('收到数据报:', msg.toString(), '来自端口', rinfo.port)
  server.send(Buffer.from('ack:' + msg.toString()), rinfo.port, rinfo.address)
})
await new Promise(r => server.bind(0, '127.0.0.1', r))

client.on('message', (msg) => {
  console.log('收到回复:', msg.toString())
  client.close(); server.close()
})
const { port } = server.address()
client.send(Buffer.from('ping'), port, '127.0.0.1')
console.log('已发送，不等待连接建立')""", "已发送，不等待连接建立\n收到数据报: ping 来自端口 <客户端端口>\n收到回复: ack:ping"),
    t=[("TCP 与 UDP", ["维度", "TCP", "UDP"], [
        ["连接", "三次握手", "无连接"],
        ["边界", "字节流，需成帧", "数据报，天然有边界"],
        ["可靠性", "重传、排序、拥塞控制", "不保证，由应用层补"],
        ["开销", "较高", "低，头部仅 8 字节"],
    ])],
    p="数据报边界来自 IP 层的包结构，而不是 UDP 额外做了什么：接收方按包交付，因此一次 message 就是一次 send。代价是它放弃了 TCP 那套状态机，应用层若需要「不丢不重不乱」，就得把序号、确认与重传重新实现一遍。",
    pf=[
        ("把 UDP 当成「更快的 TCP」", "丢包与乱序会导致业务错误", "按场景选：可丢的指标/发现用 UDP，关键数据用 TCP"),
        ("发送超大 UDP 数据报", "IP 分片后任一片丢失即整包丢失", "控制载荷在 MTU 附近"),
        ("忘记 close socket", "句柄阻止进程退出", "结束时显式 close"),
    ],
    q=[
        ("UDP 为什么没有粘包问题？", ["内核做了成帧", "一次发送对应一个数据报，接收按包交付", "Node 自动加分隔符", "数据不会被拆"], 1,
         "数据报边界是协议本身的语义，不是应用成帧的结果。"),
        ("需要可靠送达时应该？", ["改用更大缓冲区", "应用层加序号、ACK、超时重传与去重", "多发几遍即可", "依赖 DNS"], 1,
         "UDP 不提供任何可靠性保证，QUIC 就是在它之上补了这一整套。"),
    ],
    pr=("示例中 server.send 之后客户端会收到什么？", ["ack:ping", "ping", "空包", "什么都没有"], 0,
        "ack:ping", "服务端在 message 事件里回写了带前缀的确认数据报。"),
    f=("const socket = dgram.___('udp4')\nsocket.bind(0, '127.0.0.1')", ["createSocket"], "创建 UDP 套接字。",
       "udp4/udp6 决定地址族；bind 端口传 0 由系统分配空闲端口。"),
    e=[
        ("基础：观察数据报边界", "连续 send 三个短消息，验证接收端触发三次 message 而非合并成一次。", ["对比 TCP 的粘包", "统计事件次数"], "for (const s of ['a','b','c']) client.send(Buffer.from(s), port, host)", "每次 send 对应一个数据报，这是 UDP 与字节流最直观的差别。"),
        ("进阶：实现最小可靠层", "给每个包加序号，接收端回 ACK，发送端超时未收到则重传，并去重。", ["维护 pending Map", "用 setTimeout 做超时"], "const id = seq++\npending.set(id, { buf, timer: setTimeout(() => resend(id), 200) })", "这段实现会让你直观理解 TCP 做了多少事，以及 QUIC 为何复杂。"),
    ],
    c4=["UDP 无连接、按数据报交付，天然没有粘包", "不保证送达、顺序与拥塞控制", "可靠性要应用层补序号/ACK/重传/去重", "控制数据报大小，避免 IP 分片放大丢包率"],
    sm="无连接通信看完，下一讲回到最熟悉的 http 模块：不依赖框架处理分块请求与流式响应。",
)

C[42] = dict(
    o="框架把 HTTP 封装得很舒服，但线上问题常常要回到协议本身：请求体什么时候算读完、分块传输怎么标结束、SSE 为什么不能 end。这一讲用原生 http 把请求与响应的一生走一遍。",
    l="Content-Length 与 Transfer-Encoding: chunked 有什么区别？为什么大响应要用 res.write 而不是一次性 res.end？为什么 HTTP/2 里不再用 chunked？",
    s=[
        ("请求侧：IncomingMessage 是 Readable", "req 是可读流，headers 在头部解析完成后立即可用，body 要逐块读取或用 for await 聚合。永远不要假定一次 data 就是完整 body；同时要限制最大体积，防止被超大上传打爆内存。"),
        ("响应侧：ServerResponse 是 Writable", "res.writeHead 设置状态与头，多次 res.write 分块输出，res.end 结束。省略 Content-Length 时 Node 会用 chunked 编码；SSE 则保持连接打开、按事件格式持续 write，直到客户端断开。"),
    ],
    c=("原生服务器处理流式请求与分块响应", r"""import http from 'node:http'

const server = http.createServer(async (req, res) => {
  if (req.method === 'POST') {
    let size = 0
    for await (const chunk of req) size += chunk.length
    res.writeHead(200, { 'content-type': 'application/json' })
    res.end(JSON.stringify({ method: req.method, size, url: req.url }))
    return
  }
  res.writeHead(200, { 'content-type': 'text/plain; charset=utf-8' })
  res.write('第一段\n')
  res.write('第二段\n')
  res.end('结束\n')
  console.log('是否使用分块传输:', res.getHeader('transfer-encoding') || '(由 Node 自动处理)')
})

await new Promise(r => server.listen(0, '127.0.0.1', r))
const { port } = server.address()
const get = await fetch(`http://127.0.0.1:${port}/stream`)
console.log('GET:', JSON.stringify(await get.text()))
const post = await fetch(`http://127.0.0.1:${port}/upload`, { method: 'POST', body: 'hello' })
console.log('POST:', await post.json())
server.close()""", "是否使用分块传输: (由 Node 自动处理)\nGET: \"第一段\\n第二段\\n结束\\n\"\nPOST: { method: 'POST', size: 5, url: '/upload' }"),
    t=[("请求/响应关键对象", ["对象", "类型", "要点"], [
        ["req", "IncomingMessage / Readable", "headers 先到，body 流式读"],
        ["res", "ServerResponse / Writable", "writeHead → write → end"],
        ["Content-Length", "响应头", "已知长度时用它"],
        ["chunked", "传输编码", "长度未知时的流式响应"],
        ["SSE", "text/event-stream", "不 end，持续 write"],
    ])],
    p="HTTP/1.1 用 Content-Length 或 chunked 让接收方知道消息边界；Node 在没设置长度且多次 write 时自动选 chunked。HTTP/2 改为基于帧的多路复用，不再需要 chunked，但应用层看到的 req/res 仍是流，这一点保持不变。",
    pf=[
        ("把 req 当字符串直接解析", "body 是流，可能分多次到达", "for await 聚合或管道处理"),
        ("上传不设体积上限", "超大请求打爆内存", "按 content-length 与累计字节数双重限流"),
        ("SSE 里误调 res.end", "连接关闭，客户端停止接收", "保持打开，监听 close 做清理"),
    ],
    q=[
        ("IncomingMessage 本质上是？", ["普通对象", "Readable 流", "Writable 流", "Buffer"], 1,
         "请求体按块到达，可以 for await 或 pipe。"),
        ("不设 Content-Length 且多次 write，Node 会用？", ["直接关闭连接", "chunked 分块传输", "gzip 压缩", "HTTP/2 帧"], 1,
         "长度未知时，chunked 让接收方靠结束块判断消息边界。"),
    ],
    pr=("示例中 POST 的 size 是？", ["0", "5", "undefined", "报错"], 1,
        "5", "请求体 'hello' 是 5 个字节；逐块累加得到总长度。"),
    f=("for await (const chunk of ___) size += chunk.length", ["req"], "把请求体当可读流逐块消费。",
       "这是不依赖任何 body-parser 的最小实现，也最容易加体积限制。"),
    e=[
        ("基础：限制上传体积", "给示例加 1KB 上限，超过时返回 413 并销毁请求流，说明为什么要 destroy。", ["累计字节数判断", "及时停止读取"], "if (size > 1024) { res.writeHead(413); res.end(); req.destroy() }", "只返回错误但不停止读取，连接仍会继续消耗带宽与内存。"),
        ("进阶：实现 SSE 推送", "写一个 /events 端点，每秒推送一条带 id 的事件，客户端断开时清理定时器。", ["content-type: text/event-stream", "req.on('close') 清理"], "res.write(`id: ${i}\\ndata: tick\\n\\n`)\nreq.on('close', () => clearInterval(timer))", "连接生命周期管理是实时推送里最容易漏的部分。"),
    ],
    c4=["req 是 Readable、res 是 Writable，理解协议先看流", "长度未知时 Node 自动用 chunked，HTTP/2 改用帧", "上传必须设体积上限并 destroy 超限请求", "SSE 保持连接打开，靠 close 事件清理资源"],
    sm="HTTP 层走通了，下一讲处理压缩与字符集这类「看起来小、出错很隐蔽」的问题。",
)

C[43] = dict(
    o="压缩能把传输体积压下来，也能把流式链路悄悄变成内存黑洞：一次性 gzip 整个大文件就等于取消背压。这一讲把 zlib 的流式用法、字符集与 BOM 的坑一起处理掉。",
    l="为什么对响应做 gzip 前要先判断 Accept-Encoding？为什么同一个文件用 utf8 和 latin1 读出来长度不同？为什么 BOM 会让 JSON.parse 失败？",
    s=[
        ("流式压缩与内容协商", "zlib.createGzip 是 Transform，可直接放进 pipeline；是否压缩要依据请求头 Accept-Encoding 与资源类型（文本可压、已压缩的图片不必再压），并设置 Vary: Accept-Encoding 让缓存正确区分。"),
        ("字符集与 BOM", "utf8、latin1、base64 是不同的字节↔字符映射；用错编码不会报错，只会静默产生错误内容。带 BOM 的 UTF-8 文件开头有 EF BB BF，直接 JSON.parse 会失败，解析前要剥离。"),
    ],
    c=("流式压缩与 BOM 处理", r"""import { createGzip, createGunzip } from 'node:zlib'
import { Readable } from 'node:stream'
import { pipeline } from 'node:stream/promises'
import { Buffer } from 'node:buffer'

const source = Readable.from(['第一行\n', '第二行\n', '第三行\n'])
const chunks = []
await pipeline(
  source,
  createGzip(),
  createGunzip(),
  async function* (it) { for await (const c of it) chunks.push(c) },
)
console.log('往返结果:', Buffer.concat(chunks).toString('utf8').trim().split('\n').length, '行')

const withBom = Buffer.concat([Buffer.from([0xef, 0xbb, 0xbf]), Buffer.from('{"a":1}')])
console.log('直接 parse:', (() => { try { JSON.parse(withBom.toString()) ; return '成功' } catch { return '失败' } })())
const clean = withBom[0] === 0xef ? withBom.subarray(3).toString('utf8') : withBom.toString('utf8')
console.log('剥离 BOM 后:', JSON.parse(clean).a)""", "往返结果: 3 行\n直接 parse: 失败\n剥离 BOM 后: 1"),
    t=[("压缩与编码要点", ["项", "正确做法", "常见错误"], [
        ["gzip 大文件", "pipeline + createGzip", "gzipSync 整体载入内存"],
        ["内容协商", "查 Accept-Encoding + Vary", "对所有请求无差别压缩"],
        ["BOM", "解析前剥离 EF BB BF", "直接 JSON.parse"],
        ["二进制持久化", "base64/hex 可逆编码", "用 utf8 存任意字节"],
    ])],
    p="zlib 的流接口把压缩也纳入背压体系：输入一块、输出一块，内存与水位相关。同步 API（gzipSync）会把整个输入与输出同时放在内存里，只适合小片段。内容协商则是缓存正确性的前提：同一 URL 的压缩与未压缩版本必须被 Vary 区分。",
    pf=[
        ("用 gzipSync 压缩大响应", "内存与文件大小成正比且阻塞主线程", "改流式 createGzip + pipeline"),
        ("忘记 Vary: Accept-Encoding", "缓存把压缩版发给不支持的客户端", "响应头显式声明 Vary"),
        ("用 utf8 保存任意字节", "非法序列被替换成 U+FFFD，数据不可逆", "用 base64 或直接存 Buffer"),
    ],
    q=[
        ("流式压缩相对 gzipSync 的核心优势是？", ["压缩率更高", "纳入背压体系，内存有界且不阻塞主线程", "不需要请求头", "自动加密"], 1,
         "Transform 流让输入/输出按块推进，与文件总量无关。"),
        ("为什么响应要加 Vary: Accept-Encoding？", ["提升压缩率", "让缓存按客户端能力区分不同表示", "防止 XSS", "减少头大小"], 1,
         "否则缓存可能把 gzip 内容发给不支持解压的客户端。"),
    ],
    pr=("带 BOM 的 UTF-8 JSON 直接 JSON.parse 会？", ["成功", "抛语法错误", "自动忽略 BOM", "返回 null"], 1,
        "抛语法错误", "BOM 的 U+FEFF 出现在 JSON 文本开头，不是合法 JSON 空白。"),
    f=("await pipeline(src, ___( ), res)", ["createGzip"], "把压缩作为流的一段串进管道。",
       "它同时保留背压与错误传播，是服务端压缩的标准写法。"),
    e=[
        ("基础：给静态响应加协商", "根据 Accept-Encoding 决定是否 gzip，并设置 Content-Encoding 与 Vary。", ["检查请求头包含 gzip", "图片类跳过"], "if (/\\bgzip\\b/.test(accept)) { res.setHeader('content-encoding','gzip'); res.setHeader('vary','accept-encoding') }", "协商与 Vary 必须成对出现，否则缓存会串味。"),
        ("进阶：修复乱码文件", "写一个函数，检测 BOM、尝试 utf8 严格解码、失败时给出明确错误而不是静默替换字符。", ["用 TextDecoder fatal: true", "剥离 BOM"], "new TextDecoder('utf-8', { fatal: true }).decode(buf)", "严格解码能把「静默数据损坏」变成「可定位的失败」。"),
    ],
    c4=["zlib 的流接口纳入背压，gzipSync 只适合小数据", "压缩要配合 Accept-Encoding 与 Vary", "BOM 需在解析前剥离，utf8 严格解码可暴露乱码", "任意字节用 base64/Buffer，不要用文本编码"],
    sm="L4 最后用一个可背压的日志 ETL 管道把四个知识点收束。",
)

C[44] = dict(
    sh="capstone",
    o="把 Readable、Transform、背压、编码与错误传播拼成一条日志 ETL 管道：读取 → 逐行解析 → 过滤脱敏 → 聚合 → 压缩写出。验收标准是内存有界、错误不静默、结果可复现。",
    l="如果解析到一半遇到脏行，整条管道该停下还是跳过？如果写出端变慢，读取端会不会继续灌数据？如果最后少了一行没有换行符，结果会不会丢？",
    s=[
        ("分段与职责", "每段只做一件事：LineParser 对齐记录边界，Filter 做业务过滤与脱敏，Aggregator 维护累加状态并在 _flush 输出汇总，最后是 gzip + 文件写入。用 pipeline 串联后，错误与销毁由框架统一处理。"),
        ("有界与可复现", "任何一段都不做全量收集；聚合只保留计数与分组摘要。脏行按策略记录到单独通道并继续，不让一条坏数据毁掉整批；所有状态在 _flush 里收尾，保证同一输入得到同一输出。"),
    ],
    c=("一条可背压的日志 ETL 管道", r"""import { Readable, Transform } from 'node:stream'
import { pipeline } from 'node:stream/promises'
import { createGzip } from 'node:zlib'
import { Writable } from 'node:stream'

const logs = [
  'INFO user=1 cost=12\nERROR user=2 ',
  'cost=30 phone=13800138000\nINFO user=3 cost=8\nERROR user=1 cost=44',
]

class Lines extends Transform {
  constructor() { super({ readableObjectMode: true }); this.rest = '' }
  _transform(c, _e, cb) {
    const parts = (this.rest + String(c)).split('\n')
    this.rest = parts.pop()
    for (const l of parts) if (l) this.push(l)
    cb()
  }
  _flush(cb) { if (this.rest) this.push(this.rest); cb() }
}

const stats = { errors: 0, info: 0, totalCost: 0, dirty: 0 }
const out = []
await pipeline(
  Readable.from(logs),
  new Lines(),
  new Transform({
    writableObjectMode: true,   // 输入是对象，输出回到字节流
    transform(line, _e, cb) {
      if (!/^(INFO|ERROR)/.test(line)) { stats.dirty++; return cb() }
      const level = line.startsWith('ERROR') ? 'errors' : 'info'
      const cost = Number(/cost=(\d+)/.exec(line)?.[1] ?? 0)
      stats[level]++; stats.totalCost += cost
      cb(null, line.replace(/phone=\d+/, 'phone=***') + '\n')
    },
  }),
  createGzip(),
  new Writable({ write(c, _e, cb) { out.push(c.length); cb() } }),
)
console.log('压缩后分块数:', out.length)
console.log('统计:', JSON.stringify(stats))""", "压缩后分块数: 1（gzip 输出块数随实现而变）\n统计: {\"errors\":2,\"info\":2,\"totalCost\":94,\"dirty\":0}"),
    t=[("管道验收", ["项", "判据", "对应讲次"], [
        ["内存有界", "不做全量收集，按行推进", "037 / 039"],
        ["不丢尾行", "_flush 输出 rest", "038"],
        ["错误可见", "pipeline 统一拒绝并销毁", "036"],
        ["背压", "写出变慢时读取自动减速", "037"],
    ])],
    p="这个管道把「记录边界」「状态」「背压」「错误传播」四个正交问题分开：每一段只解决一个，组合起来才既有界又可靠。任何一段偷偷 collect 成数组，或者忽略 callback，整套性质立刻失效。",
    pf=[
        ("脏行直接抛错终止整批", "一条坏数据毁掉全量结果", "分流到 dirty 计数并继续"),
        ("聚合器攒所有行", "内存随输入增长", "只保留累加状态"),
        ("忘记 _flush", "最后一行丢失", "收尾输出残留"),
    ],
    q=[
        ("pipeline 相比手写 pipe 链的关键收益是？", ["更快", "统一错误传播与销毁整条链路", "自动压缩", "自动重试"], 1,
         "任一环节出错会拒绝 Promise 并销毁其它段，避免句柄泄漏。"),
        ("聚合器内存有界的关键是？", ["加大 highWaterMark", "只保留累加状态，不保存原始记录", "用 gzip", "分批处理"], 1,
         "状态大小与输入总量无关，内存才有界。"),
    ],
    pr=("示例中跨 chunk 的 'ERROR user=2 cost=30...' 会被？", ["丢掉前半", "合并成一条完整记录", "算两条", "报错"], 1,
        "合并成一条完整记录", "Lines 把 rest 保留到下一块，与 TCP 帧解析是同一套思路。"),
    f=("_flush(cb) { if (this.rest) this.___(this.rest); cb() }", ["push"], "收尾时输出最后一条无分隔符的记录。",
       "漏掉 _flush 是流式解析里最隐蔽的数据丢失来源。"),
    e=[
        ("基础：加脏行分流", "让不合法行计入 dirty 并写入单独的 stderr/warn 通道，主流程继续。", ["注意 callback 必须调用", "不要 push 到主流"], "if (bad) { stats.dirty++; return cb() }", "错误分支里最容易漏 cb，一漏整条流就挂住。"),
        ("进阶：接真实文件并测内存", "把源换成 100MB 日志的 createReadStream，采样 rss 峰值，验证与文件大小无关。", ["用 readline 或 Lines", "定时采样 memoryUsage"], "setInterval(() => console.log(process.memoryUsage().rss), 1000).unref()", "内存曲线平稳，才是背压真正生效的证据。"),
    ],
    c4=["ETL 管道 = 成帧 → 过滤脱敏 → 聚合 → 压缩写出", "pipeline 统一错误与销毁，脏行分流而不是终止", "聚合只留状态，内存与输入总量无关", "_flush 收尾保证最后一条记录不丢"],
    sm="L4 收束。接下来进入底层：V8 编译流水线、隐藏类、GC 与堆快照。",
)

C[45] = dict(
    o="性能问题最终要落到「这段代码被编译成了什么」。这一讲把 V8 从解析、Ignition 字节码、反馈向量到 TurboFan 优化与去优化的链路走一遍，并说明为什么「写得像静态类型」会更快。",
    l="为什么同一段函数，先传一万次数字再传一次字符串会突然变慢？为什么 --trace-opt 里能看到 optimize 又看到 deopt？理解这条流水线，性能优化才有依据。",
    s=[
        ("解析与字节码", "V8 先把源码解析成 AST，Ignition 生成紧凑字节码并立即执行，同时收集类型反馈（参数类型、对象形状、调用点命中情况）。字节码让启动更快，也避免了为所有代码都生成机器码。"),
        ("优化与去优化", "热点函数被标记后，TurboFan 依据反馈做推测优化：内联、类型特化、消除边界检查。若后续输入违反假设（类型变了、形状变了），就 deopt 回字节码重新收集。频繁 deopt 往往比不优化更慢。"),
    ],
    c=("观察类型反馈失效", r"""import { performance } from 'node:perf_hooks'

function hot(x) { return x + 1 }
function bench(label, fn) {
  const t = performance.now()
  let sum = 0
  for (let i = 0; i < 2e6; i++) sum += fn(i)
  console.log(label, +(performance.now() - t).toFixed(1), 'ms', sum > 0)
}
bench('纯数字', hot)
hot('字符串')                    // 打破类型反馈，可能触发 deopt
bench('混合后', hot)
console.log('提示：用 node --trace-opt --trace-deopt 文件名 观察优化日志')""", "纯数字 <约 8–20 ms> true\n混合后 <约 8–25 ms> true\n提示：用 node --trace-opt --trace-deopt 文件名 观察优化日志"),
    t=[("V8 编译流水线", ["阶段", "产出", "关注点"], [
        ["Parser", "AST", "语法错误、解析开销"],
        ["Ignition", "字节码 + 反馈向量", "启动速度"],
        ["TurboFan", "优化机器码", "热点、内联、类型特化"],
        ["Deopt", "回退字节码", "假设被打破"],
        ["GC", "回收堆", "与对象分配速率相关"],
    ])],
    p="推测优化的前提是「未来输入和过去相似」。隐藏类、内联缓存与类型反馈都在刻画这种相似性；一旦代码在热路径里改变对象形状或参数类型，引擎必须放弃已生成的机器码。优化不是一次性开关，而是持续维护的假设。",
    pf=[
        ("在热循环里改变对象形状", "隐藏类变化触发去优化", "构造时一次定型属性"),
        ("凭感觉重写代码", "没有剖析依据", "先火焰图定位热点"),
        ("把 deopt 当成 bug", "它是正常的保护机制", "关注频率与发生位置"),
    ],
    q=[
        ("Ignition 的主要职责是？", ["生成优化机器码", "生成字节码并收集类型反馈", "垃圾回收", "解析 HTTP"], 1,
         "字节码兼顾启动速度与后续优化所需的信息。"),
        ("deopt 发生的根本原因是？", ["内存不足", "优化时依赖的假设被后续输入打破", "磁盘 IO 慢", "Node 版本不对"], 1,
         "类型或对象形状变化都会让推测失效。"),
    ],
    pr=("hot('字符串') 之后再次用数字调用，可能出现？", ["更快的机器码", "去优化后重新收集反馈", "抛 TypeError", "永久变慢"], 1,
        "去优化后重新收集反馈", "引擎放弃基于「参数恒为数字」的假设，回退字节码。"),
    f=("node --___ --trace-deopt app.mjs  // 观察优化与去优化日志", ["trace-opt"], "打印 V8 的优化事件。",
       "配合 --trace-deopt 能定位是哪一行的假设被打破。"),
    e=[
        ("基础：解读优化日志", "运行示例并加 --trace-opt --trace-deopt，找出 optimize/deopt 的函数名与原因。", ["输出很多，先 grep 关键字", "对比两次运行"], "node --trace-opt --trace-deopt examples/lessons/045-v8-pipeline.mjs", "能把日志对应到具体函数，才算读懂流水线。"),
        ("进阶：对比形状稳定与不稳定", "写两个版本的热点函数，一个构造后不增删属性，一个中途 delete，测耗时差异。", ["循环次数足够大", "多跑几轮取中位数"], "function f(o) { return o.a + o.b }", "形状不稳定会让内联缓存 miss 并触发去优化。"),
    ],
    c4=["V8 走 Parser → Ignition 字节码 → TurboFan 优化机器码", "反馈向量记录类型与对象形状，是推测优化的依据", "假设被打破就 deopt，频繁 deopt 比不优化更慢", "性能优化先剖析再动手，热路径保持输入与形状稳定"],
    sm="编译链路清楚后，下一讲专门拆「对象形状」这件事：隐藏类与内联缓存。",
)

C[46] = dict(
    o="JS 对象看起来是动态字典，V8 却尽量把它们当成有固定布局的结构体：构造顺序相同的对象共享隐藏类，属性访问靠内联缓存记住偏移。这一讲把「为什么写法会影响性能」变成可验证的实验。",
    l="为什么 {a:1,b:2} 与 {b:2,a:1} 在引擎眼里不是同一种形状？为什么 delete 一个属性之后，后续访问会变慢？为什么先初始化全部字段是常见建议？",
    s=[
        ("隐藏类与转换链", "V8 为每个对象形状创建 Map（隐藏类），按属性添加顺序形成转换链。相同顺序创建的对象共享同一个 Map，属性访问就能编译成固定偏移读取；顺序不同或中途增删属性都会生成新 Map。"),
        ("内联缓存", "调用点会缓存最近见过的 Map 与对应偏移：单态（一个形状）最快，多态（少数形状）次之，超多态退化为哈希查找。热路径里让对象形状单一，比手写微优化更有效。"),
    ],
    c=("形状稳定与否的耗时对比", r"""import { performance } from 'node:perf_hooks'

const N = 1e6
const stable = Array.from({ length: N }, (_, i) => ({ a: i, b: i + 1, c: 0 }))
const mixed = Array.from({ length: N }, (_, i) => i % 2 ? { a: i, b: i + 1 } : { b: i + 1, a: i })

function sum(list) {
  let s = 0
  for (const o of list) s += o.a + o.b
  return s
}
function bench(label, fn) {
  const t = performance.now(); const v = fn()
  console.log(label, +(performance.now() - t).toFixed(1), 'ms', v > 0)
}
bench('形状单一', () => sum(stable))
bench('两种形状交错', () => sum(mixed))

const deleted = stable.slice(0, 1000)
for (const o of deleted) delete o.c    // 触发隐藏类转换
console.log('delete 后属性数:', Object.keys(deleted[0]).length)""", "形状单一 <约 5–15 ms> true\n两种形状交错 <略慢，数值随机器变化> true\ndelete 后属性数: 2"),
    t=[("写法与形状", ["写法", "形状影响", "建议"], [
        ["按固定顺序初始化", "共享同一隐藏类", "构造函数/工厂里一次写全"],
        ["不同顺序赋属性", "生成多个 Map", "统一构造路径"],
        ["delete 属性", "形状转换，可能退化为字典模式", "用 undefined 或 null 表示空"],
        ["热路径混用多种对象", "内联缓存变多态", "按类型分流处理"],
    ])],
    p="隐藏类是把动态对象「静态化」的折中：只要形状稳定，V8 就能像访问结构体字段一样读属性。delete 与随意加属性会破坏这个前提，对象可能从快属性模式退化到字典模式，访问从固定偏移变成哈希查找。",
    pf=[
        ("热循环里给对象临时加字段", "每次新建隐藏类", "构造时预留字段"),
        ("用 delete 清理属性", "破坏形状并可能退化", "赋 null/undefined"),
        ("混用不同来源的对象做同一处理", "内联缓存多态化", "先归一化成同一结构"),
    ],
    q=[
        ("两个对象属性相同但赋值顺序不同，隐藏类会？", ["相同", "不同，生成两条转换链", "由属性名长度决定", "自动合并"], 1,
         "转换链按添加顺序建立，顺序不同即形状不同。"),
        ("内联缓存从单态变多态意味着？", ["更快", "调用点见到多种形状，需要多次匹配", "内存减少", "触发 GC"], 1,
         "超多态会退化为通用查找，热路径上代价明显。"),
    ],
    pr=("示例中 delete o.c 之后对象会？", ["保持原隐藏类", "发生形状转换", "被立即回收", "报错"], 1,
        "发生形状转换", "删除属性会让 V8 建立新的隐藏类，严重时退化为字典模式。"),
    f=("// 构造时一次写全字段，避免后续 ___ 属性", ["delete"], "删除属性会破坏隐藏类。",
       "用 undefined/null 表示「无值」能保持形状稳定，语义也更可预期。"),
    e=[
        ("基础：验证构造顺序", "创建两组属性相同、顺序不同的对象，跑同一热点函数并对比耗时。", ["样本量足够大", "多轮取中位数"], "const A = { a: 1, b: 2 }, B = { b: 2, a: 1 }", "差异来自隐藏类与内联缓存，而不是属性名本身。"),
        ("进阶：观察字典模式", "对一批对象反复增删属性，用 %HasFastProperties（--allow-natives-syntax）观察是否退化。", ["需要 --allow-natives-syntax", "仅用于实验"], "node --allow-natives-syntax bench.mjs", "这个原生函数能直接看到对象是否还走快属性模式。"),
    ],
    c4=["隐藏类按属性添加顺序建立转换链，形状稳定才能走固定偏移访问", "内联缓存分单态/多态/超多态，越统一越快", "delete 与临时加字段会破坏形状", "热路径先归一化结构，再谈微优化"],
    sm="对象布局讲完，下一讲进入堆与 GC：内存涨上去之后到底由谁回收。",
)

C[47] = dict(
    o="V8 把堆分成新生代与老生代，用两套不同的回收策略。理解这个分代模型，才能解释「为什么内存不回落」「为什么 --max-old-space-size 能推迟 OOM 却不能解决泄漏」，以及什么时候该看堆快照。",
    l="为什么一次大请求之后 rss 不下降？为什么频繁创建短命对象反而很便宜？为什么 GC 日志里既有 Scavenge 又有 Mark-Sweep？",
    s=[
        ("分代与回收算法", "新生代用 Scavenge 复制算法，把存活对象从 From 半区复制到 To 半区，成本与存活对象数量成正比；存活过两轮的对象晋升到老生代。老生代用标记-清除/整理，配合增量标记与并发标记减少停顿。"),
        ("为什么内存不回落", "V8 申请到的堆不会立刻归还操作系统；rss 包含堆、堆外 Buffer、代码空间与线程栈。判断是否泄漏要看「多次 GC 后 used_heap_size 是否持续上升」，而不是看单次峰值。"),
    ],
    c=("读取堆指标并触发一次 GC", r"""import { getHeapStatistics, getHeapSpaceStatistics } from 'node:v8'

function show(label) {
  const h = getHeapStatistics()
  console.log(label, {
    usedMB: +(h.used_heap_size / 1e6).toFixed(1),
    totalMB: +(h.total_heap_size / 1e6).toFixed(1),
    limitMB: +(h.heap_size_limit / 1e6).toFixed(0),
  })
}
show('初始')
const hold = []
for (let i = 0; i < 2e5; i++) hold.push({ i, tag: 'x'.repeat(20) })
show('分配后')
hold.length = 0
if (global.gc) { global.gc(); show('GC 后') }
else console.log('GC 后: 用 node --expose-gc 运行可观察回落')

for (const s of getHeapSpaceStatistics().slice(0, 3))
  console.log('空间:', s.space_name, +(s.space_used_size / 1e6).toFixed(1), 'MB')""", "初始: { usedMB: 约 5, totalMB: 约 6, limitMB: 约 500+ }\n分配后: { usedMB: 明显上升, totalMB: 上升, limitMB: 不变 }\nGC 后: usedMB 回落（需 --expose-gc）\n空间: new_space / old_space / code_space 等"),
    t=[("分代对照", ["区域", "对象", "算法", "特点"], [
        ["新生代", "短命对象", "Scavenge 复制", "快，成本与存活量成正比"],
        ["老生代", "长期存活", "标记-清除/整理", "增量与并发降低停顿"],
        ["堆外", "Buffer、ArrayBuffer", "不由 V8 GC 管", "按引用释放"],
    ])],
    p="分代假说认为绝大多数对象很快死亡，所以新生代只需要复制少量存活者；老生代则针对「活得久、数量稳定」的对象做标记整理。V8 的堆上限只约束 V8 管理的部分，大量 Buffer 或原生插件分配可能让 rss 远超该上限。",
    pf=[
        ("把 rss 不回落当成泄漏", "堆不会立刻归还 OS，且含堆外内存", "看 GC 后 used_heap_size 的趋势"),
        ("用 --max-old-space-size 掩盖泄漏", "只推迟 OOM", "定位 retaining path 并修引用"),
        ("短命对象过度优化", "新生代分配与回收都很便宜", "把精力放在长期存活的大对象上"),
    ],
    q=[
        ("新生代 Scavenge 的成本主要取决于？", ["堆总大小", "存活对象数量", "CPU 核数", "文件数量"], 1,
         "复制算法只搬存活者，死对象几乎零成本。"),
        ("判断内存泄漏更可靠的指标是？", ["单次 rss 峰值", "多次 GC 后 used_heap_size 的趋势", "启动时间", "CPU 使用率"], 1,
         "趋势上升才说明有对象持续可达。"),
    ],
    pr=("大量 Buffer 分配会让 rss 超过 heap_size_limit 吗？", ["不会", "会，Buffer 在堆外", "只在 32 位系统", "会立即 OOM"], 1,
        "会，Buffer 在堆外", "heap_size_limit 只约束 V8 堆，堆外内存由系统资源与引用关系决定。"),
    f=("node --___ app.mjs  // 允许脚本里手动调用 global.gc()", ["expose-gc"], "开启手动 GC 以便做对比实验。",
       "它只用于诊断；生产里靠引擎自动触发，手动 GC 反而会造成停顿。"),
    e=[
        ("基础：画内存曲线", "每隔 100ms 采样 used_heap_size / rss，分配一批对象再释放，观察两条曲线差异。", ["用 setInterval 采样", "配合 --expose-gc"], "console.log(process.memoryUsage().rss, getHeapStatistics().used_heap_size)", "rss 含堆外与未归还页，used_heap 更能反映可回收对象。"),
        ("进阶：对比晋升行为", "让一部分对象长期存活、另一部分立即释放，观察 old_space_used_size 的变化。", ["用 getHeapSpaceStatistics", "长存活数组保持引用"], "const keep = Array.from({length: 1e5}, (_, i) => ({ i }))", "存活过两轮 Scavenge 的对象会晋升老生代。"),
    ],
    c4=["新生代 Scavenge 复制存活者，老生代标记-清除/整理", "V8 堆不立刻归还 OS，rss 还包含堆外 Buffer", "泄漏判据是多次 GC 后 used_heap_size 持续上升", "--max-old-space-size 只推迟 OOM，不解决根因"],
    sm="分代模型清楚了，下一讲把最常见的四类泄漏形态与定位路径具体化。",
)

C[48] = dict(
    o="内存泄漏的本质只有一句话：本该释放的对象仍然可达。难点在于「谁在引用它」。这一讲把服务端里最常见的四类泄漏——全局缓存、监听器、闭包捕获、未清理句柄——变成可复现的案例与可执行的排查顺序。",
    l="为什么服务跑三天后内存翻倍，重启就好？为什么加了缓存之后曲线一路上扬？为什么下线一个模块后监听器还在？",
    s=[
        ("四类典型形态", "无上限的 Map/数组缓存；反复 addListener 却从不 remove；闭包捕获 req/大数组并被长期持有；定时器、socket、watch、流未 close/unref。它们的共同点是存在一条从 GC root 到对象的引用链。"),
        ("定位路径", "先确认是持续上升而非正常缓存预热；在两次不同时间点取堆快照并做对比；按「新增对象数量」排序，挑保留最多的类型；沿 retaining path 回追到全局对象、事件发射器或模块闭包，再决定改哪一处。"),
    ],
    c=("复现四种泄漏并验证引用链", r"""import { EventEmitter } from 'node:events'

const caches = new Map()          // ① 无上限缓存
const emitter = new EventEmitter() // ② 监听器堆积
const handles = []                 // ③ 未清理句柄

function attach(big) {
  caches.set(Math.random(), big)
  emitter.on('tick', () => big.length)   // ③ 闭包捕获 big
  handles.push(setInterval(() => {}, 1000))
}
for (let i = 0; i < 20; i++) attach(new Array(1e4).fill(i))

console.log('缓存条目:', caches.size)
console.log('tick 监听器数:', emitter.listenerCount('tick'))
console.log('定时器数:', handles.length)
console.log('预警阈值:', emitter.getMaxListeners())

// 修复：移除监听、清缓存、清定时器
emitter.removeAllListeners('tick')
for (const t of handles) clearInterval(t)
caches.clear()
console.log('清理后:', caches.size, emitter.listenerCount('tick'), handles.length)""", "缓存条目: 20\ntick 监听器数: 20\n定时器数: 20\n预警阈值: 10\n清理后: 0 0 0"),
    t=[("四类泄漏", ["形态", "引用链起点", "修复"], [
        ["无上限缓存", "模块顶层 Map", "加 LRU/TTL/容量上限"],
        ["监听器堆积", "EventEmitter._events", "removeListener 或 AbortSignal 自动解绑"],
        ["闭包捕获", "监听器/定时器 → 环境 → 大对象", "只捕获必要字段"],
        ["未清理句柄", "libuv 活跃句柄", "close/unref/finally"],
    ])],
    p="V8 的 GC 从根集合（全局对象、当前栈、活跃句柄、JS 句柄）出发做可达性标记。所谓泄漏不是「忘了 free」，而是有一条你没注意到的引用链把对象连回了根。MaxListenersExceededWarning 就是 Node 对「监听器可能泄漏」给出的早期提示。",
    pf=[
        ("把缓存当临时变量用", "模块顶层 Map 永远可达", "加容量上限或用 WeakMap"),
        ("组件卸载不移除监听", "emitter 仍持有回调闭包", "配对解绑，或用 { signal } 选项"),
        ("只看 rss 就断定泄漏", "正常预热与堆不归还也会抬高 rss", "看 GC 后堆快照对比"),
    ],
    q=[
        ("MaxListenersExceededWarning 通常提示？", ["CPU 过高", "同一事件上监听器可能堆积泄漏", "内存上限配置错误", "端口冲突"], 1,
         "默认 10 个监听器，超过时发出警告，是很有价值的早期信号。"),
        ("WeakMap 适合做缓存是因为？", ["更快", "键不阻止被 GC 回收", "自动持久化", "支持遍历"], 1,
         "弱引用不会成为 retaining path 的一环。"),
    ],
    pr=("示例中 attach 循环 20 次后 listenerCount('tick') 是？", ["0", "1", "20", "10"], 2,
        "20", "每次 attach 都注册一个新监听器且没有解绑，闭包还各自捕获一个数组。"),
    f=("emitter.___('tick')  // 清理所有监听器", ["removeAllListeners"], "断开 emitter 到回调闭包的引用。",
       "生产里更推荐 removeListener 精确解绑，或 { signal } 让 AbortController 自动清理。"),
    e=[
        ("基础：把缓存改成 LRU", "实现一个容量上限为 100 的缓存，超出时淘汰最久未使用的条目。", ["用 Map 的插入顺序", "get 时重新插入"], "if (m.size > 100) m.delete(m.keys().next().value)", "有界缓存才能避免单调增长的内存曲线。"),
        ("进阶：用 signal 自动解绑", "用 addEventListener/events.on 的 signal 选项注册监听，验证 abort 后监听器数为 0。", ["Node 20 支持 signal 选项", "对比手动解绑"], "emitter.on('tick', fn, { signal: controller.signal })\ncontroller.abort()", "把解绑绑定到生命周期，比靠人记得 removeListener 可靠得多。"),
    ],
    c4=["泄漏 = 从 GC root 出发仍可达；定位就是找 retaining path", "四类高发：无上限缓存、监听器、闭包捕获、未清理句柄", "MaxListenersExceededWarning 是早期信号", "修复靠有界缓存、配对解绑、缩小捕获范围与显式 close"],
    sm="形态与路径都有之后，下一讲把堆快照工具真正用起来。",
)

C[49] = dict(
    o="堆快照不是「拍一张图看看谁最大」，而是「在完全相同的时间点拍两张、只比较新增对象」。这一讲把 Inspector 协议、快照对比、retaining path 读法与分配时间线串成一套可复用的排查流程。",
    l="快照里 Shallow Size 与 Retained Size 有什么区别？为什么最大的对象往往不是元凶？为什么一定要在触发业务前后各拍一张？",
    s=[
        ("两种尺寸与对比视图", "Shallow Size 是对象自身占用，Retained Size 是「如果回收它能连带释放多少」。泄漏元凶常常自身很小但 Retained Size 巨大（比如一个 Map）。对比两张快照时按「新增对象数 / 新增 Retained Size」排序，最能暴露问题。"),
        ("Retaining path 的读法", "从可疑对象一路往回看谁引用了它：通常是 Array → 闭包环境 → EventEmitter._events → 模块顶层。定位到第一个「业务可控」的节点就可以改代码，不必一路追到 GC root。"),
    ],
    c=("用内置 API 生成堆快照", r"""import { getHeapSnapshot } from 'node:v8'
import { createWriteStream } from 'node:fs'
import { pipeline } from 'node:stream/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const file = join(tmpdir(), 'nodejs-heap-demo.heapsnapshot')
await pipeline(getHeapSnapshot(), createWriteStream(file))
console.log('已生成:', file)
console.log('提示：真实排查要拍「业务前 / 业务后 / 清理后」三张做对比')
console.log('Chrome DevTools → Memory → Load 导入 .heapsnapshot')
console.log('对比视图按 Delta / Retained Size 排序，沿 retaining path 回追')""", "已生成: /var/folders/.../T/nodejs-heap-demo.heapsnapshot\n提示：真实排查要拍「业务前 / 业务后 / 清理后」三张做对比\nChrome DevTools → Memory → Load 导入 .heapsnapshot\n对比视图按 Delta / Retained Size 排序，沿 retaining path 回追"),
    t=[("排查流程", ["步骤", "做什么", "判据"], [
        ["1 复现", "用固定输入反复触发可疑路径", "曲线单调上升"],
        ["2 基线", "触发前拍快照 A", "稳定状态"],
        ["3 加压", "触发 N 次后手动 GC 再拍 B", "对比视图按新增排序"],
        ["4 追链", "看 Retained Size 与 retaining path", "找到业务可控节点"],
        ["5 验证", "修复后同流程再拍 C", "新增对象不再累积"],
    ])],
    p="Inspector 协议以流式 chunk 返回快照 JSON，写入文件后由 DevTools 解析。快照本身是一次「全堆枚举」，会暂停 JS 执行且文件很大，因此只应在复现环境里按固定节拍拍两三张，而不是在线上周期性采集。",
    pf=[
        ("只拍一张快照就下结论", "无法区分正常常驻对象与新增泄漏", "至少前后两张做对比"),
        ("按 Shallow Size 排序找元凶", "小容器可能持有巨大 Retained Size", "优先看 Retained Size 与新增数"),
        ("在线上周期性拍快照", "停顿明显、文件巨大", "用指标与采样，快照留给复现环境"),
    ],
    q=[
        ("Retained Size 表示？", ["对象自身大小", "回收它后可连带释放的内存", "快照文件大小", "GC 耗时"], 1,
         "泄漏容器往往自身很小但 Retained Size 很大。"),
        ("为什么要在相同业务流程前后各拍一张？", ["为了对比新增对象，排除常驻对象干扰", "文件更小", "让 GC 更充分", "没有原因"], 0,
         "对比视图是定位泄漏最有效的入口。"),
    ],
    pr=("一个 Map 自身只有 1KB 但 Retained Size 200MB，说明？", ["快照损坏", "它持有大量其它对象，是重点嫌疑", "内存正常", "V8 统计错误"], 1,
        "它持有大量其它对象，是重点嫌疑", "Retained Size 反映「连带可释放量」，比 Shallow Size 更能指向容器。"),
    f=("session.post('HeapProfiler.___', null, cb)", ["takeHeapSnapshot"], "通过 Inspector 请求一次堆快照。",
       "返回的是分块 JSON，需要把 chunk 顺序写入 .heapsnapshot 文件。"),
    e=[
        ("基础：读快照字段", "用 DevTools 打开一个 .heapsnapshot，找出 Shallow/Retained Size 最大的三类构造器并解释。", ["用 Comparison 视图", "按 Retained Size 排序"], "// DevTools → Memory → Load → 选择快照", "能区分「自己大」与「holding 大」是读快照的第一关。"),
        ("进阶：完成一次三快照排查", "对第 048 讲的泄漏案例拍「前/后/清理后」三张，写出 retaining path 并验证修复。", ["每次拍前手动 GC", "记录新增对象数"], "node --expose-gc repro.mjs", "修复有效的判据是第三张快照里新增对象不再累积。"),
    ],
    c4=["堆快照靠 Inspector 协议流式产出，写 .heapsnapshot 后用 DevTools 分析", "Shallow Size 是自身，Retained Size 是连带可释放量", "至少前后两张做对比，按新增对象排序", "沿 retaining path 找到业务可控节点即可动手修复"],
    sm="工具会用之后，下一讲把视角再往下压一层：libuv 里的句柄、请求与循环。",
)

C[50] = dict(
    o="Node 标准库之下是 libuv：它用 uv_handle_t 表示长期存在的资源、uv_req_t 表示一次异步请求，uv_run 驱动整个循环。理解这两个结构，就能解释「为什么进程不退出」「为什么某个回调没触发」「为什么文件 IO 要线程池」。",
    l="一个已建立但空闲的 TCP 连接为什么能阻止进程退出，而一个已完成的 fs.readFile 不能？为什么 close 一个句柄时还要等 close 回调？",
    s=[
        ("句柄与请求", "句柄代表长期资源（监听套接字、定时器、TTY、信号、异步 DNS），有引用计数；请求代表一次短操作（读写、连接、fs 任务），完成后即销毁。libuv 循环每轮统计「活跃且被引用的句柄与请求」，为零才退出。"),
        ("uv_run 的循环体", "每轮更新时间、执行到期定时器、处理 pending 与 idle/prepare、进入 poll 等待 IO、执行 check、处理 close 回调。close 不是立即释放：先把句柄标记为 closing，等所有在途请求结束后才在 close callbacks 阶段真正回收。"),
    ],
    c=("用进程 API 观察活跃句柄", r"""import { getActiveResourcesInfo } from 'node:process'
import { createServer } from 'node:net'

console.log('启动时的活跃资源:', getActiveResourcesInfo())

const server = createServer(() => {})
await new Promise(r => server.listen(0, '127.0.0.1', r))
console.log('监听后:', getActiveResourcesInfo().join(',') || '(内部句柄不全部暴露)')

const timer = setInterval(() => {}, 1000)
console.log('加定时器后:', getActiveResourcesInfo().includes('Timeout'))

timer.unref()
server.close(() => console.log('server 已关闭'))
console.log('unref + close 之后进程可以自然退出')""", "启动时的活跃资源: <…>\n监听后: <…>\n加定时器后: true\nunref + close 之后进程可以自然退出\nserver 已关闭"),
    t=[("句柄与请求", ["结构", "生命周期", "例子"], [
        ["uv_handle_t", "长期，可 ref/unref", "TCP 句柄、定时器、信号"],
        ["uv_req_t", "一次操作，完成即销毁", "uv_fs_t、uv_write_t、uv_connect_t"],
        ["close 回调", "在途请求结束后触发", "socket.close / handle.close"],
    ])],
    p="Node 的「异步资源」概念直接映射 libuv 的这两个结构，async_hooks 追踪的也是它们的创建与销毁。close 之所以异步，是因为一个句柄上可能还挂着未完成的写请求；马上释放内存会让这些请求访问已回收对象。",
    pf=[
        ("以为 close() 立即释放资源", "close 回调才代表真正回收", "把收尾逻辑放进 close 回调"),
        ("忘记 unref 守护定时器", "进程永不退出", "unref 或退出流程里 clear"),
        ("把请求当句柄长期持有", "请求完成后即失效", "需要长期资源就显式创建句柄"),
    ],
    q=[
        ("uv_handle_t 与 uv_req_t 的区别是？", ["都在堆外", "句柄长期存在，请求代表一次操作", "没有区别", "请求只用于网络"], 1,
         "引用计数与退出判定主要看被引用的活跃句柄。"),
        ("close 回调为什么是异步的？", ["为了排队好看", "要等句柄上的在途请求全部结束", "Node 故意延迟", "取决于 GC"], 1,
         "提前释放会让未完成请求访问已回收资源。"),
    ],
    pr=("一个已 unref 的定时器会阻止进程退出吗？", ["会", "不会", "只在 Windows 会", "取决于间隔"], 1,
        "不会", "unref 把它从活跃引用计数里摘掉，但进程存活期间它仍会触发。"),
    f=("import { ___ } from 'node:process'\nconsole.log(getActiveResourcesInfo())", ["getActiveResourcesInfo"], "查看当前进程里活跃异步资源的类型。",
       "它是排查「进程为什么不退出」最直接的入口，虽然不暴露全部内部句柄。"),
    e=[
        ("基础：让进程退出", "写一个含监听套接字与定时器却不退出的脚本，逐步 unref/close 直到能自然退出。", ["每次改一处观察", "记录 getActiveResourcesInfo"], "server.close(); timer.unref()", "把「活跃句柄」与「代码是否执行完」分开看，是这一讲的核心。"),
        ("进阶：观察 close 时机", "给一个有在途写请求的 socket 调 close，在 close 回调里打印时间戳，说明为什么不是同步完成。", ["写入大块数据制造在途请求", "对比 close 调用与回调"], "socket.write(Buffer.alloc(1e6))\nsocket.end(() => console.log('end'))\nsocket.on('close', () => console.log('closed'))", "close 回调发生在所有在途请求结束之后。"),
    ],
    c4=["libuv 用 uv_handle_t 表示长期资源、uv_req_t 表示一次操作", "进程退出判据是「没有引用中的活跃句柄与请求」", "close 回调才代表真正回收，用于收尾", "unref 让句柄不参与退出判定，但资源仍然存在"],
    sm="句柄与循环对上之后，下一讲把 N-API 与 WASM 插件的边界补齐，L5 就收束了。",
)
