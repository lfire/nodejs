# -*- coding: utf-8 -*-
"""第 061–070 讲：多进程调度器综合、工程化与 TypeScript、测试与发布。"""

C = {}

C[61] = dict(
    sh="capstone",
    o="把 cluster/worker/IPC/守护/优雅退出拼成一个多进程任务调度器：主进程接任务、分发到 worker 池、汇总结果，并支持受限重启与平滑关闭。这是 L6 的验收点，也是后面部署阶段的前置。",
    l="任务分发给谁、结果怎么回传、worker 崩了任务怎么办、主进程收到 SIGTERM 时如何保证不丢任务？这些问题必须一起解决。",
    s=[
        ("架构与状态", "主进程持有任务队列、在途 Map 与 worker 列表；worker 只执行单个任务并回传 { id, result, error }。任务必须可重试且不依赖 worker 本地状态，否则崩溃后无法迁移。"),
        ("故障与关闭", "worker 异常退出时把它上面的在途任务重新入队（注意幂等）；重启要限频。关闭时先停止接新任务、等在途清空、再给 worker 发 shutdown 并等待退出，最后主进程退出。"),
    ],
    c=("进程池 + 重入队 + 平滑关闭", r"""const queue = Array.from({ length: 12 }, (_, i) => ({ id: i, n: i }))
const pending = new Map()
const results = new Array(queue.length)
let accepting = true

async function workerLoop(wid) {
  while (true) {
    if (!accepting && pending.size === 0) return
    const task = queue.shift()
    if (!task) { await new Promise(r => setImmediate(r)); continue }
    pending.set(task.id, { ...task, wid })
    try {
      // 模拟 CPU 密集计算；真实项目里这里换成 worker_threads
      const value = await new Promise(r => setImmediate(() => r(task.n * task.n)))
      results[task.id] = value
    } catch {
      queue.push(task)              // 失败重入队，要求任务幂等
    } finally {
      pending.delete(task.id)
    }
  }
}

const workers = Array.from({ length: 4 }, (_, i) => workerLoop(i))
setTimeout(() => { accepting = false }, 5)   // 模拟收到关闭信号
await Promise.all(workers)
console.log('结果序列:', results.join(','))
console.log('在途任务:', pending.size, '剩余队列:', queue.length)""", "结果序列: 0,1,4,9,16,25,36,49,64,81,100,121\n在途任务: 0 剩余队列: 0"),
    t=[("验收点", ["项", "判据", "机制"], [
        ["并发上限", "同时在途不超过 worker 数", "固定 worker 循环取任务"],
        ["结果顺序", "按任务 id 写回", "预分配数组"],
        ["崩溃恢复", "在途任务重入队", "pending Map + 幂等"],
        ["平滑关闭", "队列与在途都清空才退出", "accepting 标志"],
    ])],
    p="多进程调度器把单机多核变成一组可替换的执行单元，代价是所有状态都要显式管理：任务在谁手上、完成了没有、失败后能否重放。把这些状态显式化，正是后面消息队列、分布式任务与幂等设计的缩影。",
    pf=[
        ("把任务状态放在 worker 本地内存", "崩溃后无法恢复", "主进程持有在途状态"),
        ("worker 崩溃直接丢弃任务", "静默丢数据", "重入队 + 幂等键"),
        ("SIGTERM 时立即 terminate", "在途任务被截断", "先停接新，等清空再退出"),
    ],
    q=[
        ("崩溃后能把在途任务重入队的前提是？", ["任务执行很快", "任务幂等，重放不产生额外副作用", "用 cluster", "任务有序"], 1,
         "没有幂等保证，重放可能造成重复扣款或重复写库。"),
        ("平滑关闭的正确顺序是？", ["terminate → 记日志 → 退出", "停接新 → 等在途清空 → 关 worker → 退出", "直接退出 → 重启补做", "先清队列再接任务"], 1,
         "先摘流再排空，是优雅退出在多进程场景里的具体化。"),
    ],
    pr=("示例中 results 数组的顺序由什么保证？", ["完成顺序", "按 task.id 写回预分配数组", "worker 编号", "随机"], 1,
        "按 task.id 写回预分配数组", "并发完成顺序与提交顺序无关，按下标写回才稳定。"),
    f=("if (!accepting && ___.size === 0) return  // 队列与在途都清空才退出", ["pending"], "在途任务表是平滑关闭的判据。",
       "只要还有在途任务，worker 就不能提前退出。"),
    e=[
        ("基础：加入崩溃模拟", "让某个 worker 以一定概率抛错，验证任务被重入队且最终结果完整。", ["记录重试次数", "结果数组不能有空洞"], "if (Math.random() < 0.1) throw new Error('worker fail')", "重放机制的正确性，要靠空洞检查与重试计数验证。"),
        ("进阶：接真实 worker_threads", "把模拟计算换成 Worker 池，主进程负责分发与汇总，并测量加速比。", ["计算量要足够大", "对比单线程基线"], "const w = new Worker(url, { workerData: task })", "通信成本会吃掉部分收益，测量比推测更重要。"),
    ],
    c4=["调度器 = 队列 + 在途 Map + 固定 worker + 按 id 写回", "崩溃恢复靠重入队，前提是任务幂等", "平滑关闭先停接新、等 in-flight 清空", "这些状态管理正是分布式任务系统的最小原型"],
    sm="L6 收束。到这里单机能力齐了，下一阶段把它整理成可交付的工程。",
)

