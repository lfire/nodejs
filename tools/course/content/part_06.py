# -*- coding: utf-8 -*-
"""第 051–060 讲：句柄与插件、L5 综合、多进程/线程、IPC 与优雅退出。"""

C = {}

C[51] = dict(
    o="上一讲在 libuv 层认识了句柄与请求，这一讲回到 Node API：async_hooks 如何观测异步资源的创建与销毁，为什么一个 handle 会让进程不退出，以及为什么清理必须发生在 close 回调之后。",
    l="为什么 fs.watch 关掉服务后进程还活着？为什么 async_hooks 的 destroy 回调有时迟迟不触发？为什么 setTimeout 的 Timeout 对象同时具备 ref/unref？",
    s=[
        ("异步资源的生命周期", "每个异步资源有 asyncId、triggerAsyncId 与 type。init 在创建时触发，before/after 围绕回调执行，destroy 在资源被回收时触发。只有被引用的活跃句柄会让事件循环继续运行；destroy 迟迟不来通常说明资源还没真正关闭。"),
        ("句柄清理的顺序", "停止接收新工作 → 结束在途请求 → close 句柄 → 在 close 回调里做最后收尾。跳步会让「已关闭」的假象掩盖仍在途的写操作，也可能让监视器、signal、socket 继续引用住进程。"),
    ],
    c=("用 async_hooks 观察资源生命周期", r"""import { createHook } from 'node:async_hooks'
import { getActiveResourcesInfo } from 'node:process'
import { createServer } from 'node:net'

const seen = new Map()
const hook = createHook({
  init(id, type, triggerId) { seen.set(type, (seen.get(type) || 0) + 1) },
  destroy() { /* 资源真正回收时才触发 */ },
})
hook.enable()

const server = createServer(s => s.end('bye'))
await new Promise(r => server.listen(0, '127.0.0.1', r))
console.log('监听后活跃资源类型:', getActiveResourcesInfo().join(','))
console.log('已创建的异步资源类型 Top5:',
  [...seen.entries()].sort((a, b) => b[1] - a[1]).slice(0, 5).map(([k, v]) => `${k}:${v}`).join(' '))

server.close(() => console.log('close 回调：句柄已回收'))
hook.disable()""", "监听后活跃资源类型: <…>\n已创建的异步资源类型 Top5: <…>\nclose 回调：句柄已回收"),
    t=[("async_hooks 回调", ["钩子", "时机", "用途"], [
        ["init", "异步资源创建", "建立上下文、统计资源"],
        ["before / after", "回调执行前后", "ALS、追踪 span"],
        ["destroy", "资源回收", "确认清理完成"],
        ["promiseResolve", "Promise 完成", "Promise 资源专用"],
    ])],
    p="AsyncLocalStorage 就是建立在 async_hooks 之上的：init 时把当前 store 记到资源上，before 时恢复它。这也解释了它的开销来源——每一个异步资源的创建和回调切换都要多走一层钩子，所以不应在极热的循环里无意义地创建大量资源。",
    pf=[
        ("async_hooks 里打同步日志", "日志本身又创建异步资源导致递归", "用 writeSync 或关闭钩子再输出"),
        ("以为 close() 之后资源立刻消失", "close 回调才表示回收", "收尾放进 close 回调"),
        ("长期开着 hook 做监控", "每个异步资源都有额外开销", "采样开启，或改用内置指标"),
    ],
    q=[
        ("async_hooks 的 destroy 回调何时触发？", ["init 时", "资源真正被回收时", "每次回调后", "进程退出时"], 1,
         "句柄若没 close，destroy 可能一直不来。"),
        ("AsyncLocalStorage 基于哪项能力？", ["V8 快照", "async_hooks 的异步资源追踪", "libuv 线程池", "Worker 消息"], 1,
         "它正是利用 init/before 把 store 挂到异步资源树上。"),
    ],
    pr=("一个未 close 的 fs.watcher 会让进程？", ["立刻退出", "继续存活，因为它仍是引用中的活跃句柄", "报错退出", "自动 unref"], 1,
        "继续存活，因为它仍是引用中的活跃句柄", "关闭句柄（或 unref）才会让它退出活跃计数。"),
    f=("const hook = ___( { init(id, type) { /* ... */ } })\nhook.enable()", ["createHook"], "注册一组异步资源生命周期钩子。",
       "用完要 disable，否则每个异步资源都会多走一层回调。"),
    e=[
        ("基础：列出活跃资源", "写一个同时含 server、timer、watch 的脚本，打印 getActiveResourcesInfo 并逐个清理到能退出。", ["一次只关一个观察变化", "记录类型名"], "console.log(getActiveResourcesInfo())", "能把输出里的类型对应到具体 API，排障就快了。"),
        ("进阶：确认 destroy 时机", "给 watcher 加 async_hooks，在 close 前后打印 destroy 是否触发，说明为何有延迟。", ["hook 输出用异步安全方式", "对比 close 回调时间戳"], "fs.watch(dir, cb).close()", "destroy 与 close 回调、GC 共同决定，不是调用 close 的那一瞬间。"),
    ],
    c4=["异步资源有 asyncId/type/triggerAsyncId，生命周期由 async_hooks 暴露", "只有引用中的活跃句柄会阻止进程退出", "close 回调才是真正回收点，收尾要放这里", "ALS 建立在 async_hooks 上，有额外开销，热路径要克制"],
    sm="句柄清楚了，下一讲看扩展边界：N-API、原生插件与 WASM 沙箱。",
)

