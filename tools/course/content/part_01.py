# -*- coding: utf-8 -*-
"""第 001–010 讲：导学与 JavaScript 语言地基（前半）。

字段缩写见 render_lesson.ALIAS。所有主示例都是可独立运行的 .mjs 文件，
只依赖 Node.js 20+ 内置模块。
"""

C = {}

C[1] = dict(
    o="很多人第一次接触 Node.js，是被告知「它能让 JavaScript 跑在服务器上」。这句话没错，但它没说清 Node.js 到底替换了链路里的哪一段。这一讲不写业务，只用一个能跑起来的最小请求，把浏览器、协议、运行时、V8 和操作系统各自负责什么画清楚；后面十五个阶段，本质上都是在这张图上逐层往里走。",
    l="假设页面要拉取一条用户信息。浏览器发出的是 HTTP 报文，操作系统负责把字节送进网卡，而中间那个「接住连接、解析报文、执行你的代码、再把字节写回去」的角色，才是 Node.js。把它和语言、和框架混为一谈，是后面所有概念混乱的起点。",
    s=[
        ("运行时不是语言，也不是框架", "ECMAScript 定义语法与内置对象，V8 负责把 JS 编译并执行，Node.js 则补上浏览器没有的那部分：文件、网络、进程、定时器与事件循环。Express 只是跑在它上面的一段代码。三者边界一旦分清，看到「这个 API 在浏览器里没有」就不会奇怪了。"),
        ("一次请求在进程里走过哪几步", "客户端的连接先被操作系统接住、排进队列；Node 里有一层负责看哪个连接准备好了，把它交给你的代码；你的代码读请求、算结果、写回响应。整条链路上你写的 JS 只占中间一小段，前后各层负责把字节可靠地送达与取回。这些层各有专名，L3 起会逐个点名，这一讲先记住分工就够了。"),
    ],
    c=("一次自包含的请求：看清运行时站在哪", r"""import http from 'node:http'

const server = http.createServer((req, res) => {
  res.writeHead(200, { 'content-type': 'application/json; charset=utf-8' })
  res.end(JSON.stringify({
    url: req.url,
    method: req.method,
    runtime: process.versions.node,
    pid: process.pid,
  }))
})

server.listen(0, '127.0.0.1', async () => {
  const { port } = server.address()
  const response = await fetch(`http://127.0.0.1:${port}/hello?from=cli`)
  console.log(response.status, await response.json())
  server.close()
})""", "200 {\n  url: '/hello?from=cli',\n  method: 'GET',\n  runtime: '<Node 版本>',\n  pid: <本机进程号>\n}"),
    cm=("同一个「运行时」，两种视角", [
        ("只看语言", "const add = (a, b) => a + b\nconsole.log(add(1, 2))", "这段代码在浏览器、Node、Deno 里结果一样，属于 ECMAScript 能力。"),
        ("看运行时", "import http from 'node:http'\nconsole.log(typeof http.createServer, process.versions.v8)", "http 与 process 是宿主注入的能力，浏览器里拿不到。"),
    ]),
    t=[("链路上的分层与职责", ["层", "负责什么", "不属于它的事"], [
        ["浏览器 / 客户端", "构造请求、解析响应、渲染", "不负责服务端业务逻辑"],
        ["内核与网络", "连接排队、字节收发、TLS 卸载（若在上游）", "不理解 HTTP 语义"],
        ["调度层（L3 会叫它事件循环）", "发现哪个连接就绪、安排回调执行", "不执行你写的 JS"],
        ["V8（JS 引擎）", "把你写的 JS 编译并执行", "不提供文件与网络 API"],
        ["Node 标准库", "http / fs / net / stream 等宿主能力", "不替你设计业务架构"],
    ])],
    p="Node 的默认模型先用一句话记住：等 IO 的时候不占着线程，JS 代码排成一队依次执行。所以「请求多、计算少」的服务用它很省资源，而一段又长又同步的计算会把所有请求一起拖慢。至于等待由谁接手、回调怎么排队，是 L3 事件循环那一阶段的主题；这一讲先建立直觉，不必记任何专名。",
    pf=[
        ("以为 Node 是多线程处理每个请求", "把内核的 IO 并行误当成 JS 并行", "记住 JS 回调串行进入主线程，只有 IO 等待被外包"),
        ("在浏览器里 require('node:fs') 报错", "把宿主 API 当成语言内置", "区分 ECMAScript 内置对象与 Node 模块"),
        ("服务跑起来关不掉", "服务器或定时器还没被关闭，进程就还有事要做", "显式 close() 或 clearInterval()；完整判定在第 003 讲展开"),
    ],
    q=[
        ("下面哪一项最准确地描述 Node.js？", ["一门新的编程语言", "让 JS 能访问文件/网络/进程并提供事件循环的运行时", "一个只能做 Web 开发的框架", "V8 引擎的另一个名字"], 1,
         "语言是 ECMAScript，V8 是引擎，Node 是补上宿主能力与事件循环的运行时；Web 只是它的用途之一。"),
        ("一个 HTTP 请求到达后，最先接住它的是？", ["V8 引擎", "你的路由处理函数", "操作系统把连接放进队列", "Express 中间件链"], 2,
         "顺序是操作系统接住连接 → Node 里负责调度的那一层发现就绪 → 标准库解析报文 → 你的代码 → 框架（若使用）；各层的名字会在 L3 与 L8 给出。"),
    ],
    pr=("下面代码执行后进程会立刻退出吗？", ["立刻退出，因为回调已执行完", "不会退出，服务器还在监听", "报错退出", "取决于 V8 版本"], 1,
        "进程不会退出", "只要还有服务器在监听、或还有没关掉的定时器，进程就会继续活着；第 003 讲会把这件事讲透。"),
    f=("server.listen(0, '127.0.0.1', async () => {\n  const { port } = server.___()\n  console.log(port)\n})", ["address"], "想拿到内核实际分配的端口，要读监听套接字的地址信息。",
       "address() 返回 { address, family, port }；端口传 0 是让系统选空闲端口，测试里很常用。"),
    e=[
        ("基础：把请求信息补全", "在上面的例子里再打印 req.headers['user-agent'] 与 process.platform，并说明这两个值各自来自哪一层。", ["用 req.headers 读请求头", "process.platform 来自运行时"], "console.log(req.headers['user-agent'], process.platform)", "请求头来自客户端报文，platform 来自 Node 进程所在的操作系统。"),
        ("进阶：让进程自然退出与不退出", "setInterval 和地基页的 setTimeout 同属定时器，只是会重复执行。给示例加一个 setInterval，先观察命令行是不是一直不返回；再加上 clearInterval，看它能不能结束。", ["对比加与不加 clearInterval", "观察命令行是否返回提示符"], "const t = setInterval(() => {}, 1000)\nclearInterval(t)", "「还有事没做完」就不会退出，这是后面事件循环那一阶段的引子。"),
    ],
    c4=["Node.js = JS 引擎 + 调度层 + 内置模块，语言本身仍是 JavaScript", "浏览器给 JS 的是页面能力，Node 给的是文件、网络与进程能力", "一次请求里你写的代码只占中间一小段，前后各层负责送达与取回", "框架只是跑在运行时之上的代码，不是 Node 本身"],
    tm=("运行时", "让同一门语言获得不同能力的一套宿主环境：浏览器给 DOM，Node 给文件与网络。这一讲先用角色理解，专名后面再补。"),
    ck=["能跑通配套示例，并说出输出里每一行的来源", "能用一句话区分语言、引擎、运行时与框架", "能改一处示例输入，让输出跟着变"],
    sm="这一讲只做了一件事：把 Node.js 放回它该在的位置。后面每遇到一个新 API，先问「它是语言能力、宿主能力，还是框架能力」，很多疑问会当场消失。",
)