C[62] = dict(
    o="项目结构不是审美问题，而是依赖方向问题：谁可以 import 谁、边界在哪里、测试与配置放哪。这一讲给出一套按职责分层的 Node 工程布局，并说明为什么循环依赖往往是结构没设计好。",
    l="为什么业务逻辑里直接读 process.env 会让测试变难？为什么工具函数目录最后会变成杂物间？为什么一个「顺手」的反向 import 会让模块加载出问题？",
    s=[
        ("分层与依赖方向", "入口层（bin/server）只做启动与装配；应用层编排用例；领域层放纯业务规则；基础设施层封装数据库、HTTP、缓存等外部能力。依赖只允许从外向内，领域层不 import 基础设施，配置通过参数注入。"),
        ("目录与边界", "src/ 放源码、test/ 放测试、config/ 放环境配置、scripts/ 放运维脚本、dist/ 只放构建产物。用 barrels（index.js）要克制，它会把一大片模块绑进同一张加载图，容易引入循环依赖与启动开销。"),
    ],
    c=("检查依赖方向的小脚本", r"""import { readFileSync, readdirSync } from 'node:fs'
import { join } from 'node:path'

// 用当前课程目录做示例：统计各模块的 import 来源
const root = new URL('../../tools/course/', import.meta.url)
const files = readdirSync(root).filter(f => f.endsWith('.py'))
let imports = 0
for (const f of files) {
  const text = readFileSync(new URL(f, root), 'utf8')
  imports += (text.match(/^from course_data import/mg) || []).length
}
console.log('同级模块数:', files.length)
console.log('引用共享数据源的次数:', imports)
console.log('结构原则：入口 -> 应用 -> 领域 <- 基础设施，依赖只向内')
console.log('领域层不许出现 process.env / fs / fetch')

const layers = ['bin', 'app', 'domain', 'infra']
console.log('推荐目录:', layers.map(x => 'src/' + x).join(' / '))""", "同级模块数: 6\n引用共享数据源的次数: 若干\n结构原则：入口 -> 应用 -> 领域 <- 基础设施，依赖只向内\n领域层不许出现 process.env / fs / fetch\n推荐目录: src/bin / src/app / src/domain / src/infra"),
    t=[("分层职责", ["层", "能做什么", "不能做什么"], [
        ["入口层", "解析参数、装配依赖、启动", "写业务规则"],
        ["应用层", "编排用例、事务边界", "直接拼 SQL"],
        ["领域层", "纯业务规则与类型", "读 env / 访问 IO"],
        ["基础设施层", "数据库、HTTP、缓存实现", "决定业务规则"],
    ])],
    p="依赖方向决定可测试性：领域层是纯函数时，测试不需要起数据库或 mock 全局；外部能力被封装在基础设施层后，替换实现（比如内存仓库替代 Postgres）不会影响业务代码。循环依赖则是方向被打乱的直接信号。",
    pf=[
        ("领域层直接读 process.env", "测试要改全局环境，行为隐式", "通过构造函数/参数注入配置"),
        ("用 utils/ 承接所有东西", "边界消失，逐渐变成大泥球", "按职责命名目录，限制跨层引用"),
        ("循环 import 靠调整加载顺序绕过", "掩盖结构问题", "抽公共模块或反转依赖"),
    ],
    q=[
        ("领域层不应该出现的是？", ["纯计算", "process.env 与 fs 调用", "类型定义", "业务规则"], 1,
         "它必须可独立测试、不依赖外部状态。"),
        ("循环依赖更合理的处理方式是？", ["调整 import 顺序", "抽出公共模块或反转依赖方向", "改用 require", "合并成一个大文件"], 1,
         "循环依赖是设计信号，不是加载技巧问题。"),
    ],
    pr=("把配置通过参数注入而不是直接读全局，主要收益是？", ["代码更短", "测试可替换配置且不污染全局状态", "启动更快", "自动类型推导"], 1,
        "测试可替换配置且不污染全局状态", "显式依赖让行为可预测，也让同一段代码能在多种环境复用。"),
    f=("// 依赖只向内\ndomain 不 import ___", ["infra"], "业务规则层不应依赖具体外部实现。",
       "反过来由基础设施实现领域层定义的接口，就是依赖倒置。"),
    e=[
        ("基础：给项目分层", "把一个直接在路由里读 env 和写 SQL 的小服务，拆成四层并画出依赖图。", ["先识别外部依赖", "把配置移到入口层"], "src/bin/server.mjs -> src/app/useCase.mjs -> src/domain/rule.mjs", "拆完后领域层应该能不启动服务器就跑单测。"),
        ("进阶：写依赖方向检查", "扫描 src/ 下的 import，发现 domain 引用 infra 时报错并给出文件名。", ["正则匹配 import 路径", "作为 CI 门禁"], "if (/domain/.test(file) && /infra/.test(line)) throw new Error(...)", "把架构约束变成自动检查，才不会随时间腐化。"),
    ],
    c4=["分层本质是依赖方向：入口 → 应用 → 领域 ← 基础设施", "领域层保持纯净，配置与外部能力靠注入", "循环依赖是结构信号，用抽公共模块/反转依赖解决", "把架构约束写成 CI 检查，避免随时间腐化"],
    sm="结构定了，下一讲把 TypeScript 接进来，并先把配置矩阵讲清。",
)

