# -*- coding: utf-8 -*-
"""第 031–040 讲：异步错误与上下文、并发与取消、流与 TCP 帧。"""

C = {}

C[31] = dict(
    o="异步错误最麻烦的不是抛出来，而是「从哪个栈、以什么形态」到达你面前。这一讲把 await 边界、EventEmitter 的 error 事件、进程级兜底和结构化日志串成一条完整的错误链，让每一次失败都能被定位、分类与收尾。",
    l="try/catch 为什么接不住 setTimeout 里的抛错？EventEmitter  emit('error') 没有监听器为什么会直接崩进程？兜底 handler 里该做什么、不该做什么？",
    s=[
        ("错误如何跨边界传播", "await 会把 rejection 带回当前 async 函数的栈并交给 catch；回调式 API 的异常发生在另一个调用栈，只能通过 error-first 回调或 error 事件传递。把回调包装成 Promise 时，务必在 reject 之后 return，避免继续执行。"),
        ("进程级兜底与收尾", "unhandledRejection / uncaughtException 是最后一道防线：写结构化日志、停止接收新请求、排空连接、以非零码退出，由守护进程重启。不要在兜底里尝试「恢复业务状态」，因为进程状态已经不可信。"),
    ],
    c=("三种错误边界对照", r"""import { EventEmitter } from 'node:events'

async function awaited() { throw new Error('可捕获') }
try { await awaited() } catch (e) { console.log('await 边界:', e.message) }

const em = new EventEmitter()
em.on('error', e => console.log('error 事件:', e.message))
em.emit('error', new Error('来自 emitter'))

function wrap(cb) {
  return new Promise((resolve, reject) => {
    cb((err, value) => {
      if (err) return reject(err)   // 必须 return
      resolve(value)
    })
  })
}
try { await wrap(done => done(new Error('回调错误'))) }
catch (e) { console.log('包装后:', e.message) }

process.on('unhandledRejection', reason => console.log('兜底记录:', String(reason)))
Promise.reject(new Error('漏网'))""", "await 边界: 可捕获\nerror 事件: 来自 emitter\n包装后: 回调错误\n兜底记录: Error: 漏网"),
    t=[("错误路径", ["来源", "到达方式", "正确接法"], [
        ["await 表达式", "rejection 回到当前栈", "try/catch 或 .catch"],
        ["回调式 API", "独立调用栈", "包装成 Promise 或 error-first"],
        ["EventEmitter", "error 事件", "必须注册监听器"],
        ["未处理分支", "轮次末尾判定", "unhandledRejection 兜底"],
    ])],
    p="Node 对「没有 error 监听器的 emitter」选择直接抛错而不是静默忽略，是刻意的安全默认：一个没人处理的错误往往意味着状态已损坏。同理，进程级兜底的目标不是继续服务，而是让失败可见、可重启、可复盘。",
    pf=[
        ("在兜底里继续处理请求", "进程状态不确定，可能放大故障", "记录 → 停止接流 → 优雅退出 → 重启"),
        ("reject 之后没 return", "后续代码继续执行，产生二次副作用", "错误分支里立即 return"),
        ("包装回调时漏掉同步抛错", "executor 内的 throw 需要 catch", "用 try/catch 包住回调调用"),
    ],
    q=[
        ("EventEmitter 没有 error 监听器会？", ["静默忽略", "抛出未捕获异常", "自动注册空监听器", "转为警告"], 1,
         "这是 Node 的安全默认值，迫使调用方显式处理错误。"),
        ("兜底 handler 里更合理的动作是？", ["重试失败请求", "记录并优雅退出，让守护进程重启", "重置模块缓存", "关闭日志"], 1,
         "未捕获异常后进程状态不可信，重启比硬撑更安全。"),
    ],
    pr=("回调包装里 if (err) reject(err) 少了 return 会？", ["无影响", "可能继续执行 resolve 路径产生二次副作用", "自动抛错", "Promise 永远 pending"], 1,
        "可能继续执行 resolve 路径产生二次副作用", "Promise 状态虽只认第一次，但后面的代码仍会真实执行。"),
    f=("process.on('___', r => logger.error(r))  // 未处理的 Promise 拒绝", ["unhandledRejection"], "进程级最后一道错误防线之一。",
       "它与 uncaughtException 成对使用；两者都应以记录与退出为主，不做业务恢复。"),
    e=[
        ("基础：给 emitter 补错误边界", "写一个会 emit('error') 的模块，分别在有/无监听器时运行，记录差异。", ["对比两次输出", "说明为何选择抛错"], "const em = new EventEmitter()\nsetImmediate(() => em.emit('error', new Error('boom')))", "无监听器时进程以非零码退出，这个默认能及早暴露漏处理。"),
        ("进阶：实现优雅兜底", "在 uncaughtException 里记录日志、关闭服务器、设置 exitCode，并说明为什么不用 process.exit()。", ["server.close 要等待", "给清理设超时"], "process.on('uncaughtException', e => {\n  log(e); server.close(() => { process.exitCode = 1 })\n})", "process.exit 会截断未完成的异步写日志与连接排空。"),
    ],
    c4=["await 能把 rejection 带回当前栈，回调与事件不能", "error 事件必须注册监听器，否则进程抛未捕获异常", "包装回调时错误分支要 return，executor 要 try/catch", "兜底 handler 只做记录与优雅退出，不做状态恢复"],
    sm="错误边界立住后，下一讲解决日志与链路追踪的关键：请求上下文如何跨异步调用自动透传。",
)