C[2] = dict(
    o="环境这一步最容易被跳过，也最容易在三个月后回来咬人：本机是 22，线镜像是 18，某个 API 行为不一致；或者全局装了一堆包，换台机器就复现不了。这一讲把版本管理、第一个程序和调试器一次配好，并说明为什么教程主线选 Node 20+ 的 LTS。",
    l="你需要同时解决三件事：能在一台机器上切换多个 Node 版本、能让项目自己声明所需版本、能在代码跑偏时看到调用栈而不是靠 console.log 猜。这三件事对应版本管理器、package.json 的 engines 与 Inspector 调试协议。",
    s=[
        ("为什么是 LTS，以及版本怎么锁", "Node 每年 4 月发偶数主版本，10 月进入 LTS，维护约 30 个月。生产环境选 LTS 而不是 Current，是因为 ABI、依赖生态与安全补丁都按 LTS 节奏走。项目里用 .nvmrc 或 .node-version 固定版本，再在 package.json 写 engines 做提示。"),
        ("第一行代码与调试入口", "node 既能执行文件也能用 --eval 跑片段；--watch 会在文件变化后重启，--inspect 打开 Inspector 协议，让 Chrome DevTools 或编辑器接进来打断点。调试器不是出错才用，观察一次事件循环的调用栈比读十篇解释更快。"),
    ],
    c=("打印环境指纹并验证调试协议可用", r"""import os from 'node:os'
import { versions, platform, arch, execPath } from 'node:process'

const info = {
  node: versions.node,
  v8: versions.v8,
  uv: versions.uv,
  platform: `${platform}/${arch}`,
  cpus: os.availableParallelism(),
  totalMemGB: +(os.totalmem() / 1024 ** 3).toFixed(1),
  execPath,
}
console.log(JSON.stringify(info, null, 2))
console.log('inspect 参数：node --inspect examples/lessons/002-setup.mjs')""", "{\n  \"node\": \"20.x.x\",\n  \"v8\": \"11.x.x\",\n  \"uv\": \"1.x.x\",\n  \"platform\": \"darwin/arm64\",\n  \"cpus\": 8,\n  \"totalMemGB\": 16.0,\n  \"execPath\": \"<Node 可执行文件路径>\"\n}\ninspect 参数：node --inspect examples/lessons/002-setup.mjs"),
    cm=("版本固定：两种粒度", [
        ("机器级", "# .nvmrc\n20.18.0\n\n# 使用：nvm use  # 读取当前目录的 .nvmrc", "切换本机默认版本，适合同时维护多个项目。"),
        ("项目级", "{\n  \"engines\": { \"node\": \">=20 <23\" },\n  \"packageManager\": \"npm@10.8.2\"\n}", "声明约束与包管理器版本，CI 与协作者能对齐。"),
    ]),
    t=[("常用启动参数", ["参数", "作用", "适用场景"], [
        ["--watch", "文件变化后自动重启进程", "本地开发迭代"],
        ["--inspect / --inspect-brk", "打开 Inspector，后者在首行暂停", "断点、堆快照、CPU 剖析"],
        ["--env-file=.env", "从文件注入环境变量", "本地配置，避免硬编码"],
        ["--experimental-strip-types", "直接运行带类型注解的 TS（新版本）", "轻量脚本，不引入编译链"],
    ])],
    p="node 启动时先创建 V8 Isolate 与 Context，再把 process、Buffer、定时器等宿主对象注入全局，最后加载入口模块。所谓「版本差异」，一部分来自 V8 的 ECMAScript 支持进度，一部分来自 Node 标准库本身的增删。因此 engines 只是约定，真正可复现要靠锁文件与容器镜像。",
    pf=[
        ("npm install 全局包装完，项目仍报找不到模块", "全局包不在项目解析路径里", "用本地 devDependencies 与 npx，不要依赖全局安装"),
        ("本地能跑、CI 报错", "Node 版本或锁文件不一致", "固定 .nvmrc / engines，CI 用 npm ci 而不是 npm install"),
        ("--inspect 连不上", "只监听了 127.0.0.1 或容器端口未映射", "容器内用 --inspect=0.0.0.0:9229 并映射端口"),
    ],
    q=[
        ("为什么生产项目优先选 LTS？", ["LTS 版本性能一定更高", "LTS 有更长的维护窗口与更稳定的 ABI/生态兼容", "LTS 不允许使用 ESM", "LTS 不需要锁文件"], 1,
         "LTS 的价值在可预期的维护周期与生态兼容，不是性能或语法限制。"),
        ("项目里同时有 .nvmrc 和 engines，各自解决什么？", ["两者完全相同", ".nvmrc 给版本管理器切换本机版本，engines 向协作者/CI 声明约束", "engines 会自动安装 Node", ".nvmrc 只影响 npm"], 1,
         "engines 默认只是警告（可用 engine-strict 变强制），不会替你安装运行时。"),
    ],
    pr=("node --watch app.mjs 修改文件后会发生什么？", ["热替换内存里的模块", "重启整个进程", "只重新编译改动的函数", "没有任何变化"], 1,
        "重启整个进程", "--watch 是进程级重启，模块状态不会保留；这点和前端 HMR 不同，写长连接服务时要特别注意。"),
    f=("console.log(process.___.node) // 读取 Node 版本", ["versions"], "process 上有一个汇总各依赖版本的对象。",
       "process.versions 同时含 node、v8、uv、openssl 等，排查兼容性问题时比只看 process.version 更有用。"),
    e=[
        ("基础：给项目加版本约束", "新建 .nvmrc 与 package.json 的 engines 字段，说明两者分别在哪一步生效。", ["用 node -v 验证", "engines 可用 npm 的 engine-strict 配置"], "echo '20.18.0' > .nvmrc", ".nvmrc 影响本机版本管理器；engines 影响安装时的兼容性提示与 CI 校验。"),
        ("进阶：用 Inspector 观察调用栈", "在示例代码里设一个断点，查看 process 对象是在哪一层注入的，并截一张调用栈。", ["node --inspect-brk", "Chrome 打开 chrome://inspect"], "// 在 DevTools 的 Sources 面板打断点\nconsole.log(process.versions.node)", "调用栈会经过模块加载与 C++ 绑定的边界，能直观看到宿主对象先于用户代码存在。"),
    ],
    c4=["偶数版本 10 月进 LTS，生产选 LTS 而不是 Current", ".nvmrc 管本机切换，engines 管项目声明，锁文件管依赖可复现", "--watch 是进程级重启，不保留模块状态", "--inspect 走 Inspector 协议，断点/堆快照/CPU 剖析都从这里进"],
    tm=("LTS", "Long-Term Support：偶数主版本进入长期维护窗口，持续获得安全与缺陷修复，适合生产环境。"),
    ck=["本机与项目的 Node 版本都能被明确固定", "能用 --inspect 连上调试器并读到调用栈", "知道 --watch 重启会清空内存状态"],
    sm="环境配好之后，教程里所有示例都默认跑在 Node 20+ 的 ESM 下。下一步我们不再看工具，而是跟着一条命令走进 Node 内部。",
)