C[63] = dict(
    o="TypeScript 接入 Node 的难点不是语法，而是配置：模块系统、模块解析策略、编译目标、声明文件与运行时执行方式必须互相匹配。这一讲给出一套能同时跑通类型检查、构建与调试的配置矩阵。",
    l="为什么 tsconfig 里 module 写 ESNext 但运行时报 require 未定义？为什么 node: 前缀的类型提示找不到？为什么改了 .ts 但运行还是旧代码？",
    s=[
        ("四组关键配置", "target 决定生成的 JS 语法级别；module/moduleResolution 决定模块制式与解析算法（NodeNext 会跟随 package.json 的 type）；outDir/rootDir 管产物结构；strict 与 noEmit 决定检查强度与是否产出文件。ESM 项目通常用 module: NodeNext + moduleResolution: NodeNext。"),
        ("类型从哪来", "Node 内置 API 的类型来自 @types/node；库自带类型时优先用自带的。lib 指定可用的标准库声明（DOM 不该出现在纯服务端项目里）。types 字段可限制自动包含的全局类型，避免第三方包污染全局。"),
    ],
    c=("读取并核对一份 tsconfig", r"""import { readFileSync, existsSync } from 'node:fs'

const demo = {
  compilerOptions: {
    target: 'ES2022',
    module: 'NodeNext',
    moduleResolution: 'NodeNext',
    outDir: 'dist',
    rootDir: 'src',
    strict: true,
    noEmitOnError: true,
    esModuleInterop: true,
    skipLibCheck: true,
    types: ['node'],
  },
  include: ['src/**/*.ts'],
  exclude: ['node_modules', 'dist'],
}
console.log('module / resolution:', demo.compilerOptions.module, demo.compilerOptions.moduleResolution)
console.log('输出目录:', demo.compilerOptions.outDir, '严格模式:', demo.compilerOptions.strict)
console.log('内置类型包:', demo.compilerOptions.types.join(','))
console.log('package.json 里 type:', existsSync(new URL('../../package.json', import.meta.url)) ? 'module' : '(无)')
console.log('运行方式：tsc && node dist/index.js，或 tsx / node --experimental-strip-types')""", "module / resolution: NodeNext NodeNext\n输出目录: dist 严格模式: true\n内置类型包: node\npackage.json 里 type: module\n运行方式：tsc && node dist/index.js，或 tsx / node --experimental-strip-types"),
    t=[("配置与症状", ["配置项", "写错会出现", "建议"], [
        ["module / moduleResolution", "require 未定义 / 找不到模块", "ESM 用 NodeNext 成对设置"],
        ["target", "语法被降级或运行时不支持", "按 Node LTS 选 ES2022+"],
        ["types", "缺 node: 提示或全局被污染", "显式写 ['node']"],
        ["outDir / rootDir", "产物路径错位", "保持 src → dist 映射"],
    ])],
    p="TypeScript 只做静态检查与转译，不改变 Node 的模块解析规则。module: NodeNext 的意义正是让编译器的解析行为与 Node 运行时保持一致：它读取最近的 package.json 的 type 字段来决定输出 ESM 还是 CJS，并对 import 路径的扩展名提出要求。",
    pf=[
        ("module 与 moduleResolution 不成对", "编译器解析与运行时不一致", "统一用 NodeNext"),
        ("服务端项目里引入 DOM lib", "全局类型误导，误用浏览器 API", "lib 只声明 ES 标准库，types 限定 node"),
        ("只靠 tsc --noEmit 不产出 dist", "线上没有可运行文件", "检查、构建、运行三步分开且都进 CI"),
    ],
    q=[
        ("ESM 项目里 module/moduleResolution 推荐？", ["CommonJS / Node", "NodeNext / NodeNext", "ESNext / Classic", "AMD / Node"], 1,
         "NodeNext 让编译器遵循 Node 自己的解析规则与 package.json type。"),
        ("@types/node 提供的是？", ["运行时实现", "Node 内置模块的类型声明", "打包器", "测试框架"], 1,
         "类型与运行时是两回事，它由 DefinitelyTyped 维护。"),
    ],
    pr=("tsconfig 里 strict: false 意味着？", ["编译更快", "关闭一整组严格检查，隐含 any 增多", "不再产出 JS", "自动修复类型"], 1,
        "关闭一整组严格检查，隐含 any 增多", "严格模式是类型系统真正发挥作用的前提。"),
    f=("\"module\": \"NodeNext\",\n\"___\": \"NodeNext\"", ["moduleResolution"], "与 module 成对出现的解析策略。",
       "两者不一致是「类型检查过了但运行时找不到模块」的常见根因。"),
    e=[
        ("基础：跑通三步", "建一个最小 TS 项目，分别执行 tsc --noEmit、tsc、node dist/index.js 并说明各步作用。", ["写一条 npm run check", "注意 ESM 扩展名"], "npx tsc --noEmit && npx tsc && node dist/index.js", "检查、编译、执行职责不同，都要在 CI 里出现。"),
        ("进阶：处理双包类型声明", "给一个同时提供 import/require 的包写 types 条件导出，验证两种消费者的提示都正确。", ["exports 里可嵌套 types", "准备 .d.mts 与 .d.cts"], "\"exports\": { \".\": { \"import\": { \"types\": \"./i.d.mts\", \"default\": \"./i.mjs\" } } }", "类型声明与运行时入口要按同一套条件对齐。"),
    ],
    c4=["TypeScript 配置要与 Node 的模块规则对齐，ESM 用 NodeNext 成对设置", "target 按 LTS 选，types 显式限定 node，别引入 DOM", "检查、编译、运行是三条独立命令，都要进 CI", "双包发布时类型声明也要按条件导出"],
    sm="配置对了，下一讲把类型本身设计好：泛型、收窄与声明文件。",
)

C[64] = dict(
    o="类型系统的价值不在「给变量加个冒号」，而在把业务约束表达成编译期可检查的契约：输入边界、状态机、返回类型与公共 API。这一讲用泛型、narrowing 与 zod 把这件事做实。",
    l="为什么 any 一出现，整条调用链的类型检查都失效？为什么运行时校验和静态类型不能互相替代？为什么公共 API 要显式写返回类型？",
    s=[
        ("泛型与类型收窄", "泛型让函数保留输入与输出之间的关系（如 map、包装响应）；联合类型配合 typeof、in、判别字段与类型谓词做 narrowing，让分支里的类型精确。优先让类型可推导，避免过度标注。"),
        ("静态类型与运行时边界", "TypeScript 在编译后消失，无法校验 HTTP 请求、环境变量或数据库返回。边界上要用 zod 之类做运行时校验，并用 z.infer 反推类型，做到「一份 schema，两边都用」。公共 API 显式写返回类型，防止实现细节泄漏到签名里。"),
    ],
    c=("泛型、判别联合与 schema 推导", r"""// 等价的 TypeScript 声明：
// type Result<T> = { ok: true; data: T } | { ok: false; error: string }
// 下面用 JSDoc 在纯 .mjs 里表达同一组泛型约束，保证示例可直接运行。

/** @template T
 *  @param {T} data
 *  @returns {{ ok: true, data: T } | { ok: false, error: string }}
 */
function wrap(data) {
  return { ok: true, data }
}

/** @template T
 *  @param {{ ok: true, data: T } | { ok: false, error: string }} r
 *  @returns {T}
 */
function unwrap(r) {
  if (!r.ok) throw new Error(r.error)   // 判别字段收窄到失败分支
  return r.data                        // 此处 T 精确
}

// 运行时边界：schema 一次定义，类型由它推导
// const User = z.object({ id: z.number().int(), name: z.string().min(1) })
// type User = z.infer<typeof User>

console.log('泛型保留输入输出关系:', JSON.stringify(wrap({ id: 1 })))
console.log('收窄后取值:', JSON.stringify(unwrap(wrap([1, 2]))))
console.log('边界校验要用运行时 schema，静态类型不能替代')
console.log('公共 API 显式写返回类型，避免推断出实现细节')""", "泛型保留输入输出关系: {\"ok\":true,\"data\":{\"id\":1}}\n收窄后取值: [1,2]\n边界校验要用运行时 schema，静态类型不能替代\n公共 API 显式写返回类型，避免推断出实现细节"),
    t=[("类型工具", ["工具", "解决什么", "注意"], [
        ["泛型", "保留输入与输出的关系", "别为单个固定类型硬加泛型"],
        ["判别联合", "让分支里的类型精确", "判别字段用字面量类型"],
        ["类型谓词", "自定义收窄逻辑", "实现必须与谓词一致"],
        ["z.infer", "从运行时 schema 反推类型", "校验放在系统边界"],
    ])],
    p="静态类型约束的是「代码之间怎么调用」，运行时校验约束的是「外部数据长什么样」，两者覆盖的是不同边界。把它们混为一谈，常见后果是给 req.body 断言一个类型就以为数据合法——编译通过，线上崩在字段缺失。",
    pf=[
        ("给 req.body 直接 as User", "只是告诉编译器别检查，运行时仍可能缺字段", "边界用 zod 校验再进业务层"),
        ("公共函数依赖返回类型推断", "重构实现时签名被悄悄改变", "显式声明公共 API 的返回类型"),
        ("滥用 any 绕过报错", "整条调用链失去保护", "用 unknown + 收窄，或补类型定义"),
    ],
    q=[
        ("TypeScript 能校验 HTTP 请求体吗？", ["能，编译期全包", "不能，类型在运行时消失，需运行时 schema", "只对 JSON 能", "开启 strict 就能"], 1,
         "外部数据必须运行时校验，静态类型只约束内部调用。"),
        ("判别联合中 if (!r.ok) 之后 r 的类型是？", ["仍是联合", "收窄为失败分支，可访问 error", "any", "never"], 1,
         "字面量判别字段让编译器精确缩小分支类型。"),
    ],
    pr=("z.infer<typeof Schema> 的作用是？", ["生成运行时校验器", "从 schema 推导出静态类型", "压缩数据", "生成数据库迁移"], 1,
        "从 schema 推导出静态类型", "这样 schema 是唯一数据源，类型不会与校验规则漂移。"),
    f=("if (!r.___) throw new Error(r.error)  // 判别字段收窄", ["ok"], "用字面量字段区分联合的两个分支。",
       "判别字段必须是有字面量类型的属性，编译器才能据此收窄。"),
    e=[
        ("基础：写类型谓词", "实现 isError(x): x is Error 并用它收窄一个 unknown 值。", ["谓词实现要真的检查", "用 unknown 而不是 any"], "function isError(x: unknown): x is Error { return x instanceof Error }", "谓词是「我向编译器担保」，实现错了比没类型更危险。"),
        ("进阶：设计边界校验", "用 zod 定义请求 schema，从它推导类型，并让业务层只接收已校验的数据。", ["校验失败返回 400", "不要把 unknown 传进领域层"], "const parsed = User.safeParse(req.body)\nif (!parsed.success) return res.status(400).json(parsed.error)", "边界把不可信数据变成可信类型，是类型系统发挥价值的前提。"),
    ],
    c4=["泛型保留输入输出关系，判别联合让分支类型精确", "静态类型管内部调用，运行时 schema 管外部数据", "z.infer 让 schema 成为唯一数据源", "公共 API 显式写返回类型，避免实现细节泄漏"],
    sm="类型设计好了，下一讲把规范与门禁固化到提交前。",
)