C[32] = dict(
    o="给每个请求分配 traceId 很容易，难的是让它在几十层异步调用里自动可用，而不必把参数一路手传。AsyncLocalStorage 正是为此设计：它把上下文跟着异步资源走，而不是跟着全局变量走。",
    l="为什么用全局变量存 traceId 在并发请求下会串？为什么 AsyncLocalStorage 能穿过 await、定时器和 Promise，却在线程池回调里需要额外注意？",
    s=[
        ("异步资源与上下文传播", "ALS 基于 async_hooks 的异步资源树：run() 建立一段作用域，其内部创建的所有异步资源都会继承这份 store。因此 await 之后的续体、setTimeout 回调都能读到同一个上下文，不同请求之间互不干扰。"),
        ("边界与成本", "ALS 有额外开销，热路径里不要无意义地嵌套；在 enterWith 与 run 之间优先选 run（作用域清晰）。跨进程、跨线程不会自动传播，需要把 traceId 放进消息头或任务载荷里显式传递。"),
    ],
    c=("两个并发请求各自的上下文", r"""import { AsyncLocalStorage } from 'node:async_hooks'

const als = new AsyncLocalStorage()
const delay = ms => new Promise(r => setTimeout(r, ms))

function log(stage) {
  const ctx = als.getStore()
  console.log(`[${ctx?.traceId ?? '-'}] ${stage}`)
}

async function handle(traceId, ms) {
  return als.run({ traceId }, async () => {
    log('收到请求')
    await delay(ms)
    log('下游返回')
    await Promise.resolve().then(() => log('微任务里'))
    return traceId
  })
}

await Promise.all([handle('A-1', 20), handle('B-2', 5)])
log('作用域外')""", "[A-1] 收到请求\n[B-2] 收到请求\n[B-2] 下游返回\n[B-2] 微任务里\n[A-1] 下游返回\n[A-1] 微任务里\n[-] 作用域外"),
    t=[("上下文方案对照", ["方案", "并发安全", "代价"], [
        ["全局变量/模块变量", "否，请求之间会串", "最低"],
        ["逐层传参", "是", "侵入所有函数签名"],
        ["AsyncLocalStorage", "是", "有异步资源追踪开销"],
        ["显式消息头", "跨进程必需", "需协议配合"],
    ])],
    p="ALS 的 store 挂在异步资源的层级上，而不是调用栈上：await 之后函数帧已经换过，但它创建的 Promise 续体仍属于同一棵异步树，所以能取回原 store。这也解释了为什么它无法跨越 worker_threads 与子进程——那是全新的资源树。",
    pf=[
        ("用模块级变量存当前用户", "并发请求互相覆盖", "改用 ALS 或显式传参"),
        ("用 enterWith 导致作用域外泄漏", "它修改当前执行上下文而非建立明确作用域", "优先用 als.run(fn)"),
        ("以为 traceId 会自动跨进程", "ALS 只在同一进程内传播", "在消息头/任务载荷里显式携带"),
    ],
    q=[
        ("AsyncLocalStorage 的上下文靠什么传播？", ["调用栈", "异步资源树（async_hooks）", "全局变量", "V8 堆快照"], 1,
         "因此 await 之后的续体仍能读到同一份 store。"),
        ("跨 worker_threads 传递 traceId 需要？", ["什么都不做", "显式放进任务载荷或消息头", "用全局变量", "加大 ALS 作用域"], 1,
         "不同线程是独立的异步资源树，上下文不会自动跟着走。"),
    ],
    pr=("示例中 B-2 会先打印「下游返回」吗？", ["会", "不会，A 先", "不确定", "都不会"], 0,
        "会", "B 的延迟更短；两个请求的 ALS 作用域互不干扰，只由真实异步时序决定先后。"),
    f=("const als = new ___( )\nals.run({ traceId }, handler)", ["AsyncLocalStorage"], "建立一段异步上下文作用域。",
       "run 内部创建的所有异步资源都会继承这份 store，是请求级上下文的标准做法。"),
    e=[
        ("基础：给日志自动加前缀", "封装一个 logger，让它自动从 ALS 读 traceId 并加到每条日志，不修改业务函数签名。", ["logger 内部 getStore()", "没有上下文时回退 '-'"], "function info(msg) { console.log(`[${als.getStore()?.traceId ?? '-'}] ${msg}`) }", "上下文在基础设施层注入，业务代码无需感知。"),
        ("进阶：把上下文带到队列消息", "模拟把任务发给另一个进程/worker，要求消费端日志里的 traceId 与生产端一致。", ["消息里带 traceId", "消费端用 als.run 重建作用域"], "queue.push({ traceId: als.getStore().traceId, payload })", "跨边界必须显式序列化上下文，这是分布式追踪的起点。"),
    ],
    c4=["ALS 基于异步资源树传播上下文，能穿过 await 与微任务", "并发请求互不影响，替代全局变量与逐层传参", "优先用 run() 建立明确作用域，避免 enterWith 泄漏", "跨进程/线程必须显式序列化 traceId"],
    sm="上下文打通了，下一讲把它用在最实际的场景：并发上限、重试与退避。",
)

C[33] = dict(
    o="不加控制地 Promise.all 一万个任务，往往不是「快」，而是把连接池、文件描述符和下游服务一起打满。这一讲把并发控制写成可复用的三种形态：分批、并发池、以及带退避的重试。",
    l="下游限流 100 QPS，你一次发一万条请求会发生什么？失败后立刻全量重试又会发生什么？答案不是「加个 catch」，而是给并发与重试都设上边界。",
    s=[
        ("分批与并发池", "分批把数组切成固定大小，每批 Promise.all，简单但批次之间会等最慢的一个；并发池让固定数量的 worker 持续从队列取下一个任务，吞吐更平稳。两者都要保证结果按原顺序写回，而不是按完成顺序 push。"),
        ("重试、退避与抖动", "只对可重试错误重试；退避时间按指数增长并加随机抖动，避免大量客户端在同一时刻齐步重试造成惊群。重试必须配合幂等键，否则重复请求会产生重复副作用。"),
    ],
    c=("并发池 + 可重试任务", r"""const delay = ms => new Promise(r => setTimeout(r, ms))
let active = 0, peak = 0

async function mapLimit(items, limit, fn) {
  const out = new Array(items.length)
  let cursor = 0
  await Promise.all(Array.from({ length: limit }, async () => {
    while (cursor < items.length) {
      const i = cursor++
      out[i] = await fn(items[i], i)
    }
  }))
  return out
}

async function withRetry(fn, times = 3) {
  for (let i = 0; i < times; i++) {
    try { return await fn() }
    catch (e) {
      if (i === times - 1) throw e
      await delay(10 * 2 ** i + Math.random() * 10)  // 指数退避 + 抖动
    }
  }
}

const result = await mapLimit([1, 2, 3, 4, 5], 2, async (v) => {
  active++; peak = Math.max(peak, active)
  await delay(10)
  active--
  return v * 2
})
console.log('结果:', result.join(','))
console.log('峰值并发:', peak)
console.log('重试示例:', await withRetry(async () => 'ok'))""", "结果: 2,4,6,8,10\n峰值并发: 2\n重试示例: ok"),
    t=[("三种控制方式", ["方式", "适用", "局限"], [
        ["串行 await", "有严格先后依赖", "总耗时线性累加"],
        ["分批 Promise.all", "数量可控、实现简单", "批次受最慢任务拖累"],
        ["并发池", "大量任务、下游有上限", "需自己处理错误传播"],
        ["信号量", "共享资源限流", "要与取消信号配合"],
    ])],
    p="并发控制的本质是把「无限的请求意愿」映射成「有限的在途数量」。在途数量必须与下游的容量约束匹配：连接池大小、文件描述符上限、目标 QPS。重试则会在故障期间放大在途数量，所以退避、抖动、重试预算与熔断要一起设计。",
    pf=[
        ("一次性 Promise.all 上万任务", "瞬时打满连接池与描述符", "用并发池限制在途数"),
        ("失败立即全量重试", "惊群放大故障", "指数退避 + 抖动 + 重试预算"),
        ("结果按完成顺序 push", "输出顺序错乱", "按下标写回预分配数组"),
    ],
    q=[
        ("并发池相比分批 Promise.all 的主要优势是？", ["代码更短", "worker 持续取任务，不被每批最慢者拖住", "自动重试", "不需要错误处理"], 1,
         "分批会在批尾空等，池让慢任务只占用一个 worker。"),
        ("重试加随机抖动是为了？", ["提高成功率上限", "避免大量客户端同步重试形成惊群", "减少网络延迟", "绕过限流"], 1,
         "同步退避会让所有客户端在同一毫秒一起重发。"),
    ],
    pr=("mapLimit(items, 2, fn) 的峰值并发是？", ["items.length", "2", "1", "随机"], 1,
        "2", "只有两个 worker 循环取任务，任一时刻最多两个任务在途。"),
    f=("await delay(10 * 2 ** i + Math.___() * 10)  // 退避加抖动", ["random"], "给固定退避时间加随机扰动。",
       "抖动把重试时刻打散，是故障恢复期避免二次冲击的关键。"),
    e=[
        ("基础：实现分批版本", "写 mapBatch(items, size, fn)，与并发池对比 12 个耗时不均任务的总耗时。", ["注意每批都要 await", "结果按下标写回"], "for (let i = 0; i < items.length; i += size)\n  out.push(...await Promise.all(items.slice(i, i+size).map(fn)))", "分批在每批结束时空等，池通常更稳。"),
        ("进阶：加错误分类与重试预算", "改造 withRetry，只对 err.retryable 为真的错误重试，并限制总重试次数不超过 3。", ["区分 4xx/5xx", "记录重试次数到日志"], "catch (e) { if (!e.retryable || i === times-1) throw e }", "错误分类是重试策略的前提，盲目重试会把故障放大。"),
    ],
    c4=["并发控制 = 限制在途数量，使其匹配下游容量", "并发池比分批更平稳，结果要按下标写回", "重试只针对可重试错误，配合指数退避与抖动", "重复请求必须有幂等键，否则重试会制造重复副作用"],
    sm="并发有边界了，下一讲把「中途放弃」也做对：AbortController 与可取消任务。",
)