C[3] = dict(
    o="执行 node app.mjs 时，终端上只多了一行输出，中间却发生了解析参数、创建 Isolate、注入全局、解析模块图、编译执行、进入事件循环、等待句柄清空这一长串动作。把这条链路走一遍，你后面看到「模块循环引用」「顶层 await」「进程不退出」都不会再觉得是玄学。",
    l="同一个文件，有时瞬间结束，有时一直挂着；有时顶层 await 能直接写，有时报语法错误。这些差异都发生在「启动到执行」这一段，而不是你的业务代码里。",
    s=[
        ("从 CLI 到 Isolate", "入口先解析 node 参数与环境变量，创建 V8 Isolate（一个独立的堆与执行上下文），再建 Context 并注入 process、Buffer、全局定时器等宿主对象。此时还没有任何用户模块被加载。"),
        ("模块图、执行与循环", "ESM 会先做解析与实例化，建立模块记录与绑定关系，再按深度优先求值；CommonJS 则是边 require 边执行并缓存。用户代码跑完后，Node 进入 libuv 事件循环；只要还有引用中的句柄或请求，进程就不会退出。"),
    ],
    c=("用一次启动把阶段打点", r"""import { getHeapStatistics } from 'node:v8'

console.log('[1] 用户模块开始求值')
const heapMB = +(getHeapStatistics().total_heap_size / 1024 ** 2).toFixed(1)
console.log('[2] V8 堆已分配约', heapMB, 'MB')

const t = setTimeout(() => console.log('[4] 定时器回调'), 10)
Promise.resolve().then(() => console.log('[3] 微任务先于定时器'))
t.unref()  // 只影响「进程能否被它拖住」，不影响回调本身
console.log('[5] 同步代码结束，准备进入事件循环')

// 留一个仍被引用的定时器，进程才不会在 [4] 触发前退出
setTimeout(() => {}, 30)""", "[1] 用户模块开始求值\n[2] V8 堆已分配约 5.2 MB\n[5] 同步代码结束，准备进入事件循环\n[3] 微任务先于定时器\n[4] 定时器回调"),
    cm=("顶层 await 的两种模块制式", [
        ("ESM", "const data = await fetch('https://example.com')\nconsole.log(data.status)", "ESM 求值阶段允许顶层 await，模块图会等待它完成。"),
        ("CommonJS", "// 顶层 await 不合法\n;(async () => {\n  const data = await fetch(url)\n})()", "CJS 同步执行，需要自己包一层 async 函数。"),
    ]),
    t=[("启动链路的关键节点", ["阶段", "发生什么", "可观察的信号"], [
        ["参数与环境", "读 CLI、NODE_OPTIONS、--env-file", "process.execArgv、process.env"],
        ["Isolate / Context", "创建 V8 堆并注入宿主全局", "getHeapStatistics()、typeof process"],
        ["模块解析与实例化", "建立 ESM 模块记录与绑定", "循环引用时可能读到未初始化的绑定"],
        ["求值", "执行顶层代码，注册回调与句柄", "同步输出最先打印"],
        ["事件循环", "取出就绪事件、微任务、定时器", "微任务先于 timers 阶段"],
        ["退出", "无活跃引用句柄，执行 exit 事件", "process.on('exit') 只能做同步清理"],
    ])],
    p="进程退出不是「代码写完就结束」，而是 libuv 循环发现没有引用中的句柄与请求。监听套接字、未清理的定时器、未关闭的文件句柄都会让它继续活着；unref() 则显式告诉循环「别因为我而不退出」。这也是优雅退出要逐一 close 连接、清定时器的原因。",
    pf=[
        ("顶层 await 报语法错误", "文件被当成 CommonJS（无 type: module 且扩展名是 .js）", "用 .mjs 或 package.json 里 type: module"),
        ("循环引用时拿到 undefined", "ESM 绑定尚未求值完成", "把共享状态抽到第三个模块，或改成函数内延迟读取"),
        ("exit 事件里写异步日志没输出", "exit 回调只允许同步操作", "异步收尾放在 beforeExit / 显式 close 流程里"),
    ],
    q=[
        ("ESM 模块图的求值顺序是？", ["完全并行", "先解析与实例化建立绑定，再按依赖顺序求值", "按文件名字母序", "由事件循环随机决定"], 1,
         "解析/实例化/求值三阶段分离，正是顶层 await 与循环引用语义的来源。"),
        ("下列哪种情况进程仍不会退出？", ["所有句柄都 unref 了", "还有一个引用中的监听套接字", "同步代码已执行完", "只注册了 process.on('exit')"], 1,
         "监听套接字是引用中的活跃句柄；exit 监听器本身不阻止退出。"),
    ],
    pr=("示例中 [3] 与 [4] 谁先打印？", ["[4] 先", "[3] 先", "顺序随机", "都不会打印"], 1,
        "[3] 微任务先于定时器", "同步栈清空后先排空微任务队列，再进入事件循环的 timers 阶段；unref 只影响退出判定，不影响本次执行。"),
    f=("const t = setTimeout(() => {}, 1000)\nt.___() // 让定时器不阻止进程退出", ["unref"], "想保留定时器，但不让它成为进程存活的理由。",
       "unref() 把句柄从活跃引用计数里摘掉；若又需要它兜住进程，可用 ref() 加回来。"),
    e=[
        ("基础：区分 exit 与 beforeExit", "分别注册两个事件，观察触发次数，并说明为什么 exit 里不能 await。", ["beforeExit 在无活跃句柄时触发", "exit 是最后一步"], "process.on('beforeExit', () => console.log('before'))\nprocess.on('exit', () => console.log('exit'))", "beforeExit 仍可安排新的异步工作；exit 回调必须同步完成。"),
        ("进阶：复现 ESM 循环引用", "写两个互相 import 的模块，一个在顶层读另一个的导出，观察 TDZ 报错，再改成函数内读取。", ["注意 const 的暂时性死区", "把读取推迟到调用时"], "// b.mjs: export const value = 1\n// a.mjs: import { value } from './b.mjs'\nconsole.log(value)", "绑定先建立、值后填充；函数内读取时求值已完成，因此能拿到值。"),
    ],
    c4=["启动顺序：参数 → Isolate/Context → 模块图 → 求值 → 事件循环 → 退出", "ESM 三阶段分离（解析/实例化/求值），CJS 边 require 边执行并缓存", "进程退出判据是「没有引用中的活跃句柄」", "exit 事件只能同步清理，异步收尾要提前显式完成"],
    tm=("Isolate", "V8 中相互隔离的虚拟机实例，拥有独立的堆、GC 与执行状态；一个 Node 进程通常只用一个，worker_threads 会各建一个。"),
    ck=["能按顺序复述一次 node 命令的完整启动链路", "能解释顶层 await 与循环引用在不同模块制式下的差别", "能用 unref / close 控制进程是否退出"],
    sm="这一讲给后面所有章节装了一个坐标：任何现象，先定位它发生在启动链路的哪一段。接下来把工具链补齐，然后正式进入语言与运行时。",
)