C[52] = dict(
    o="当 JS 层的优化到头，还有两条路：用 N-API 写原生插件，或用 WASM 把计算放进沙箱。这一讲不教 C++，而是把两者的 ABI 稳定性、内存所有权、隔离边界与回退成本讲清，让你能判断什么场景值得付出这份复杂度。",
    l="为什么早期原生插件换个 Node 版本就要重编？WASM 真的比 JS 快吗？插件崩溃会把整个进程带走吗？",
    s=[
        ("N-API 与 ABI 稳定", "N-API 是 Node 提供的 C API 稳定层，把插件与 V8 内部结构解耦：按 ABI 版本编译一次，可在多个 Node 版本间复用。代价是要处理跨边界的类型转换、内存所有权与线程安全函数，且原生崩溃会直接终止进程。"),
        ("WASM 沙箱与取舍", "WASM 提供线性内存与导入白名单，默认无法访问文件/网络，隔离性远好于原生插件；适合算法、编解码、不可信插件。但跨边界拷贝有成本，IO 能力要靠宿主显式授予，性能收益只在计算密集且数据批量传入时才明显。"),
    ],
    c=("加载并运行一段最小 WASM 模块", r"""// WAT 等价：导出一个 add(a, b) -> a + b
// 用最小二进制字节数组构造，避免依赖外部工具链
const bytes = new Uint8Array([
  0x00,0x61,0x73,0x6d, 0x01,0x00,0x00,0x00,
  0x01,0x07,0x01, 0x60,0x02,0x7f,0x7f,0x01,0x7f,
  0x03,0x02,0x01,0x00,
  0x07,0x07,0x01, 0x03,0x61,0x64,0x64,0x00,0x00,
  0x0a,0x09,0x01, 0x07,0x00,0x20,0x00,0x20,0x01,0x6a,0x0b,
])
const { module, instance } = await WebAssembly.instantiate(bytes)
console.log('WASM add(2, 3) =', instance.exports.add(2, 3))
console.log('导入为空，默认无文件/网络能力:', WebAssembly.Module.imports(module).length === 0)
console.log('线性内存:', instance.exports.memory ? '有' : '未导出')
console.log('N-API 插件需要 .node 二进制与编译链，此处只做选型对比')""", "WASM add(2, 3) = 5\n导入为空，默认无文件/网络能力: true\n线性内存: 未导出\nN-API 插件需要 .node 二进制与编译链，此处只做选型对比"),
    t=[("扩展方案对照", ["方案", "优势", "代价"], [
        ["纯 JS", "零构建、可移植", "CPU 热点上限"],
        ["N-API 插件", "接近原生性能、可访问系统 API", "编译链、ABI 管理、崩溃风险"],
        ["WASM", "沙箱隔离、跨语言", "跨边界拷贝、IO 需显式授予"],
        ["子进程/worker", "隔离进程边界", "序列化与调度开销"],
    ])],
    p="跨边界的成本常常被低估：把大数组从 JS 堆拷进 WASM 线性内存、或把 C++ 结构转成 JS 对象，可能吃掉算法本身省下的时间。判断标准不是「这段代码慢不慢」，而是「批量数据进、批量结果出，且计算时间远大于拷贝时间」。",
    pf=[
        ("为几十次加法引入 WASM", "跨边界开销超过收益", "先剖析，确认热点成立"),
        ("原生插件里直接操作 V8 内部对象", "版本升级即失效", "只用 N-API 稳定接口"),
        ("以为 WASM 天然能读文件", "默认无导入能力", "由宿主显式注入受控函数"),
    ],
    q=[
        ("N-API 主要解决什么？", ["让 JS 更快", "把插件与 V8 内部结构解耦，提供稳定 ABI", "自动内存回收", "替代 npm"], 1,
         "按 ABI 版本编译的插件可跨多个 Node 版本运行。"),
        ("WASM 相比原生插件最大的优势是？", ["一定更快", "默认沙箱隔离，崩溃与越权风险更小", "无需编译", "能直接访问数据库"], 1,
         "线性内存 + 导入白名单让不可信代码也能安全运行。"),
    ],
    pr=("一个没有 imports 的 WASM 模块能访问文件系统吗？", ["能", "不能，除非宿主注入导入函数", "取决于 Node 版本", "只能读不能写"], 1,
        "不能，除非宿主注入导入函数", "WASM 的能力边界完全由宿主提供的 imports 决定。"),
    f=("const { instance } = await WebAssembly.___(bytes)", ["instantiate"], "把字节序列编译并实例化成可调用模块。",
       "它同时返回 module 与 instance；imports 为空意味着没有任何宿主能力。"),
    e=[
        ("基础：给 WASM 注入受控能力", "给模块提供一个 log 导入函数，使它只能打印而不能访问任意 API。", ["构造带 import 的模块", "宿主控制函数实现"], "const imports = { env: { log: (x) => console.log('wasm:', x) } }", "宿主决定能力边界，这是插件沙箱的核心思路。"),
        ("进阶：做一次选型推演", "针对「图片缩放 1000 张」与「解析 100 条 JSON」分别判断是否值得引入 WASM/N-API，写出理由。", ["估算跨边界拷贝量", "考虑构建与运维成本"], "// 结论：前者可评估，后者不值得", "技术选型的结论要落到成本与约束，而不是性能直觉。"),
    ],
    c4=["N-API 提供稳定 ABI，让原生插件跨 Node 版本复用", "原生插件崩溃会带走整个进程，内存所有权要显式管理", "WASM 默认沙箱隔离，能力来自宿主注入的 imports", "跨边界拷贝常吃掉计算收益，必须先剖析再引入"],
    sm="扩展边界讲完，L5 用一次完整的泄漏定位实战收束。",
)