C[34] = dict(
    o="超时、用户取消、连接断开、服务关闭，本质上都是同一个需求：让已经开始的工作停下来。Node 用 AbortController/AbortSignal 提供了统一的协作式取消协议，这一讲把它接到 fetch、定时器和自定义任务上。",
    l="客户端断开后，你的聚合查询还在跑吗？SIGTERM 到了，队列里的任务会怎样？「取消」不是让它不可见，而是让资源真的被释放。",
    s=[
        ("信号如何传播", "controller.abort() 把 signal.aborted 置真并派发 abort 事件；消费方监听事件或检查 aborted，主动停止工作、关闭句柄、抛出 AbortError。AbortSignal.any() 可把多个信号合并，timeout() 生成定时信号。"),
        ("协作式而非强制式", "JS 无法从外部强行终止一段同步 CPU 循环，取消只能由任务自己检查信号。因此要把 signal 透传到 fetch、定时器、流式读取与业务循环，并在 finally 里释放资源。"),
    ],
    c=("把取消贯穿到多个 API", r"""import { setTimeout as sleep } from 'node:timers/promises'

const controller = new AbortController()
const { signal } = controller

async function job(label) {
  try {
    await sleep(100, label, { signal })
    console.log(label, '正常完成')
  } catch (e) {
    console.log(label, '被取消:', e.name)
  }
}
const jobs = [job('A'), job('B')]
setTimeout(() => controller.abort(), 10)
await Promise.all(jobs)

console.log('signal.aborted:', signal.aborted)
console.log('reason:', signal.reason?.name)

const timeout = AbortSignal.timeout(20)
try { await sleep(100, 'x', { signal: timeout }) }
catch (e) { console.log('超时信号:', e.name) }""", "A 被取消: AbortError\nB 被取消: AbortError\nsignal.aborted: true\nreason: AbortError\n超时信号: AbortError"),
    t=[("取消相关 API", ["API", "作用", "备注"], [
        ["AbortController", "创建可取消的信号源", "abort(reason) 可带原因"],
        ["AbortSignal.timeout", "定时自动 abort", "适合超时兜底"],
        ["AbortSignal.any", "合并多个信号", "任一触发即取消"],
        ["signal.throwIfAborted", "同步检查并抛错", "适合循环体里检查"],
    ])],
    p="取消是「协议」而不是「中断」：signal 只是广播状态，任务必须在关键点检查它。这就是为什么写长循环时要周期性 throwIfAborted，写流时要监听 abort 去 destroy，写聚合请求时要让所有下游都收到同一个 signal。",
    pf=[
        ("用 race 实现超时就以为取消了", "被放弃的任务仍在跑", "把 signal 透传到下游"),
        ("同步长循环无法响应取消", "没有检查点", "循环里周期性 signal.throwIfAborted()"),
        ("abort 后没清理句柄", "临时文件、流、连接残留", "finally 里统一释放"),
    ],
    q=[
        ("AbortController 的取消属于？", ["强制中断线程", "协作式：任务自己检查信号并停止", "垃圾回收", "进程信号"], 1,
         "JS 没有从外部终止同步代码的机制，任务必须配合。"),
        ("AbortSignal.any([a, b]) 表示？", ["两个都触发才取消", "任一触发即取消", "忽略所有信号", "合并成新超时"], 1,
         "常用于把「用户取消」与「服务关闭」两个来源合并。"),
    ],
    pr=("示例中 job('A') 会正常完成吗？", ["会", "不会，10ms 后被 abort", "取决于机器", "会打印两次"], 1,
        "不会，10ms 后被 abort", "timers/promises 监听 signal，abort 时以 AbortError 拒绝该次等待。"),
    f=("for (const row of rows) {\n  signal.___()  // 同步检查取消\n  process(row)\n}", ["throwIfAborted"], "在同步循环里设置取消检查点。",
       "没有检查点的 CPU 循环无法响应 abort，这是协作式取消的固有约束。"),
    e=[
        ("基础：给长循环加检查点", "写一个处理十万条数据的循环，让它在 abort 后尽快停下并打印已处理数量。", ["每 1000 条检查一次", "捕获 AbortError"], "for (let i = 0; i < 1e5; i++) { if (i % 1000 === 0) signal.throwIfAborted(); work(i) }", "检查点密度决定取消响应延迟，要在开销与灵敏度之间取平衡。"),
        ("进阶：把关闭信号与请求信号合并", "用 AbortSignal.any 组合 SIGTERM 关闭信号与单次请求超时，验证任一方触发都能取消任务。", ["SIGTERM 里 abort controller", "注意 reason 区分来源"], "const signal = AbortSignal.any([shutdown.signal, AbortSignal.timeout(1000)])", "reason 能告诉你取消来自哪里，便于日志分类与指标统计。"),
    ],
    c4=["取消是协作式协议，signal 只广播状态", "AbortSignal.timeout / any / throwIfAborted 覆盖常见场景", "长循环要有检查点，流要在 abort 时 destroy", "把同一个 signal 透传到所有下游，finally 里统一清理"],
    sm="取消做对之后，L3 用一个带并发上限和取消能力的任务队列收束。",
)