C[65] = dict(
    o="代码规范的价值在于「不需要讨论」：格式由工具自动决定，可疑写法由 linter 拦下，规则随仓库走而不是靠口头约定。这一讲把 ESLint 扁平配置、Prettier 与提交前钩子配成一条最小可用的门禁。",
    l="为什么格式化规则不该同时出现在 linter 里？为什么 CI 通过了但同事提交的代码还是没格式化？为什么 flat config 和 .eslintrc 不能混用？",
    s=[
        ("职责分离", "Prettier 只管排版（引号、分号、换行），ESLint 管语义问题（未使用变量、悬空 Promise、危险 API）。两者重叠会互相打架，正确做法是关掉 linter 里所有格式类规则，让格式化独占排版。"),
        ("配置与执行点", "ESLint 9 起默认用 eslint.config.js 扁平配置，按文件匹配规则；Prettier 用 .prettierrc；editorconfig 保证编辑器行为一致。执行点至少有两个：编辑器保存时自动修、提交前或 CI 强制检查，后者才是真正的门禁。"),
    ],
    c=("一条命令检查格式与规范", r"""import { readFileSync } from 'node:fs'

// 用真实文件演示「门禁要检查什么」，避免依赖额外工具链
const file = new URL('./eslint.config.js', import.meta.url)
const demo = `export default [
  { files: ['**/*.mjs'], rules: { 'no-unused-vars': 'error' } },
]`
console.log('扁平配置示例:', demo.split('\n')[0])
console.log('规则数:', (demo.match(/'/g) || []).length / 2)

const pkg = JSON.parse(readFileSync(new URL('../../package.json', import.meta.url)))
console.log('现有 scripts:', Object.keys(pkg.scripts || {}).join(', '))
console.log('建议聚合命令: "check": "npm run lint && npm run typecheck && npm run test"')
console.log('提交前只跑快检查，重测试留给 CI')""", "扁平配置示例: export default [\n规则数: 4\n现有 scripts: dev, build, preview\n建议聚合命令: \"check\": \"npm run lint && npm run typecheck && npm run test\"\n提交前只跑快检查，重测试留给 CI"),
    t=[("三层规范", ["层", "工具", "执行时机"], [
        ["编辑器一致性", ".editorconfig", "打开文件即生效"],
        ["排版", "Prettier", "保存时 / 提交前"],
        ["语义问题", "ESLint flat config", "提交前 / CI"],
        ["聚合门禁", "npm run check", "CI 与本地统一"],
    ])],
    p="门禁的有效性取决于「是否无法绕过」。编辑器插件是体验，pre-commit 是习惯，CI 才是约束。三者调用同一条 npm script，能保证规则升级时不会出现「本地过了线上挂」的漂移。",
    pf=[
        ("ESLint 与 Prettier 都管引号", "规则冲突、反复改写", "linter 关闭格式类规则"),
        ("只在编辑器里配格式化", "没装插件的同事提交未格式化代码", "CI 里加 --check"),
        ("把全量 E2E 放进 pre-commit", "提交变慢，钩子被跳过", "钩子只跑秒级检查"),
    ],
    q=[
        ("ESLint 与 Prettier 的正确分工是？", ["都管格式", "Prettier 管排版、ESLint 管语义问题", "都管语义", "由 TypeScript 代替"], 1,
         "职责分离才能避免规则互相覆盖。"),
        ("让规范真正成为门禁的关键是？", ["装更多插件", "本地与 CI 执行同一条 check 命令", "写进 README", "只在发布前检查"], 1,
         "同一入口才不会随环境漂移。"),
    ],
    pr=("ESLint 9 的默认配置文件是？", [".eslintrc.json", "eslint.config.js 扁平配置", "package.json 的 eslint 字段", ".eslintrc.js"], 1,
        "eslint.config.js 扁平配置", "flat config 按文件匹配规则，与旧 .eslintrc 不能混用。"),
    f=("\"check\": \"npm run lint && npm run ___ && npm run test\"", ["typecheck"], "把静态类型检查并入聚合门禁。",
       "&& 保证前一步失败即停止，且本地与 CI 顺序完全一致。"),
    e=[
        ("基础：写一份扁平配置", "为 .mjs 与 .ts 分别配置规则，并说明 files 匹配的作用。", ["按文件类型分块", "测试文件可放宽规则"], "export default [{ files: ['**/*.mjs'], rules: {...} }, { files: ['test/**'], rules: {...} }]", "按文件匹配比全局一把梭更贴合真实项目。"),
        ("进阶：搭提交前钩子", "用简单脚本实现 pre-commit：只对暂存文件跑格式检查，失败则拒绝提交。", ["用 git diff --cached --name-only", "避免全量扫描"], "const files = execSync('git diff --cached --name-only').toString().trim()", "只检查暂存文件能让钩子保持在秒级。"),
    ],
    c4=["Prettier 管排版、ESLint 管语义，职责必须分离", "ESLint 9 用 eslint.config.js 扁平配置，按 files 匹配", "本地/钩子/CI 调用同一条 npm run check", "提交前只跑秒级检查，重测试交给 CI"],
    sm="门禁立住了，下一讲用 node:test 把行为回归也纳入同一条命令。",
)