C[53] = dict(
    sh="capstone",
    o="把 V8、GC、快照、句柄四讲串成一次完整实战：构造一个会缓慢泄漏的服务，复现、采样、对比快照、沿 retaining path 找到引用源、修复，再用同样流程验证曲线变平。这是底层阶段最贴近生产的一讲。",
    l="曲线一路上扬时，你先改代码还是先取证？修复之后怎么证明「真的修好了」，而不是「刚好 GC 了一次」？",
    s=[
        ("取证流程", "固定输入与并发、记录 rss 与 used_heap_size 的时间序列；在基线点、加压 N 次后、清理后各拍一张快照；用 --expose-gc 排除缓存干扰。只有「GC 后仍持续上升」才进入定位阶段。"),
        ("定位与修复验证", "在对比视图里按新增对象与 Retained Size 排序，找到持有者；沿引用链回追到业务可控节点（缓存、监听器、闭包、句柄）。修复后用同一脚本重跑，判据是第三张快照不再出现同类新增对象、时间序列变平。"),
    ],
    c=("可复现的泄漏与修复对照", r"""import { getHeapStatistics } from 'node:v8'
import { EventEmitter } from 'node:events'

const emitter = new EventEmitter()
const leaky = new Map()
let seq = 0

function request(body) {
  leaky.set(++seq, body)                      // ① 无上限缓存
  emitter.on('done', () => body.length)       // ② 监听器捕获 body
  setTimeout(() => {}, 60_000).unref()        // ③ 句柄（已 unref，不阻止退出）
}
for (let i = 0; i < 2000; i++) request({ payload: 'x'.repeat(200), at: i })

function metrics(label) {
  const h = getHeapStatistics()
  console.log(label, {
    usedMB: +(h.used_heap_size / 1e6).toFixed(1),
    cache: leaky.size,
    listeners: emitter.listenerCount('done'),
  })
}
metrics('泄漏态')
emitter.removeAllListeners('done')
leaky.clear()
if (global.gc) global.gc()
metrics('修复后')
console.log('验证：重复该流程，修复后的 usedMB 应不再随请求数增长')""", "泄漏态 { usedMB: 6.3, cache: 2000, listeners: 2000 }\n修复后 { usedMB: 6.4, cache: 0, listeners: 0 }\n验证：重复该流程，修复后的 usedMB 应不再随请求数增长"),
    t=[("复盘报告要素", ["项", "内容", "判据"], [
        ["现象", "曲线、时间、触发路径", "可复现"],
        ["取证", "三张快照、GC 后指标", "排除预热与缓存"],
        ["根因", "retaining path 到业务节点", "能指出具体代码行"],
        ["修复", "有界/解绑/close", "同流程曲线变平"],
    ])],
    p="内存问题的排查难点从来不在工具，而在「控制变量」：请求量、并发、GC 时机、缓存预热都会影响曲线。把复现脚本固化下来，修复前后跑同一套流程，结论才可信；否则很容易把一次偶然 GC 当成修复成功。",
    pf=[
        ("一看到内存涨就调大 --max-old-space-size", "只推迟 OOM", "先取证再改引用"),
        ("只拍一张快照", "无法区分常驻与新增", "至少三张做对比"),
        ("修完不做压力复跑", "无法证明修复有效", "同一脚本重复验证"),
    ],
    q=[
        ("判断泄漏是否修复的可靠方式是？", ["看一次 rss 下降", "同一复现流程下 GC 后曲线不再上升", "重启服务", "调大内存上限"], 1,
         "控制变量 + 重复验证，排除偶然 GC。"),
        ("retaining path 应该追到？", ["必须追到 GC root 全程", "第一个业务可控的引用节点", "最大的对象", "V8 内部"], 1,
         "找到能改的那一行就够了，继续往下追是引擎实现细节。"),
    ],
    pr=("示例中 emitter.listenerCount('done') 在循环后是？", ["0", "1", "2000", "10"], 2,
        "2000", "每次请求都注册一个新监听器且从不解绑，闭包还各自捕获 body。"),
    f=("if (global.gc) global.___()  // 排除缓存干扰再采样", ["gc"], "手动触发一次完整 GC。",
       "只在 --expose-gc 下可用；对比 GC 后的数字才能判断对象是否真的可达。"),
    e=[
        ("基础：写复现脚本", "把示例改成可接收请求数次数的函数，用固定参数连续跑三轮并打印 usedMB 序列。", ["每轮前手动 GC", "记录 CSV 方便画图"], "for (let r = 0; r < 3; r++) { run(2000); metrics(r) }", "可复现是排查的第一前提。"),
        ("进阶：产出复盘报告", "按「现象/取证/根因/修复/验证」五段写一份复盘，附快照对比的关键数字。", ["写清触发路径", "给出可验证判据"], "// 报告模板见练习提示", "能写清楚判据，说明排查已经从「碰运气」变成流程。"),
    ],
    c4=["泄漏排查五步：复现 → 基线 → 加压 → 追链 → 验证", "控制变量与手动 GC 是结论可信的前提", "修复要落到引用链上第一个业务可控节点", "同一脚本复跑曲线变平，才算真的修好"],
    sm="底层阶段收束。从这里开始把单线程的能力扩展到多核：进程、线程与守护。",
)

C[54] = dict(
    o="child_process 提供四种不同的启动方式，选错会直接导致命令注入、输出截断或子进程僵死。这一讲把 spawn/exec/fork/execFile 的差别、stdio 管道与退出码处理讲清。",
    l="为什么 exec('ls ' + userInput) 是危险的？为什么输出很多时 exec 会报错而 spawn 不会？为什么 fork 能直接发消息？",
    s=[
        ("四种 API 的边界", "exec 走 shell 且把输出攒在缓冲区（有 maxBuffer 上限）；execFile 直接执行文件、不经 shell，能避免命令注入；spawn 返回流式 stdio，适合大量输出与长任务；fork 是 spawn 的特例，自动建立 IPC 通道。"),
        ("stdio 与生命周期", "子进程的 stdout/stderr 是 Readable，要按背压消费；exit 与 close 不同——close 表示 stdio 全部关闭。父进程要处理 error（启动失败）、非零 code 与 signal（被杀），并在必要时设置 timeout 与 kill。"),
    ],
    c=("安全地启动子进程并消费输出", r"""import { spawn, execFile } from 'node:child_process'
import { promisify } from 'node:util'

const run = promisify(execFile)
const { stdout } = await run(process.execPath, ['--version'])
console.log('execFile 输出:', stdout.trim())

const ps = spawn(process.execPath, ['-e', "console.log('a');console.error('e')"])
let out = '', err = ''
ps.stdout.on('data', c => out += c)
ps.stderr.on('data', c => err += c)
const { code, signal } = await new Promise(resolve => ps.on('close', (...a) =>
  resolve({ code: a[0], signal: a[1] })))
console.log('stdout:', JSON.stringify(out.trim()))
console.log('stderr:', JSON.stringify(err.trim()))
console.log('退出码/信号:', code, signal)
console.log('注入风险提示：永远不要把用户输入拼进 shell 命令字符串')""", "execFile 输出: v20.x.x\nstdout: \"a\"\nstderr: \"e\"\n退出码/信号: 0 null\n注入风险提示：永远不要把用户输入拼进 shell 命令字符串"),
    t=[("四种 API", ["API", "是否经 shell", "输出形态"], [
        ["exec", "是", "缓冲字符串，有上限"],
        ["execFile", "否", "缓冲字符串，有上限"],
        ["spawn", "否（可配）", "流，适合大量输出"],
        ["fork", "否", "流 + IPC 消息通道"],
    ])],
    p="exec 的便利性来自 shell，但 shell 也正是注入风险的来源：分号、管道、反引号都会被解释。参数化调用（execFile/spawn + 数组参数）让每个参数保持独立，不经过字符串拼接，这是子进程安全的分界线。",
    pf=[
        ("把用户输入拼进 exec 命令", "shell 元字符导致任意命令执行", "用 execFile/spawn 加数组参数"),
        ("只监听 exit 不监听 close", "stdio 可能还没读完，输出丢失", "收尾等 close"),
        ("不消费 stdout 流", "缓冲区满导致子进程阻塞", "按背压读取或继承 stdio"),
    ],
    q=[
        ("输出量很大时应选？", ["exec", "spawn + 流式消费", "execSync", "fork"], 1,
         "exec/execFile 有 maxBuffer，超出会报错甚至杀掉子进程。"),
        ("exit 与 close 事件的区别是？", ["完全相同", "close 表示 stdio 流全部关闭", "exit 只在报错时触发", "close 由 V8 触发"], 1,
         "要拿到完整输出应等 close。"),
    ],
    pr=("spawn 启动一个不存在的文件会先触发？", ["exit", "error 事件", "close", "message"], 1,
        "error 事件", "启动失败时可能不会走正常的 exit 流程，必须单独处理。"),
    f=("const ps = ___(cmd, args)  // 参数用数组，不经 shell", ["spawn"], "以流式 stdio 启动子进程。",
       "数组参数不会被 shell 解释，是避免命令注入的关键写法。"),
    e=[
        ("基础：对比 exec 与 spawn", "用两种方式跑输出 1MB 的命令，观察 maxBuffer 报错与流式处理的差别。", ["设置较小的 maxBuffer", "统计收到的字节数"], "execFile(cmd, [], { maxBuffer: 1024 }, cb)", "报错信息本身就是「为什么长任务要用流」的答案。"),
        ("进阶：写带超时与杀进程的封装", "实现 run(cmd, args, { timeout })，超时后 kill 并返回明确错误，避免僵尸进程。", ["用 setTimeout + ps.kill", "区分 code 与 signal"], "const t = setTimeout(() => ps.kill('SIGTERM'), ms)\nps.on('close', () => clearTimeout(t))", "超时后还要考虑 SIGKILL 兜底与子进程的子进程。"),
    ],
    c4=["exec 经 shell、execFile/spawn 参数化，后者才能避免注入", "大输出用 spawn 流式消费，收尾等 close", "fork 自带 IPC 通道，适合 Node 子进程", "错误处理要覆盖 error、非零 code 与 signal"],
    sm="子进程能安全启动了，下一讲用 cluster 把多核真正用起来。",
)