C[35] = dict(
    sh="capstone",
    o="把 L3 的四块能力——微任务调度、并发上限、可重试错误、协作式取消——压进一个调度器。验收标准不是「能跑完」，而是：并发不超上限、结果顺序稳定、取消后不再启动新任务、失败任务按分类重试且不影响其它任务。",
    l="如果队列里有 20 个任务、并发上限 3，中途收到 abort，调度器应该在多久内停下？已经启动的任务要不要等它完成？重试次数怎么计入统计？",
    s=[
        ("结构：队列 + worker + 状态", "用一个游标指向下一个任务，固定数量 worker 循环取值；每个任务的执行包一层 withRetry；用统一 signal 控制整体取消；结果写回预分配数组，统计成功/失败/重试次数。"),
        ("取消与收尾语义", "abort 后不再从队列取新任务，已在途任务收到同一个 signal 自行退出；不要把「被取消」计入失败率，但要在结果里显式标记，便于上层区分「没做」和「做错了」。"),
    ],
    c=("带上限、重试与取消的调度器", r"""const delay = ms => new Promise(r => setTimeout(r, ms))

async function schedule(tasks, { limit = 3, retries = 1, signal } = {}) {
  const out = new Array(tasks.length).fill(null)
  const stats = { ok: 0, failed: 0, cancelled: 0, retries: 0 }
  let cursor = 0

  async function worker() {
    while (cursor < tasks.length) {
      if (signal?.aborted) return
      const i = cursor++
      let attempt = 0
      while (true) {
        try {
          out[i] = await tasks[i](signal)
          stats.ok++
          break
        } catch (e) {
          if (e.name === 'AbortError' || signal?.aborted) { stats.cancelled++; break }
          if (attempt++ >= retries) { stats.failed++; out[i] = { error: e.message }; break }
          stats.retries++
          await delay(5 * attempt)
        }
      }
    }
  }
  await Promise.all(Array.from({ length: limit }, worker))
  return { out, stats }
}

const tasks = Array.from({ length: 8 }, (_, i) => async () => {
  await delay(10)
  return i * i
})
const { out, stats } = await schedule(tasks, { limit: 3, retries: 1 })
console.log('结果:', out.join(','))
console.log('统计:', JSON.stringify(stats))""", "结果: 0,1,4,9,16,25,36,49\n统计: {\"ok\":8,\"failed\":0,\"cancelled\":0,\"retries\":0}"),
    t=[("验收用例", ["场景", "期望", "考的能力"], [
        ["20 任务 / limit 3", "峰值并发 3，顺序不乱", "并发池"],
        ["中途 abort", "不再启动新任务，在途自行退出", "取消传播"],
        ["偶发失败 1 次", "重试成功且计入 retries", "错误分类"],
        ["持续失败", "计入 failed，不影响其它任务", "错误隔离"],
    ])],
    p="调度器把「在途数量」变成了一个显式不变量：无论队列多长，worker 数固定。取消与重试都必须围绕这个不变量设计——重试会延长在途时间，取消要防止队列继续被消费，否则上限仍会被间接突破。",
    pf=[
        ("abort 后继续取任务", "只在任务内部检查了信号", "worker 取任务前也要检查 signal.aborted"),
        ("把取消计入失败率", "指标语义被污染", "分开统计 cancelled 与 failed"),
        ("重试无上限", "故障期间在途任务持续积压", "设重试预算与退避"),
    ],
    q=[
        ("调度器里取消检查应该放在？", ["只在任务内部", "取任务前与任务内部都要", "只在 finally", "不需要"], 1,
         "只查任务内部会导致已取消后仍不断从队列取新任务。"),
        ("为什么结果要写回预分配数组？", ["更省内存", "保证输出顺序与输入一致", "自动去重", "方便 JSON 序列化"], 1,
         "并发完成顺序与提交顺序无关，按下标写回才稳定。"),
    ],
    pr=("limit=3 且 8 个任务时，峰值在途数是？", ["8", "3", "1", "不确定"], 1,
        "3", "只有 3 个 worker 循环取任务，与队列长度无关。"),
    f=("if (___?.aborted) return  // 取任务前先检查", ["signal"], "取消后停止消费队列。",
       "它与任务内部的 throwIfAborted 配合，才能让取消既及时又不留尾巴。"),
    e=[
        ("基础：补取消测试", "给调度器加 AbortController，在中途 abort，打印 stats 并说明在途任务的命运。", ["观察 cancelled 计数", "确认 cursor 不再前进"], "const c = new AbortController()\nsetTimeout(() => c.abort(), 25)\nawait schedule(tasks, { limit: 3, signal: c.signal })", "在途任务收到同一 signal 自行抛 AbortError，队列停止消费。"),
        ("进阶：加优先级与超时", "给任务加 priority 与单次超时，要求高优先级先入队、超时按取消处理。", ["先排序再调度", "用 AbortSignal.timeout 合并"], "const s = AbortSignal.any([outer, AbortSignal.timeout(50)])", "优先级改变的是入队顺序，不改变在途上限这个不变量。"),
    ],
    c4=["调度器 = 固定 worker + 队列游标 + 结果按序写回", "取消要在取任务前与任务内双重检查", "重试需预算与退避，且不能突破并发上限", "cancelled / failed / retries 分开统计，指标才有意义"],
    sm="异步阶段收束。从这里开始处理「比内存大、比请求久」的数据：流、背压与网络字节。",
)

