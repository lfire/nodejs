# -*- coding: utf-8 -*-
"""第 011–020 讲：语言地基收束、运行时架构与模块系统。"""

C = {}

C[11] = dict(
    o="地基页见过的 for...of、数组展开与解构，再加上生成器，背后是同一个协议：对象只要提供 Symbol.iterator 并返回一个迭代器，就能被所有消费端统一处理。这一讲把迭代协议与生成器的惰性语义讲透，因为流、异步迭代与分页处理都建立在这层抽象上。",
    l="一个百万行的日志文件不可能先读进数组再遍历。你需要的不是更快的循环，而是「要一行给一行」的拉取模型——这正是迭代器与生成器提供的东西。",
    s=[
        ("可迭代、迭代器、可关闭", "可迭代对象有 Symbol.iterator；迭代器有 next() 返回 { value, done }；生成器同时实现两者，并支持 return/throw 提前收尾。for...of 会在 break 时调用 return()，让资源有机会释放。"),
        ("惰性与组合", "生成器只在被拉取时执行，yield 处暂停并保留整个执行上下文。多个生成器可以用 yield* 组合成管道，每一段只处理当前一个值，内存占用与数据总量无关。"),
    ],
    c=("手写可迭代对象与惰性管道", r"""const range = {
  *[Symbol.iterator]() {
    for (let i = 1; i <= 5; i++) yield i
  },
}
console.log([...range], Math.max(...range))

function* take(iterable, n) {
  let i = 0
  for (const v of iterable) {
    if (i++ >= n) return
    yield v
  }
}
function* map(iterable, fn) {
  for (const v of iterable) yield fn(v)
}
const pipeline = take(map(range, x => x * x), 3)
console.log([...pipeline])

function* withCleanup() {
  try { yield 1; yield 2 } finally { console.log('finally: 释放资源') }
}
for (const v of withCleanup()) { if (v === 1) break }""", "[ 1, 2, 3, 4, 5 ] 5\n[ 1, 4, 9 ]\nfinally: 释放资源"),
    cm=("一次性数组 vs 惰性管道", [
        ("数组", "const rows = readAll() // 全部载入\nconst out = rows.map(f).slice(0, 3)", "峰值内存与数据总量成正比。"),
        ("生成器", "const out = [...take(map(readLines(), f), 3)]", "一次只持有一行，且取够三个就停止生产。"),
    ]),
    t=[("三种抽象", ["概念", "必须提供", "谁在消费"], [
        ["可迭代对象", "Symbol.iterator()", "for...of、展开、解构、Array.from"],
        ["迭代器", "next() -> { value, done }", "循环内部、流的读取端"],
        ["生成器", "上面两者 + return/throw", "惰性管道、状态机、协程式写法"],
    ])],
    p="迭代协议把「数据从哪来」与「怎么处理」解耦：消费端只认识 next()，生产端可以是数组、文件行、网络帧或无限序列。Node 的 Readable 在异步版本里沿用了同样的拉取思路，区别只是 next() 返回 Promise，即 async iterator。",
    pf=[
        ("把生成器当数组重复遍历", "迭代器是单次消费，用完 done 恒为 true", "每次遍历重新调用 Symbol.iterator()"),
        ("break 后资源没释放", "忘记在 finally 里清理", "把清理放进生成器的 finally，for...of 会调用 return()"),
        ("管道里意外全量缓冲", "某一步用了 [...iterable] 或 Array.from", "保持每一步都是 yield 转发"),
    ],
    q=[
        ("for...of 在 break 时会对生成器做什么？", ["什么都不做", "调用迭代器的 return()，触发 finally", "抛异常", "重置迭代器"], 1,
         "这是生成器能做资源清理的关键机制。"),
        ("生成器相比数组管道最大的优势是？", ["语法更短", "惰性求值，峰值内存与数据总量无关", "运行更快", "自动并行"], 1,
         "它一次只处理一个值，且下游可以提前停止上游生产。"),
    ],
    pr=("[...take(map(range, x => x * x), 3)] 的结果是？", ["[1,4,9,16,25]", "[1,4,9]", "[1,2,3]", "无限循环"], 1,
        "[1,4,9]", "take 取满三个后 return，map/range 都随之停止，平方值只计算了前三个。"),
    f=("function* gen() { ___ 1; yield 2 }", ["yield"], "在函数体内产出一个值并暂停执行。",
       "yield 会保留局部变量与执行位置，下一次 next() 从原处继续，这正是惰性语义的来源。"),
    e=[
        ("基础：实现自定义可迭代", "给一个对象加 Symbol.iterator，让它能被展开与 for...of 消费。", ["方法名要写成计算属性", "别忘了 return { value, done }"], "const o = { *[Symbol.iterator]() { yield 'a'; yield 'b' } }\nconsole.log([...o])", "生成器方法同时返回迭代器，是最简洁的实现方式。"),
        ("进阶：给管道加资源清理", "写一个逐行读取的生成器，在 finally 里关闭文件句柄，验证 break 时会触发。", ["用 fs.openSync / readline 模拟", "重点验证 finally"], "function* lines() {\n  console.log('open')\n  try { yield 'a'; yield 'b' } finally { console.log('close') }\n}", "提前退出时 for...of 调用 return()，finally 保证句柄不泄漏。"),
    ],
    c4=["可迭代提供 Symbol.iterator，迭代器提供 next()，生成器两者兼备", "生成器惰性求值，一次只持有一个值", "for...of 提前退出会调用 return()，finally 可用于释放资源", "async iterator 是同一模型在异步 IO 上的版本"],
    tm=("惰性求值", "只在消费端拉取时才计算下一个值，未消费的部分完全不产生开销。"),
    sm="迭代协议是后面 Stream、异步迭代与背压的语言基础。下一讲把它推到异步：Promise 状态机。",
)