C[55] = dict(
    o="cluster 让多个进程共享同一个监听端口：主进程持有监听句柄，通过 IPC 把连接分发给工作进程。理解这套机制，才能解释 sticky session、惊群与重启时的连接抖动。",
    l="为什么多个 worker 能 listen 同一个端口而不报 EADDRINUSE？为什么 WebSocket/会话有时需要在主进程做粘性分发？为什么 worker 崩溃后已建立的连接会断？",
    s=[
        ("端口共享与分发", "主进程创建监听套接字，worker 的 listen 请求被转成「向主进程要句柄」。新连接到达后由主进程按策略（默认轮询，或 SCHED_RR）把句柄发给某个 worker，由它处理后续数据。"),
        ("会话保持与重启", "轮询分发不保证同一客户端落到同一 worker，依赖本地内存会话的方案会失效；应把会话外置到 Redis，或在主进程按 IP/ cookie 做粘性分发。worker 退出只影响它持有的连接，因此滚动重启要配合优雅退出与连接排空。"),
    ],
    c=("观察 cluster 主从与句柄分发", r"""import cluster from 'node:cluster'
import { availableParallelism } from 'node:os'
import http from 'node:http'

if (cluster.isPrimary) {
  console.log('主进程 pid:', process.pid, 'CPU 数:', availableParallelism())
  const workers = []
  for (let i = 0; i < 2; i++) workers.push(cluster.fork({ WORKER_ID: String(i) }))
  let ready = 0
  for (const w of workers) w.on('listening', () => {
    if (++ready === workers.length) {
      console.log('全部 worker 就绪，共享同一监听端口')
      for (const w2 of workers) w2.send('shutdown')
    }
  })
  cluster.on('exit', (w, code) => console.log('worker 退出:', w.process.pid, code))
} else {
  const id = process.env.WORKER_ID
  const server = http.createServer((_req, res) => res.end('from ' + id))
  server.listen(0, '127.0.0.1', () => process.send?.('listening'))
  process.on('message', m => { if (m === 'shutdown') { server.close(); process.exit(0) } })
}""", "主进程 pid: <pid> CPU 数: <核数>\n全部 worker 就绪，共享同一监听端口\nworker 退出: <pid> 0\nworker 退出: <pid> 0"),
    t=[("cluster 要点", ["机制", "行为", "影响"], [
        ["句柄分发", "主进程持有监听 socket", "worker 不真正 bind 端口"],
        ["轮询策略", "SCHED_RR 或按 OS 分发", "本地会话可能错乱"],
        ["IPC", "send/message 通道", "可用于就绪与关闭信号"],
        ["worker 崩溃", "主进程可重新 fork", "该进程上的连接会断"],
    ])],
    p="cluster 的本质是「多进程 + 共享监听句柄」，不是端口复用魔法。它解决的是多核利用与进程级隔离，代价是进程间不共享内存：缓存、会话、计数器都要外置或显式同步。现代部署里 K8s 多副本常替代 cluster，但理解它仍是读懂进程模型的基础。",
    pf=[
        ("把会话存在 worker 内存里", "轮询分发导致会话丢失", "外置 Redis 或做粘性分发"),
        ("worker 崩溃直接整体重启", "所有连接同时断开", "逐个替换 + 优雅退出"),
        ("用 cluster 共享大缓存", "进程间不共享内存", "用外部存储或 SharedArrayBuffer 方案"),
    ],
    q=[
        ("cluster 里真正持有监听套接字的是？", ["每个 worker 各一个", "主进程", "内核自动均衡", "V8"], 1,
         "worker 的 listen 被转成向主进程请求句柄。"),
        ("本地内存会话在 cluster 下容易失效，因为？", ["内存不够", "连接可能被分发到不同 worker", "端口冲突", "序列化失败"], 1,
         "进程间内存不共享，会话必须外置或做粘性分发。"),
    ],
    pr=("worker 退出时，它已建立的 TCP 连接会？", ["自动迁移到其它 worker", "断开，需要客户端重连", "被主进程接管", "永久挂起"], 1,
        "断开，需要客户端重连", "连接句柄属于该进程，优雅退出要先把在途请求处理完再关闭。"),
    f=("if (cluster.___) { /* 主进程分支 */ }", ["isPrimary"], "判断当前进程是否为主进程。",
       "主进程负责 fork 与监控，worker 负责实际请求处理。"),
    e=[
        ("基础：打印分发结果", "起 2 个 worker，连发 10 个请求并统计各自处理数量，说明分发策略。", ["响应里带上 WORKER_ID", "用 fetch 循环"], "res.end('handled by ' + process.env.WORKER_ID)", "观察轮询分布，是理解句柄分发最直观的方式。"),
        ("进阶：实现崩溃自动补充", "主进程监听 exit 并重新 fork，同时限制重启频率避免无限崩溃循环。", ["记录近期退出次数", "设置冷却窗口"], "cluster.on('exit', () => { if (allow()) cluster.fork() })", "无限重启会把日志与 CPU 打满，限频是守护逻辑的必备部分。"),
    ],
    c4=["cluster = 主进程持有监听句柄 + 多 worker 分摊连接", "进程间不共享内存，会话与缓存要外置", "轮询分发可能破坏本地会话，需粘性分发或外部存储", "worker 断开会影响其连接，滚动重启要配合优雅退出"],
    sm="进程模型之后，下一讲看更轻量的并行：worker_threads 与线程池。",
)