C[36] = dict(
    o="Node 里的流不是「读文件的另一种写法」，而是一套有状态、有事件契约的抽象：Readable 生产、Writable 消费、Duplex 双向、Transform 边读边改。这一讲先把四种流与它们的两种模式讲清。",
    l="为什么加了 data 监听后数据就开始自己流出来？为什么 pipe 之后还要监听 error？为什么同一个流不能既用 for await 又用 on('data')？",
    s=[
        ("四种类型与两种模式", "Readable/Writable/Duplex/Transform 是按能力划分；流动模式（flowing）靠 data 事件主动推送，暂停模式（paused）靠 read() 或 for await 主动拉取。切换模式会改变数据消费方式，混用容易丢数据。"),
        ("事件契约", "Readable 有 data/end/readable/error；Writable 有 drain/finish/error；pipe 负责把两者连起来并转发背压，但不会自动转发错误。任何一条管道都要在每一段上处理 error，否则一段失败会让整条链路静默挂住。"),
    ],
    c=("流动模式与拉取模式", r"""import { Readable } from 'node:stream'

const flowing = Readable.from(['a', 'b', 'c'])
flowing.on('data', chunk => console.log('flowing:', chunk))
flowing.on('end', () => console.log('flowing end'))
await new Promise(r => flowing.on('end', r))

const paused = Readable.from(['x', 'y', 'z'])
for await (const chunk of paused) console.log('paused:', chunk)

const duplexish = Readable.from([1, 2, 3])
console.log('是否 Readable:', duplexish.readable === true)
console.log('对象模式:', duplexish.readableObjectMode)""", "flowing: a\nflowing: b\nflowing: c\nflowing end\npaused: x\npaused: y\npaused: z\n是否 Readable: true\n对象模式: true"),
    t=[("四种流", ["类型", "能力", "例子"], [
        ["Readable", "被读取", "fs.createReadStream、http.IncomingMessage"],
        ["Writable", "被写入", "fs.createWriteStream、http.ServerResponse"],
        ["Duplex", "读写兼有", "net.Socket"],
        ["Transform", "读进后改写再输出", "zlib.createGzip、自定义转换器"],
    ])],
    p="流内部维护一个缓冲区与状态机：生产速度超过消费速度时，缓冲超过 highWaterMark，write() 返回 false；下游 drain 事件后再继续。这个「生产者主动询问是否还能写」的机制，就是背压的雏形。",
    pf=[
        ("混用 on('data') 与 for await", "两种模式切换导致数据丢失", "一条链路只用一种消费方式"),
        ("pipe 后不监听 error", "某段失败无处上报，链路静默挂死", "每段都注册 error，或用 pipeline()"),
        ("以为 end 等于关闭底层资源", "end 只是数据读完", "需要时显式 destroy / close"),
    ],
    q=[
        ("Transform 流的特点是？", ["只读", "只写", "读入数据、转换后输出", "只能处理字符串"], 2,
         "它是 Duplex 的特例，_transform 里把输入写成输出。"),
        ("pipe 会自动转发 error 吗？", ["会", "不会，需要每段单独处理或用 pipeline", "只在对象模式会", "由 Node 版本决定"], 1,
         "这正是官方推荐 stream.pipeline 的原因：它统一处理错误与销毁。"),
    ],
    pr=("Readable.from(['a','b']) 默认是什么模式？", ["流动", "暂停，需消费才流动", "关闭", "错误"], 1,
        "暂停，需消费才流动", "只有添加 data 监听、pipe 或 for await 之后才开始真正产出数据。"),
    f=("import { pipeline } from 'node:stream/promises'\nawait ___(readable, transform, writable)", ["pipeline"], "把多段流串起来并统一处理错误与销毁。",
       "pipeline 在任一环节出错时销毁整条链路，比手写 pipe 链安全得多。"),
    e=[
        ("基础：对比两种消费方式", "用同一个 Readable 分别以 on('data') 与 for await 读取，说明模式切换发生在哪一步。", ["不要在同一实例上混用", "观察 end 事件"], "const r = Readable.from([1,2,3])\nfor await (const v of r) console.log(v)", "for await 走异步迭代器接口，属于主动拉取语义。"),
        ("进阶：用 pipeline 处理错误", "构造一段中途抛错的 Transform，验证 pipeline 会销毁上下游且 Promise 被拒绝。", ["对比手写 pipe", "检查 destroy 是否被调用"], "await pipeline(src, badTransform, dest)", "错误传播与资源销毁，是流链路里最容易被漏掉的两件事。"),
    ],
    c4=["四种流按能力划分，流动/暂停是按消费方式划分", "一条链路只用一种消费模式，避免丢数据", "pipe 不转发 error，优先用 stream/promises 的 pipeline", "end/finish 表示数据结束，不等于底层句柄已释放"],
    sm="类型契约清楚了，下一讲把最关键的机制补上：highWaterMark 与背压。",
)