C[12] = dict(
    o="Promise 不是「更好看的回调」，它是一台有明确状态与调度规则的机器：pending 只能单向迁移一次，then 返回新 Promise，回调永远在微任务队列里执行。把这些规则写清楚，A+ 实现、并发组合与 unhandledRejection 都不再靠背。",
    l="为什么 then 里的 console.log 比 setTimeout 先打印？为什么 Promise.resolve().then(() => { throw ... }) 不会被外层 try/catch 接住？答案在状态机与微任务调度里。",
    s=[
        ("三态与不可变结果", "Promise 从 pending 迁移到 fulfilled 或 rejected 后就锁定结果与原因，后续 then 直接消费已 settled 的值。resolve 传入另一个 Promise 时会「跟随」它的状态，这是链式传播的基础。"),
        ("then 返回新 Promise 与微任务", "then 的回调返回值决定新 Promise 的状态；抛错则 rejected。回调按规范进入微任务队列，因此在当前同步栈清空后、下一个宏任务之前执行。这个调度顺序解释了绝大多数输出题。"),
    ],
    c=("把状态机与调度顺序跑一遍", r"""const p = new Promise((resolve) => {
  console.log('[1] executor 同步执行')
  resolve('A')
})
console.log('[2] resolve 之后仍是同步代码')

p.then(v => { console.log('[4] then:', v); return v + 'B' })
 .then(v => console.log('[5] 链式:', v))

Promise.reject(new Error('boom'))
  .catch(e => { console.log('[6] catch:', e.message); return 'recovered' })
  .then(v => console.log('[7] 恢复:', v))

setTimeout(() => console.log('[8] 定时器'), 0)
console.log('[3] 同步栈结束')""", "[1] executor 同步执行\n[2] resolve 之后仍是同步代码\n[3] 同步栈结束\n[4] then: A\n[6] catch: boom\n[5] 链式: AB\n[7] 恢复: recovered\n[8] 定时器"),
    t=[("组合器的失败语义", ["组合器", "成功条件", "失败/注意"], [
        ["Promise.all", "全部 fulfilled，结果按输入顺序", "任一 rejected 立即失败，其余仍在跑"],
        ["Promise.allSettled", "永远 fulfilled", "返回每项 status/value/reason"],
        ["Promise.race", "第一个 settled", "第一个 rejected 即失败"],
        ["Promise.any", "第一个 fulfilled", "全部失败才 AggregateError"],
    ])],
    p="Promise 的核心是「把一次未来结果的订阅与执行解耦」：executor 同步运行，回调异步调度；状态锁定保证订阅时机不影响结果。微任务队列在每次调用栈清空后被排空，因此链式 then 会在同一个 tick 内连续执行完，排在其后的定时器要等下一轮循环。",
    pf=[
        ("用 try/catch 接 then 里的异常", "异常发生在微任务，栈已不同", "用 .catch 或 async 内 await + try/catch"),
        ("Promise.all 里一个失败就以为其它任务取消", "其它 Promise 仍会继续执行", "需要取消就配 AbortSignal"),
        ("忘记 return 导致链断掉", "then 回调没返回内层 Promise", "显式 return，让链等待内层完成"),
    ],
    q=[
        ("then 回调在什么时机执行？", ["注册时同步执行", "当前同步栈清空后的微任务队列", "下一个宏任务", "进程退出前"], 1,
         "规范保证异步调度，因此 Promise 不会出现「同步/异步不一致」的竞态。"),
        ("Promise.all 中一个 Promise rejected 后，其余任务会？", ["被自动取消", "继续执行，只是结果不再被采用", "一起 rejected", "转为 allSettled"], 1,
         "Promise 没有内建取消语义，这正是 AbortController 存在的原因。"),
    ],
    pr=("示例中 [3] 与 [4] 谁先打印？", ["[4] 先", "[3] 先", "顺序不定", "都不会"], 1,
        "[3] 先", "同步栈先跑完，微任务队列随后排空；then 回调虽已注册，也不会插到同步代码前面。"),
    f=("Promise.resolve(1).___(v => v + 1).then(console.log)", ["then"], "订阅结果并返回新的 Promise。",
       "then 返回的新 Promise 由回调返回值决定状态，这才让链式调用成为可能。"),
    e=[
        ("基础：实现一个最小 then", "写一个 MyPromise 类，支持构造、resolve、then 链式与微任务调度（用 queueMicrotask）。", ["状态只能迁移一次", "用 queueMicrotask 保证异步"], "class MyPromise {\n  constructor(exec) { this.state = 'pending'; exec(v => this._resolve(v)) }\n  _resolve(v) { this.state = 'fulfilled'; this.value = v }\n  then(fn) { return new MyPromise(res => queueMicrotask(() => res(fn(this.value)))) }\n}", "重点是状态锁定 + 回调异步化，这两点决定所有上层行为。"),
        ("进阶：对比 all 与 allSettled", "构造三个任务（其中一个失败），分别用 all / allSettled 处理并说明适用场景。", ["批量接口用 all + 快速失败", "报表类用 allSettled"], "const rs = await Promise.allSettled([ok(), bad(), ok()])\nconsole.log(rs.map(r => r.status))", "部分结果仍有价值时用 allSettled；强依赖全部成功时用 all。"),
    ],
    c4=["Promise 三态单向迁移一次，结果锁定", "executor 同步执行，then 回调走微任务队列", "then 返回新 Promise，返回值/抛错决定下一环状态", "组合器失败语义不同；all 不取消其余任务"],
    tm=("微任务队列", "调用栈清空后立即排空的高优先级回调队列，Promise 回调与 queueMicrotask 都在这里执行。"),
    sm="状态机清楚了，async/await 就只是它的语法层。下一讲把错误传播与并发组合一起补齐。",
)

C[13] = dict(
    o="async/await 让异步代码看起来像同步代码，但「看起来」正是风险所在：一个 await 串行化一段流程，一串 await 就可能把本来可以并行的请求排队。这一讲同时解决错误传播和并发组合，让写法既好读又不牺牲吞吐。",
    l="两个互不依赖的下游各要 100ms，用两次 await 就是 200ms；用 Promise.all 是 100ms。而在循环里无脑 await，更是把并发度直接降到 1。",
    s=[
        ("await 到底等什么", "await 会把当前函数剩余部分包装成微任务续体，注册到被等待值的 then 上；遇到非 Promise 值也会包装成已 fulfilled 的 Promise。它让出的是当前 async 函数的执行权，不是阻塞线程。"),
        ("并发组合与错误边界", "无依赖的任务先发起再一起 await；有上限的批量任务用分批或信号量。await 只能在 async 函数或模块顶层使用，try/catch 能接住该 await 的 rejection，但接不住未 return 的旁路 Promise。"),
    ],
    c=("串行、并行与分批的实际耗时", r"""const delay = (ms, v) => new Promise(r => setTimeout(() => r(v), ms))

async function serial() {
  const a = await delay(30, 'A')
  const b = await delay(30, 'B')
  return a + b
}
async function parallel() {
  const pa = delay(30, 'A')
  const pb = delay(30, 'B')
  return (await pa) + (await pb)
}
async function batched(items, limit) {
  const out = []
  for (let i = 0; i < items.length; i += limit) {
    out.push(...await Promise.all(items.slice(i, i + limit).map(delay30)))
  }
  return out
}
const delay30 = (v) => delay(30, v)
console.time('serial'); console.log(await serial()); console.timeEnd('serial')
console.time('parallel'); console.log(await parallel()); console.timeEnd('parallel')
console.log(await batched([1, 2, 3, 4, 5], 2))""", "AB\nserial: 约 60ms\nAB\nparallel: 约 30ms\n[ 1, 2, 3, 4, 5 ]"),
    cm=("循环里的两种写法", [
        ("串行", "for (const id of ids) {\n  rows.push(await fetchRow(id))\n}", "易读但总耗时是单次耗时 × 数量。"),
        ("有限并发", "for (let i = 0; i < ids.length; i += 8) {\n  rows.push(...await Promise.all(\n    ids.slice(i, i + 8).map(fetchRow)))\n}", "分批把并发度控制在 8，既不压垮下游也不退化成串行。"),
    ]),
    t=[("组合方式选型", ["场景", "推荐写法", "原因"], [
        ["任务互不依赖", "先发起，再 Promise.all", "总耗时取决于最慢的一个"],
        ["数量大且下游有限流", "分批 / 信号量", "避免瞬时打满连接池"],
        ["有严格先后顺序", "逐个 await", "后一步依赖前一步结果"],
        ["允许部分失败", "allSettled", "保留可用结果"],
    ])],
    p="async 函数返回 Promise，await 相当于把后续代码注册为续体。引擎在 await 处暂停的是函数帧而非线程，事件循环仍可处理其它回调。理解这一点就能解释「为什么 await 不会阻塞定时器」，也能解释「为什么在循环里 await 会串行」。",
    pf=[
        ("循环里逐个 await 导致超时", "并发度被降到 1", "分批 Promise.all 或并发池"),
        ("忘记 await 导致异常丢失", "旁路 Promise 的 rejection 无人处理", "return / await 每一条分支"),
        ("try/catch 包不住错误", "错误发生在未被 await 的分支或回调里", "确保异步操作都在 await 链上"),
    ],
    q=[
        ("两个无依赖的 100ms 请求，用两次 await 的总耗时约是？", ["100ms", "200ms", "取决于 CPU", "0ms"], 1,
         "第二次请求在第一次结束后才发起；先发起再一起 await 才是 100ms。"),
        ("顶层 await 可以在哪里使用？", ["任意 CommonJS 文件", "ESM 模块顶层", "任意回调函数内", "只有浏览器"], 1,
         "ESM 求值阶段支持顶层 await，CommonJS 需要包一层 async 函数。"),
    ],
    pr=("示例中 serial 与 parallel 的耗时比约为？", ["1:1", "2:1", "1:2", "不确定"], 1,
        "2:1", "串行把两段 30ms 相加；并行让两段等待重叠，只花最慢的那段时间。"),
    f=("const [a, b] = await Promise.___([taskA(), taskB()])", ["all"], "把多个 Promise 聚合成一个结果数组。",
       "all 在全部成功时按输入顺序返回结果；任一失败则整体快速失败。"),
    e=[
        ("基础：把串行改成并行", "把示例里的 serial 改成先发起再等待，并用 console.time 对比。", ["注意不要在发起时就 await", "结果顺序由 all 保证"], "const pa = delay(30, 'A'), pb = delay(30, 'B')\nconsole.log((await pa) + (await pb))", "关键是把「发起」与「等待」拆成两步。"),
        ("进阶：实现带上限的并发池", "写一个 mapLimit(items, limit, fn)，保证同时最多 limit 个任务在跑且结果顺序不变。", ["用工作函数反复取下一个索引", "结果按下标写回"], "async function mapLimit(items, limit, fn) {\n  const out = new Array(items.length); let i = 0\n  await Promise.all(Array.from({ length: limit }, async () => {\n    while (i < items.length) { const k = i++; out[k] = await fn(items[k]) }\n  }))\n  return out\n}", "每个 worker 抢下一个索引，既限制并发又保持顺序。"),
    ],
    c4=["await 让出的是函数执行权，不阻塞线程", "把「发起」与「等待」拆开，无依赖任务并行化", "大批量任务用分批或并发池控制并发度", "每条异步分支都要 await/return，否则 rejection 会漏出 try/catch"],
    tm=("续体", "await 之后要执行的代码，被引擎包装成回调注册到 Promise 上，在微任务队列里恢复执行。"),
    sm="并发与错误边界立住之后，下一讲把异常对象本身设计好：错误原因、异步栈与分类。",
)