C[56] = dict(
    o="worker_threads 让一个进程内跑多条 JS 执行线程，各有独立 Isolate 与事件循环，但共享进程资源。它适合 CPU 密集任务与需要共享内存的场景，代价是消息序列化与线程生命周期管理。",
    l="为什么 worker 里不能直接改主线程的对象？为什么传大对象会很慢？为什么线程池比「每来一个任务开一个 worker」更合理？",
    s=[
        ("隔离与通信", "每个 worker 有自己的 V8 Isolate、事件循环与模块缓存，通过 parentPort/postMessage 通信。传递的数据默认用结构化克隆（拷贝），可用 transferList 把 ArrayBuffer 所有权零拷贝转移；SharedArrayBuffer 则真正共享。"),
        ("线程池与生命周期", "创建线程有固定成本，高频任务应复用固定数量的 worker，用任务队列 + Promise 映射请求 id 与结果。要监听 error/exit，退出时 terminate 或在任务完成后自动结束，避免线程泄漏。"),
    ],
    c=("用 worker 计算 CPU 密集任务", r"""import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads'

if (isMainThread) {
  const run = (n) => new Promise((resolve, reject) => {
    const w = new Worker(new URL(import.meta.url), { workerData: n })
    w.on('message', resolve)
    w.on('error', reject)
    w.on('exit', code => { if (code !== 0) reject(new Error('worker 退出 ' + code)) })
  })
  console.log('主线程仍可响应:', typeof setImmediate)
  console.log('worker 计算结果:', await run(2e7))
} else {
  let sum = 0
  for (let i = 0; i < workerData; i++) sum += Math.sqrt(i) % 2
  parentPort.postMessage(+sum.toFixed(0))
}""", "主线程仍可响应: function\nworker 计算结果: 约 10000000（数值随浮点累加略有差异）"),
    t=[("通信方式", ["方式", "成本", "适用"], [
        ["postMessage 结构化克隆", "拷贝，与数据量成正比", "普通对象、少量数据"],
        ["transferList", "零拷贝转移所有权", "大 ArrayBuffer"],
        ["SharedArrayBuffer", "真正共享", "需要 Atomics 同步"],
        ["MessageChannel", "独立双向通道", "复杂拓扑"],
    ])],
    p="worker 解决的是「主线程不能被 CPU 占住」，而不是「多核自动加速」：任务本身仍需被拆成可并行单元，且通信与序列化会吃掉一部分收益。判断标准是计算耗时远大于创建线程与传递数据的成本。",
    pf=[
        ("每个请求开一个 worker", "创建与销毁开销压过收益", "固定大小的 worker 池"),
        ("用 postMessage 传大 Buffer 不 transfer", "结构化克隆产生大拷贝", "用 transferList 或 SharedArrayBuffer"),
        ("不监听 error/exit", "worker 崩溃后 Promise 永远 pending", "两条事件都兜底并映射拒绝"),
    ],
    q=[
        ("worker_threads 之间默认如何传递数据？", ["共享同一堆", "结构化克隆（拷贝）", "直接引用", "JSON 文件"], 1,
         "各线程 Isolate 独立，跨线程不能直接共享普通对象。"),
        ("传大 ArrayBuffer 时更合理的做法是？", ["多拷几次", "放进 transferList 转移所有权", "改成字符串", "用全局变量"], 1,
         "转移后原线程不再持有该缓冲区，避免大拷贝。"),
    ],
    pr=("worker 内部抛出未捕获异常会？", ["静默忽略", "触发主线程的 error 事件并以非零码退出", "自动重启", "阻塞主线程"], 1,
        "触发主线程的 error 事件并以非零码退出", "所以每个 worker 都要挂 error 与 exit 兜底。"),
    f=("const w = new ___(new URL(import.meta.url), { workerData: n })", ["Worker"], "在当前进程里创建一条新的 JS 执行线程。",
       "用同一个文件配合 isMainThread 分叉，是写最小示例的常用技巧。"),
    e=[
        ("基础：实现 worker 池", "把示例改成固定 4 个 worker 的池，用队列分发 20 个任务并映射结果。", ["每个任务分配 id", "用 Map 存 resolve"], "const pending = new Map()\nw.on('message', ({ id, value }) => pending.get(id)?.(value))", "池化后创建成本被摊薄，才是生产可用的形态。"),
        ("进阶：对比 transfer 与克隆", "传 50MB Buffer，分别用 postMessage 与 transferList，测耗时与原线程是否还能读取。", ["用 performance.now()", "注意转移后原 buffer.byteLength 为 0"], "w.postMessage(buf, [buf])", "转移是所有权移动，不是复制；这一点决定后续能否继续使用。"),
    ],
    c4=["worker 各有 Isolate 与事件循环，通信靠 postMessage", "结构化克隆有拷贝成本，大 Buffer 用 transferList 或 SAB", "固定大小的 worker 池优于每任务一线程", "error/exit 必须兜底，否则任务 Promise 会永远挂着"],
    sm="线程能用之后，下一讲处理共享内存带来的新难题：数据竞争与 Atomics。",
)