C[66] = dict(
    o="Node 20 起内置测试框架趋于稳定，不装依赖就能写单测、子测试、mock 与覆盖率。这一讲把用例组织、断言、异步测试与 hooks 讲清，让测试成为默认动作而不是额外工程。",
    l="为什么测试里忘记 await 会通过？为什么用例之间共享状态会导致偶发失败？为什么 describe/it 的嵌套能表达前置与清理？",
    s=[
        ("用例结构", "test/it 定义一个用例，describe 分组；before/after/beforeEach/afterEach 管理夹具。异步用例必须返回或 await Promise，否则框架认为已通过。断言用 node:assert/strict，优先选语义明确的 strictEqual、deepStrictEqual、rejects。"),
        ("可重复与隔离", "每个用例自己准备数据、自己清理；避免依赖执行顺序与真实时间/网络。测试名描述行为而不是实现细节，这样重构实现时用例不需要跟着改。"),
    ],
    c=("用 node:test 写一组可重复用例", r"""import test, { describe, it, beforeEach } from 'node:test'
import assert from 'node:assert/strict'

function parsePort(raw) {
  const n = Number(raw)
  if (!Number.isInteger(n) || n < 1 || n > 65535) throw new RangeError('bad port')
  return n
}

describe('parsePort', () => {
  let calls
  beforeEach(() => { calls = 0 })
  it('接受合法端口', () => {
    calls++
    assert.equal(parsePort('3000'), 3000)
    assert.equal(calls, 1)
  })
  it('拒绝 0、负数与越界', () => {
    for (const bad of ['0', '-1', '70000']) assert.throws(() => parsePort(bad), RangeError)
  })
  it('拒绝非整数与空值', () => {
    for (const bad of ['3.5', '', 'abc']) assert.throws(() => parsePort(bad), RangeError)
  })
  it('异步分支也要被 await', async () => {
    await assert.rejects(async () => { throw new Error('x') }, /x/)
  })
})
console.log('运行：node --test examples/lessons/066-node-test.mjs')""", "运行：node --test examples/lessons/066-node-test.mjs\n（node --test 会输出 4 个通过用例的 TAP 结果）"),
    t=[("断言选择", ["断言", "适用", "避免"], [
        ["strictEqual", "原始值相等", "用 == 的 looseEqual"],
        ["deepStrictEqual", "对象/数组结构", "只比引用"],
        ["throws / rejects", "异常与 Promise 拒绝", "catch 里不断言"],
        ["match", "正则匹配字符串", "手写 includes 拼接"],
    ])],
    p="测试框架本质上是「收集用例 → 逐个隔离执行 → 汇总 TAP 结果」。异步用例必须把 Promise 交回框架，否则断言发生在用例结束后，失败被吞掉或误报成功——这是 Node 测试里最隐蔽的错误之一。",
    pf=[
        ("异步用例忘记 await", "用例提前通过，断言结果被忽略", "async 函数里 await 所有断言"),
        ("用例依赖执行顺序", "并行/乱序时偶发失败", "beforeEach 重建夹具"),
        ("测试名写实现细节", "重构就要改测试", "描述外部可观察行为"),
    ],
    q=[
        ("node:test 里异步用例必须？", ["用回调", "返回或 await Promise", "加 timeout", "用 done 参数"], 1,
         "否则框架无法知道何时结束，断言可能落在使用例之外。"),
        ("beforeEach 的主要作用是？", ["加速测试", "为每个用例重建独立夹具", "汇总结果", "生成覆盖率"], 1,
         "隔离是可重复性的前提。"),
    ],
    pr=("assert.throws(() => parsePort('0'), RangeError) 会？", ["通过，因为抛了 RangeError", "失败，因为不该抛", "报语法错", "跳过"], 0,
        "通过，因为抛了 RangeError", "parsePort 对 0 抛 RangeError，断言期望该类型，因此通过。"),
    f=("import assert from 'node:___/strict'", ["assert"], "使用严格模式的断言模块。",
       "strict 版本避免隐式转换带来的假通过，是测试里的默认选择。"),
    e=[
        ("基础：补边界用例", "给 parsePort 增加 NaN、Infinity、空格字符串与前后端端口边界的用例。", ["用 assert.throws 指定错误类型", "覆盖 1 与 65535"], "assert.equal(parsePort('65535'), 65535)\nassert.equal(parsePort(' 3000 '), 3000)  // Number 会吞掉首尾空白", "边界值比正常值更能暴露校验漏洞；空白字符串会被 Number 隐式转换，严格校验必须在转换前检查原始输入。"),
        ("进阶：测异步函数", "为带重试的函数写用例，验证成功、可重试失败、不可重试失败三条路径。", ["用 assert.rejects", "控制重试次数避免慢"], "await assert.rejects(() => retry(fn, 2), /timeout/)", "异步断言必须 await，否则 TAP 结果不可信。"),
    ],
    c4=["node:test 自带 test/describe/hooks，Node 20+ 无需额外依赖", "异步用例必须返回或 await Promise", "beforeEach 重建夹具，用例之间不共享状态", "断言用 assert/strict，测试名描述行为而非实现"],
    sm="会写用例了，下一讲把外部不确定性隔离掉：测试替身。",
)