C[14] = dict(
    o="生产环境里最贵的往往不是报错，而是报错信息丢掉了原因：上层只看到「请求失败」，下层真正的超时、连接拒绝、字段校验失败全被吞掉。这一讲把 Error 的 cause、name 分类、异步栈与进程级兜底一次设计到位。",
    l="一个 fetch 超时被包装成 ServiceError 之后，还能不能查到原始错误？跨 await 之后错误栈会不会断？未处理的 rejection 是直接崩还是只打警告？这些都要有明确策略。",
    s=[
        ("错误对象与 cause 链", "Error 自带 name/message/stack；ES2022 起支持 { cause } 保留原始异常。自定义错误类继承 Error 时要设置 name 并修复原型链，否则 instanceof 与日志分类都会失准。"),
        ("异步边界与兜底", "await 会把 rejection 带回当前栈，但 setTimeout 回调里的抛错不会。process 上的 uncaughtException 与 unhandledRejection 是最后一道防线：记录、优雅退出，而不是继续带着不确定状态服务请求。"),
    ],
    c=("带 cause 的错误链与兜底", r"""class ServiceError extends Error {
  constructor(message, options) {
    super(message, options)
    this.name = 'ServiceError'
    this.code = 'UPSTREAM_FAILED'
  }
}

async function callUpstream() {
  try {
    throw new Error('ECONNRESET')
  } catch (cause) {
    throw new ServiceError('拉取用户信息失败', { cause })
  }
}

try {
  await callUpstream()
} catch (err) {
  console.log(err.name, err.code, err.message)
  console.log('cause:', err.cause?.message)
  console.log('instanceof:', err instanceof ServiceError)
}

process.on('unhandledRejection', (reason) => {
  console.log('兜底记录:', String(reason))
})
Promise.reject(new Error('忘了 catch'))""", "ServiceError UPSTREAM_FAILED 拉取用户信息失败\ncause: ECONNRESET\ninstanceof: true\n兜底记录: Error: 忘了 catch"),
    t=[("错误分类与处理策略", ["类别", "例子", "策略"], [
        ["可重试", "ETIMEDOUT、503、网络抖动", "指数退避 + 上限 + 幂等键"],
        ["不可重试", "参数校验失败、401", "立即返回，记录结构化日志"],
        ["编程错误", "TypeError、断言失败", "修代码，兜底后重启进程"],
        ["资源耗尽", "EMFILE、堆溢出", "告警 + 限流 + 扩容"],
    ])],
    p="Error 的 stack 是捕获时生成的字符串，跨异步边界不会自动续接；async 函数之所以能保留较完整的栈，是因为引擎把各个 await 帧的调用信息做了拼接（zero-cost async stack traces）。cause 则解决了「包装时丢失根因」这个更常见的问题。",
    pf=[
        ("包装异常时丢掉原始错误", "只 new Error('失败') 不传 cause", "用 { cause } 保留，日志里打完整链"),
        ("自定义错误 instanceof 失效", "没设置 name/原型，或编译目标过低", "显式 super、设置 name，必要时 Object.setPrototypeOf"),
        ("靠 unhandledRejection 继续提供服务", "进程状态已不确定", "记录后优雅退出，由守护进程重启"),
    ],
    q=[
        ("new Error('外层', { cause }) 里的 cause 用来解决什么？", ["加快抛错", "保留被包装的原始异常，便于定位根因", "自动重试", "改变错误类型"], 1,
         "错误链是排障时最关键的信息，包装时丢弃会造成「只有现象没有原因」。"),
        ("捕获到 uncaughtException 后更合理的做法是？", ["忽略并继续服务", "记录、清理、优雅退出并让守护进程重启", "自动重试出错请求", "关闭日志"], 1,
         "未捕获异常意味着进程状态可能已被破坏，继续服务风险更高。"),
    ],
    pr=("setTimeout(() => { throw new Error('x') }, 0) 能被外层 try/catch 接住吗？", ["能", "不能，会触发 uncaughtException", "能，但栈会丢", "取决于严格模式"], 1,
        "不能，会触发 uncaughtException", "抛错发生在另一个调用栈；只有 await 能把 rejection 带回当前 async 函数的 try/catch。"),
    f=("throw new ServiceError('失败', { ___: originalError })", ["cause"], "把底层异常挂到包装错误上。",
       "cause 是标准字段，日志系统与 APM 会沿它展开完整错误链。"),
    e=[
        ("基础：写可分类的错误类", "实现 ValidationError 与 UpstreamError，都继承 Error 且 instanceof 正常，并各带一个 code。", ["设置 name", "super(message, { cause })"], "class ValidationError extends Error {\n  constructor(m, o) { super(m, o); this.name = 'ValidationError'; this.code = 'BAD_INPUT' }\n}", "name/code 让日志聚合与告警规则能按类型区分，而不是按 message 文本匹配。"),
        ("进阶：给重试加错误分类", "写一个只重试可重试错误的 retry(fn, times)，并保留最后一次的 cause。", ["按 err.code 判断", "退避加抖动"], "async function retry(fn, n = 3) {\n  for (let i = 0; i < n; i++) {\n    try { return await fn() } catch (e) { if (!isRetryable(e) || i === n-1) throw e }\n  }\n}", "错误分类是重试策略的前提；对不可重试错误重试只会放大故障。"),
    ],
    c4=["用 { cause } 保留原始异常，包装时不丢根因", "自定义错误类要设 name / code 并修复原型链", "async 栈由引擎拼接，定时器回调里的抛错属于另一个栈", "unhandledRejection / uncaughtException 只做记录与优雅退出"],
    tm=("错误链", "通过 cause 把多层包装的异常串起来，排障时能从表层现象一路追到根因。"),
    sm="错误设计就绪，语言地基可以用一个真正的实现收束：手写 Promise。",
)