C[57] = dict(
    o="SharedArrayBuffer 让多条线程看到同一块内存，性能很好，但也把数据竞争带进了 JS。这一讲用 Atomics 写出正确的并发计数，并说明内存序、锁与「为什么普通 ++ 不安全」。",
    l="四个 worker 各对同一个计数器加一百万次，结果会等于四百万吗？为什么需要 Atomics.add 而不是 ++？Atomics.wait 又适合什么场景？",
    s=[
        ("共享内存与竞争", "SAB 是可在 worker 间共享的线性内存视图，TypedArray 在上面读写。普通 ++ 是「读-改-写」三步，多个线程交错执行会丢失更新；Atomics 提供不可分割的读改写操作与内存序保证。"),
        ("同步原语与代价", "Atomics.add/sub/compareExchange 做原子运算，Atomics.load/store 保证可见性，Atomics.wait/notify 可做阻塞等待（主线程不可 wait）。原子操作有额外成本，且忙等会吃满 CPU，通常只在计数器、标志位、无锁结构里使用。"),
    ],
    c=("对比普通累加与 Atomics 原子累加", r"""import { Worker, isMainThread, workerData } from 'node:worker_threads'

if (isMainThread) {
  const N = 4, LOOP = 20000
  const sab = new SharedArrayBuffer(4)
  const view = new Int32Array(sab)
  const workers = Array.from({ length: N }, () => new Worker(new URL(import.meta.url), {
    workerData: { sab, loop: LOOP },
  }))
  await Promise.all(workers.map(w => new Promise((res, rej) => {
    w.on('exit', res)
    w.on('error', rej)
  })))
  console.log('原子累加结果:', Atomics.load(view, 0), '期望:', N * LOOP)

  const plain = new Int32Array(new SharedArrayBuffer(4))
  for (let i = 0; i < N * LOOP; i++) plain[0]++   // 单线程对照
  console.log('单线程普通累加:', plain[0])
  console.log('多线程普通累加会丢失更新，故这里用 Atomics 保证正确')
} else {
  const { sab, loop } = workerData
  const v = new Int32Array(sab)
  for (let i = 0; i < loop; i++) Atomics.add(v, 0, 1)
}""", "原子累加结果: 80000 期望: 80000\n单线程普通累加: 80000\n多线程普通累加会丢失更新，故这里用 Atomics 保证正确"),
    t=[("Atomics 常用操作", ["操作", "用途", "备注"], [
        ["add / sub", "原子增减", "计数器、序号分配"],
        ["load / store", "保证可见性的读写", "配合内存序"],
        ["compareExchange", "CAS 无锁更新", "实现自旋锁/状态机"],
        ["wait / notify", "阻塞等待与唤醒", "主线程不能 wait"],
    ])],
    p="原子性解决「操作不可分割」，可见性解决「改动何时被别的线程看到」，两者不是一回事。Atomics 在 JS 里提供顺序一致的内存序，代价是阻止部分优化；因此共享内存适合高频小数据同步，而不是替代消息队列传递复杂对象。",
    pf=[
        ("用普通 ++ 做跨线程计数", "读改写交错导致丢失更新", "用 Atomics.add"),
        ("在主线程 Atomics.wait", "主线程不允许阻塞等待", "只在 worker 里 wait"),
        ("把复杂对象序列化进 SAB", "需要自己管布局与生命周期", "复杂数据仍用 postMessage"),
    ],
    q=[
        ("Atomics.compareExchange 的典型用途是？", ["格式化字符串", "CAS 实现无锁状态更新", "压缩数据", "创建 worker"], 1,
         "比较并交换是构建自旋锁与状态机的原子原语。"),
        ("为什么跨线程 v[0]++ 不安全？", ["TypedArray 不支持", "读-改-写三步可能被其它线程交错", "内存不够", "V8 禁止"], 1,
         "交错执行会让两次更新基于同一个旧值。"),
    ],
    pr=("四个 worker 各用 Atomics.add 加 20000 次，结果是？", ["一定小于 80000", "恰好 80000", "随机", "取决于 CPU 核数"], 1,
        "恰好 80000", "原子操作保证每次加一都不可丢失，结果与线程调度无关。"),
    f=("const v = new Int32Array(sab)\n___.add(v, 0, 1)", ["Atomics"], "对共享内存做不可分割的加法。",
       "它同时提供可见性保证，是跨线程计数的标准写法。"),
    e=[
        ("基础：验证丢失更新", "用普通 ++ 让 4 个 worker 各加 20000 次，重复跑几次记录结果分布。", ["结果通常小于期望", "多跑几轮观察波动"], "new Worker(file, { workerData: { sab, loop } })", "与原子版对比，能直观看到竞争带来的正确性损失。"),
        ("进阶：用 CAS 实现自旋锁", "用 compareExchange 保护一段临界区，统计等待次数并说明忙等的代价。", ["状态 0 空闲 1 占用", "用 Atomics.wait 避免忙等"], "while (Atomics.compareExchange(lock, 0, 0, 1) !== 0) {}", "自旋锁适合临界区极短的场景，长临界区应改用 wait/notify。"),
    ],
    c4=["SAB 让线程共享同一块内存，也引入数据竞争", "普通 ++ 会丢失更新，Atomics.add 保证原子性", "load/store 管可见性，compareExchange 管 CAS，wait/notify 管阻塞", "共享内存适合小数据同步，复杂对象仍用消息传递"],
    sm="共享内存讲完，下一讲把进程间通信做成有请求应答关联的协议。",
)

C[58] = dict(
    o="进程间通信不只是「发个消息」：请求与应答要能对上、错误要能传回、超时要能取消、序列化要能承载业务数据。这一讲在 child_process 的 IPC 上实现一套最小但完整的 RPC 协议。",
    l="两个请求几乎同时发出，回来的结果怎么知道属于谁？子进程抛错时父进程怎么拿到堆栈？消息里能传哪些类型？",
    s=[
        ("消息协议三要素", "每条请求带唯一 id、方法与参数；应答带同一个 id、结果或结构化错误；父进程用 Map<id, {resolve, reject, timer}> 管理在途请求，超时后拒绝并清理。没有 id 的协议无法支持并发。"),
        ("序列化与边界", "IPC 默认用结构化克隆（Node 内部用 JSON 序列化进阶版），能传普通对象、数组、Buffer、Map/Set，但不能传函数、类实例方法或循环引用之外的复杂句柄。跨语言/跨进程时建议显式用 JSON 或 protobuf 定义 schema。"),
    ],
    c=("带 id 关联与超时的最小 RPC", r"""import { fork } from 'node:child_process'
import { fileURLToPath } from 'node:url'

if (process.send) {
  // 子进程分支：按 method 分派并回传结构化结果或错误
  const handlers = {
    sum: (xs) => xs.reduce((a, b) => a + b, 0),
    boom: () => { throw new Error('boom: 故意失败') },
  }
  process.on('message', ({ id, method, params }) => {
    try { process.send({ id, result: handlers[method](params) }) }
    catch (e) { process.send({ id, error: e.message }) }
  })
} else {
  const child = fork(fileURLToPath(new URL(import.meta.url)), [], {
    stdio: ['ignore', 'inherit', 'inherit', 'ipc'],
  })
  const pending = new Map()
  let seq = 0
  child.on('message', ({ id, result, error }) => {
    const p = pending.get(id)
    if (!p) return
    clearTimeout(p.timer); pending.delete(id)
    error ? p.reject(new Error(error)) : p.resolve(result)
  })
  function call(method, params, ms = 1000) {
    const id = ++seq
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        pending.delete(id); reject(new Error('timeout ' + id))
      }, ms)
      pending.set(id, { resolve, reject, timer })
      child.send({ id, method, params })
    })
  }
  console.log('RPC sum:', await call('sum', [1, 2, 3]))
  console.log('RPC 错误:', await call('boom', []).catch(e => e.message))
  child.disconnect()
}""", "RPC sum: 6\nRPC 错误: boom: 故意失败"),
    t=[("协议要素", ["字段", "作用", "缺失后果"], [
        ["id", "关联请求与应答", "并发下结果错配"],
        ["error", "结构化传回错误", "子进程错误被吞"],
        ["timeout", "清理在途请求", "Map 无限增长"],
        ["schema", "约束可序列化类型", "运行时类型意外"],
    ])],
    p="跨进程通信本质上是分布式系统的最小模型：网络不可靠（这里是消息可能延迟或进程崩溃）、应答可能乱序、错误需要显式编码。把 id、超时、结构化错误这三件事做对，后面理解 RPC、消息队列与 gRPC 都会顺畅。",
    pf=[
        ("不带 id 直接按顺序配对", "并发请求结果错配", "每条消息带唯一 id"),
        ("子进程抛错不回传", "父进程只能等超时", "catch 后 send 结构化 error"),
        ("超时只 reject 不清理 Map", "在途记录泄漏", "定时器里同步 delete"),
    ],
    q=[
        ("IPC 协议里 id 的核心作用是？", ["加密", "把乱序应答关联到原请求", "压缩消息", "限流"], 1,
         "只要存在并发请求，没有 id 就无法正确配对。"),
        ("结构化克隆不能传递的是？", ["普通对象", "函数与类实例方法", "Buffer", "Map"], 1,
         "可序列化数据才能跨进程，行为与句柄不能。"),
    ],
    pr=("超时后若不清理 pending Map 会？", ["无影响", "条目持续累积造成内存泄漏", "自动重发", "进程退出"], 1,
        "条目持续累积造成内存泄漏", "每个在途请求都要有明确的终态：成功、失败或超时。"),
    f=("const pending = new ___( )\npending.set(id, { resolve, reject, timer })", ["Map"], "保存所有在途请求的终态回调。",
       "它是 RPC 客户端的核心状态，必须随应答或超时同步清理。"),
    e=[
        ("基础：补全子进程分支", "把示例拆成两个文件，子进程根据 method 分派并回传 result/error。", ["用 process.on('message')", "catch 里 send error"], "process.on('message', ({ id, method, params }) => {\n  try { process.send({ id, result: handlers[method](params) }) }\n  catch (e) { process.send({ id, error: e.message }) }\n})", "协议两端都实现后，才能真正验证并发 id 关联。"),
        ("进阶：加取消与重试", "给 call 增加 AbortSignal，取消时从 pending 移除；对超时请求按策略重试一次。", ["区分取消与超时", "重试要用新 id"], "const p = pending.get(id); clearTimeout(p.timer); pending.delete(id)", "取消与重试是分布式调用里最容易写错的两条分支。"),
    ],
    c4=["IPC 协议必须有 id、结构化 error 与超时清理", "在途请求用 Map 管理，超时/取消都要显式终态", "结构化克隆可传数据但传不了行为与句柄", "这套模型是理解 RPC 与消息队列的最小原型"],
    sm="协议能自己写了，下一讲看生产环境怎么把进程守住：守护与重启策略。",
)