C[4] = dict(
    o="写教程代码和交付工程代码之间，还隔着一层「门禁」：格式、静态检查、类型、测试、提交前钩子。这一讲不引入新语法，只把本地开发会反复用到的工具串成一条可复用的流水线，并说明每道门禁究竟在防哪一类错误。",
    l="很多人把 ESLint 当成排版工具、把 TypeScript 当成编译工具，结果配置越加越多却没解决实际问题。更有效的思路是：先列出你会犯的错，再决定由哪一层拦住它。",
    s=[
        ("四道门禁各管什么", "格式化管一致性与无意义 diff；linter 管可疑写法与潜在 bug；类型检查管跨模块的契约；测试管行为回归。它们检查的对象不同，不能互相替代，也不该重复配置同一条规则。"),
        ("把门禁固化到提交前", "package.json 的 scripts 是统一入口，pre-commit 钩子或 CI 工作流负责调用。关键是让「本地能跑的那条命令」和「CI 跑的那条命令」完全一样，否则门禁只在一半场景生效。"),
    ],
    c=("一条命令跑完所有检查", r"""import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'

const pkg = JSON.parse(readFileSync(new URL('../../package.json', import.meta.url)))
const steps = ['lint', 'typecheck', 'test']

for (const step of steps) {
  if (!pkg.scripts?.[step]) {
    console.log(`skip  ${step}（未配置脚本）`)
    continue
  }
  console.log(`run   ${step} -> npm run ${step}`)
  // 真实项目里换成：execFileSync('npm', ['run', step], { stdio: 'inherit' })
}
console.log('check complete')""", "skip  lint（未配置脚本）\nskip  typecheck（未配置脚本）\nskip  test（未配置脚本）\ncheck complete"),
    cm=("同一条规则，放在哪一层", [
        ("格式化层", "// .prettierrc\n{ \"singleQuote\": true, \"semi\": false }", "只管排版，不判断语义，适合自动修复。"),
        ("静态检查层", "// eslint.config.js\nexport default [{ rules: { 'no-unused-vars': 'error' } }]", "能发现未使用变量、悬空 Promise 等语义问题。"),
    ]),
    t=[("门禁与它防住的错误", ["门禁", "防什么", "不防什么"], [
        ["格式化", "风格漂移、无意义 diff", "逻辑错误"],
        ["Linter", "未使用变量、危险 API、悬空 Promise", "跨模块类型不匹配"],
        ["类型检查", "接口契约、可空性、拼写错误", "运行时行为与性能"],
        ["单元/集成测试", "行为回归、边界条件", "没写到的分支"],
        ["提交前钩子 / CI", "忘记跑检查、环境不一致", "需求本身写错"],
    ])],
    p="工具链本质上是把「人每次都要记得做的事」变成「不记得也会发生的事」。Node 工程里 scripts 之所以重要，是因为它是唯一被 npm、编辑器插件、CI 共同认识的入口；把命令散落在文档里，等于没有门禁。",
    pf=[
        ("本地通过、CI 失败", "两边命令或 Node 版本不同", "统一 npm ci + 同一个 npm run check，固定 engines"),
        ("格式化与 lint 互相打架", "两套规则都管同一处排版", "让 linter 关闭格式类规则，格式化只由 Prettier 负责"),
        ("钩子太慢被同事跳过", "提交前跑了全量 E2E", "pre-commit 只跑快速检查，重测试留给 CI"),
    ],
    q=[
        ("把 no-unused-vars 交给格式化工具合适吗？", ["合适，所有工具都能做", "不合适，它需要语义分析，属于 linter", "只能交给 TypeScript", "只能交给 CI"], 1,
         "格式化只看文本排版；识别「变量是否被引用」需要作用域分析。"),
        ("让门禁真正生效的关键是？", ["装尽可能多的插件", "本地与 CI 执行同一条命令", "把规则写成文档", "只在大版本发布前跑"], 1,
         "命令统一后，编辑器、钩子、CI 三处行为才一致。"),
    ],
    pr=("npm scripts 里叫 check 的命令，CI 里直接 npm run check 有什么好处？", ["没有任何好处", "保证本地与 CI 执行同一套检查", "会自动修复代码", "会跳过 TypeScript"], 1,
        "保证本地与 CI 执行同一套检查", "scripts 是共同入口；把命令写进脚本，避免 CI 里复制粘贴出一版逐渐漂移的命令。"),
    f=('// package.json\n"scripts": { "___": "npm run lint && npm run test" }', ["check"], "给这条聚合命令起一个所有工具都认识的名字。",
       "常见命名是 check / verify / ci；关键是本地、钩子、CI 都调用同一个名字。"),
    e=[
        ("基础：补齐 scripts", "给项目加上 lint、typecheck、test、check 四条脚本，并说明 check 为什么放最后。", ["用 && 串联", "保证失败即停止"], "\"check\": \"npm run lint && npm run typecheck && npm run test\"", "&& 保证前一步失败就不继续，也保证 CI 与本地顺序一致。"),
        ("进阶：区分快检查与慢检查", "设计 pre-commit 与 CI 两条命令，说明哪些检查该放哪边，并给出理由。", ["提交前应在数秒内结束", "E2E / 压测放 CI"], "\"precommit\": \"npm run lint && npm run typecheck\"", "提交前钩子只做快速反馈；耗时且依赖外部环境的测试放在 CI 的独立阶段。"),
    ],
    c4=["格式化、lint、类型、测试检查的对象不同，不能互相替代", "npm scripts 是编辑器/钩子/CI 共同认识的唯一入口", "本地与 CI 必须执行同一条命令", "提交前只跑快检查，重测试留给 CI"],
    tm=("门禁", "在代码进入仓库或发布前自动执行的一组检查，目标是让错误在成本最低的环节被发现。"),
    ck=["项目里有一条聚合检查命令", "该命令在本地与 CI 完全一致", "能说清每道门禁各防哪类错误"],
    sm="工具链到这里就够了：后面每一讲都可以把注意力放在知识本身，而不是反复收拾环境。下一讲把十五个阶段的关系摊开。",
)

C[5] = dict(
    o="132 讲不是 132 个孤立知识点，而是一条有前置依赖的链。这一讲把十五个阶段为什么这样排讲清楚：哪几段是地基、哪几段是分水岭、哪几段可以按需跳读，以及三种基础的人分别该从哪一讲切入。",
    l="最常见的失败模式不是某讲太难，而是跳过了一段看似「暂时用不上」的前置，到后面遇到问题时不知道该回哪里补。提前看清依赖，比事后盲查高效得多。",
    s=[
        ("四段式递进", "L0–L2 建立语言与运行时直觉；L3–L6 拆异步、流、V8 与并发，这是分水岭；L7–L12 把能力变成可交付的工程与线上系统；L13–L14 回到源码与架构，用贯穿项目收束。每一段的输出正好是下一段的输入。"),
        ("三条选路", "零基础按顺序读；有前端经验的人从 L2 切入、按需回补 L1；已经写服务的人用能力自评定位，直接进 L5 / L10 / L11 / L12。跳读时务必看每讲顶部标注的前置，避免「能跑但不理解」。"),
    ],
    c=("把课程地图打印成一张表", r"""const stages = [
  ['L0-L2', '导学 / 语言 / 运行时', '能解释一次请求经过了哪些层'],
  ['L3-L6', '异步 / 流 / V8 / 并发', '能判断什么会阻塞事件循环'],
  ['L7-L12', '工程化到高可用', '能交付并运维一个服务'],
  ['L13-L14', '源码 / 架构 / 贯穿实战', '能解释取舍并做技术选型'],
]

for (const [range, topic, exit] of stages) {
  console.log(`${range.padEnd(7)} ${topic.padEnd(22)} -> ${exit}`)
}
console.log('跳读入口：/practice/interview 做能力自评')""", "L0-L2   导学 / 语言 / 运行时       -> 能解释一次请求经过了哪些层\nL3-L6   异步 / 流 / V8 / 并发      -> 能判断什么会阻塞事件循环\nL7-L12  工程化到高可用             -> 能交付并运维一个服务\nL13-L14 源码 / 架构 / 贯穿实战    -> 能解释取舍并做技术选型\n跳读入口：/practice/interview 做能力自评"),
    t=[("选路建议", ["你的起点", "建议入口", "需要回补"], [
        ["完全没写过服务端", "第 001 讲顺序读", "L1 语言地基不要跳"],
        ["熟悉前端 JS", "L2 第 016 讲", "闭包、this、迭代协议按需回 L1"],
        ["已在写 Node 服务", "能力自评后按短板切入", "事件循环与内存机制建议补一遍"],
        ["只查具体问题", "速查表 / 全文搜索", "遇到概念断层再回主线"],
    ])],
    p="教程的排布依据是「认知负担」而不是「API 清单顺序」：先让学习者能对，再让能快；先单进程，再并发；先本地能跑，再线上可观测。这样每引入一个新机制，都能挂到前一阶段已经建立的心智模型上，而不是凭空多记一个名词。",
    pf=[
        ("从框架章节直接开始", "缺运行时与异步前置，中间件、错误边界都会靠猜", "至少补 L2 与 L3 的核心讲次"),
        ("把综合讲当目录看", "综合讲是验收点，不是索引", "先读对应阶段的小节再来做综合项目"),
        ("跳读时不看前置标注", "「能跑」但解释不了失败原因", "每讲顶部的 StageHeader 列了前置与目标"),
    ],
    q=[
        ("本站把事件循环放在哪个位置，为什么？", ["最后一章，作为拓展", "L3，作为语言与工程之间的分水岭", "L0 导学里一次讲完", "不单独讲"], 1,
         "它解释了绝大多数异步与稳定性现象，必须在讲工程化之前建立。"),
        ("已经在写 Node 服务的人最合理的进入方式是？", ["从第 001 讲一字不落读完", "用能力自评定位短板后按阶段切入", "只看源码章节", "只做最后的贯穿项目"], 1,
         "有经验者应把时间投在缺口上，并按需回补前置。"),
    ],
    pr=("如果把 L7 工程化提前到 L3 之前，最可能出现什么问题？", ["没有任何影响", "配置与测试都见过，但解释不了异步失败与阻塞", "构建会失败", "TypeScript 无法安装"], 1,
        "配置与测试都见过，但解释不了异步失败与阻塞", "顺序的价值在于每个新机制都有可挂载的心智模型；跳过机制层，工程实践会退化成抄配置。"),
    f=("教程按「认知负担」排布：先能对，再能___；先单进程，再并发。", ["快"], "与「能对」相对的是速度层面的追求。",
       "先正确性后性能，是避免过早优化的具体做法：没有可验证的正确行为，性能数字没有意义。"),
    e=[
        ("基础：给自己选一条路线", "写出你的起点、入口讲次、需要回补的三个前置，并说明为什么。", ["参考选路表", "看每讲的前置标注"], "// 例：前端背景 -> L2 第 016 讲，回补闭包与迭代协议", "路线要落到具体讲次，而不是笼统的「先学基础」。"),
        ("进阶：找出两个阶段的依赖边", "从 L3 到 L8 里挑两处，说明前一阶段的哪个输出是后一阶段的必需输入。", ["例如背压 → 上传限流", "例如事件循环 → 优雅退出"], "// 例：L4 的背压 -> L8 的 multipart 上传不会打爆内存", "能说清依赖边，就说明地图已经建立，而不是只记住了目录。"),
    ],
    c4=["十五个阶段按四段递进：直觉 → 机制 → 工程 → 架构", "L3–L6 是分水岭，解释绝大多数异步与稳定性现象", "跳读前先看每讲顶部的前置与出口能力", "能说清阶段之间的依赖边，才算建立了地图"],
    tm=("前置依赖", "某讲默认读者已经具备的知识；跳读时缺的不是代码，而是解释失败原因所需的心智模型。"),
    ck=["能说出四段递进各自的出口能力", "为自己选定了入口与回补清单", "能举出至少两条阶段间的依赖边"],
    sm="地图摊开之后，导学阶段就结束了。下面进入 JavaScript 语言地基：先把异步、闭包、原型这些 Node 天天依赖的语义夯实。",
)