C[15] = dict(
    sh="capstone",
    o="这一讲不引入新知识，而是把前九讲的语言语义压进一个可验证的交付物：实现符合 Promise A+ 核心语义的 MyPromise。写完之后，闭包、微任务调度、状态机、错误链会第一次以「同一段代码」的形式同时出现。",
    l="评判标准不是「能跑通 resolve」，而是一组边界：resolve 一个 Promise 时会不会跟随、then 回调抛错会不会传给下一环、多次 resolve 会不会被忽略、回调是否异步执行。",
    s=[
        ("先把状态机写对", "类里保存 state / value / reason 与两组回调队列；resolve/reject 只在 pending 时生效。resolve 若收到 thenable，要把它展开并跟随其状态，避免嵌套 Promise 泄漏到上层。"),
        ("再补链式与调度", "then 返回新 Promise；用 queueMicrotask 调度回调，把回调返回值交给 resolvePromise 决定下一环状态。catch / finally / 静态 resolve / reject / all 都只是基于 then 的语法糖。"),
    ],
    c=("最小 A+ 实现与自检", r"""class MyPromise {
  constructor(executor) {
    this.state = 'pending'; this.value = undefined
    this.onFulfilled = []; this.onRejected = []
    const resolve = (v) => {
      if (v instanceof MyPromise) return v.then(resolve, reject)
      if (this.state !== 'pending') return
      this.state = 'fulfilled'; this.value = v
      this.onFulfilled.forEach(fn => fn())
    }
    const reject = (r) => {
      if (this.state !== 'pending') return
      this.state = 'rejected'; this.value = r
      this.onRejected.forEach(fn => fn())
    }
    try { executor(resolve, reject) } catch (e) { reject(e) }
  }
  then(onOk, onErr) {
    const next = new MyPromise((resolve, reject) => {
      const run = (fn, fallback) => queueMicrotask(() => {
        if (typeof fn !== 'function') return fallback()
        try { resolve(fn(this.value)) } catch (e) { reject(e) }
      })
      if (this.state === 'fulfilled') run(onOk, () => resolve(this.value))
      else if (this.state === 'rejected') run(onErr, () => reject(this.value))
      else {
        this.onFulfilled.push(() => run(onOk, () => resolve(this.value)))
        this.onRejected.push(() => run(onErr, () => reject(this.value)))
      }
    })
    return next
  }
  catch(fn) { return this.then(undefined, fn) }
  static resolve(v) { return new MyPromise(r => r(v)) }
  static all(list) {
    return new MyPromise((resolve, reject) => {
      const out = []; let left = list.length
      if (!left) return resolve(out)
      list.forEach((p, i) => MyPromise.resolve(p).then(
        v => { out[i] = v; if (--left === 0) resolve(out) }, reject))
    })
  }
}

new MyPromise(r => r(1)).then(v => v + 1).then(console.log)
new MyPromise((_, j) => j(new Error('x'))).catch(e => e.message).then(console.log)
console.log('同步结束，回调应在之后打印')
MyPromise.all([MyPromise.resolve('A'), MyPromise.resolve('B')]).then(console.log)""", "同步结束，回调应在之后打印\n2\nx\n[ 'A', 'B' ]"),
    t=[("自检用例", ["用例", "期望", "考的是什么"], [
        ["多次 resolve", "只第一次生效", "状态锁定"],
        ["resolve(MyPromise)", "跟随内层状态与值", "thenable 展开"],
        ["then 回调抛错", "下一环 rejected", "错误传播"],
        ["同步 resolve 后 then", "回调仍异步", "微任务调度"],
        ["all 空数组", "立即 fulfilled []", "边界条件"],
    ])],
    p="A+ 规范里最容易被忽略的是 Promise Resolution Procedure：resolve 收到的值若带 then 方法，必须异步展开并防重入。真实引擎还处理了 thenable 的自我保护与循环引用，但核心不变——Promise 链是一棵由回调返回值动态决定的状态树。",
    pf=[
        ("then 回调同步执行", "没用 queueMicrotask / MutationObserver 调度", "所有回调统一异步化"),
        ("链式断在第二步", "回调里没 return 内层 Promise", "resolve(fn(...)) 要能展开 thenable"),
        ("reject 后仍能 resolve", "状态没有锁定判断", "resolve/reject 开头检查 pending"),
    ],
    q=[
        ("then 返回的对象应该是什么？", ["原 Promise 本身", "一个新的 Promise", "undefined", "回调的返回值"], 1,
         "新 Promise 让链可以继续，且每一环状态由上一环回调的返回值决定。"),
        ("resolve 收到另一个 Promise 时应该？", ["直接把它当普通值", "跟随其状态与结果", "抛 TypeError", "忽略"], 1,
         "这就是 Promise Resolution Procedure，是链式组合能成立的关键。"),
    ],
    pr=("示例中「同步结束」这行会最先打印吗？", ["会", "不会，then 回调先", "不确定", "会报错"], 0,
        "会", "所有 then 回调都通过 queueMicrotask 调度，同步代码一定先完成。"),
    f=("then(onOk) { return new ___(...) }", ["MyPromise"], "让链式调用的每一环都返回新的 Promise。",
       "返回同一个实例会让多个 then 共享状态，无法表达「每一环有自己的结果」。"),
    e=[
        ("基础：补 finally 与静态 reject", "给实现补上这两个方法，并验证 finally 不改变原结果、也不吞掉异常。", ["finally 用 then 包装", "回调返回值不改变链值"], "finally(fn) { return this.then(\n  v => MyPromise.resolve(fn()).then(() => v),\n  e => MyPromise.resolve(fn()).then(() => { throw e })) }", "finally 的回调返回值被忽略，但抛错会覆盖原结果。"),
        ("进阶：用官方测试思路压测实现", "写 6 个断言覆盖状态锁定、异步调度、错误传播、thenable 展开、all 顺序、空数组。", ["用 assert 模块", "异步用例要 await"], "import assert from 'node:assert/strict'\nconst p = new MyPromise(r => { r(1); r(2) })\nassert.equal(await p, undefined) // 需要用原生 Promise 包装", "自检用例比功能堆砌更能暴露实现漏洞。"),
    ],
    c4=["Promise 核心 = 状态锁定 + 回调异步调度 + then 返回新 Promise", "resolve 必须展开 thenable，否则链式组合失效", "catch/finally/all 都是基于 then 的组合", "实现是否合格要靠边界用例，而不是跑通 happy path"],
    tm=("thenable", "任何带 then 方法的对象；Promise 会异步展开它并跟随其最终状态。"),
    sm="语言地基到这里收束。从下一讲开始进入 Node.js 本体：先看整体架构，再逐层拆模块与包。",
)