C[59] = dict(
    o="进程会崩，关键不是「永不崩」，而是崩了能自动恢复且不会陷入无限重启循环。这一讲把守护进程、退出码、重启限频与健康状态串成一套可运维的策略。",
    l="为什么 PM2 能在崩溃后拉起服务？为什么无限重启反而比不重启更危险？为什么「进程活着」不等于「服务可用」？",
    s=[
        ("守护与重启策略", "守护进程监控子进程 exit 事件，按退出码决定重启；区分「预期退出（部署、SIGTERM）」与「异常退出（非零码、信号）」。必须给重启加时间窗口与次数上限，达到阈值后停止重启并告警，避免崩溃-重启循环打满 CPU 与日志。"),
        ("存活 ≠ 可用", "进程存在只说明事件循环还在跑；连接池耗尽、下游不可用、死锁都可能让它无法正确响应。因此还要有就绪探针与业务级健康检查，由负载均衡按健康状态摘流量。"),
    ],
    c=("带限频的重启守护", r"""import { fork } from 'node:child_process'
import { fileURLToPath } from 'node:url'

const MAX = 3, WINDOW = 10_000
const history = []
let running = true, restarts = 0

function allowRestart() {
  const now = Date.now()
  while (history.length && now - history[0] > WINDOW) history.shift()
  if (history.length >= MAX) return false
  history.push(now)
  return true
}
function start() {
  const child = fork(fileURLToPath(new URL(import.meta.url)), [], { stdio: 'ignore' })
  child.on('exit', (code, signal) => {
    if (!running || code === 0) return
    if (!allowRestart()) { console.log('重启过频，停止拉起并告警'); return }
    console.log('异常退出，准备重启:', { code, signal, n: ++restarts })
    start()
  })
}
console.log('守护策略:', { MAX, WINDOW, restarts })
console.log('真实项目用 PM2 / systemd / K8s 承担这一层')
console.log('健康检查应基于业务可用性，而不只是进程存在')
running = false""", "守护策略: { MAX: 3, WINDOW: 10000, restarts: 0 }\n真实项目用 PM2 / systemd / K8s 承担这一层\n健康检查应基于业务可用性，而不只是进程存在"),
    t=[("退出情形", ["情形", "是否重启", "处理"], [
        ["code 0 / SIGTERM", "否（预期退出）", "部署流程接管"],
        ["非零 code", "是，但限频", "记录堆栈并告警"],
        ["OOM / SIGKILL", "是，需排查内存", "结合堆指标定位"],
        ["窗口内超过 N 次", "停止重启", "防止崩溃循环放大故障"],
    ])],
    p="守护进程解决的是「进程级可用性」，而系统可用性还依赖依赖健康、资源与流量控制。把这两层混在一起，就会出现「进程一直被拉起但所有请求都 500」的假可用状态——这正是健康检查与就绪探针存在的理由。",
    pf=[
        ("无限重启不设限", "崩溃循环打满 CPU 与磁盘日志", "加时间窗口与次数上限"),
        ("用进程存在判断可用", "无法反映下游与连接池状态", "加业务级就绪探针"),
        ("把部署退出当异常重启", "滚动发布被守护逻辑打断", "区分 SIGTERM 与异常码"),
    ],
    q=[
        ("重启限频的主要目的是？", ["节省内存", "避免崩溃-重启循环放大故障", "加快启动", "减少日志"], 1,
         "无限重启会让故障自我放大，必须有熔断。"),
        ("健康检查应基于？", ["进程是否存在", "业务可用性（依赖、连接池、关键路径）", "CPU 使用率", "启动时间"], 1,
         "存活探针只说明循环还在，就绪探针才决定能否接流量。"),
    ],
    pr=("进程收到 SIGTERM 且正常退出码 0，守护进程应该？", ["立即重启", "视为预期退出，不重启", "告警并重启", "忽略并继续监控"], 1,
        "视为预期退出，不重启", "部署与缩容都走这条路径，误重启会打断发布。"),
    f=("if (!___()) { console.log('重启过频，停止拉起'); return }", ["allowRestart"], "在拉起前检查是否超过限频阈值。",
       "滑动窗口记录近期重启时间，是守护策略里最常用的一层保护。"),
    e=[
        ("基础：区分退出原因", "写一个会被不同信号/退出码结束的子进程，让守护逻辑分别打印「预期/异常」判定。", ["SIGTERM 与 code 1 对比", "记录到日志"], "child.kill('SIGTERM')", "把退出原因分类，是守护逻辑能否配合发布的前提。"),
        ("进阶：加就绪探针", "在守护进程里定期请求 /ready，连续三次失败就停止接流并触发重启。", ["探针要有超时", "区分未就绪与已崩溃"], "await fetch('http://127.0.0.1:3000/ready', { signal: AbortSignal.timeout(500) })", "探针覆盖的是「进程活着但服务不可用」这一大块盲区。"),
    ],
    c4=["守护进程按退出原因决定是否拉起，必须限频", "区分预期退出（SIGTERM）与异常退出（非零码）", "存活不等于可用，要有业务级就绪探针", "生产用 PM2 / systemd / K8s 承担这一层"],
    sm="守得住之后，最后一讲解决「怎么体面地停下来」：优雅退出。",
)