C[37] = dict(
    o="背压是流设计里最容易被跳过、也最容易在大数据量下出事的部分：生产快、消费慢时，不减速就会让缓冲区无限膨胀。这一讲把 highWaterMark、write() 返回值、drain 事件与 pipe 的传播链串成一条闭环。",
    l="为什么 fastProducer.pipe(slowConsumer) 不会把内存撑爆？手写循环里什么时候该停下等 drain？为什么 read() 返回 null 不代表数据结束？",
    s=[
        ("水位线与写返回值", "highWaterMark 是缓冲区的目标上限（字节或对象数），不是硬上限。Writable.write() 在缓冲超过水位时返回 false，这是一个「请暂停生产」的信号，不是错误。收到 false 后应停止写入，等 drain 事件再继续。"),
        ("pipe 如何传播背压", "pipe 内部监听 data，把 dest.write() 的返回值作为暂停/恢复依据：返回 false 就 src.pause()，dest 触发 drain 再 src.resume()。整条链路因此自动按最慢的一段速度运行，内存保持有界。"),
    ],
    c=("手写一次带背压的写入", r"""import { Writable } from 'node:stream'
import { once } from 'node:events'

const slow = new Writable({
  highWaterMark: 4,
  write(chunk, _enc, cb) { setTimeout(cb, 5) },  // 模拟慢消费
})

let written = 0, waits = 0
for (let i = 0; i < 20; i++) {
  const ok = slow.write(`row-${i}\n`)
  written++
  if (!ok) { waits++; await once(slow, 'drain') }
}
slow.end()
await once(slow, 'finish')
console.log('写入行数:', written)
console.log('等待 drain 次数:', waits)
console.log('水位线:', slow.writableHighWaterMark)""", "写入行数: 20\n等待 drain 次数: 若干次（取决于写入节奏）\n水位线: 4"),
    t=[("背压关键信号", ["信号", "含义", "该做什么"], [
        ["write() 返回 false", "缓冲超过水位", "暂停生产，等 drain"],
        ["drain 事件", "缓冲已回落到可继续", "恢复生产"],
        ["read() 返回 null", "当前暂无数据，不代表结束", "等 readable 事件"],
        ["end / finish", "数据生产/消费完毕", "收尾与关闭资源"],
    ])],
    p="背压把「速度匹配」从应用层下沉到流协议：每一段都能向上游表达自己的处理能力，无需中心调度。它的代价是协议必须被遵守——只要有一环忽略 write() 返回值继续狂写，内存就会被这一环的缓冲吃光。",
    pf=[
        ("忽略 write() 返回值", "缓冲无限增长，最终 OOM", "检查返回值并 await drain"),
        ("把 read() === null 当成结束", "提前终止读取，丢数据", "等 readable 或用 for await"),
        ("把 highWaterMark 当硬上限", "它只是触发 false 的阈值", "按信号协作，不依赖精确容量"),
    ],
    q=[
        ("Writable.write() 返回 false 表示？", ["写入失败", "缓冲超过水位，应暂停生产", "流已关闭", "数据类型错误"], 1,
         "它不是错误，是背压信号；错误通过 error 事件或回调传递。"),
        ("pipe 为什么能自动限速？", ["内部限速定时器", "按目标 write() 返回值 pause/resume 源流", "压缩数据", "丢弃多余数据"], 1,
         "最慢的一段决定整条链路的速度。"),
    ],
    pr=("read() 返回 null 说明？", ["数据已全部结束", "当前缓冲区没有可用数据", "发生错误", "流被销毁"], 1,
        "当前缓冲区没有可用数据", "应等待 readable 事件或改用异步迭代，end 事件才表示真正结束。"),
    f=("if (!dest.write(chunk)) await ___(dest, 'drain')", ["once"], "等待目标缓冲回落后恢复生产。",
       "once 来自 node:events，把事件转成一次性的 Promise，写循环里非常常用。"),
    e=[
        ("基础：把示例改成流式管道", "用 Readable.from 生成数据、Transform 转换、Writable 慢消费，验证整条链路内存稳定。", ["用 pipeline 串联", "观察 peak 内存"], "await pipeline(Readable.from(data), transform, slow)", "链路里任一环遵守背压，整条管道就按最慢者速度推进。"),
        ("进阶：制造一次无背压的 OOM 风险", "写一个忽略 write 返回值的循环，记录可写缓冲长度变化，再改成等待 drain 对比。", ["观察 writableLength", "数据块加大更明显"], "while (i < 1e5) dest.write(Buffer.alloc(1024))", "writableLength 会持续上涨；加 drain 等待后保持有界。"),
    ],
    c4=["highWaterMark 是触发写暂停的阈值，不是硬容量", "write() === false 时暂停，等 drain 再恢复", "pipe 通过 pause/resume 自动传播背压", "忽略背压信号是流式处理里最常见的 OOM 根因"],
    sm="背压闭环成立，下一讲写自己的 Transform 并支持对象模式。",
)

C[38] = dict(
    o="业务里真正有价值的流，往往是自己写的那一段：逐行解析、字段脱敏、格式转换、聚合窗口。Transform 把「读进来 → 改一下 → 写出去」标准化，对象模式还让流能直接传对象而不必编码成字节。",
    l="日志行是不定长的，为什么不能简单按 chunk 切？对象模式下 highWaterMark 的单位是什么？为什么 _transform 里必须调用 callback 且只能调一次？",
    s=[
        ("_transform 与 _flush", "_transform(chunk, enc, cb) 收到一段数据，用 this.push(...) 输出零个或多个结果，最后调用 cb() 表示这段处理完；cb(err) 表示失败。_flush(cb) 在流结束前调用，用来输出残留缓冲区（如最后一行没换行的数据）。"),
        ("对象模式与状态", "设置 readableObjectMode / writableObjectMode 为 true 后，chunk 是任意 JS 对象，highWaterMark 按对象个数计。跨 chunk 的状态（半行、半帧、累计计数）要放在实例字段上，而不是闭包局部变量里随用随丢。"),
    ],
    c=("一个逐行解析 + 过滤的 Transform", r"""import { Transform, Readable } from 'node:stream'
import { pipeline } from 'node:stream/promises'

class LineFilter extends Transform {
  constructor(keyword) {
    super({ readableObjectMode: true })
    this.keyword = keyword
    this.rest = ''
  }
  _transform(chunk, _enc, cb) {
    this.rest += String(chunk)
    const lines = this.rest.split('\n')
    this.rest = lines.pop()          // 保留最后一段不完整的行
    for (const line of lines) {
      if (line.includes(this.keyword)) this.push({ line, length: line.length })
    }
    cb()
  }
  _flush(cb) {
    if (this.rest.includes(this.keyword)) this.push({ line: this.rest, length: this.rest.length })
    cb()
  }
}

const src = Readable.from(['INFO ok\nERROR ', 'disk full\nWARN low\nERROR end'])
const out = []
await pipeline(
  src,
  new LineFilter('ERROR'),
  async function* (iterable) { for await (const x of iterable) out.push(x) },
)
console.log(JSON.stringify(out))""", "[{\"line\":\"ERROR disk full\",\"length\":15},{\"line\":\"ERROR end\",\"length\":9}]"),
    t=[("Transform 契约", ["钩子", "何时调用", "必须做"], [
        ["_transform", "每收到一段数据", "push 结果并调用 cb 一次"],
        ["_flush", "输入结束前", "输出残留缓冲"],
        ["_destroy", "销毁时", "释放外部资源"],
        ["callback(err)", "任意时刻出错", "让 pipeline 统一销毁链路"],
    ])],
    p="流的 chunk 边界由生产者决定，与业务记录边界（行、帧、JSON 对象）没有对应关系。因此任何「按记录解析」的 Transform 都必须自己维护跨 chunk 的残留状态，这也是 _flush 存在的意义——否则最后一条不带分隔符的记录会被静默丢掉。",
    pf=[
        ("按 chunk 直接 split 丢数据", "记录跨 chunk 被切断", "实例上保留 rest，_flush 里收尾"),
        ("_transform 忘记调 callback", "流永久挂起", "所有分支都要走到 cb"),
        ("对象模式混用字节与对象", "下游收到非预期类型", "明确设置两端 ObjectMode"),
    ],
    q=[
        ("_flush 的典型用途是？", ["初始化状态", "输出最后一段不带分隔符的残留数据", "关闭文件", "重置水位线"], 1,
         "它是保证不丢最后一条记录的关键钩子。"),
        ("对象模式下 highWaterMark 按什么计？", ["字节数", "对象个数", "字符数", "行数"], 1,
         "对象模式下缓冲区按对象数量衡量，与字节模式语义不同。"),
    ],
    pr=("示例中「ERROR 」跨了两个 chunk，最终会被合并成？", ["丢掉", "ERROR disk full", "ERROR 与 disk full 两条", "报错"], 1,
        "ERROR disk full", "rest 保留了前半段，与下一 chunk 拼接后才按换行切分。"),
    f=("_flush(cb) {\n  if (this.rest) this.___(this.rest)\n  cb()\n}", ["push"], "把残留数据输出到下游。",
       "push(null) 表示结束，但 Transform 的结束由框架处理，这里只需 push 普通值。"),
    e=[
        ("基础：写字段脱敏 Transform", "接收对象流，把 phone 字段中间四位替换成 ****，保持对象模式输出。", ["设置 writableObjectMode", "不要修改原对象"], "_transform(obj, _, cb) { this.push({ ...obj, phone: mask(obj.phone) }); cb() }", "对象模式下直接处理 JS 值，避免 JSON 编解码开销。"),
        ("进阶：实现滑动窗口聚合", "写一个 Transform，按每 100 条记录输出一次统计（数量、平均值），并在 _flush 里输出不足 100 的尾批。", ["实例上保存累加器", "尾批处理不能漏"], "_flush(cb) { if (this.count) this.push(this.summary()); cb() }", "有状态转换器的正确性主要在收尾，而不是中间过程。"),
    ],
    c4=["_transform 处理一段、this.push 输出、cb() 收尾，三者缺一不可", "跨 chunk 的残留状态放实例字段，_flush 里输出", "对象模式按对象个数衡量水位", "chunk 边界不等于业务记录边界，所有解析器都要自己对齐"],
    sm="自定义转换器就绪，下一讲把它用在真正的大文件上：恒定内存处理。",
)