C[16] = dict(
    o="把 Node 拆成几层之后，很多性能与稳定性问题会自动归类：JS 层的循环卡住主线程，libuv 层的线程池打满会拖慢文件与 DNS，内核层的连接队列溢出则表现为连接超时。这一讲建立这张分层图，并给出判断「阻塞发生在哪一层」的方法。",
    l="为什么一个正则能把服务卡住，而一次 readFile 不会？为什么 crypto.pbkdf2 调多了响应变慢？如果只说「Node 是单线程」，这两个现象会互相矛盾。",
    s=[
        ("四层职责", "V8 执行 JS 与管理堆；Node 标准库把 JS API 绑定到 C++ 层；libuv 提供事件循环、线程池与跨平台 IO；内核负责真实的 socket、文件与调度。业务代码在最上层，任何耗时都会沿这条链向下传导。"),
        ("阻塞的分界线", "JS 同步执行占用主线程；网络 IO 大多由内核就绪通知驱动，不占线程池；文件 IO、DNS lookup、部分 crypto 与 zlib 会提交到默认 4 线程的 libuv 池。CPU 密集任务既不在内核也不在线程池，只能靠 worker_threads 或进程卸载。"),
    ],
    c=("测量一次事件循环延迟，定位阻塞层", r"""import { performance } from 'node:perf_hooks'
import { monitorEventLoopDelay } from 'node:perf_hooks'

const h = monitorEventLoopDelay({ resolution: 10 })
h.enable()

function busy(ms) {
  const end = performance.now() + ms
  while (performance.now() < end) { /* 占用主线程 */ }
}
// 刚 enable 时直方图还没有样本，mean 会是 NaN；先让事件循环跑几轮再取基线
await new Promise(r => setTimeout(r, 30))
console.log('基线延迟(ms):', +((h.mean / 1e6).toFixed(2)))
busy(40)
setTimeout(() => {
  console.log('忙等后 P99(ms):', +((h.percentile(99) / 1e6).toFixed(2)))
  h.disable()
}, 80)""", "基线延迟(ms): 0.00\n忙等后 P99(ms): 约 40.00（具体数值随机器负载变化）"),
    cm=("两类耗时，两种解法", [
        ("CPU 密集", "function hash(n) { let x = 0; for (let i = 0; i < n; i++) x += i; return x }", "占主线程，必须拆到 worker_threads / 子进程，或改算法。"),
        ("IO 密集", "await fs.promises.readFile(bigFile)", "等待外包给内核与线程池，主线程可继续处理其它请求。"),
    ]),
    t=[("典型 API 落在哪一层", ["操作", "承担者", "会卡主线程吗"], [
        ["JS 大循环 / 正则回溯", "V8 主线程", "会"],
        ["HTTP 请求等待响应", "内核 + libuv 轮询", "不会"],
        ["fs.readFile", "libuv 线程池", "不会（任务本身）"],
        ["crypto.pbkdf2", "libuv 线程池", "不会，但会排队"],
        ["JSON.parse 超大字符串", "V8 主线程", "会"],
    ])],
    p="事件循环的每个阶段都只做「取出就绪回调并交给 JS 主线程执行」。所以系统吞吐的瓶颈常常不是 IO 带宽，而是主线程被长任务占据后，回调无法及时被取出。monitorEventLoopDelay 测的正是这段间隔，它比 CPU 使用率更能反映服务的响应能力。",
    pf=[
        ("把「单线程」理解成「不能并发」", "IO 并发由内核与 libuv 承担", "区分 JS 执行并发与 IO 并发"),
        ("线程池打满误判为网络问题", "文件/DNS/crypto 排队，表现为整体变慢", "测 UV_THREADPOOL_SIZE 与任务队列"),
        ("在主线程做 JSON 序列化大对象", "V8 主线程长任务", "流式序列化或分块处理"),
    ],
    q=[
        ("fs.readFile 的等待主要由谁承担？", ["V8 主线程", "libuv 线程池", "浏览器渲染线程", "Nginx"], 1,
         "文件 IO 在多数平台上无法用就绪通知高效完成，因此提交给线程池。"),
        ("下列哪项一定会阻塞事件循环？", ["await fetch()", "fs.createReadStream 读取", "一亿次同步循环", "setTimeout 回调注册"], 2,
         "同步 CPU 任务占用主线程，其它三项都是异步等待或注册。"),
    ],
    pr=("示例中 busy(40) 之后事件循环延迟 P99 会？", ["不变", "升到约 40ms", "降到 0", "变成负数"], 1,
        "升到约 40ms", "忙等占住主线程 40ms，期间定时器与 IO 回调都无法被取出执行。"),
    f=("const h = ___( { resolution: 10 })\nh.enable()", ["monitorEventLoopDelay"], "直接测量事件循环的调度延迟。",
       "它返回直方图，percentile(99) 比平均值更能反映长尾卡顿。"),
    e=[
        ("基础：给阻塞分类", "把「大正则、readFile、pbkdf2、JSON.parse、fetch」分别归到 V8 / 线程池 / 内核，并说明判断依据。", ["看是否同步执行", "看是否提交线程池"], "// 用 UV_THREADPOOL_SIZE=1 对比 pbkdf2 并发耗时", "线程池大小直接影响这类 API 的排队时间，是验证归属的实验方法。"),
        ("进阶：用 UV_THREADPOOL_SIZE 做实验", "并发跑 8 次 pbkdf2，分别在线程池 1 与 4 下测总耗时，解释差异。", ["设置环境变量再启动进程", "用 console.time"], "UV_THREADPOOL_SIZE=1 node bench.mjs\nUV_THREADPOOL_SIZE=4 node bench.mjs", "池大小决定并行度；CPU 核数更多时也不应无限调大，线程切换与内存同样有成本。"),
    ],
    c4=["Node = V8 + 标准库/C++ 绑定 + libuv + 内核", "网络 IO 走就绪通知，文件/DNS/部分 crypto 走默认 4 线程池", "CPU 密集任务只能靠 worker/子进程卸载，不能靠 IO 模型", "事件循环延迟直方图比 CPU 使用率更贴近服务响应能力"],
    tm=("长任务", "在主线程上连续执行、使其它回调无法及时被取出的一段同步代码。"),
    sm="分层图立住之后，接下来两讲拆模块系统：CommonJS 怎么加载，ESM 又为什么不一样。",
)