C[6] = dict(
    o="写 Node 时你会同时碰到三套东西：ECMAScript 规定的语法与内置对象、宿主环境注入的 API、以及 V8 内部的编译与优化策略。这一讲把三者拆开，因为后面很多「为什么这样写更快」「为什么这个 API 在浏览器里没有」都要靠这条分界线回答。",
    l="同样一行 const x = 1，在规范里是词法声明，在 V8 里可能被优化成常量，在 Node 里还牵涉模块作用域。混着谈会让人以为「JS 就是解释器逐行读」，从而误解闭包、提升与性能。",
    s=[
        ("规范、宿主与引擎", "ECMAScript 只规定语言行为；WHATWG / Node 各自提供宿主 API（浏览器给 DOM，Node 给 fs/http）；V8 负责把源码变成可执行代码并管理堆。规范允许实现有不同的优化路径，只要可观察行为一致。"),
        ("从源码到字节码", "V8 先解析成 AST，Ignition 生成字节码并收集反馈，热点函数再由 TurboFan 优化为机器码；若类型反馈失效会去优化回退。所以 JS 不是「逐行解释」，也不是传统意义上的静态编译。"),
    ],
    c=("区分语言内置与宿主注入", r"""import inspector from 'node:inspector'

console.log('语言内置:', typeof Object, typeof Promise, typeof Array.from)
console.log('Node 注入:', typeof process, typeof Buffer, typeof setImmediate)
console.log('浏览器没有 node: 前缀模块:', typeof globalThis.document)

const src = 'function add(a, b) { return a + b }'
console.log('这段源码由 V8 解析并编译，长度', src.length)
console.log('Inspector 可用，可做 CPU/堆采样:', typeof inspector.Session === 'function')""", "语言内置: function function function\nNode 注入: object function function\n浏览器没有 node: 前缀模块: undefined\n这段源码由 V8 解析并编译，长度 36\nInspector 可用，可做 CPU/堆采样: true"),
    cm=("同一个能力的两处来源", [
        ("规范定义", "Promise.resolve(1).then(console.log)", "任何符合 ECMAScript 的引擎都必须提供。"),
        ("宿主提供", "import fs from 'node:fs'\nawait fs.promises.readFile('a.txt', 'utf8')", "只有 Node 提供，浏览器里没有这个模块。"),
    ]),
    t=[("三层职责对照", ["层", "定义什么", "典型例子"], [
        ["ECMAScript", "语法、类型、内置对象、执行语义", "Promise、Proxy、迭代协议"],
        ["宿主（Node / 浏览器）", "可被 JS 调用的宿主能力", "node:fs、process、DOM、fetch"],
        ["引擎（V8）", "编译、执行、内存与优化策略", "Ignition、TurboFan、GC、隐藏类"],
    ])],
    p="规范只约束「可观察行为」，不约束实现。这让 V8 可以做隐藏类、内联缓存、逃逸分析等激进优化，只要观测结果不变。副作用是：那些依赖对象形状稳定的优化，可能因为你中途 delete 属性或改变类型而失效——这是 L5 会展开的性能主线。",
    pf=[
        ("把 fetch 说成「Node 发明的 API」", "fetch 来自 Web 标准，Node 18+ 才内置实现", "区分标准来源与运行时实现"),
        ("以为 JS 逐行解释所以没有编译期", "V8 有解析、字节码与 JIT 优化阶段", "读性能问题时用 --trace-opt / 火焰图"),
        ("用 Node 特有全局写通用库", "代码在浏览器或边缘运行时直接崩", "只依赖规范能力，或按条件导出适配层"),
    ],
    q=[
        ("Promise 属于哪一层？", ["宿主 API", "ECMAScript 语言内置", "V8 私有实现", "Node 标准库"], 1,
         "Promise 由规范定义，任何合规引擎都提供；Node 只是也实现了它。"),
        ("V8 的 TurboFan 主要做什么？", ["解析 HTTP 报文", "把热点函数优化成机器码", "管理文件描述符", "实现 npm 依赖解析"], 1,
         "Ignition 生成字节码并收集反馈，TurboFan 负责热点优化，反馈失效时去优化。"),
    ],
    pr=("在浏览器里执行 import fs from 'node:fs' 会怎样？", ["正常拿到 fs 模块", "解析失败：没有该模块", "自动降级为空对象", "由 V8 提供 polyfill"], 1,
        "解析失败：没有该模块", "模块解析属于宿主职责；node: 前缀是 Node 特有的内置模块命名空间。"),
    f=("V8 先由 ___ 生成字节码，热点函数再交给 TurboFan 优化。", ["Ignition"], "这是 V8 的解释器/字节码生成组件。",
       "Ignition 同时收集类型反馈，供 TurboFan 做推测优化；反馈不成立就 deopt 回字节码。"),
    e=[
        ("基础：给 API 分类", "把 Promise、fetch、process、Buffer、Proxy 分成「语言 / 宿主 / 引擎」三类，并写出判断依据。", ["看它是否属于 ECMAScript 规范", "看是否需要模块导入"], "console.log(typeof Promise, typeof process, typeof Buffer)", "判断依据是「规范是否要求」，而不是「用起来像不像内置」。"),
        ("进阶：观察一次去优化", "写一个先传数字再传字符串的热点函数，用 --trace-deopt 观察反馈失效。", ["node --trace-deopt 文件名", "保持函数被调用足够多次"], "function f(x) { return x + 1 }\nfor (let i = 0; i < 1e5; i++) f(i)\nf('a')", "参数类型变化让基于反馈的优化假设失效，V8 会丢弃优化代码回到字节码。"),
    ],
    c4=["ECMAScript 定语义、宿主定 API、V8 定编译与内存策略", "V8 走 AST → Ignition 字节码 → TurboFan 热点优化，反馈失效会去优化", "可观察行为由规范约束，实现方式由引擎自由选择", "跨运行时代码只依赖规范能力，宿主能力要做适配"],
    tm=("JIT", "Just-In-Time：运行时根据收集到的类型反馈把热点字节码编译成机器码，假设失效时回退。"),
    ck=["能把手边的 API 归到语言/宿主/引擎三层", "能复述 V8 的编译流水线", "知道哪些写法会让优化假设失效"],
    sm="这条分界线会在后面反复用到。接下来从最容易被误解、又最影响 Node 内存与异步行为的闭包开始。",
)