C[39] = dict(
    o="「文件比内存大」是服务端常态。这一讲把逐行读取、编码、写入与内存边界放到同一套实验里：用流 + 异步迭代把处理内存压到与文件总量无关，并解释 readline、StringDecoder 与 pipeline 各自负责什么。",
    l="一个 4GB 日志要统计 ERROR 数量，readFile 显然不行；那 createReadStream 就一定安全吗？如果某一行有 200MB 呢？如果编码是多字节中文呢？",
    s=[
        ("恒定内存的三个条件", "读取用流而不是整体 Buffer；解析按记录边界而不是按 chunk；写出用背压感知的 pipeline 而不是攒数组。三者都满足时，峰值内存主要取决于「单条记录长度 + 水位线缓冲」，与文件总量无关。"),
        ("编码与异常长的行", "readline 的 crlfDelay: Infinity 能正确处理 CRLF 跨 chunk；StringDecoder 处理多字节字符被切断的问题。极端长行是内存上限的真实威胁，生产里要设单行长度上限并单独记录，而不是无限拼接。"),
    ],
    c=("流式统计一个大文件", r"""import { createReadStream, createWriteStream } from 'node:fs'
import { createInterface } from 'node:readline'
import { Transform } from 'node:stream'
import { pipeline } from 'node:stream/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { writeFile } from 'node:fs/promises'

const src = join(tmpdir(), 'big-lines-demo.log')
await writeFile(src, Array.from({ length: 5000 }, (_, i) =>
  `${i % 7 === 0 ? 'ERROR' : 'INFO'} line ${i}`).join('\n'))

const rl = createInterface({ input: createReadStream(src), crlfDelay: Infinity })
let errors = 0, total = 0
for await (const line of rl) {
  total++
  if (line.startsWith('ERROR')) errors++
}
console.log('总行数:', total, 'ERROR:', errors)
console.log('峰值内存只与单行长度相关，不随总行数增长')

const out = join(tmpdir(), 'big-lines-summary.txt')
await pipeline(
  createReadStream(src),
  new Transform({ transform(c, _e, cb) { cb(null, String(c).toUpperCase()) } }),
  createWriteStream(out),
)
console.log('转换写出完成')""", "总行数: 5000 ERROR: 715\n峰值内存只与单行长度相关，不随总行数增长\n转换写出完成"),
    t=[("大文件处理选型", ["方案", "峰值内存", "适用"], [
        ["readFile + split", "与文件大小成正比", "小文件"],
        ["createReadStream + readline", "单行长度 + 缓冲", "逐行日志"],
        ["pipeline + Transform", "水位线 + 单块", "转换/压缩/脱敏"],
        ["按字节随机访问", "固定", "有索引的二进制格式"],
    ])],
    p="Node 的流把「读取」变成拉取模型，readline 再把字节流还原成记录流。内存有界的前提是任何一层都不做全量聚合：统计用累加器而不是数组，转换逐块输出，写入遵守背压。一旦某层 collect 成数组，前面的努力就全部作废。",
    pf=[
        ("用 readFile 再 split", "整文件进内存且再复制一份数组", "改流式逐行处理"),
        ("统计结果攒数组最后再算", "结果与输入同量级", "用累加器边读边算"),
        ("忽略超长行", "单行可能吃掉全部内存", "设上限、截断并单独记录"),
    ],
    q=[
        ("流式处理的峰值内存主要取决于？", ["文件总大小", "单条记录长度与水位缓冲", "磁盘剩余空间", "CPU 核数"], 1,
         "只要不做全量聚合，内存与文件总量无关。"),
        ("crlfDelay: Infinity 解决什么？", ["压缩率", "CRLF 跨 chunk 被拆开导致多算一行", "编码问题", "背压"], 1,
         "它让 \\r\\n 即使分在两个 chunk 里也被识别为一个换行。"),
    ],
    pr=("示例中 total 与 errors 的数量关系是？", ["errors 恒为 total/7", "大约 total/7 向上取整", "二者相等", "随机"], 1,
        "大约 total/7 向上取整", "每 7 行有一条 ERROR，从 0 开始计数。"),
    f=("const rl = createInterface({ input: createReadStream(p), ___: Infinity })", ["crlfDelay"], "避免 CRLF 被拆到两个 chunk 时误判成两个换行。",
       "readline 会暂存末尾的 \\r，等下一块确认是否是 \\r\\n。"),
    e=[
        ("基础：统计内存占用", "对 10 行与 10 万行的文件分别跑示例，打印 process.memoryUsage().rss 峰值并对比。", ["在循环里采样", "注意 GC 时机"], "console.log(Math.round(process.memoryUsage().rss / 1e6) + 'MB')", "两者应处于同一量级，证明内存与总量无关。"),
        ("进阶：加单行长度上限", "给逐行处理加 1MB 上限，超长行截断并计入 overflow 统计，说明为什么不能无限拼接。", ["记录当前行长度", "超限后丢弃剩余片段"], "if (line.length > 1e6) { overflow++; continue }", "上限把最坏情况变成可预期的常量，是生产级解析器的必要防线。"),
    ],
    c4=["恒定内存 = 流式读 + 按记录解析 + 背压写 + 不全量聚合", "readline 的 crlfDelay 处理跨 chunk 换行，StringDecoder 处理多字节", "超长行是真实内存风险，要设上限并单独统计", "任何一层 collect 成数组都会让前功尽弃"],
    sm="文件层讲完，下一讲下到字节边界：TCP 粘包与协议帧设计。",
)