C[17] = dict(
    o="require 看起来只是一句取模块，实际包含路径解析、扩展名补全、读取、包装、执行与缓存六步。理解这一步，循环引用、单例、热更新失效、以及「为什么改了文件没生效」都有确定答案。",
    l="两个模块互相 require 时，为什么有时拿到空对象？为什么同一个模块被 require 十次只执行一次？为什么 mock 一个已经加载过的模块不生效？答案都在 Module._cache 和包装函数里。",
    s=[
        ("解析与包装", "require 先按相对/绝对/裸包名解析路径，依次尝试精确文件、.js/.json/.node 与目录的 package.json main / index.js。找到后把源码包进一个函数，注入 exports、require、module、__filename、__dirname，这就是模块作用域的来源。"),
        ("执行与缓存", "模块首次加载时执行包装函数，把 module.exports 写入缓存；后续 require 直接返回缓存引用。循环引用时，后加载的一方拿到的是对方「尚未填充完」的 exports 对象，因此函数声明可用、赋值表达式可能还没跑。"),
    ],
    c=("观察 require 缓存与包装", r"""import { createRequire } from 'node:module'
const require = createRequire(import.meta.url)

// 用内置模块观察缓存对象与解析结果
console.log('解析:', require.resolve('node:fs'))
const fs1 = require('node:fs')
const fs2 = require('node:fs')
console.log('同一引用:', fs1 === fs2)

console.log('module 包装注入了这些参数（示意）:')
console.log(['exports', 'require', 'module', '__filename', '__dirname'].join(', '))

const cacheKeys = Object.keys(require.cache).length
console.log('当前进程缓存条目数:', cacheKeys)
console.log('删除缓存可强制下次重新执行: delete require.cache[id]')""", "解析: node:fs\n同一引用: true\nmodule 包装注入了这些参数（示意）:\nexports, require, module, __filename, __dirname\n当前进程缓存条目数: <数字>\n删除缓存可强制下次重新执行: delete require.cache[id]"),
    t=[("加载六步", ["步骤", "做什么", "可观察点"], [
        ["解析", "相对/绝对路径、裸包、node_modules 逐级向上", "require.resolve"],
        ["补全", ".js / .json / .node / 目录入口", "require.extensions"],
        ["读源码", "同步读取文件内容", "模块加载是同步的"],
        ["包装", "套函数注入 5 个参数", "module.wrapper"],
        ["执行", "填充 module.exports", "顶层代码只跑一次"],
        ["缓存", "按绝对路径写入 require.cache", "重复 require 命中缓存"],
    ])],
    p="CommonJS 的语义是「同步执行 + 值拷贝式导出」：exports 是 module.exports 的一个引用，导出值在赋值那一刻确定。因此它天然适合服务端启动时同步加载，但无法在编译期做静态分析，也不支持顶层 await；这两点正是 ESM 要改的地方。",
    pf=[
        ("给 exports 重新赋值导致导出丢失", "exports = {...} 切断了与 module.exports 的引用", "用 module.exports = {...}"),
        ("循环引用拿到空对象", "对方 exports 尚未填充完", "把共享状态抽到第三模块，或改为函数内延迟读取"),
        ("热更新不生效", "require.cache 仍返回旧引用", "删除缓存条目并重新 require（注意旧引用仍存在）"),
    ],
    q=[
        ("同一个模块被 require 多次，顶层代码执行几次？", ["每次一次", "只一次", "取决于文件大小", "两次"], 1,
         "缓存按解析后的绝对路径保存 module.exports，重复调用直接返回引用。"),
        ("CommonJS 为什么不支持顶层 await？", ["V8 不支持", "模块加载与执行是同步的，求值阶段不等待异步", "Node 禁止", "需要 Babel"], 1,
         "ESM 把求值做成可等待的阶段，才让顶层 await 成为可能。"),
    ],
    pr=("exports = { a: 1 } 之后，调用方 require 会拿到什么？", ["{ a: 1 }", "原来的 module.exports（通常 {}）", "undefined", "报错"], 1,
        "原来的 module.exports（通常 {}）", "重新给 exports 赋值只改了局部变量指向，module.exports 仍是初始对象。"),
    f=("// 导出整个对象要用 ___.exports = { a: 1 }", ["module"], "真正被缓存与返回的是这个字段。",
       "exports 只是 module.exports 的快捷引用，重新赋值会断开引用。"),
    e=[
        ("基础：验证模块缓存", "写两个文件互相引用同一个计数模块，观察计数只初始化一次，并打印 require.cache 的键。", ["用绝对路径作键", "观察内存地址"], "// counter.cjs: let n = 0; module.exports = { inc: () => ++n }\nconst a = require('./counter.cjs'); const b = require('./counter.cjs')\nconsole.log(a === b, a.inc(), b.inc())", "两次 inc 返回 1、2，说明共享同一个实例。"),
        ("进阶：复现循环引用", "构造 a.cjs 与 b.cjs 互相 require，观察各自拿到的导出，再改成函数内读取修复。", ["注意执行顺序", "函数声明会提升"], "// a.cjs\nexports.name = 'a'\nconst b = require('./b.cjs')\nexports.read = () => b.name", "把读取延后到函数调用时，对方模块已完成求值。"),
    ],
    c4=["require = 解析 → 补全 → 读取 → 包装 → 执行 → 缓存", "包装函数注入 exports/require/module/__filename/__dirname", "模块按绝对路径缓存，顶层代码只执行一次", "循环引用拿到的是未填充完的 exports，宜延迟读取或抽第三模块"],
    tm=("module.exports", "CommonJS 模块真正对外导出的对象，被 require 缓存并返回；exports 只是它的初始引用。"),
    sm="CommonJS 的同步模型讲清了，下一讲对照 ESM 的三阶段求值。",
)