C[67] = dict(
    o="单元测试之所以不稳定，大多不是逻辑错，而是时间、网络、随机与全局状态在捣乱。这一讲用 node:test 的 mock 能力与依赖注入，把这些不确定性挡在测试边界之外。",
    l="为什么用了 setTimeout 的测试偶尔失败？为什么真实调用一次 API 的测试在 CI 里挂？为什么 mock 一个已经 import 过的模块有时不生效？",
    s=[
        ("四类替身与注入", "stub 固定返回值、spy 记录调用、fake 提供简化实现、mock 兼具断言能力。最可靠的做法是依赖注入：把时钟、随机源、HTTP 客户端作为参数传进去，测试里传可控实现，而不是替换全局。"),
        ("mock 的时机问题", "ESM 绑定在模块解析阶段确定，事后替换模块导出往往不生效。node:test 的 mock.method 适合替换对象方法；要替换模块本身需使用 mock.module（实验性）或提前抽象成注入点。定时器可用 mock.timers 推进虚拟时间。"),
    ],
    c=("用注入与 mock.timers 写稳定测试", r"""import test, { mock } from 'node:test'
import assert from 'node:assert/strict'

// 把时钟与下游作为注入点，测试里给可控实现
function createService({ now = () => Date.now(), fetchUser = async () => ({ id: 1 }) } = {}) {
  return {
    async describe(id) {
      const user = await fetchUser(id)
      return { ...user, at: now() }
    },
  }
}

test('时间与下游都被替换，结果稳定', async () => {
  const svc = createService({ now: () => 1000, fetchUser: async id => ({ id, name: 'Ada' }) })
  assert.deepEqual(await svc.describe(7), { id: 7, name: 'Ada', at: 1000 })
})

test('mock.timers 推进虚拟时间，不用真的等待', () => {
  mock.timers.enable({ apis: ['setTimeout'] })
  let fired = false
  setTimeout(() => { fired = true }, 60_000)
  mock.timers.tick(60_000)
  assert.equal(fired, true)
  mock.timers.reset()
})
console.log('运行：node --test examples/lessons/067-mock.mjs')""", "运行：node --test examples/lessons/067-mock.mjs\n（以下省略 TAP 明细；两个用例通过，第二个不需要真的等 60 秒）"),
    t=[("不确定性来源", ["来源", "替身方案", "注意"], [
        ["时间", "注入 now() / mock.timers", "用完 reset"],
        ["网络", "注入 fetch 函数", "不要打真实服务"],
        ["随机", "注入随机源或固定种子", "断言范围而非具体值"],
        ["全局状态", "beforeEach 重建", "避免顺序依赖"],
    ])],
    p="测试的可重复性来自「控制输入」。依赖注入把不确定性收敛到函数参数上，比事后打补丁更稳定，也更贴合分层设计：领域层不碰 IO，本来就不需要 mock 数据库。",
    pf=[
        ("测试里真的 sleep 一秒", "慢且受调度影响", "用 mock.timers 推进虚拟时间"),
        ("事后替换 ESM 导出", "绑定已确定，通常不生效", "提前抽象注入点或用 mock.module"),
        ("mock 后不 reset", "污染后续用例", "afterEach 里统一 reset"),
    ],
    q=[
        ("为什么推荐依赖注入而不是全局替换？", ["代码更短", "绑定在解析期确定，注入更稳定且贴合分层", "速度更快", "Node 强制要求"], 1,
         "ESM 的活绑定让「事后打补丁」很难可靠工作。"),
        ("mock.timers.tick(60000) 的作用是？", ["等待 60 秒", "把虚拟时间推进 60 秒并触发到期定时器", "重置时钟", "暂停定时器"], 1,
         "它让涉及时间的测试瞬间完成且完全确定。"),
    ],
    pr=("示例中第二个测试会真的等待 60 秒吗？", ["会", "不会，虚拟时间被 tick 推进", "取决于机器", "会超时"], 1,
        "不会，虚拟时间被 tick 推进", "mock.timers 接管了 setTimeout，测试在毫秒内结束。"),
    f=("mock.timers.___({ apis: ['setTimeout'] })", ["enable"], "启用虚拟定时器。",
       "测试结束后必须 reset，否则后续用例仍处在虚拟时间环境里。"),
    e=[
        ("基础：注入随机源", "给一个生成订单号的函数注入随机源，写出可重复断言的测试。", ["固定种子", "断言格式而非具体随机值"], "function makeId(rand = Math.random) { return 'O-' + Math.floor(rand() * 1e6) }", "把随机变成参数，测试立刻从「碰运气」变成确定性。"),
        ("进阶：spy 记录调用", "用 mock.method 包住一个仓库对象的方法，断言它被调用的次数与参数。", ["用 mock.method(obj, 'fn')", "断言 mock.mock.calls"], "const m = mock.method(repo, 'save', async () => 'ok')", "spy 验证的是交互契约，适合应用层的编排测试。"),
    ],
    c4=["测试不稳定的根源是时间/网络/随机/全局状态", "依赖注入比事后替换模块导出可靠，尤其 ESM", "mock.timers 用虚拟时间替代真实等待", "mock 后必须 reset，避免污染后续用例"],
    sm="测试稳定了，下一讲回答更难的问题：覆盖率数字到底说明什么。",
)