C[40] = dict(
    o="TCP 是字节流，没有「消息」概念：一次 send 可能被拆成多次 data，也可能几次 send 被合并成一次 data。所有基于 TCP 的协议都必须自己定义帧边界。这一讲实现长度前缀帧，并用它把粘包与半包一次性解决。",
    l="客户端连发两条 JSON，服务端 on('data') 却只收到一段拼在一起的内容；或者收到半条 JSON 解析失败。这不是 Node 的 bug，而是字节流的本来面目。",
    s=[
        ("为什么必须成帧", "内核按 MSS/MTU 与发送时机决定分段，TCP 只保证字节顺序与可靠到达，不保证写入边界。常见成帧方式有三种：固定长度、分隔符（如 \\n，需转义）、长度前缀（最通用，可承载二进制）。"),
        ("状态机式解析", "解析器维护一个累积 buffer 与状态：不足 4 字节头就等；读满头拿到长度后，不足 body 也等；够了就切出一帧交给业务，剩余字节继续下一轮。关键是「不丢剩余、不假设一次 data 恰好一帧」。"),
    ],
    c=("长度前缀帧的编码与解析", r"""function encode(obj) {
  const body = Buffer.from(JSON.stringify(obj), 'utf8')
  const head = Buffer.alloc(4)
  head.writeUInt32BE(body.length)
  return Buffer.concat([head, body])
}

class FrameDecoder {
  constructor(onFrame) { this.buf = Buffer.alloc(0); this.onFrame = onFrame }
  push(chunk) {
    this.buf = this.buf.length ? Buffer.concat([this.buf, chunk]) : chunk
    while (this.buf.length >= 4) {
      const len = this.buf.readUInt32BE(0)
      if (len > 1 << 20) throw new Error('帧过大')
      if (this.buf.length < 4 + len) return       // 半包：等下一块
      const body = this.buf.subarray(4, 4 + len)
      this.onFrame(JSON.parse(body.toString('utf8')))
      this.buf = this.buf.subarray(4 + len)       // 保留剩余字节
    }
  }
}

const frames = []
const dec = new FrameDecoder(f => frames.push(f))
const wire = Buffer.concat([encode({ id: 1 }), encode({ id: 2 })])
// 模拟粘包 + 半包：先给 7 字节，再给剩下的
dec.push(wire.subarray(0, 7))
dec.push(wire.subarray(7))
console.log('解出的帧:', JSON.stringify(frames))""", "解出的帧: [{\"id\":1},{\"id\":2}]"),
    t=[("成帧方式", ["方式", "优点", "局限"], [
        ["固定长度", "解析最简单", "浪费带宽、不适配变长数据"],
        ["分隔符", "文本协议直观", "需转义，二进制不友好"],
        ["长度前缀", "通用、可承载二进制", "要限制最大帧长"],
        ["TLV", "可扩展类型字段", "实现更复杂"],
    ])],
    p="帧解析器的本质是一个有限状态机：读头 → 读体 → 产出 → 循环。把「等待更多字节」显式表达成 return，而不是抛错或丢弃，是它能在任意分片下都正确的原因。长度字段必须有上限，否则一个恶意的 4 字节就能让服务申请巨大内存。",
    pf=[
        ("假设一次 data 就是一条消息", "TCP 没有消息边界", "必须自己成帧并缓存剩余字节"),
        ("长度字段不设上限", "恶意长度导致巨额内存分配", "设 MAX_FRAME 并断开连接"),
        ("用 Buffer.concat 无限累积", "攻击下内存持续增长", "超过上限直接 destroy"),
    ],
    q=[
        ("TCP 保证的是？", ["每次 write 对应一次 data", "字节顺序与可靠到达", "消息边界", "固定延迟"], 1,
         "消息边界必须由应用层协议自己定义。"),
        ("长度前缀解析里，读满头但 body 不足时应该？", ["丢弃已有数据", "保留缓冲并返回，等下一块", "抛解析错误", "按 0 长度处理"], 1,
         "这是半包的正常状态，不是异常。"),
    ],
    pr=("示例中第一次只 push 了 7 字节，会解出帧吗？", ["会解出 1 帧", "不会，等待剩余字节", "报错", "解出空帧"], 1,
        "不会，等待剩余字节", "4 字节头给出的长度大于当前剩余，解析器返回等待下一块。"),
    f=("head.___(body.length)  // 写入 4 字节大端长度", ["writeUInt32BE"], "用网络字节序写长度前缀。",
       "大端序是网络协议惯例；解析端必须用对应的 readUInt32BE。"),
    e=[
        ("基础：换成分隔符协议", "用 \\n 分帧实现同样的解析，并说明 JSON 里含换行时为什么要转义或改用长度前缀。", ["维护 rest", "处理最后无换行的一段"], "const lines = (rest + chunk).split('\\n')\nrest = lines.pop()", "分隔符法对文本友好，但对任意二进制载荷不安全。"),
        ("进阶：用 net 跑真实连接", "写一个 net 服务端与客户端，客户端连发 100 帧并故意拆分 write，验证服务端全部解出。", ["用 net.createServer", "人为切分 Buffer"], "socket.write(wire.subarray(0, 3))\nsetImmediate(() => socket.write(wire.subarray(3)))", "真实 socket 上的分片不可预测，协议必须不依赖它。"),
    ],
    c4=["TCP 是字节流，不保留 write 边界", "长度前缀帧 = 定长头 + 变长体 + 剩余缓存", "半包等待、粘包循环解析，二者用同一个状态机处理", "必须限制最大帧长，防止恶意长度导致内存放大"],
    sm="字节边界立住之后，后面 HTTP/2、RPC、WebSocket 的分帧思路都与此同源。",
)