C[7] = dict(
    o="闭包常常被一句「函数能记住外层变量」带过，但真正在服务里出问题时，需要知道它记住的到底是什么：是变量环境的引用，不是值的快照；是一整条作用域链，不是单独一个变量。这一讲把这两点讲透，顺带解释内存泄漏与循环里绑定错乱的根因。",
    l="一个请求处理器里随手把整个 req 对象塞进回调，几分钟后内存涨了一截；或者 for (var i...) 里注册十个回调，全部打印 10。这两个现象都来自同一个机制，只是表现不同。",
    s=[
        ("词法环境与变量环境", "每次函数执行都会创建词法环境，内部函数持有对它的引用。只要内部函数还可达，外层环境就不能回收——它保留的是绑定，所以后续赋值会被看到，而不是创建时的快照。"),
        ("作用域链与回收边界", "查找变量沿作用域链逐层向外；闭包让链上的环境对象保持可达。V8 会尽量只捕获实际用到的变量，但捕获一个巨大的对象（如 req、整个缓存）依然会把整块数据留在堆里。"),
    ],
    c=("闭包持有的是绑定，不是快照", r"""function makeCounter() {
  let n = 0
  return () => ++n
}
const count = makeCounter()
console.log(count(), count(), count())

function captureLoop() {
  const fns = []
  for (var i = 0; i < 3; i++) fns.push(() => i)
  for (let j = 0; j < 3; j++) fns.push(() => j)
  return fns.map(f => f()).join(',')
}
console.log(captureLoop())

function hold(name) {
  const big = new Array(1000).fill(name)
  return () => big.length
}
console.log(hold('req').call(null))""", "1 2 3\n3,3,3,0,1,2\n1000"),
    cm=("两种循环绑定", [
        ("var：共享一个绑定", "for (var i = 0; i < 3; i++)\n  setTimeout(() => console.log(i), 0)\n// 3 3 3", "var 是函数作用域，三个回调指向同一个 i。"),
        ("let：每次迭代新建绑定", "for (let i = 0; i < 3; i++)\n  setTimeout(() => console.log(i), 0)\n// 0 1 2", "块级作用域为每轮迭代创建独立环境。"),
    ]),
    t=[("闭包相关现象对照", ["现象", "机制", "修正"], [
        ["循环里全部打印最后一个值", "var 共享函数作用域绑定", "改用 let 或传参固化"],
        ["内存不回落", "闭包让大对象保持可达", "只捕获需要的字段，用完置 null"],
        ["稍后读到的值变了", "闭包持有绑定而非快照", "需要快照时显式拷贝值"],
        ["模块级缓存无限增长", "顶层环境长期可达", "加容量上限或 WeakMap"],
    ])],
    p="词法环境在编译期就确定了结构，运行期填值；内部函数的 [[Environment]] 指向创建它的环境。GC 判定的是可达性而不是「有没有被调用过」，所以只要闭包还在监听器数组、定时器或模块缓存里，它引用的整条链就都不会被回收。",
    pf=[
        ("把整个 req 塞进回调", "闭包让请求体与头部持续可达", "只保留 traceId / userId 等必要字段"),
        ("用 var 注册异步回调", "共享同一个函数作用域绑定", "let 或立即执行函数固化当前值"),
        ("以为把外层变量置空就释放了", "闭包仍持有环境引用", "同时注销监听器/定时器，解除对闭包的引用"),
    ],
    q=[
        ("闭包捕获的是？", ["变量值的拷贝", "变量绑定所在的词法环境", "函数调用栈的副本", "全局对象的快照"], 1,
         "因此后续赋值会被闭包看到，这是「输出 3」与「稍后值变了」的共同原因。"),
        ("下列哪项最容易造成常驻内存增长？", ["闭包只捕获一个数字", "监听器数组里保存了捕获大对象的闭包且从不移除", "使用 let 声明循环变量", "函数返回后立即被回收"], 1,
         "可达性决定回收；监听器数组是常见的隐式长期引用。"),
    ],
    pr=("fns.map(f => f()).join(',') 的输出是？", ["0,1,2,0,1,2", "3,3,3,0,1,2", "3,3,3,3,3,3", "0,1,2,3,3,3"], 1,
        "3,3,3,0,1,2", "前三个回调共享 var i 的同一个绑定；后三个各持有 let j 在当轮迭代创建的独立绑定。"),
    f=("for (___ i = 0; i < 3; i++) setTimeout(() => console.log(i), 0) // 输出 0 1 2", ["let"], "需要每轮迭代一个独立绑定。",
       "let 在 for 循环里会为每次迭代创建新的词法环境，回调因此各自捕获不同的绑定。"),
    e=[
        ("基础：修复循环绑定", "把示例里的 var 版本改成输出 0 1 2，写出两种方式并说明差异。", ["let 是语言级方案", "IIFE / 传参是显式固化"], "for (let i = 0; i < 3; i++) setTimeout(() => console.log(i), 0)", "let 让语言帮你建环境；IIFE 则在每次迭代手动复制一份值。"),
        ("进阶：定位一次闭包泄漏", "写一个注册监听器、捕获大数组、忘记注销的小服务，说明堆快照里该沿哪条引用链回追。", ["EventEmitter 会保存监听器", "看 retaining path"], "const em = new EventEmitter()\nconst big = new Array(1e5).fill(0)\nem.on('tick', () => big.length)", "从 big 沿 retaining path 会看到监听器数组 → 闭包环境 → big；注销监听器后链断开。"),
    ],
    c4=["闭包持有词法环境的引用，不是创建时值的快照", "var 共享函数作用域绑定，let 为每轮迭代新建绑定", "泄漏的根因是可达性：闭包让整条作用域链保持存活", "只捕获必要字段、及时注销监听器，是服务端里最实用的两条纪律"],
    tm=("词法环境", "编译期确定结构、运行期填入绑定的作用域记录；内部函数通过 [[Environment]] 引用它。"),
    ck=["能解释循环里 var 与 let 的输出差异", "能说出闭包导致泄漏的完整引用链", "会主动缩小闭包捕获范围"],
    sm="闭包是后面 AsyncLocalStorage、中间件上下文与内存泄漏排查的共同基础。下一讲解决另一个高频困惑：this 到底由谁决定。",
)