C[60] = dict(
    o="优雅退出的目标不是「进程快速结束」，而是「不再接新请求、把在途请求处理完、关闭资源、再退出」。这一讲把 SIGTERM、连接排空、健康检查摘流与强制超时串成一条标准流程。",
    l="收到 SIGTERM 后直接 process.exit() 会丢掉什么？server.close() 到底等什么？长连接与后台任务怎么处理？如果清理卡住，谁来兜底？",
    s=[
        ("四步关闭流程", "① 把就绪探针置为失败，让负载均衡停止派新流量；② server.close() 停止监听并等在途请求结束；③ 关闭连接池、消费者、定时器、watcher 等资源；④ 设一个强制超时，超时后带非零码退出，避免永远挂着。"),
        ("边界与验证", "server.close() 只停止接受新连接，不会主动断开 keep-alive 空闲连接（新版本可用 closeIdleConnections）；WebSocket/SSE 要主动通知客户端重连。后台任务要收到 AbortSignal 后自行收尾。"),
    ],
    c=("一次完整的优雅退出", r"""import http from 'node:http'

let ready = true
const server = http.createServer(async (_req, res) => {
  if (!ready) { res.writeHead(503); return res.end('draining') }
  await new Promise(r => setTimeout(r, 20))   // 模拟在途请求
  res.end('ok')
})
await new Promise(r => server.listen(0, '127.0.0.1', r))

async function shutdown(signal) {
  ready = false                               // ① 摘流
  console.log('收到', signal, '就绪状态:', ready)
  const force = setTimeout(() => {
    console.log('清理超时，强制退出'); process.exit(1)
  }, 3000)
  force.unref()
  await new Promise(r => server.close(r))     // ② 等在途完成
  clearTimeout(force)                         // ③ 资源清理已完成
  console.log('连接已排空，进程自然退出')
}
process.on('SIGTERM', shutdown)
console.log('服务器已启动；示例将在 100ms 后自动发送 SIGTERM 演示退出流程')
setTimeout(() => process.kill(process.pid, 'SIGTERM'), 100)""", "服务器已启动；示例将在 100ms 后自动发送 SIGTERM 演示退出流程\n收到 SIGTERM 就绪状态: false\n连接已排空，进程自然退出"),
    t=[("关闭步骤", ["步骤", "动作", "漏掉的后果"], [
        ["摘流", "ready=false / 探针失败", "新请求继续打到正在关闭的实例"],
        ["停监听", "server.close()", "在途请求被截断"],
        ["清资源", "池、定时器、消费者", "句柄残留或重复消费"],
        ["兜底超时", "强制 exit(1)", "进程永远不退出"],
    ])],
    p="优雅退出是分布式协作：实例自己宣布「不再接流」，负载均衡通过健康检查或注册中心把流量摘走，中间需要一点时间窗口。因此 K8s 的 preStop / terminationGracePeriodSeconds 与应用的 SIGTERM 处理必须一起设计。",
    pf=[
        ("SIGTERM 里直接 process.exit()", "在途请求、日志与连接全部被截断", "走排空流程，最后才退出"),
        ("以为 server.close() 会断开 keep-alive", "空闲连接可能让 close 回调迟迟不来", "用 closeIdleConnections 或限时兜底"),
        ("不设强制超时", "某个资源卡住就永远不退出", "设置 unref 的强制退出定时器"),
    ],
    q=[
        ("server.close() 的回调表示？", ["进程即将退出", "停止监听且在途连接处理完毕", "所有定时器已清理", "负载均衡已摘流"], 1,
         "它只管监听与在途连接，其它资源要自己关。"),
        ("优雅退出为什么需要强制超时？", ["为了更快", "防止某个清理步骤卡住导致永不退出", "Node 要求", "触发 GC"], 1,
         "兜底超时是可用性与正确性的最后平衡。"),
    ],
    pr=("收到 SIGTERM 后把 ready 置 false，健康检查应返回？", ["200", "503，让上游停止派流量", "404", "保持原状态"], 1,
        "503，让上游停止派流量", "就绪探针失败是摘流的信号，与存活探针语义不同。"),
    f=("process.on('___', shutdown)  // 部署平台发送的终止信号", ["SIGTERM"], "优雅退出的标准入口信号。",
       "SIGKILL 无法被捕获，所以平台会先发 SIGTERM 并给一段宽限期。"),
    e=[
        ("基础：验证在途不丢", "在 shutdown 前发起一个 100ms 请求，发送 SIGTERM 后确认它仍正常完成。", ["用 console.time 记录", "对比直接 exit 的结果"], "const p = fetch(url); process.kill(process.pid, 'SIGTERM')\nconsole.log(await (await p).text())", "在途请求不丢，是优雅退出最核心的验收。"),
        ("进阶：接 K8s 生命周期", "说明 preStop 延迟、terminationGracePeriodSeconds 与应用清理超时的关系，并给出一组推荐值。", ["宽限期要大于清理超时", "preStop 留出摘流时间"], "terminationGracePeriodSeconds: 30\n// 应用清理超时 20s，preStop sleep 5s", "三层时间窗必须相互匹配，否则会出现「平台先杀进程」。"),
    ],
    c4=["优雅退出四步：摘流 → stop 监听 → 清资源 → 兜底退出", "server.close 只处理监听与在途连接，其它资源自己清", "长连接要主动通知，后台任务要响应 AbortSignal", "应用层超时、preStop 与平台宽限期必须匹配"],
    sm="L6 收束。到这里服务已经能被安全守护与关闭，下一阶段把它变成可交付的工程。",
)