C[18] = dict(
    o="ESM 把「找文件、建立绑定、执行代码」拆成三个独立阶段，因此能做静态分析、循环引用更可预测、也支持顶层 await。代价是它与 CommonJS 的互操作有明确边界，不能简单当成另一种 require 语法。",
    l="为什么 import 必须写在顶层？为什么 ESM 里循环引用有时报 TDZ 而不是拿到 undefined？为什么 import 的路径不能拼接变量？这些都是三阶段模型的直接后果。",
    s=[
        ("解析、实例化、求值", "解析阶段只处理静态 import/export 并构建模块图；实例化阶段为每个导出创建绑定（此时还没有值，存在暂时性死区）；求值阶段按依赖顺序执行顶层代码并填值。顶层 await 让求值阶段可以等待。"),
        ("活绑定与静态性", "ESM 导出的是绑定的引用而不是值快照，导出方后续赋值会被导入方看到。静态模块结构让打包器与引擎能做 tree-shaking、预解析与并行加载，但也意味着不能动态拼接 import 说明符（需要 import() 动态导入）。"),
    ],
    c=("观察活绑定与动态导入", r"""import { createRequire } from 'node:module'
const require = createRequire(import.meta.url)

// 用内置模块演示 import() 的动态导入形态
const path = await import('node:path')
console.log('动态导入:', typeof path.join)

// ESM 的 import.meta.url 是模块自身的 URL
console.log('当前模块 URL:', import.meta.url.startsWith('file:'))

// 顶层 await 只在 ESM 求值阶段合法
const started = await Promise.resolve('求值完成')
console.log(started)

// createRequire 是在 ESM 里加载 CommonJS 的官方桥
console.log('桥接 CJS:', typeof require('node:os').platform)""", "动态导入: function\n当前模块 URL: true\n求值完成\n桥接 CJS: function"),
    cm=("动态场景的两种写法", [
        ("静态 import", "import fs from 'node:fs'", "说明符必须是字面量，可被静态分析与预加载。"),
        ("动态 import()", "const name = 'node:' + mod\nconst m = await import(name)", "返回 Promise，在运行时决定加载哪个模块。"),
    ]),
    t=[("CJS 与 ESM 对照", ["维度", "CommonJS", "ESM"], [
        ["加载时机", "运行时同步 require", "解析/实例化/求值三阶段"],
        ["导出语义", "值（module.exports 对象）", "活绑定"],
        ["顶层 await", "不支持", "支持"],
        ["循环引用", "拿到未填充完的 exports", "可能触发 TDZ"],
        ["静态分析", "困难", "天然支持"],
    ])],
    p="活绑定意味着「导入的不是拷贝而是一条指向导出变量的连接」。这解释了为什么 ESM 循环引用里读 const 会进暂时性死区：绑定已建立但尚未赋值。也解释了为什么把逻辑放进函数再调用通常能避开问题——那时求值已完成。",
    pf=[
        ("在 ESM 里直接用 __dirname", "该变量由 CJS 包装函数注入，ESM 没有", "用 import.meta.url + fileURLToPath"),
        ("用变量拼接静态 import 路径", "静态解析阶段不接受表达式", "改用 await import(expr)"),
        ("循环引用里顶层读 const 报 TDZ", "绑定已建、值未填", "延迟到函数内读取，或抽公共模块"),
    ],
    q=[
        ("ESM 导出的是？", ["值的拷贝", "活绑定", "JSON 字符串", "模块对象的快照"], 1,
         "导出方后续赋值会被导入方观察到，这是与 CJS 最重要的语义差别。"),
        ("顶层 await 能用的根本原因？", ["V8 特殊优化", "ESM 求值阶段允许异步等待", "Node 全局是 async", "package.json 配置"], 1,
         "CJS 同步执行模型没有可等待的求值阶段。"),
    ],
    pr=("ESM 里 console.log(__dirname) 会？", ["打印目录", "ReferenceError", "打印 undefined", "打印 file URL"], 1,
        "ReferenceError", "__dirname/__filename 来自 CommonJS 的包装函数，ESM 里要用 import.meta.url 换算。"),
    f=("import { fileURLToPath } from 'node:url'\nconst dir = fileURLToPath(new URL('.', ___))", ["import.meta.url"], "ESM 里用模块自身 URL 定位目录。",
       "import.meta.url 是 file: URL，配合 new URL('.', ...) 与 fileURLToPath 可替代 __dirname。"),
    e=[
        ("基础：换算 __dirname", "在 .mjs 里打印当前文件所在目录，并说明为什么不能直接拼字符串。", ["用 new URL('.', import.meta.url)", "处理空格与百分号编码"], "const dir = fileURLToPath(new URL('.', import.meta.url))\nconsole.log(dir)", "URL 语义会处理路径分隔符与编码，比手写字符串切片可靠。"),
        ("进阶：验证活绑定", "写两个 ESM 模块，一个导出 let 并在函数里修改，另一个导入后观察值随时间变化。", ["导出 let 而非 const", "用定时器观察"], "// counter.mjs\nexport let n = 0\nexport const inc = () => ++n", "导入方读到的是绑定，inc 之后会看到新值；CJS 的值导出不具备这个语义。"),
    ],
    c4=["ESM 三阶段：解析建图 → 实例化建绑定 → 求值填值", "导出是活绑定，循环引用可能触发暂时性死区", "顶层 await 合法，import 说明符必须静态可分析", "ESM 里用 import.meta.url / createRequire 补齐 CJS 能力"],
    tm=("活绑定", "导入变量与导出变量指向同一个绑定，导出方后续赋值会实时反映到所有导入方。"),
    sm="两种模块制式都清楚了，下一讲解决工程里最现实的问题：一个包如何同时被两者正确消费。",
)

C[19] = dict(
    o="发布一个既要被 require 又要被 import 的包，最容易踩的不是语法，而是解析规则：exports 映射一旦存在就会封死子路径，条件导出的顺序还会决定谁拿到哪份文件。这一讲把双包发布讲成一套可检查的配置。",
    l="为什么加了 exports 之后 require('pkg/internal/file') 突然报 ERR_PACKAGE_PATH_NOT_EXPORTED？为什么浏览器和 Node 需要不同的实现文件？为什么双包会产生「两份状态」？",
    s=[
        ("exports 是公开的边界", "package.json 的 exports 一旦声明，就取代 main 成为唯一入口映射，未列出的子路径对外不可见。用 \".\"、\"./feature\" 等键显式导出，既能防止内部文件被误用，也能为不同条件提供不同实现。"),
        ("条件导出与双包陷阱", "import / require / node / browser / default 按书写顺序匹配，最具体的条件放前面、default 兜底。若 CJS 与 ESM 各加载一份同一份状态（例如缓存），就会出现两个实例，应把共享状态放在唯一实现里，再分别做薄包装。"),
    ],
    c=("检查 exports 映射的解析结果", r"""import { createRequire } from 'node:module'
const require = createRequire(import.meta.url)

const pkg = {
  name: '@demo/dual',
  type: 'module',
  main: './dist/index.cjs',
  exports: {
    '.': {
      import: './dist/index.mjs',
      require: './dist/index.cjs',
      default: './dist/index.mjs',
    },
    './package.json': './package.json',
  },
}
console.log('import 条件:', pkg.exports['.'].import)
console.log('require 条件:', pkg.exports['.'].require)
console.log('未导出的子路径:', Object.keys(pkg.exports).includes('./internal') ? '可见' : '不可见')
console.log('package.json 子路径:', pkg.exports['./package.json'])
console.log('require 在 ESM 里的桥:', typeof require('node:path').join)""", "import 条件: ./dist/index.mjs\nrequire 条件: ./dist/index.cjs\n未导出的子路径: 不可见\npackage.json 子路径: ./package.json\nrequire 在 ESM 里的桥: function"),
    t=[("条件导出顺序", ["条件", "命中场景", "注意事项"], [
        ["node", "Node 环境", "与 import/require 可组合嵌套"],
        ["import", "ESM 导入", "要指向 ESM 实现"],
        ["require", "CJS 加载", "要指向 CJS 实现"],
        ["browser", "打包器浏览器目标", "避免误用 node: 内置模块"],
        ["default", "兜底", "必须放最后"],
    ])],
    p="exports 是解析器层面的契约：Node 在解析阶段就按条件挑选目标文件，不会执行代码再判断。因此「加 exports 后内部路径失效」不是回归，而是边界收紧。双包的状态分裂问题则来自两个文件各自初始化，正确做法是让两份入口都 re-export 同一份核心实现。",
    pf=[
        ("加 exports 后子路径报错", "未列出的路径被封死", "显式导出允许的子路径，或调整内部引用"),
        ("双包出现两份单例状态", "CJS/ESM 各初始化了一次", "共享状态收敛到唯一实现，入口只做包装"),
        ("条件顺序写反", "default 放最前导致其它条件永不命中", "最具体在前，default 最后"),
    ],
    q=[
        ("exports 字段存在时，未列出的子路径会？", ["仍可访问", "对外不可见", "回退到 main", "只在开发环境可见"], 1,
         "exports 就是包的公开边界，这是它最重要的设计意图。"),
        ("双包发布里「两份状态」的根因是？", ["缓存键不同", "CJS 与 ESM 入口各自执行了一遍初始化", "Node 会复制模块", "V8 有多个 Isolate"], 1,
         "两个入口文件是两份模块记录，各自的顶层状态互不相通。"),
    ],
    pr=("exports 里把 default 写在第一个条件会怎样？", ["无影响", "其它条件永远不会命中", "构建报错", "只有 ESM 可用"], 1,
        "其它条件永远不会命中", "条件按对象键的书写顺序匹配，第一个满足者即返回。"),
    f=("\"exports\": { \".\": { \"import\": \"./i.mjs\", \"___\": \"./i.cjs\" } }", ["require"], "为 CommonJS 消费者指定实现文件。",
       "require 条件命中 CJS 加载路径；不要让它指向 .mjs，否则会抛 ERR_REQUIRE_ESM。"),
    e=[
        ("基础：给包写 exports", "为一个有主入口与 util 子路径的包写 exports，同时允许读取自身 package.json。", ["显式列出 ./util", "加 ./package.json"], "{\n  \"exports\": {\n    \".\": \"./dist/index.mjs\",\n    \"./util\": \"./dist/util.mjs\",\n    \"./package.json\": \"./package.json\"\n  }\n}", "显式白名单让内部重构不破坏外部消费者。"),
        ("进阶：设计双包并验证", "写出 import/require/default 三组条件，说明如何验证两种消费者都能加载且状态只有一份。", ["分别用 .mjs 与 .cjs 测试", "检查单例计数"], "// 核心：core.mjs 持有唯一状态\n// index.mjs: export * from './core.mjs'\n// index.cjs: module.exports = await import('./core.mjs')（示意）", "真实工程里 CJS 入口通常用同步包装，避免顶层 await；关键是共享实现只有一份。"),
    ],
    c4=["exports 是包的公开边界，存在时未列出子路径不可访问", "条件按书写顺序匹配，最具体在前、default 最后", "双包状态分裂来自两份入口各自初始化", "共享状态收敛到唯一核心实现，入口只做薄包装"],
    tm=("条件导出", "按运行环境（import/require/node/browser）选择不同实现文件的 exports 子字段。"),
    sm="入口契约定了，下一讲把 package.json 里其它影响解析与发布的字段一次补齐。",
)