C[8] = dict(
    o="this 的规则其实只有四条，难的是它不看函数「定义在哪」，只看「怎么被调用」。原型链同样如此：属性查找是一条运行时的链，class 只是给这条链套了一层语法糖。把这两件事拆开，框架里那些 bind、箭头函数和 ctx 封装就不再神秘。",
    l="把对象方法传给回调函数就丢了 this；在 class 方法里写箭头函数又「意外地」正常。这不是引擎随机，而是绑定规则与词法 this 的区别。",
    s=[
        ("四种绑定与箭头函数", "默认绑定、隐式绑定、显式绑定（call/apply/bind）、new 绑定按优先级生效；箭头函数没有自己的 this，沿词法作用域向外找。严格模式下默认绑定是 undefined 而不是全局对象，ESM 默认就是严格模式。"),
        ("原型链与 class", "属性读取先查自身，再沿 [[Prototype]] 逐层向上；写入通常落在自身，除非遇到 setter。class 的方法定义在原型上且不可枚举，字段初始化才落在实例上。 super 依赖 [[HomeObject]]，不是简单的语法替换。"),
    ],
    c=("把绑定规则一次跑完", r"""const obj = {
  name: 'obj',
  show() { return this?.name },
  arrow: () => this?.name,
}
const detached = obj.show

console.log('隐式:', obj.show())
console.log('默认:', detached())
console.log('显式:', obj.show.call({ name: 'bound' }))

function Person(name) { this.name = name }
Person.prototype.say = function () { return this.name }
console.log('new:', new Person('ada').say())
console.log('原型:', Object.getPrototypeOf(new Person('x')) === Person.prototype)
console.log('箭头词法:', obj.arrow())""", "隐式: obj\n默认: undefined\n显式: bound\nnew: ada\n原型: true\n箭头词法: undefined"),
    cm=("同一段逻辑，两种 this 写法", [
        ("普通方法", "const handler = {\n  id: 1,\n  run() { setTimeout(function () {\n    console.log(this?.id) // undefined\n  }, 0) }\n}", "回调是默认绑定，丢失了外层 this。"),
        ("箭头函数", "const handler = {\n  id: 1,\n  run() { setTimeout(() => {\n    console.log(this.id) // 1\n  }, 0) }\n}", "箭头函数沿词法作用域取到 run 的 this。"),
    ]),
    t=[("绑定规则优先级", ["调用形式", "this 指向", "备注"], [
        ["new F()", "新建实例", "优先级最高"],
        ["call/apply/bind", "显式指定的对象", "bind 返回的函数不能再被 call 改写"],
        ["obj.f()", "obj", "隐式绑定，赋值后立即丢失"],
        ["f()", "严格模式 undefined / 否则全局", "ESM 默认严格模式"],
        ["箭头函数", "词法外层的 this", "不受以上四条影响"],
    ])],
    p="每个函数内部有 [[ThisMode]]：箭头函数是 lexical，普通函数是 global/strict。原型链查找发生在 [[Get]] 内部方法里，会一路走到 null；这也是为什么在原型上放可变对象会被所有实例共享——写入看似在实例，实际读到的是原型上同一个引用。",
    pf=[
        ("把方法当回调传出去后报错", "隐式绑定丢失，严格模式下 this 为 undefined", "用箭头函数包裹或提前 bind"),
        ("实例之间共享了数组状态", "可变对象放在原型上，被所有实例共享", "在构造函数/字段初始化里为每实例创建"),
        ("以为 class 有独立的一套继承", "class 仍基于原型链，只是语法与不可枚举方法", "用 getPrototypeOf / 属性描述符验证"),
    ],
    q=[
        ("ESM 里直接调用一个普通函数，this 是？", ["全局对象", "undefined", "模块对象", "调用者对象"], 1,
         "ESM 默认严格模式，默认绑定为 undefined。"),
        ("class 的方法实际放在哪里？", ["每个实例各一份", "原型上且不可枚举", "全局对象上", "模块闭包里"], 1,
         "方法定义在原型上，字段初始化才落在实例。"),
    ],
    pr=("obj.arrow() 的输出是？", ["obj", "undefined", "报错", "global"], 1,
        "undefined", "箭头函数在对象字面量里定义，词法外层是模块顶层；ESM 顶层的 this 是 undefined，可选链让它返回 undefined 而不是抛错。"),
    f=("const bound = obj.show.___({ name: 'fixed' })\nconsole.log(bound())", ["bind"], "需要永久固定 this，而不是调用一次。",
       "bind 返回的新函数内部记录绑定值，后续再 call 也无法改写；apply/call 只作用于当次调用。"),
    e=[
        ("基础：修复丢失的 this", "把示例里的 detached 改成能打印 obj，给出 bind 与箭头函数两种写法。", ["注意 bind 返回新函数", "箭头函数取词法 this"], "const ok = obj.show.bind(obj)\nconsole.log(ok())", "两种方案适用场景不同：bind 适合传给第三方回调，箭头适合在同一作用域内定义。"),
        ("进阶：验证原型共享陷阱", "写一个把数组放在原型上的构造函数，创建两个实例并互相影响，再修正为每实例独立。", ["用 push 观察共享", "把初始化移入构造函数"], "function T() {}\nT.prototype.items = []\nconst a = new T(), b = new T()\na.items.push(1)\nconsole.log(b.items.length) // 1", "items 的引用在原型上，两个实例读到同一个数组对象。"),
    ],
    c4=["this 由调用形式决定，不由定义位置决定；箭头函数走词法 this", "绑定优先级：new > 显式 > 隐式 > 默认", "ESM 默认严格模式，默认绑定为 undefined", "class 是原型链的语法糖，方法在原型上，可变状态不要放原型"],
    tm=("[[Prototype]]", "对象内部指向另一个对象的链接，属性查找在自身未命中时沿这条链向上，直到 null。"),
    ck=["能判断任意调用点的 this", "能解释 class 与原型链的关系", "知道原型上放可变对象的后果"],
    sm="this 和原型是框架设计里最常被打包装的两处语义：Koa 的 ctx、Nest 的依赖注入都要回到这里。下一讲处理类型与隐式转换。",
)

C[9] = dict(
    o="动态类型不等于「没有类型」，强类型也不等于「不能转换」。Node 服务里最常见的线上事故之一，就是请求参数以字符串进来，被 ==、+、真值判断悄悄转换后走了另一条分支。这一讲把转换规则与真值表整理成能预判的形式。",
    l="if (req.query.count) 在 count='0' 时是什么结果？'5' + 1 和 '5' - 1 又分别是什么？如果只能靠试，说明规则还没建立。",
    s=[
        ("七种原始类型与装箱", "Undefined、Null、Boolean、Number、String、Symbol、BigInt 是原始值；访问属性时引擎临时装箱成包装对象，调用结束即丢弃。typeof null === 'object' 是历史遗留，判断数组用 Array.isArray 而不是 typeof。"),
        ("转换发生在哪几处", "ToPrimitive 由运算符或上下文触发：+ 有字符串参与就走拼接，- * / 走 ToNumber；== 会做类型转换而 === 不会；if、&&、||、! 走 ToBoolean。对象转换由 valueOf / Symbol.toPrimitive / toString 决定优先级。"),
    ],
    c=("把高频转换一次打印清楚", r"""const cases = [
  ["'5' + 1", '5' + 1], ["'5' - 1", '5' - 1], ["'5' == 5", '5' == 5],
  ['null == undefined', null == undefined], ['[] == false', [] == false],
  ["Boolean('0')", Boolean('0')], ["Number('')", Number('')],
  ["typeof null", typeof null], ["typeof BigInt(1)", typeof BigInt(1)],
]
for (const [expr, value] of cases) console.log(expr, '=>', value)

const req = { query: { count: '0' } }
console.log('if (count):', req.query.count ? '进入分支' : '跳过')
console.log('显式转换:', Number(req.query.count) === 0 ? '进入分支' : '跳过')""", "'5' + 1 => 51\n'5' - 1 => 4\n'5' == 5 => true\nnull == undefined => true\n[] == false => true\nBoolean('0') => true\nNumber('') => 0\ntypeof null => object\ntypeof BigInt(1) => bigint\nif (count): 进入分支\n显式转换: 进入分支"),
    cm=("边界校验的两种写法", [
        ("依赖隐式转换", "if (req.query.count) doSomething(req.query.count)", "字符串 '0' 是真值，'  ' 也是真值，分支会误入。"),
        ("先校验再转换", "const n = Number(req.query.count)\nif (Number.isFinite(n) && n >= 0) doSomething(n)", "明确类型与取值范围，行为可预判。"),
    ]),
    t=[("真值表速查", ["值", "Boolean()", "常见误判"], [
        ["0 / -0 / 0n / NaN", "false", "以为所有数字都是真值"],
        ["'' / \"\"", "false", "忘记空字符串"],
        ["'0' / 'false' / ' '", "true", "把查询参数当数字真值用"],
        ["[] / {} / function", "true", "以为空容器是假值"],
        ["null / undefined", "false", "用 == 与 0 混淆"],
    ])],
    p="抽象相等比较的算法规定了类型不同时如何双向转换，结果常常反直觉（[] == false 为真）。工程上统一用 === 并不是教条，而是把「是否允许转换」这个决策从引擎手里拿回来，显式写在代码里；边界数据再用 zod 之类的校验层集中处理。",
    pf=[
        ("用 if (query.flag) 判断字符串开关", "'false' 与 '0' 都是真值", "先解析成布尔，再判断"),
        ("用 typeof 判断数组或 null", "二者都返回 object", "Array.isArray / 直接 === null"),
        ("把 BigInt 与 Number 混算", "混算会抛 TypeError，且 == 可能绕过", "统一类型后再运算，序列化时单独处理"),
    ],
    q=[
        ("'5' + 1 与 '5' - 1 的结果分别是？", ["6 和 4", "'51' 和 4", "'51' 和 '4'", "都是 6"], 1,
         "+ 遇到字符串走拼接，- 只做数值转换。"),
        ("为什么工程里统一用 ===？", ["性能更好", "避免引擎替你决定类型转换", "=== 会做更严格的装箱", "== 已被废弃"], 1,
         "核心是把转换决策显式化，而不是依赖抽象相等算法。"),
    ],
    pr=("Boolean('0') 的结果是？", ["false", "true", "undefined", "报错"], 1,
        "true", "只有空字符串是假值；非空字符串哪怕内容是 '0' 也是真值，这是查询参数最常见的坑。"),
    f=("const n = ___(req.query.count)\nif (Number.isFinite(n)) use(n)", ["Number"], "把边界上的字符串显式转成数值。",
       "Number 会返回 NaN 表示失败，配合 Number.isFinite 可同时挡住空串、Infinity 与非法输入。"),
    e=[
        ("基础：写出真值表", "用代码验证 0、'0'、[]、null、NaN 五种值的 Boolean 结果，并各举一个生产里的误判场景。", ["用 Boolean() 或 !!", "结合查询参数思考"], "for (const v of [0, '0', [], null, NaN]) console.log(Boolean(v))", "重点记住非空字符串与空对象都是真值。"),
        ("进阶：堵住查询参数分支", "给 /api/items?count=0 写一段校验，要求 count 必须是非负整数，并说明为什么 if (count) 不行。", ["先 Number 再 Number.isInteger", "注意空串会被转成 0"], "const n = Number(raw)\nif (!Number.isInteger(n) || n < 0) throw new Error('bad count')", "空串 Number('') 得 0，若业务不允许空值，要在转换前先检查原始字符串。"),
    ],
    c4=["+ 有字符串参与就拼接，- * / 走数值转换", "非空字符串（含 '0'、'false'）都是真值，空数组/对象也是真值", "统一用 ===，把类型转换决策显式写在代码里", "边界数据先校验再转换，Number.isFinite 能挡住 NaN 与 Infinity"],
    tm=("装箱", "访问原始值的属性时，引擎临时创建对应的包装对象；调用结束后丢弃，因此给原始值挂属性不会保留。"),
    ck=["能预判常见运算符与真值判断的结果", "边界校验不再依赖隐式转换", "知道 typeof 的局限与 BigInt 的混算限制"],
    sm="类型是边界防护的第一层，后面 zod 与 DTO 会把它系统化。下一讲看对象本身：描述符、Proxy 与 Reflect。",
)