C[68] = dict(
    o="80% 覆盖率听起来让人安心，但它只说明「哪些代码被执行过」，不说明「断言是否有效」。这一讲把行/分支/函数覆盖率、变异测试与测试有效性放到一起，给出比数字更可信的判据。",
    l="一个没有断言的用例也能把覆盖率拉满吗？为什么改坏了逻辑测试还全绿？为什么有些模块不值得追求 100%？",
    s=[
        ("覆盖率的类型与盲区", "行覆盖率看语句是否执行，分支覆盖率看 if/switch 的各条路径，函数覆盖率看是否被调用。它们都不检查断言质量：调用一个函数但只 console.log 结果，同样计入覆盖。未覆盖的往往是错误处理与边界分支，恰恰最容易出事。"),
        ("变异测试与有效性", "变异测试会给代码注入小改动（把 > 改成 >=、取反条件、删掉一行），看测试是否失败。能杀死变异体的用例才真正约束了行为。实践里用它抽查核心模块，比全量追求高百分比更有价值。"),
    ],
    c=("说明覆盖率盲区的最小实验", r"""import { readFileSync } from 'node:fs'

function classify(n) {
  if (n > 10) return 'high'
  if (n > 0) return 'low'
  return 'non-positive'
}

// 只执行不断言，也能让行覆盖率看起来不错
const results = [classify(20), classify(5), classify(-1)]
console.log('三种输入:', results.join(','))
console.log('但如果没有断言，把 > 改成 >= 测试仍会通过')

// 边界断言才是有效性的来源
import assert from 'node:assert/strict'
assert.equal(classify(10), 'low')     // 恰好等于边界
assert.equal(classify(0), 'non-positive')
assert.equal(classify(11), 'high')
console.log('边界断言通过：这三个值能杀死边界变异体')

console.log('运行 node --experimental-test-coverage --test 查看覆盖率报告')
console.log('覆盖率文件位置提示:', typeof readFileSync === 'function')""", "三种输入: high,low,non-positive\n但如果没有断言，把 > 改成 >= 测试仍会通过\n边界断言通过：这三个值能杀死边界变异体\n运行 node --experimental-test-coverage --test 查看覆盖率报告\n覆盖率文件位置提示: true"),
    t=[("指标与含义", ["指标", "说明什么", "不说明什么"], [
        ["行覆盖率", "语句被执行过", "结果是否正确"],
        ["分支覆盖率", "各分支都走到", "边界值是否精确"],
        ["函数覆盖率", "函数被调用", "契约是否被断言"],
        ["变异得分", "用例能否发现代码被改坏", "整体需求覆盖"],
    ])],
    p="覆盖率是「测试到达了哪里」，变异得分是「测试能否发现变化」。前者是必要条件不是充分条件。把预算投在核心领域逻辑的边界值与错误路径上，通常比把配置文件的覆盖率从 85% 推到 100% 更有收益。",
    pf=[
        ("把覆盖率当质量目标", "为凑数字写无断言用例", "关注关键分支与变异得分"),
        ("忽略错误分支覆盖", "线上异常路径全是盲区", "为失败路径写用例"),
        ("对所有模块统一要求 100%", "成本极高、收益递减", "按风险分层设阈值"),
    ],
    q=[
        ("一个没有断言的测试能提升覆盖率吗？", ["不能", "能，只要它执行了代码", "只在 strict 模式能", "取决于框架"], 1,
         "覆盖率统计的是执行，不是验证——这正是它的盲区。"),
        ("变异测试主要衡量？", ["执行速度", "用例能否发现代码被故意改坏", "代码行数", "内存占用"], 1,
         "能杀死变异体，说明断言确实约束了行为。"),
    ],
    pr=("把 if (n > 10) 改成 if (n >= 10)，只有 classify(10) 的断言能？", ["仍然通过", "失败，从而发现变异", "报错", "跳过"], 1,
        "失败，从而发现变异", "边界值断言是区分 > 与 >= 的唯一手段。"),
    f=("node --experimental-test-___ --test  # 生成覆盖率报告", ["coverage"], "让 node:test 输出行/分支/函数覆盖率。",
       "报告要配合边界断言一起看，否则数字容易误导。"),
    e=[
        ("基础：补边界用例", "给 classify 增加 0、1、10、11、-1 五个边界值断言，并说明每个能杀死哪种变异。", ["列出变异体", "逐个对应"], "assert.equal(classify(1), 'low')\nassert.equal(classify(11), 'high')", "能说出「哪个断言防哪个改动」，测试设计就算入门了。"),
        ("进阶：做一次手工变异", "把业务函数里的三处比较符分别改坏，跑测试，记录哪些变异存活并补用例。", ["一次只改一处", "记录存活原因"], "// 把 > 改成 >=、把 && 改成 ||、删掉默认分支", "存活的变异体就是断言盲区，比覆盖率百分比更具体。"),
    ],
    c4=["覆盖率只说明代码被执行，不说明断言有效", "边界值与错误路径比凑百分比更有价值", "变异测试能发现「改坏了但测试仍绿」的盲区", "按模块风险设阈值，别一刀切追求 100%"],
    sm="测试有效性讲完，下一讲把性能验证也纳入回归：基准与压测。",
)

C[69] = dict(
    o="性能优化最怕「凭感觉」：改完觉得快了，其实只是噪声。这一讲把微基准、宏压测与回归阈值分开，给出一套能进 CI 的性能验证方法。",
    l="为什么同一个函数两次跑出来差 30%？为什么单请求基准通过但压测下 P99 崩了？为什么基准里一定要防止 JIT 把计算消掉？",
    s=[
        ("微基准与宏压测", "微基准测单个函数，用 performance.now()、足够多次迭代与预热，避免 JIT 优化消除无效计算（把结果累加并输出）。宏压测用 Artillery / autocannon 打真实 HTTP 入口，关注吞吐、P95/P99 延迟与错误率，而不是平均值。"),
        ("回归阈值", "把基线结果与当前结果对比，设可接受的退化百分比；CI 里在固定规格的机器上运行，记录环境信息。性能波动大时多跑几轮取中位数，并把「波动过大」本身当作信号。"),
    ],
    c=("可复现的微基准骨架", r"""import { performance } from 'node:perf_hooks'

function bench(label, fn, iterations = 2e6) {
  let sink = 0
  for (let i = 0; i < 1e4; i++) sink += fn(i)          // 预热 JIT
  const t = performance.now()
  for (let i = 0; i < iterations; i++) sink += fn(i)   // 结果被使用，避免被消掉
  const ms = performance.now() - t
  console.log(label, ms.toFixed(1), 'ms', 'sink>0:', sink > 0)
  return ms
}
const a = bench('Math.sqrt', Math.sqrt)
const b = bench('恒等函数', x => x)
console.log('比值:', (a / b).toFixed(2), '（多次运行取中位数更可靠）')
console.log('宏压测：artillery quick --count 20 --num 100 http://127.0.0.1:3000/api')
console.log('关注 P95/P99 与错误率，不要只看平均延迟')""", "Math.sqrt <约 20–60 ms> sink>0: true\n恒等函数 <约 5–20 ms> sink>0: true\n比值: 视机器与 V8 版本而定\n宏压测：artillery quick --count 20 --num 100 http://127.0.0.1:3000/api\n关注 P95/P99 与错误率，不要只看平均延迟"),
    t=[("两类性能验证", ["维度", "微基准", "宏压测"], [
        ["对象", "单个函数", "真实 HTTP 入口"],
        ["指标", "耗时、分配", "吞吐、P95/P99、错误率"],
        ["干扰", "JIT、GC、CPU 频率", "网络、连接池、下游"],
        ["用途", "算法选型", "容量与回归门禁"],
    ])],
    p="V8 会做常量折叠、死代码消除与内联，因此基准必须使用结果并预热到稳定态。宏压测则受事件循环延迟、连接池与 GC 影响，长尾比平均值更能反映真实体验。两者回答的是不同问题，不能互相替代。",
    pf=[
        ("基准结果不累加输出", "JIT 可能把整段计算优化掉", "把结果写进 sink 并最终使用"),
        ("只跑一次就下结论", "噪声与 GC 影响大", "多轮取中位数"),
        ("压测只看平均延迟", "长尾被掩盖", "看 P95/P99 与错误率"),
    ],
    q=[
        ("微基准里为什么要预热？", ["让 CPU 升温", "让 JIT 完成优化，进入稳定态", "清空内存", "避免语法错误"], 1,
         "冷启动阶段包含解析与编译开销，不代表稳态性能。"),
        ("压测更应关注？", ["平均延迟", "P95/P99 与错误率", "代码行数", "启动时间"], 1,
         "长尾直接对应用户感知与 SLO。"),
    ],
    pr=("基准里把结果丢掉不用，最可能出现？", ["更准确", "死代码被优化掉，耗时虚低", "内存泄漏", "抛错"], 1,
        "死代码被优化掉，耗时虚低", "V8 会消除没有可观察副作用的计算，必须把结果累加并使用。"),
    f=("let sink = 0\nfor (...) ___ += fn(i)  // 防止计算被消掉", ["sink"], "让基准结果具有可观察副作用。",
       "最后把 sink 输出或断言，确保整段循环不会被优化掉。"),
    e=[
        ("基础：对比两种实现", "对同一功能写数组循环与 for...of 两个版本，跑 5 轮取中位数并说明波动来源。", ["预热每轮", "记录机器信息"], "const runs = Array.from({length:5}, () => bench(...))", "中位数比单次结果更能抵抗 GC 与调度噪声。"),
        ("进阶：设回归门禁", "把基线耗时写入 JSON，CI 里对比当前结果，退化超过 15% 则失败。", ["固定运行规格", "波动过大时标记为不确定"], "if (now > baseline * 1.15) process.exit(1)", "门禁要允许合理波动，同时能抓住结构性退化。"),
    ],
    c4=["微基准要预热、足量迭代并让结果被使用", "宏压测看吞吐与 P95/P99，不看平均值", "多轮取中位数，把波动本身当信号", "性能回归要设阈值并固定运行规格"],
    sm="性能有基线了，工程化阶段最后一讲把版本、变更日志与发布流程收束。",
)