C[20] = dict(
    o="package.json 不只是依赖清单，它同时决定模块类型、入口、哪些文件会被发布、脚本如何执行、以及安装时的兼容性提示。这一讲按「解析 / 发布 / 运行」三组把关键字段过一遍，避免发布后才发现漏了文件或装不上。",
    l="为什么本地能跑，npm publish 之后别人 require 不到？为什么 files 白名单写了却把 README 漏掉？为什么某些依赖装到了 devDependencies 结果线上缺包？都是配置问题而不是代码问题。",
    s=[
        ("解析相关字段", "type 决定 .js 被当 ESM 还是 CJS；main/module/exports 决定入口（exports 优先）；imports 定义包内私有别名；engines 声明运行时约束。字段之间是有优先级的，混用时要以解析器的规则为准。"),
        ("发布与运行相关字段", "files 是发布白名单，package.json/README/LICENSE 会始终包含；bin 把命令注册成可执行文件；scripts 提供统一入口；dependencies 与 devDependencies 决定 npm ci --omit=dev 之后还剩什么。"),
    ],
    c=("用 npm 自带能力检查发布清单", r"""import { readFileSync } from 'node:fs'
import { createRequire } from 'node:module'

const require = createRequire(import.meta.url)
const pkg = JSON.parse(readFileSync(new URL('../../package.json', import.meta.url)))

console.log('name/version:', pkg.name, pkg.version)
console.log('type:', pkg.type || '(默认 commonjs)')
console.log('scripts:', Object.keys(pkg.scripts || {}).join(', '))
console.log('devDependencies:', Object.keys(pkg.devDependencies || {}).join(', '))
console.log('files 白名单:', (pkg.files || ['(未声明，按 .gitignore 排除)']).join(', '))
console.log('bin 指令:', Object.keys(pkg.bin || {}).join(', ') || '(无)')
console.log('提示：用 npm publish --dry-run 查看真实发布文件列表')""", "name/version: nodejs-zero-to-builder 1.0.0\ntype: module\nscripts: dev, build, preview\ndevDependencies: vitepress\nfiles 白名单: (未声明，按 .gitignore 排除)\nbin 指令: (无)\n提示：用 npm publish --dry-run 查看真实发布文件列表"),
    t=[("字段分组速查", ["组", "字段", "作用"], [
        ["解析", "type / exports / main / imports", "决定入口与模块制式"],
        ["发布", "files / bin / private", "决定带上哪些文件、是否注册命令"],
        ["运行", "scripts / engines / packageManager", "统一命令与版本约束"],
        ["依赖", "dependencies / peerDependencies / devDependencies", "决定生产环境装什么"],
    ])],
    p="npm 在打包时会按 files 白名单与 .npmignore / .gitignore 取交集，但 package.json、README、LICENSE、main 指向的文件永远包含。因此「本地能跑但发布后缺文件」通常是构建产物没进白名单，或者 main 指向了 dist/ 却没把 dist/ 列进去。",
    pf=[
        ("发布后缺少 dist 产物", "files 白名单没包含构建目录", "把 dist 列入 files，并用 --dry-run 验证"),
        ("线上缺依赖", "把运行时依赖误装成 devDependencies", "生产依赖放 dependencies，CI 用 --omit=dev 验证"),
        ("bin 指令装了不能执行", "入口文件缺 shebang 或未声明 bin", "首行加 #!/usr/bin/env node 并配置 bin"),
    ],
    q=[
        ("package.json 里 exports 存在时，入口以谁为准？", ["main", "module", "exports", "index.js"], 2,
         "exports 优先级最高，且会限制未列出的子路径。"),
        ("npm publish --dry-run 的主要价值是？", ["加速发布", "在真正发布前查看实际会上传的文件列表", "自动修复版本号", "自动生成文档"], 1,
         "它能提前暴露 files/白名单配置错误。"),
    ],
    pr=("把运行时依赖放进 devDependencies，生产用 npm ci --omit=dev 会？", ["正常安装", "该依赖不会被安装，运行时报找不到模块", "自动移到 dependencies", "只警告"], 1,
        "该依赖不会被安装，运行时报找不到模块", "--omit=dev 会跳过开发依赖；生产依赖必须放在 dependencies。"),
    f=("// 可执行入口首行\n#!/usr/bin/env ___\nconsole.log('cli')", ["node"], "shebang 让系统知道用哪个解释器执行。",
       "npm 在安装包时会为 bin 字段创建可执行链接，缺 shebang 会导致脚本无法直接运行。"),
    e=[
        ("基础：给包补发布配置", "为一个 CLI 包写 type、bin、files、engines 与 scripts，并用 --dry-run 检查清单。", ["bin 指向带 shebang 的文件", "files 包含 dist"], "\"bin\": { \"mytool\": \"./bin/cli.mjs\" },\n\"files\": [\"bin\", \"dist\"]", "发布前检查清单比发布后补版本更省事。"),
        ("进阶：验证生产依赖完整", "用 npm ci --omit=dev 装一遍，再运行入口，确认没有误放到 devDependencies 的运行时依赖。", ["在干净目录或容器里做", "观察 MODULE_NOT_FOUND"], "npm ci --omit=dev && node dist/index.mjs", "这是发布前最容易被跳过、上线后最致命的一步检查。"),
    ],
    c4=["exports 优先于 main，且是包的公开边界", "files 决定发布白名单，务必包含构建产物", "运行时依赖必须在 dependencies，用 --omit=dev 验证", "bin 入口要有 shebang，发布前跑 npm publish --dry-run"],
    tm=("files", "package.json 中声明的发布白名单；未声明时按 .npmignore/.gitignore 排除，但核心元数据文件始终包含。"),
    sm="包的配置讲完了，下一讲进入依赖树与锁文件：可复现构建到底靠什么。",
)