C[10] = dict(
    o="对象在 JS 里不是一张随意的哈希表：每个属性都带描述符，读取与写入会经过 [[Get]] / [[Set]] 内部方法，Proxy 则可以在这层插一脚。理解描述符后，冻结、不可枚举、只读配置、以及 ORM/校验库的元编程写法都会变得直白。",
    l="为什么 Object.keys 看不到 class 的方法？为什么 Object.freeze 之后某些属性还是能改？为什么用 Proxy 包装后性能会掉？答案都在属性描述符与内部方法的调用路径上。",
    s=[
        ("数据描述符与访问器描述符", "每个属性有 configurable、enumerable，以及 value/writable 或 get/set 二选一。defineProperty 默认把所有布尔位设为 false，这解释了「为什么新加的属性没出现在枚举里」。freeze 实际是把 writable 与 configurable 关掉，且只对自有属性生效。"),
        ("Proxy 与 Reflect 的分工", "Proxy 拦截 13 种内部方法（get/set/has/ownKeys 等），Reflect 提供对应的默认行为。陷阱函数里用 Reflect 转发可以保持 receiver 正确；但每次属性访问都多一层调用，热路径上要谨慎使用。"),
    ],
    c=("用描述符解释三个常见现象", r"""const target = { name: 'node' }
Object.defineProperty(target, 'hidden', { value: 42, enumerable: false })

console.log('keys:', Object.keys(target))
console.log('hidden:', target.hidden)
console.log('descriptor:', Object.getOwnPropertyDescriptor(target, 'hidden'))

const frozen = Object.freeze({ nested: { n: 1 } })
frozen.nested.n = 2
console.log('浅冻结仍可改:', frozen.nested.n)

const traced = new Proxy(target, {
  get(t, key, receiver) {
    if (key === 'name') return Reflect.get(t, key, receiver).toUpperCase()
    return Reflect.get(t, key, receiver)
  },
})
console.log('proxy:', traced.name)""", "keys: [ 'name' ]\nhidden: 42\ndescriptor: { value: 42, writable: false, enumerable: false, configurable: false }\n浅冻结仍可改: 2\nproxy: NODE"),
    cm=("元编程的两种粒度", [
        ("defineProperty", "Object.defineProperty(o, 'id', {\n  value: 1, enumerable: false, writable: false\n})", "改单个属性的描述符，开销一次性。"),
        ("Proxy", "new Proxy(o, { get(t, k) { return Reflect.get(t, k) } })", "拦截所有属性访问，灵活但有持续调用成本。"),
    ]),
    t=[("描述符字段", ["字段", "作用", "默认值"], [
        ["configurable", "能否删除/改描述符", "defineProperty 时 false"],
        ["enumerable", "是否出现在 for...in / Object.keys", "defineProperty 时 false"],
        ["writable", "能否通过赋值修改", "defineProperty 时 false"],
        ["get / set", "读写时调用访问器", "与 value/writable 互斥"],
    ])],
    p="属性查找不是简单的 map 查询：[[Get]] 会先找自有属性，未命中沿原型链，找到访问器就调用 getter，并传入最初的 receiver。Proxy 的 get 陷阱若不把 receiver 传给 Reflect，访问器里的 this 会指向错误对象，这是很多「响应式对象」实现的隐蔽 bug。",
    pf=[
        ("freeze 之后嵌套对象仍被修改", "freeze 是浅层，只处理自有属性", "递归冻结或用不可变数据结构"),
        ("defineProperty 加的属性枚举不到", "布尔描述符默认是 false", "显式写 enumerable: true / configurable: true"),
        ("Proxy 里 this 绑错", "get 陷阱漏传 receiver", "用 Reflect.get(t, key, receiver) 转发"),
    ],
    q=[
        ("Object.defineProperty 省略 enumerable 时，属性会出现在 Object.keys 里吗？", ["会", "不会，默认 false", "取决于严格模式", "只有在原型上才会"], 1,
         "defineProperty 的三个布尔位默认都是 false，与对象字面量的默认行为不同。"),
        ("Proxy 的 get 陷阱里为什么推荐用 Reflect.get(t, k, receiver)？", ["性能更好", "保持 receiver 正确，访问器里的 this 才不会错", "Reflect 会自动深拷贝", "Proxy 要求必须这样写"], 1,
         "漏传 receiver 会让 getter 的 this 指向 proxy 之外的对象。"),
    ],
    pr=("Object.freeze({ nested: { n: 1 } }) 后修改 nested.n 会？", ["抛 TypeError", "静默失败", "成功修改为 2", "只在严格模式成功"], 2,
        "成功修改为 2", "freeze 只冻结自有属性，nested 引用的对象本身没有被冻结；要深冻结需递归处理。"),
    f=("const p = new Proxy(t, { get(t, k, r) { return ___.get(t, k, r) } })", ["Reflect"], "转发默认行为时保持 receiver。",
       "Reflect 的静态方法与 Proxy 陷阱一一对应，用来执行对象原本的内部方法语义。"),
    e=[
        ("基础：控制枚举与只读", "定义一个不可枚举、不可写、可配置的 id 属性，验证 Object.keys 与赋值行为。", ["显式写全三个布尔位", "用 getOwnPropertyDescriptor 复核"], "Object.defineProperty(o, 'id', { value: 1, enumerable: false, writable: false, configurable: true })", "配置类元数据常见做法：不参与枚举，也不允许业务代码覆盖。"),
        ("进阶：写一个深冻结", "实现 deepFreeze，处理对象、数组与循环引用，并说明为什么生产里更倾向不可变数据。", ["用 WeakSet 防循环", "递归前先冻结自身"], "function deepFreeze(o, seen = new WeakSet()) {\n  if (!o || typeof o !== 'object' || seen.has(o)) return o\n  seen.add(o); Object.freeze(o)\n  for (const v of Object.values(o)) deepFreeze(v, seen)\n  return o\n}", "深冻结成本高且只防意外写入，不解决「新版本数据」的问题；不可变结构在更新语义上更清晰。"),
    ],
    c4=["属性描述符决定可枚举、可写、可配置，defineProperty 默认全 false", "freeze 是浅层且只处理自有属性", "Proxy 拦截内部方法，Reflect 执行默认行为", "get 陷阱务必透传 receiver，否则访问器 this 会错"],
    tm=("[[Get]]", "读取属性时被调用的内部方法：查自有属性、沿原型链、处理访问器，并把最初的 receiver 传下去。"),
    ck=["能通过描述符解释冻结与枚举行为", "能写出正确的 Proxy 转发", "知道热路径上 Proxy 的成本来源"],
    sm="描述符与 Proxy 是后面装饰器、ORM 与校验库的底层。语言地基到这里过半，下一讲进入迭代协议与生成器。",
)