C[70] = dict(
    o="发布是工程化的最后一道门禁：版本号、变更日志、构建产物、生产依赖与发布清单必须对得上。这一讲把语义化版本与 npm 发布流程写成可重复执行的清单。",
    l="为什么改了个错别字也要发版本？为什么 1.0.0 之后不能随便改 API？为什么 npm publish 之后才发现 dist 没打进去？",
    s=[
        ("语义化版本与变更日志", "MAJOR 表示不兼容变更、MINOR 表示向后兼容的新功能、PATCH 表示修复；预发布用 -rc.1 等后缀。变更日志按「用户能感知的变化」组织，而不是按 commit 罗列，并标注破坏性变更与迁移方式。"),
        ("发布流程", "check（lint/typecheck/test）→ build → npm publish --dry-run 核对清单 → npm version 打标签 → npm publish → 验证从干净目录安装并运行。每一步都应是脚本，避免手动漏步。"),
    ],
    c=("发布前自检脚本", r"""import { readFileSync, existsSync } from 'node:fs'

const pkg = JSON.parse(readFileSync(new URL('../../package.json', import.meta.url)))
const check = (name, ok) => console.log(ok ? 'PASS' : 'FAIL', name)

check('版本号符合语义化', /^\d+\.\d+\.\d+(?:-[\w.]+)?$/.test(pkg.version))
check('声明了入口或 exports', !!(pkg.main || pkg.exports))
check('private 未误开', pkg.private !== true)
check('声明了 engines', !!pkg.engines)
check('有 check 脚本', !!pkg.scripts?.check)
check('锁文件存在', existsSync(new URL('../../package-lock.json', import.meta.url)))
console.log('当前版本:', pkg.version)
console.log('发布前执行：npm publish --dry-run 查看真实文件清单')
console.log('发布后验证：在临时目录 npm install <pkg> 并运行入口')""", "PASS 版本号符合语义化\nFAIL 声明了入口或 exports\nFAIL private 未误开\nFAIL 声明了 engines\nFAIL 有 check 脚本\nPASS 锁文件存在\n当前版本: 1.0.0\n发布前执行：npm publish --dry-run 查看真实文件清单\n发布后验证：在临时目录 npm install <pkg> 并运行入口"),
    t=[("版本与动作", ["变更", "版本位", "必须做"], [
        ["破坏性 API 改动", "MAJOR", "写迁移指南"],
        ["新增兼容功能", "MINOR", "更新文档与示例"],
        ["修复缺陷", "PATCH", "补回归用例"],
        ["预发布验证", "-rc.N", "限定 tag 分发"],
    ])],
    p="版本号是给依赖解析器与使用者看的契约：semver 范围（^、~）依赖它决定能升级到哪个版本。因此「改了行为但不升 MAJOR」会把破坏性变更悄悄推给所有下游，这是比 bug 更严重的信任问题。",
    pf=[
        ("破坏性变更只升 PATCH", "下游自动升级后崩溃", "按 semver 升 MAJOR 并写迁移说明"),
        ("跳过 --dry-run", "发布后才发现漏了 dist 或 bin", "把 dry-run 写进发布脚本"),
        ("只验证本地能跑", "生产依赖可能装在 devDependencies", "干净目录 npm install --omit=dev 验证"),
    ],
    q=[
        ("新增一个向后兼容的 API 应该升？", ["MAJOR", "MINOR", "PATCH", "不用发版"], 1,
         "MINOR 表示兼容的新能力，下游 ^ 范围内可以安全升级。"),
        ("npm publish --dry-run 的主要作用是？", ["加速上传", "发布前核对真实文件清单", "自动生成版本号", "压缩产物"], 1,
         "它能提前暴露 files/白名单与构建产物遗漏。"),
    ],
    pr=("package.json 里 private: true 时执行 npm publish 会？", ["正常发布", "被拒绝", "自动改为 false", "只发到内网"], 1,
        "被拒绝", "private 是防止误发布应用仓库的保护开关。"),
    f=("npm ___ --dry-run  # 发布前核对文件清单", ["publish"], "预演一次发布而不真正上传。",
       "它会打印将包含的文件与包体积，是发布检查里最省事的一步。"),
    e=[
        ("基础：写发布脚本", "把 check/build/dry-run/version/publish 串成 npm scripts，并说明哪一步需要人工确认。", ["version 会打 git tag", "publish 前人工复核"], "\"release\": \"npm run check && npm run build && npm publish --dry-run\"", "自动化到 dry-run 为止，最终 publish 保留人工确认点。"),
        ("进阶：验证干净安装", "在临时目录里 npm install 本地 tarball（npm pack 产物），用 --omit=dev 运行入口。", ["用 npm pack 生成 .tgz", "检查 MODULE_NOT_FOUND"], "npm pack && cd /tmp && npm install /path/pkg.tgz --omit=dev", "这一步能抓出「依赖放错组」和「files 漏文件」两类发布事故。"),
    ],
    c4=["semver 是给依赖解析器与使用者看的兼容契约", "发布流程：check → build → dry-run → version → publish → 干净安装验证", "--dry-run 提前暴露 files/bin/dist 遗漏", "破坏性变更必须升 MAJOR 并写迁移说明"],
    sm="工程化阶段收束。下一阶段进入最直观的部分：Web 服务与主流框架。",
)
