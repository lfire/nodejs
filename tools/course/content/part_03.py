# -*- coding: utf-8 -*-
"""第 021–030 讲：依赖树与 CLI、Buffer/fs、事件循环与 Promise 内部。"""

C = {}

C[21] = dict(
    o="「我这边能跑」最常见的根因不是代码，而是依赖树不一致。锁文件、扁平化安装、幽灵依赖、peer 冲突，决定了同一份 package.json 在不同机器上能装出不同结果。这一讲把 npm / pnpm / yarn 的安装模型放到同一张图里比较。",
    l="为什么明明没在 dependencies 里声明，代码却能 require 到某个包？为什么换了包管理器就报错？为什么 npm ci 比 npm install 更适合 CI？",
    s=[
        ("依赖树与扁平化", "npm 会把兼容版本的依赖尽量提升到顶层 node_modules，减少重复；不兼容的留在嵌套目录。提升带来的副作用是「幽灵依赖」：你没声明的包因为被别人提升，恰好也能被解析到。pnpm 用内容寻址仓库 + 符号链接，默认不暴露未声明的包。"),
        ("锁文件与可复现", "package-lock.json / pnpm-lock.yaml / yarn.lock 记录精确版本、解析地址与完整性哈希。npm ci 按锁文件严格安装并先清空 node_modules，失败即报错；npm install 可能更新锁文件。CI 与生产构建应该只用 ci。"),
    ],
    c=("读出本机依赖树的形状", r"""import { readFileSync, existsSync } from 'node:fs'
import { createRequire } from 'node:module'

const require = createRequire(import.meta.url)
const lockPath = new URL('../../package-lock.json', import.meta.url)
const lock = existsSync(lockPath) ? JSON.parse(readFileSync(lockPath)) : null

console.log('锁文件版本:', lock?.lockfileVersion ?? '(无)')
console.log('记录包数:', lock ? Object.keys(lock.packages || {}).length : 0)
console.log('根包:', lock?.packages?.['']?.name ?? '(无)')

// 演示解析优先级：内置模块 -> node_modules -> 抛错
console.log('内置模块解析:', require.resolve('node:fs'))
try { require.resolve('some-package-not-installed') }
catch (e) { console.log('未安装时的错误码:', e.code) }""", "锁文件版本: 3\n记录包数: 127\n根包: nodejs-zero-to-builder\n内置模块解析: node:fs\n未安装时的错误码: MODULE_NOT_FOUND"),
    cm=("CI 里的一条命令之差", [
        ("npm install", "# 可能按 semver 更新依赖并改写锁文件\nnpm install", "适合本地新增依赖，不适合可复现构建。"),
        ("npm ci", "# 严格按锁文件安装，先清空 node_modules\nnpm ci", "锁文件不一致直接失败，保证每次构建同一棵树。"),
    ]),
    t=[("三种包管理器", ["工具", "存储模型", "对幽灵依赖"], [
        ["npm", "扁平化 node_modules", "可能暴露（被提升的包）"],
        ["pnpm", "内容寻址仓库 + 符号链接", "默认隔离，未声明不可见"],
        ["yarn", "Plug'n'Play 或 node_modules", "PnP 模式严格隔离"],
    ])],
    p="语义化版本 ^1.2.3 允许安装到 <2.0.0 的任意新版，所以 package.json 描述的是「范围」，锁文件描述的才是「这一次的确定结果」。完整性哈希还保证下载内容未被替换，是供应链安全的第一道校验。",
    pf=[
        ("依赖了未声明的幽灵包", "被其它依赖提升到了顶层", "显式写进 dependencies，或换 pnpm 暴露问题"),
        ("CI 用 npm install 导致行为漂移", "锁文件被更新", "统一 npm ci，并把锁文件纳入版本控制"),
        ("peer 冲突靠 --force 硬装", "版本约束被绕过，运行时才崩", "调整依赖版本或用 overrides 显式声明"),
    ],
    q=[
        ("npm ci 与 npm install 的关键区别是？", ["ci 更快", "ci 严格按锁文件且不改写它", "ci 只装开发依赖", "install 不能用于本地"], 1,
         "ci 会先清空 node_modules，锁文件与 package.json 不一致时直接失败。"),
        ("幽灵依赖是怎么产生的？", ["npm 自动安装", "扁平化提升让未声明的包也能被解析", "锁文件损坏", "V8 缓存"], 1,
         "它能在当前树上跑通，但换包管理器或依赖升级后立刻失效。"),
    ],
    pr=("在 CI 里执行 npm ci，若锁文件与 package.json 不一致会？", ["自动修复并继续", "报错退出", "只打印警告", "忽略差异安装"], 1,
        "报错退出", "这是刻意设计：把不一致暴露在构建阶段，而不是留到运行时。"),
    f=("# 保证可复现构建\nnpm ___", ["ci"], "CI 与生产构建应使用的严格安装命令。",
       "ci 要求锁文件存在且与 package.json 匹配，安装结果与锁文件逐项一致。"),
    e=[
        ("基础：读懂锁文件", "打开 package-lock.json，找出某个间接依赖的版本、resolved 与 integrity 字段，说明各自作用。", ["packages 键是安装路径", "integrity 是内容哈希"], "// 用 JSON.parse 后打印 lock.packages['node_modules/xxx']", "resolved 决定下载源，integrity 决定下载内容是否可信。"),
        ("进阶：制造并修复幽灵依赖", "在一个临时项目里只装 A，却在代码里 require 它的某个子依赖，观察能否解析；再换 pnpm 重试。", ["对比两种 node_modules 结构", "最后显式补声明"], "npm install express\nnode -e \"console.log(require.resolve('qs'))\"", "能解析说明 qs 被提升；pnpm 下会 MODULE_NOT_FOUND，这正是它更严格的地方。"),
    ],
    c4=["锁文件记录精确版本与完整性哈希，是可复现构建的依据", "npm ci 严格按锁文件安装，CI/生产只用它", "扁平化提升会产生幽灵依赖，pnpm 默认隔离", "不要靠 --force 绕过 peer 冲突，用版本或 overrides 解决"],
    tm=("幽灵依赖", "代码使用了未在 package.json 声明、但因依赖提升而恰好可解析的包，换环境即失效。"),
    sm="依赖可复现了，下一讲把 scripts、生命周期与全局指令串成一个可发布的命令行工具。",
)

C[22] = dict(
    o="npm scripts 不只是快捷方式，它有一套确定的生命周期与 PATH 规则：pre/post 钩子自动执行，node_modules/.bin 被临时加入 PATH，参数可以用 -- 透传。理解这些，才能把一个脚本变成能全局调用的 bin 指令。",
    l="为什么 npm run build 之前没写 prebuild 却也跑了检查？为什么在 scripts 里能直接写 vitepress 而不用 npx？为什么自己的命令加了 bin 还是提示找不到？",
    s=[
        ("scripts 的执行环境", "npm 执行脚本时会把 node_modules/.bin 加到 PATH，注入 npm_package_* 环境变量，并用 shell 执行字符串。因此局部安装的 CLI 可以直接调用；跨平台要避免依赖 shell 特有语法，或用 Node 脚本代替。"),
        ("生命周期与 bin", "pre<name> / post<name> 会成对自动触发；prepare 在打包与本地安装时运行，适合构建。bin 字段把文件注册成命令，安装时生成软链接；入口首行必须有 shebang，且文件需有可执行权限语义。"),
    ],
    c=("观察脚本注入的环境与 PATH", r"""import { execFileSync } from 'node:child_process'

console.log('npm 注入的包变量示例:', process.env.npm_package_name || '(直接运行时为空)')
console.log('PATH 含 .bin:', (process.env.PATH || '').includes('node_modules/.bin'))

const out = execFileSync(process.execPath, ['--version'], { encoding: 'utf8' }).trim()
console.log('子进程 node 版本:', out)
console.log('参数透传示意: npm run test -- --grep async')
console.log('生命周期示意: prebuild -> build -> postbuild')""", "npm 注入的包变量示例: (直接运行时为空)\nPATH 含 .bin: false\n子进程 node 版本: v20.x.x\n参数透传示意: npm run test -- --grep async\n生命周期示意: prebuild -> build -> postbuild"),
    cm=("把脚本暴露成全局指令", [
        ("package.json", "{\n  \"bin\": { \"hello\": \"./bin/cli.mjs\" }\n}", "安装时生成指向该文件的命令链接。"),
        ("入口文件", "#!/usr/bin/env node\nconsole.log('hello from', process.argv.slice(2))", "shebang 决定用哪个解释器执行，缺了就无法直接运行。"),
    ]),
    t=[("生命周期钩子", ["钩子", "触发时机", "典型用途"], [
        ["pre<name>", "同名脚本之前", "预检查、生成代码"],
        ["post<name>", "同名脚本之后", "产物校验、通知"],
        ["prepare", "npm install / publish 前", "构建 dist"],
        ["prepublishOnly", "仅 publish 前", "最终校验"],
    ])],
    p="npm scripts 的价值在于「所有工具都认识同一个入口」：编辑器、CI、钩子调用的是同一条命令。bin 则把入口从项目内提升到系统 PATH，解析靠 package.json 的 bin 字段与 npm 创建的链接，和 Node 模块解析是两套机制。",
    pf=[
        ("scripts 里写 shell 专属语法，Windows 上失败", "跨平台 shell 差异", "改用 Node 脚本或 cross-env 之类工具"),
        ("bin 命令安装了却执行不了", "缺 shebang 或文件未被发布", "首行加 #!/usr/bin/env node，检查 files 白名单"),
        ("prepare 里做了重构建导致安装很慢", "prepare 在每次本地 install 都跑", "重构建放 prepublishOnly，本地用显式 build"),
    ],
    q=[
        ("scripts 里能直接调用局部 CLI 的原因是？", ["全局安装过", "npm 临时把 node_modules/.bin 加入 PATH", "V8 自动解析", "package.json 自动补全"], 1,
         "这是 npm 的执行环境注入，不是 Node 的模块解析能力。"),
        ("入口文件缺少 shebang 会导致？", ["只是警告", "bin 命令无法被系统直接执行", "自动降级为 .cjs", "安装失败"], 1,
         "系统不知道该用哪个解释器；npm 只会创建链接，不会补解释器声明。"),
    ],
    pr=("npm run test -- --grep async 里的 -- 作用是？", ["注释掉后面内容", "把后续参数原样透传给脚本", "强制重新安装", "切换运行模式"], 1,
        "把后续参数原样透传给脚本", "npm 会把自己消费的参数与传给脚本的参数用 -- 分开。"),
    f=("\"___\": { \"mycli\": \"./bin/cli.mjs\" }", ["bin"], "把包内文件注册成可执行命令。",
       "安装时 npm 在 .bin 目录创建链接；全局安装则链到全局可执行目录。"),
    e=[
        ("基础：写一组带钩子的脚本", "给项目加 precheck / check / postcheck，观察执行顺序并说明失败时后续钩子是否运行。", ["用 && 或独立脚本", "注意 pre 失败会中断"], "\"precheck\": \"echo prepare\",\n\"check\": \"node -e \\\"console.log('run')\\\"\",\n\"postcheck\": \"echo done\"", "任一环节非零退出会中断后续钩子，这正是门禁期望的行为。"),
        ("进阶：发布一个最小 CLI", "写带 shebang 的入口、配置 bin 与 files，用 npm link 在全局验证命令可用。", ["npm link 会创建全局链接", "改代码后无需重新 link"], "#!/usr/bin/env node\nconsole.log(process.argv.slice(2))", "验证重点是 PATH 与 shebang，而不是 Node 能否解析模块。"),
    ],
    c4=["npm 执行 scripts 时注入 PATH 与 npm_package_* 环境变量", "pre/post 自动成对触发，prepare 在 install/publish 前运行", "bin 命令需要 shebang 且文件要进发布白名单", "-- 用于把参数原样透传给脚本"],
    tm=("shebang", "脚本首行的 #!/usr/bin/env node，告诉操作系统用哪个解释器执行该文件。"),
    sm="命令行工具能发布了，接下来进入二进制与文件：Buffer 和 fs 是服务端数据的底层。",
)

C[23] = dict(
    o="服务端处理的不只是字符串：上传的文件、网络帧、图片、压缩包都是字节。Buffer 是 Node 在 V8 堆外管理这段内存的容器，理解它与编码、TypedArray 的关系，才能避免乱码、越界与不必要的拷贝。",
    l="为什么 buf.toString('utf8') 可能解出替换字符？为什么 slice 出来的 Buffer 改了会影响原对象？为什么把大文件全读进 Buffer 会明显抬高内存？",
    s=[
        ("Buffer 与 TypedArray", "Buffer 是 Uint8Array 的子类，但内存由 Node 在堆外分配并池化，小 Buffer 从预分配池里切分。buf.slice / subarray 返回的是共享同一段内存的视图，不是拷贝；需要独立副本要用 Buffer.from(buf)。"),
        ("编码与边界", "utf8 是变长编码，按字节截断会把一个多字节字符切坏，解出 U+FFFD。正确的做法是按字符边界处理，或用 StringDecoder 保留不完整的多字节序列，等待下一块数据。"),
    ],
    c=("共享内存与多字节字符截断", r"""import { StringDecoder } from 'node:string_decoder'

const src = Buffer.from('你好Node', 'utf8')
console.log('字节数:', src.length, '字符数:', src.toString().length)

const view = src.subarray(0, 3)
console.log('前 3 字节直接转字符串:', JSON.stringify(view.toString('utf8')))

const dec = new StringDecoder('utf8')
console.log('StringDecoder 第一段:', JSON.stringify(dec.write(Buffer.from([0xe4, 0xbd]))))
console.log('StringDecoder 补完整:', JSON.stringify(dec.write(Buffer.from([0xa0]))))

const copy = Buffer.from(src.subarray(0, 2))
copy[0] = 0x00
console.log('from 是副本，原 Buffer 不变:', src[0] !== 0)""", "字节数: 11 字符数: 7\n前 3 字节直接转字符串: \"你\"\nStringDecoder 第一段: \"\"\nStringDecoder 补完整: \"你\"\nfrom 是副本，原 Buffer 不变: true"),
    cm=("两种切片语义", [
        ("共享视图", "const a = Buffer.from('abc')\nconst b = a.subarray(0, 2)\nb[0] = 0x7a\nconsole.log(a.toString()) // zbc", "零拷贝，但修改会互相影响。"),
        ("独立副本", "const a = Buffer.from('abc')\nconst b = Buffer.from(a.subarray(0, 2))\nb[0] = 0x7a\nconsole.log(a.toString()) // abc", "多一次分配，适合要长期持有的片段。"),
    ]),
    t=[("常见编码", ["编码", "特点", "适用"], [
        ["utf8", "变长 1–4 字节", "文本、JSON、HTTP 默认"],
        ["latin1 / binary", "每字节一个码点", "无损保存任意字节"],
        ["base64", "3 字节转 4 字符", "文本协议里传二进制"],
        ["hex", "每字节 2 字符", "校验和、调试"],
    ])],
    p="Buffer 的池化分配让大量小对象不必频繁向系统申请内存，但也意味着 subarray 出来的视图会让整块池内存保持可达——这和闭包捕获大对象是同一类问题。处理大文件时应该流式分块，而不是把它变成一个巨大的 Buffer。",
    pf=[
        ("按字节切分后中文变乱码", "utf8 字符被截断", "用 StringDecoder 或按字符边界处理"),
        ("改了 slice 结果污染原数据", "subarray 共享底层内存", "需要独立副本就 Buffer.from"),
        ("把整个上传文件 Buffer.alloc", "堆外内存随文件大小线性增长", "改用流 + 背压"),
    ],
    q=[
        ("Buffer.from(buf.subarray(...)) 与 buf.subarray(...) 的区别是？", ["完全一样", "前者复制内存，后者共享内存", "前者只支持 utf8", "后者会抛错"], 1,
         "共享视图省一次拷贝，但生命周期与写入会互相牵连。"),
        ("处理分块 utf8 数据时应使用？", ["直接 toString", "StringDecoder", "JSON.parse", "Buffer.alloc"], 1,
         "StringDecoder 会暂存不完整的多字节序列，等下一块补齐再输出字符。"),
    ],
    pr=("Buffer.from('你').length 是？", ["1", "2", "3", "4"], 2,
        "3", "「你」在 utf8 里占 3 个字节；字符数与字节数不是同一个概念。"),
    f=("const dec = new ___( 'utf8')\ndec.write(chunk)", ["StringDecoder"], "分块解码时保留未完成的字节序列。",
       "它是解决流式中文乱码最直接的方案，不需要自己维护字节边界。"),
    e=[
        ("基础：无损保存任意字节", "把一段含 0xff 的二进制数据转成可打印字符串再还原，比较 base64 与 utf8 的结果。", ["utf8 会引入替换字符", "base64 可逆"], "const b = Buffer.from([0xff, 0x00, 0x80])\nconsole.log(b.toString('base64'))\nconsole.log(Buffer.from(b.toString('base64'), 'base64').equals(b))", "文本协议里承载二进制必须用可逆编码。"),
        ("进阶：验证池化与共享", "创建两个小 Buffer，观察它们的 buffer/byteOffset，并说明为什么长期持有 subarray 有内存风险。", ["打印 buf.buffer.byteLength", "对比 Buffer.from 副本"], "const a = Buffer.from('hello')\nconst v = a.subarray(0, 2)\nconsole.log(v.buffer === a.buffer, v.byteOffset)", "视图让整块底层 ArrayBuffer 保持可达，大池 + 小视图会放大驻留内存。"),
    ],
    c4=["Buffer 是 Uint8Array 子类，内存在 V8 堆外并池化", "subarray 是共享视图，Buffer.from 才是副本", "utf8 变长，分块解码要用 StringDecoder", "大文件不要整体 Buffer 化，交给流与背压"],
    tm=("堆外内存", "由 Node 直接向系统申请、不受 V8 堆上限约束的内存区域，Buffer 就分配在这里。"),
    sm="字节层清楚了，下一讲把它们落到文件系统：句柄、原子写与监听。",
)

C[24] = dict(
    o="文件写入最怕的不是写不进去，而是写了一半进程崩了，留下一个内容不完整的文件。这一讲把 fs 的同步/异步形态、文件句柄、临时文件 + rename 的原子写、以及监听的可靠性问题一次讲清。",
    l="为什么直接 writeFile 覆盖配置在崩溃时会留下半个 JSON？为什么 fs.watch 在编辑器保存时会触发两次甚至不触发？为什么服务里要显式 close 句柄？",
    s=[
        ("三种 API 形态", "同步 API 会阻塞主线程，只适合启动阶段的小配置读取；回调/Promise API 走线程池，适合运行时；createReadStream 走流，适合大文件。FileHandle 提供显式生命周期，配合 finally 能保证 close。"),
        ("原子写与监听", "写到同目录的临时文件、fsync、再 rename 覆盖，是崩溃安全的常见做法（同目录保证 rename 原子）。fs.watch 依赖平台事件，可能重复、丢失或合并；生产里通常用「监听 + 去抖 + 重新读取校验」而不是直接信任事件。"),
    ],
    c=("一次原子写入与句柄清理", r"""import { open, rename, unlink, readFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join, dirname } from 'node:path'

const target = join(tmpdir(), 'nodejs-tutorial-config.json')
const tmp = target + '.tmp'
let handle
try {
  handle = await open(tmp, 'w')
  await handle.writeFile(JSON.stringify({ version: 2, enabled: true }, null, 2))
  await handle.sync()
} finally {
  await handle?.close()
}
await rename(tmp, target)
console.log('读取结果:', await readFile(target, 'utf8'))
await unlink(target)

// 监听要在退出前关闭，否则句柄会阻止进程自然退出
console.log('目录:', dirname(target))""", "读取结果: {\n  \"version\": 2,\n  \"enabled\": true\n}\n目录: /var/folders/.../T（或系统临时目录）"),
    cm=("两种写入策略", [
        ("直接覆盖", "await fs.writeFile(path, data)", "简单，但写入中途崩溃会留下不完整文件。"),
        ("临时文件 + rename", "await fs.writeFile(tmp, data)\nawait fs.rename(tmp, path)", "同目录 rename 是原子操作，读者只会看到旧版或新版。"),
    ]),
    t=[("fs API 选型", ["形态", "适用", "风险"], [
        ["*Sync", "启动期读小配置", "运行时会阻塞事件循环"],
        ["promises / callback", "运行中读写", "线程池排队"],
        ["createReadStream", "大文件", "需处理背压与错误事件"],
        ["fs.watch", "变更通知", "事件可能重复或丢失"],
    ])],
    p="rename 的原子性由文件系统保证，但前提是临时文件与目标在同一目录、同一挂载点；跨分区会退化成拷贝+删除。fsync 则确保数据真正落盘而不是只停在页缓存，对配置与状态文件很重要。",
    pf=[
        ("崩溃后配置变半个 JSON", "直接覆盖写入", "临时文件 + sync + rename"),
        ("fs.watch 触发两次", "编辑器先写临时文件再重命名", "去抖并重新读取内容校验"),
        ("进程不退出", "句柄或 watcher 未 close", "finally 里 close，或显式 unref"),
    ],
    q=[
        ("为什么原子写要求临时文件与目标同目录？", ["更快", "保证 rename 在同一文件系统内原子完成", "避免权限问题", "Node 的限制"], 1,
         "跨挂载点会退化成复制，原子性消失。"),
        ("运行时读取大配置文件应该用？", ["readFileSync", "fs.promises.readFile 或流", "require 直接加载", "Buffer.alloc"], 1,
         "同步 API 会阻塞主线程；超大文件还要进一步用流。"),
    ],
    pr=("await handle.sync() 的作用是？", ["刷新 JS 缓存", "把数据刷到磁盘而非只停在页缓存", "关闭文件", "重命名"], 1,
        "把数据刷到磁盘而非只停在页缓存", "它降低断电/崩溃时丢失已写入数据的概率。"),
    f=("await fs.___(tmp, target) // 原子替换目标文件", ["rename"], "同目录重命名是原子操作。",
       "读者要么看到旧文件要么看到新文件，不存在中间态。"),
    e=[
        ("基础：实现 writeJsonAtomic", "把示例封装成函数，覆盖写入失败时清理临时文件的分支。", ["try/finally 关句柄", "catch 里 unlink tmp"], "async function writeJsonAtomic(p, obj) {\n  const t = p + '.tmp'\n  const h = await open(t, 'w')\n  try { await h.writeFile(JSON.stringify(obj)); await h.sync() } finally { await h.close() }\n  await rename(t, p)\n}", "失败路径要删临时文件，否则目录里会积累垃圾。"),
        ("进阶：给 watch 加去抖", "监听一个目录，把 100ms 内的多次事件合并成一次，再读取内容确认真的变了。", ["用 setTimeout 去抖", "记录内容哈希"], "let timer\nwatcher.on('change', () => {\n  clearTimeout(timer)\n  timer = setTimeout(reload, 100)\n})", "事件只是提示，真正的一致性判断要靠重新读取。"),
    ],
    c4=["同步 fs 只用于启动期，运行时用 Promise API 或流", "原子写 = 同目录临时文件 + sync + rename", "fs.watch 事件可能重复/丢失，要去抖并复读校验", "句柄与 watcher 必须显式 close，否则进程不退出"],
    tm=("FileHandle", "fs.promises 里代表一个已打开文件的对象，提供读写与 close，生命周期需要显式管理。"),
    sm="文件与二进制就绪，这一阶段用一个真正能发布的 CLI 包收束。",
)

C[25] = dict(
    sh="capstone",
    o="把前九讲拼起来：一个能读文件、解析参数、输出统计、还能被全局调用的 CLI 包。这个项目的价值不在功能，而在于它会迫使你同时处理模块制式、bin 注册、异步错误、原子写与发布清单——正是运行时阶段的全部出口能力。",
    l="验收标准很具体：npx 或全局命令能执行；参数错误时给出非零退出码与用法；处理大文件不整体载入内存；写入结果崩溃安全；npm publish --dry-run 里能看到入口文件。",
    s=[
        ("目录与入口设计", "把解析、核心逻辑、CLI 输出分成三个模块：bin/cli.mjs 只负责参数与退出码，src/core.mjs 是纯逻辑（便于测试），src/args.mjs 处理 argv。这样的分层让核心逻辑不依赖 process，也方便后面补单测。"),
        ("错误与退出码", "参数错误用 exit code 2，运行时错误用 1，成功 0；错误信息写 stderr，结果写 stdout。CLI 的所有异步分支都要 await，顶层 main() 用 catch 统一兜底，避免 unhandledRejection。"),
    ],
    c=("一个可运行的最小 CLI 核心", r"""import { createReadStream } from 'node:fs'
import { readFile, writeFile, rename } from 'node:fs/promises'
import { createInterface } from 'node:readline'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

export async function countLines(file, filter = '') {
  const rl = createInterface({
    input: createReadStream(file),
    crlfDelay: Infinity,
  })
  let total = 0, matched = 0
  for await (const line of rl) {
    total++
    if (filter && line.includes(filter)) matched++
  }
  return { total, matched, filter }
}

export async function saveReport(obj) {
  const target = join(tmpdir(), 'line-report.json')
  const tmp = target + '.tmp'
  await writeFile(tmp, JSON.stringify(obj, null, 2))
  await rename(tmp, target)   // 同目录原子替换
  return target
}

const file = join(tmpdir(), 'cli-demo.log')
await writeFile(file, 'INFO start\nERROR node failed\nINFO done\n')
const report = await countLines(file, 'node')
console.log('统计:', report)
console.log('报告:', await saveReport(report))
console.log('提示：把 main() 包进 try/catch，参数错误用 process.exitCode = 2')""", "统计: { total: 3, matched: 1, filter: 'node' }\n报告: /var/folders/.../T/line-report.json\n提示：把 main() 包进 try/catch，参数错误用 process.exitCode = 2"),
    t=[("验收清单", ["项", "判据", "对应讲次"], [
        ["可全局执行", "bin + shebang + npm link 后命令可用", "022"],
        ["参数与退出码", "缺参数时 stderr + exit 2", "014 / 022"],
        ["大文件", "逐行流式读取，内存不随文件增长", "011 / 023 / 024"],
        ["崩溃安全", "临时文件 + rename 写报告", "024"],
        ["可发布", "--dry-run 能看到 bin 与 src", "019 / 020"],
    ])],
    p="这个项目的每一处设计都能回溯到前九讲：ESM 入口与 exports（018/019）、bin 与 shebang（022）、fs 异步与原子写（024）、异步迭代（011）、错误兜底（014）。把知识点挂到同一个可运行产物上，比分散记 API 更牢。",
    pf=[
        ("把全部逻辑写进 cli.mjs", "核心逻辑无法被 import 与测试", "拆出 src/core.mjs，CLI 只做 I/O 与退出码"),
        ("用 readFile 读整个日志", "内存随文件大小线性增长", "改用 createReadStream + for await"),
        ("catch 里只 console.log 就继续", "退出码仍是 0，CI 无法判定失败", "设置 process.exitCode 并给出明确错误"),
    ],
    q=[
        ("CLI 里参数错误更合理的退出码是？", ["0", "1", "2", "任意"], 2,
         "惯例是 2 表示用法错误，1 表示运行时失败，0 表示成功。"),
        ("把核心逻辑拆成纯模块的主要收益是？", ["文件更小", "可独立 import 做单元测试，不依赖 process", "启动更快", "自动支持 CJS"], 1,
         "可测试性与依赖方向，是分层真正的目的。"),
    ],
    pr=("for await (const line of rl) 读取大文件时内存占用主要取决于？", ["文件总大小", "单行长度", "CPU 核数", "线程池大小"], 1,
        "单行长度", "逐行拉取，一次只持有一行；极端长行才是内存风险点。"),
    f=("async function main() {\n  try { await run() } catch (e) { console.error(e); process.___ = 1 }\n}", ["exitCode"], "设置退出码而不是立即退出，让清理有机会完成。",
       "process.exitCode 允许事件循环排空；process.exit() 会截断未完成的异步写操作。"),
    e=[
        ("基础：补参数解析", "给 CLI 加 --filter 与 --help，缺文件参数时打印用法并退出码 2。", ["解析 process.argv.slice(2)", "帮助写 stdout，错误写 stderr"], "const [file, ...rest] = process.argv.slice(2)\nif (!file) { console.error('用法: mycli <file> [--filter s]'); process.exitCode = 2 }", "退出码是脚本被 CI 与其它工具消费的接口。"),
        ("进阶：发布并验证", "配置 bin/files/engines，跑 npm publish --dry-run 与 npm link，从另一个目录执行命令。", ["检查 shebang", "确认 src 在发布清单"], "npm publish --dry-run\nnpm link\nmycli ./big.log --filter ERROR", "发布前检查清单 + 全局链接验证，是这个项目最后两道验收。"),
    ],
    c4=["CLI 分三层：bin 管参数与退出码、core 管纯逻辑、args 管解析", "大文件用流与异步迭代，内存只与单行长度相关", "写报告用临时文件 + rename 保证崩溃安全", "发布前用 --dry-run 检查清单，用 npm link 验证全局执行"],
    tm=("退出码", "进程结束时返回给调用方的整数，0 成功、非 0 失败；是 CLI 被自动化消费的接口。"),
    sm="运行时阶段收束。从这里开始进入全站最重要的分水岭：事件循环与异步。",
)

C[26] = dict(
    o="事件循环常被画成一个圈，但真正有用的是它的六个阶段和阶段之间的边界：每个阶段取出什么回调、微任务在什么时机插入、一次 tick 从哪里开始又在哪里结束。这一讲按一次完整 tick 走一遍。",
    l="setTimeout(fn, 0) 和 setImmediate(fn) 谁先？在顶层调用与在 IO 回调里调用，答案可能相反。这不是随机，而是阶段顺序决定的。",
    s=[
        ("六个阶段", "timers 执行到期的 setTimeout/setInterval；pending callbacks 处理上一轮延后的系统回调；idle/prepare 是内部使用；poll 取出就绪 IO 并可能等待；check 执行 setImmediate；close callbacks 处理关闭事件。每个阶段后都会排空微任务队列。"),
        ("一次 tick 的边界", "循环从 timers 开始，若 poll 队列为空且没有 setImmediate，会在 poll 阶段等待新 IO；若有 setImmediate 或定时器将到期，则结束等待进入下一阶段。所谓「阻塞」通常就是某个阶段里的回调占住主线程太久。"),
    ],
    c=("阶段顺序与 poll 的影响", r"""import { readFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { writeFile } from 'node:fs/promises'

const file = join(tmpdir(), 'loop-demo.txt')
await writeFile(file, 'ok')

setTimeout(() => console.log('[timer]'), 0)
setImmediate(() => console.log('[immediate 顶层]'))
Promise.resolve().then(() => console.log('[microtask]'))

await readFile(file, 'utf8')
setImmediate(() => console.log('[immediate 在 IO 回调后]'))
setTimeout(() => console.log('[timer 在 IO 回调后]'), 0)
console.log('[同步结束]')""", "[microtask]\n[immediate 顶层]\n[timer]\n[同步结束]\n[immediate 在 IO 回调后]\n[timer 在 IO 回调后]"),
    cm=("两处调用位置，先后顺序不同", [
        ("顶层", "setTimeout(() => log('t'), 0)\nsetImmediate(() => log('i'))", "从 timers 阶段开始，顺序受系统时钟与启动耗时影响，常见 t 先。"),
        ("IO 回调内", "readFile(p, () => {\n  setTimeout(() => log('t'), 0)\n  setImmediate(() => log('i'))\n})", "poll 之后必到 check，因此 i 一定先于 t。"),
    ]),
    t=[("六阶段速查", ["阶段", "处理什么", "常见 API"], [
        ["timers", "到期定时器", "setTimeout / setInterval"],
        ["pending callbacks", "延后的系统回调", "TCP 错误等"],
        ["idle / prepare", "libuv 内部", "—"],
        ["poll", "就绪 IO，可能等待", "fs / net / http"],
        ["check", "立即回调", "setImmediate"],
        ["close callbacks", "关闭事件", "socket.on('close')"],
    ])],
    p="poll 阶段是唯一可能「停下来等」的地方：队列为空时，若有 setImmediate 就进入 check，若有定时器快到期就回到 timers，否则阻塞等待新事件。理解这一点，就能解释「服务空闲时 CPU 为 0 但进程仍活着」以及「为什么一个长回调会推迟所有阶段」。",
    pf=[
        ("以为 setTimeout(0) 精确为 0ms", "它只是最快在下一次 timers 阶段被检查", "需要精确时序用 hrtime 测量，不要依赖 0"),
        ("把 setImmediate 当成「同步之后马上」", "它固定在 check 阶段", "在 IO 回调里它先于 timer，在顶层不一定"),
        ("在回调里做长循环", "整个阶段被占住，后续阶段全推迟", "拆任务或用 worker"),
    ],
    q=[
        ("在 fs.readFile 的回调里同时注册 setImmediate 与 setTimeout(0)，通常？", ["timer 先", "immediate 先", "随机", "都不执行"], 1,
         "IO 回调在 poll 阶段执行，之后必经 check 阶段，才回到下一轮 timers。"),
        ("微任务在什么时机执行？", ["每个阶段结束后且调用栈清空时", "只在进程退出前", "只在 check 阶段", "由线程池决定"], 0,
         "每个阶段之后都会排空微任务队列，Promise 回调因此优先于下一个宏任务。"),
    ],
    pr=("示例中 [同步结束] 会排在 [microtask] 前面吗？", ["会", "不会，微任务先", "不确定", "都不会打印"], 1,
        "不会，微任务先", "[同步结束] 这行写在第二个 await 之后，本身已是微任务 continuation；Promise.then 的回调比它更早入队，所以先打印。把它移到第一个 await 之前，才会看到同步输出排在微任务前面。"),
    f=("// poll 之后必经的阶段\nset___(() => console.log('check'))", ["Immediate"], "这个 API 的回调固定在 check 阶段执行。",
       "它名字里的 immediate 容易误导，实际并不比微任务更快。"),
    e=[
        ("基础：画出一次 tick", "用六个阶段的顺序解释示例输出，标出每一步属于哪个阶段。", ["区分微任务与宏任务", "注意顶层 await 引入的微任务边界"], "// 在每段输出里标注阶段名", "能把输出逐行对上阶段，才算真正读懂循环图。"),
        ("进阶：测量阶段延迟", "用 monitorEventLoopDelay 分别在空闲、忙等、密集 IO 三种情况下采样，解释 P99 差异。", ["用 percentile(99)", "对比三种负载"], "const h = monitorEventLoopDelay({ resolution: 10 }); h.enable()\n// ...负载...\nconsole.log(h.percentile(99) / 1e6)", "P99 反映的是「回调被推迟多久」，直接对应服务长尾延迟。"),
    ],
    c4=["六阶段顺序：timers → pending → idle/prepare → poll → check → close", "每个阶段后都会排空微任务队列", "poll 是唯一可能阻塞等待新 IO 的阶段", "IO 回调里 setImmediate 一定先于下一轮 timers"],
    tm=("tick", "事件循环从 timers 到 close callbacks 走完一轮的过程；一轮里可能执行多个回调。"),
    sm="阶段图立住了，下一讲专门拆最容易造成饥饿与顺序意外的微任务队列。",
)

C[27] = dict(
    o="微任务队列优先级高于所有宏任务，但这不是「越快越好」：一个不断产生微任务的链可以把事件循环彻底饿死，定时器与 IO 永远得不到执行。这一讲把 nextTick 与 Promise 微任务的差别、以及饥饿的边界讲清。",
    l="为什么 process.nextTick 比 Promise.then 还早？为什么一个递归的 queueMicrotask 会让服务停止响应？为什么 Node 官方文档建议多数场景优先用 queueMicrotask？",
    s=[
        ("两个队列，两个优先级", "Node 有 nextTickQueue 与 microTaskQueue。在同一个宏任务回调内，当前操作结束后先排空 nextTickQueue，再排空 Promise/queueMicrotask 微任务队列，然后才进入下一个事件循环阶段。例外是 ESM 模块顶层：求值本身就在微任务里，nextTick 会排到当前微任务之后。nextTick 优先级更高，因此递归调用会直接饿死 IO。"),
        ("饥饿与递推边界", "微任务是在「当前栈清空后」执行的，如果在微任务里又注册微任务，新任务会在同一轮里继续排空，循环不会前进。递归 Promise 链、无终止条件的 queueMicrotask 都会造成这种效果；正确做法是把长任务切到 setImmediate 或流式分批处理。"),
    ],
    c=("观察两个队列的先后顺序", r"""let tick = 0

Promise.resolve().then(() => console.log('[3] Promise 微任务'))
process.nextTick(() => console.log('[2] nextTick'))
queueMicrotask(() => console.log('[4] queueMicrotask'))
setTimeout(() => console.log('[6] timer'), 0)
setImmediate(() => console.log('[7] check'))

console.log('[1] 同步结束')

// 用 setImmediate 把递归切成多个 tick，避免饥饿
function chunk(n) {
  if (n === 0) return console.log('[5] 分批完成')
  process.nextTick(() => console.log('  nextTick 剩余', n))
  setImmediate(() => chunk(n - 1))
}
chunk(2)""", "[1] 同步结束\n[3] Promise 微任务\n[4] queueMicrotask\n[2] nextTick\n  nextTick 剩余 2\n[6] timer\n[7] check\n  nextTick 剩余 1\n[5] 分批完成"),
    t=[("调度优先级", ["机制", "所在队列", "相对顺序"], [
        ["同步代码", "调用栈", "最先"],
        ["process.nextTick", "nextTickQueue", "栈清空后最先排空"],
        ["Promise.then / queueMicrotask", "microTaskQueue", "nextTick 之后"],
        ["setTimeout(0)", "timers 阶段", "下一轮循环"],
        ["setImmediate", "check 阶段", "poll 之后"],
    ])],
    p="nextTickQueue 在同一个宏任务回调内先于 microTaskQueue 排空，因此常说「nextTick 比 Promise 微任务更早」。但这条结论有前提：ESM 模块顶层求值本身就发生在一个微任务里，此时 nextTick 要等当前微任务结束才轮到，本讲示例里 [3] Promise 反而先于 [2] 打印。想稳定观察 nextTick 优先，应把注册放进 setImmediate 或 IO 回调这类宏任务回调里；递归使用还会无限延长当前操作，使 poll 阶段永远得不到机会。",
    pf=[
        ("递归 nextTick 导致服务无响应", "nextTickQueue 在本轮被反复填满", "改成 setImmediate 分批，让每轮循环都能推进"),
        ("以为 nextTick 是「下一个 tick」", "它其实在当前操作尾部执行", "命名误导，按「当前操作结束前」理解"),
        ("用微任务做大批数据处理", "同一轮里排空不完，IO 被饿死", "流式处理或按批切换宏任务"),
    ],
    q=[
        ("在 setImmediate 回调里同时注册 nextTick 与 Promise.then，谁先执行？", ["Promise.then", "nextTick", "随机", "都不执行"], 1,
         "nextTickQueue 在同一个宏任务回调内先于微任务队列排空；ESM 模块顶层求值是微任务，属于例外。"),
        ("递归 queueMicrotask 会造成？", ["栈溢出报错后恢复", "事件循环饥饿，IO 与定时器得不到执行", "自动切换到 setImmediate", "没有任何影响"], 1,
         "新注册的微任务在同一轮继续排空，循环无法前进到下一个阶段。"),
    ],
    pr=("示例中 [2] nextTick 会排在 [3] Promise 微任务之前吗？", ["会", "不会，Promise 微任务先", "不确定", "取决于 Node 版本"], 1,
        "不会，Promise 微任务先", "示例是 .mjs，顶层求值本身发生在一个微任务里；nextTick 要等当前微任务结束才排空，所以 [3] 先于 [2]。把注册移进 setImmediate 回调，才会看到 nextTick 优先。"),
    f=("// 把长任务切到下一轮 check 阶段\nset___(() => doNextChunk())", ["Immediate"], "让事件循环有机会推进到 poll 与 IO 回调。",
       "setImmediate 是「让出当前轮」的常用手段，比递归微任务安全得多。"),
    e=[
        ("基础：写出完整输出顺序", "不运行代码，按队列规则推导示例每一行的顺序，再运行核对。", ["先同步，再 Promise/queueMicrotask 微任务（ESM 顶层）", "nextTick 随后，最后才是 timer/check"], "// 按优先级列表逐项标注", "能推导输出说明队列模型已经建立，而不是靠试。"),
        ("进阶：复现并修复饥饿", "写一个递归 queueMicrotask 的循环，观察定时器不再触发；用计数器 + setImmediate 改成可控分批。", ["别让示例真的无限跑", "加计数上限"], "let i = 0\nfunction loop() { if (i++ < 1e6) queueMicrotask(loop) }\nloop()\nsetTimeout(() => console.log('永远看不到'), 0)", "修复思路是每批处理固定数量后让出一轮循环。"),
    ],
    c4=["在宏任务回调内 nextTickQueue 先于 microTaskQueue 排空；ESM 模块顶层是例外", "微任务里再生微任务会在同一轮继续排空，可能饿死 IO", "递归长任务用 setImmediate 切批，让事件循环推进", "多数新代码优先用 queueMicrotask，nextTick 留给需要更早执行的兼容场景"],
    tm=("事件循环饥饿", "微任务或同步任务持续占满当前轮，使 timers/poll/check 等阶段永远得不到执行机会。"),
    sm="优先级队列清楚了，下一讲把定时器三种 API 的真实语义与常见误差讲透。",
)

C[28] = dict(
    o="setTimeout、setInterval、setImmediate 看起来都是「稍后执行」，但它们分属不同阶段，精度、漂移与清理方式都不一样。这一讲把这些差异落到可测量的代码上，并给出定时任务在服务端里的可靠写法。",
    l="setInterval(fn, 100) 能保证每 100ms 执行一次吗？如果 fn 自己耗时 150ms 呢？进程退出前忘了清理定时器会发生什么？",
    s=[
        ("定时器的精度与漂移", "setTimeout 的延迟是「最早检查时间」而不是「精确执行时间」：到期后要等 timers 阶段被轮询、且主线程空闲。setInterval 按固定周期注册，但回调执行耗时会让后续触发推迟甚至被合并；长时间任务更适合用递归 setTimeout 按实际结束时间排下一次。"),
        ("清理、unref 与超时控制", "定时器返回 Timeout 对象，clearTimeout/clearInterval 解除；unref() 让它不再阻止进程退出，ref() 加回。Node 20 起 AbortSignal.timeout 与 timers/promises 的 setTimeout 能配合取消语义使用。"),
    ],
    c=("测量漂移并验证 unref", r"""import { setTimeout as sleep } from 'node:timers/promises'
import { performance } from 'node:perf_hooks'

const t0 = performance.now()
await sleep(30)
console.log('实际等待(ms):', +(performance.now() - t0).toFixed(1), '（>= 30，受调度影响）')

// 递归 setTimeout 按实际结束时间排下一次，避免 setInterval 的堆积
const abort = new AbortController()
let rounds = 0
function schedule() {
  const timer = setTimeout(() => {
    console.log('第', ++rounds, '轮')
    if (rounds < 3) schedule()
    else abort.abort()          // 三轮打完再取消长睡眠，输出不受机器负载影响
  }, 10)
  timer.unref()
}
schedule()

try {
  await sleep(1000, 'done', { signal: abort.signal })
} catch (e) {
  console.log('被取消:', e.name)
}""", "实际等待(ms): 约 30.5（>= 30）\n第 1 轮\n第 2 轮\n第 3 轮\n被取消: AbortError"),
    cm=("周期性任务的两种写法", [
        ("setInterval", "setInterval(fn, 100)", "周期固定，但回调变慢时会堆积或合并触发。"),
        ("递归 setTimeout", "function run() {\n  fn()\n  setTimeout(run, 100)\n}", "按实际结束时间排下一次，不会堆积，但要自己处理错误与取消。"),
    ]),
    t=[("三种 API 对照", ["API", "阶段", "要点"], [
        ["setTimeout", "timers", "延迟是下限，不保证精确"],
        ["setInterval", "timers", "回调耗时会造成漂移与堆积"],
        ["setImmediate", "check", "poll 之后立即执行，与 IO 回调关系密切"],
        ["timers/promises", "timers", "可 await，支持 AbortSignal 取消"],
    ])],
    p="定时器在 libuv 里按到期时间组织成最小堆，timers 阶段只取出已到期的那批。所谓「不精确」有两层原因：系统时钟粒度与主线程是否被占住。因此定时任务不能用来做精确节流，也不能假设回调会按声明间隔被调度。",
    pf=[
        ("用 setInterval 做耗时不确定的任务", "回调堆积、漂移甚至重入", "改递归 setTimeout 或任务队列"),
        ("守护定时器阻止进程退出", "Timeout 仍是引用中的活跃句柄", "unref() 或退出流程里 clearTimeout"),
        ("以为 setTimeout(0) 会比 setImmediate 快", "顶层顺序受启动耗时影响", "在 IO 回调里才有确定的 check 先后"),
    ],
    q=[
        ("setInterval(fn, 100) 中 fn 耗时 150ms，会发生？", ["仍严格每 100ms 一次", "后续触发被推迟或合并，产生漂移", "自动并行执行两次", "抛错"], 1,
         "事件循环阶段被占住时，到期回调只能等待主线程空闲。"),
        ("想让定时器不再阻止进程退出，用？", ["clearTimeout", "unref()", "ref()", "setImmediate"], 1,
         "unref 把句柄从活跃引用计数里摘掉，定时器仍会在进程存活时触发。"),
    ],
    pr=("await sleep(30) 的实际等待时间通常是？", ["恰好 30.000ms", "略大于 30ms", "小于 30ms", "随机"], 1,
        "略大于 30ms", "延迟是最早检查时间，加上系统时钟粒度与调度开销，只会大于等于声明值。"),
    f=("const { signal } = new ___( )\nawait sleep(1000, 'x', { signal })", ["AbortController"], "创建可取消的信号源。",
       "timers/promises 接受 signal，取消时会以 AbortError 拒绝，便于统一错误边界。"),
    e=[
        ("基础：对比漂移", "分别用 setInterval 与递归 setTimeout 跑 5 轮，每轮人为忙等 30ms，打印实际间隔。", ["用 performance.now()", "观察是否堆积"], "const t = performance.now()\nsetInterval(() => console.log(performance.now() - t), 100)", "递归写法把下一次排在这次结束后，间隔更可控。"),
        ("进阶：给定时任务加取消", "用 AbortController 在进程收到 SIGTERM 时取消所有在途睡眠，并确认没有残留句柄。", ["监听 process.on('SIGTERM')", "catch AbortError"], "process.on('SIGTERM', () => controller.abort())", "优雅退出要求定时任务也能被中断，而不是等它自然到期。"),
    ],
    c4=["setTimeout 的延迟是最早检查时间，不是精确执行时间", "setInterval 在回调变慢时会漂移/堆积，递归 setTimeout 更可控", "unref 让定时器不阻止退出，clear* 才是真正取消", "timers/promises 配合 AbortSignal 可写出可取消的等待"],
    tm=("Timeout", "Node 定时器返回的对象，持有引用状态、可 clear、可 unref/ref，也参与进程退出判定。"),
    sm="定时器讲完，下一讲看另一条隐藏的并发通道：libuv 线程池。",
)

C[29] = dict(
    o="网络 IO 大多靠内核就绪通知，但文件 IO、DNS 查询、部分加密与压缩运算会提交到 libuv 的默认线程池。线程池打满时，表现常常是「所有请求一起变慢」，很容易被误判成网络或数据库故障。这一讲把它变成可测量的对象。",
    l="为什么 UV_THREADPOOL_SIZE 从 4 调到 8，某些接口压测结果明显变好，另一些完全不变？为什么 CPU 核数增加了却不建议无上限调大线程池？",
    s=[
        ("哪些 API 会占线程池", "fs 的大多数异步操作、dns.lookup、crypto.pbkdf2/scrypt/randomBytes 的部分路径、zlib 的异步方法会提交任务；而 net/http 的 socket 等待由内核与 epoll/kqueue 承担，不占线程。同步版本（*Sync）直接在主线程执行，也不占池。"),
        ("池大小与排队", "默认 4 个线程，任务按提交顺序排队。CPU 密集型任务放到池里只是换个地方占核，并不会凭空变快；池过大反而增加上下文切换与内存。诊断方式是压测时对比 UV_THREADPOOL_SIZE，并观察事件循环延迟是否同步升高。"),
    ],
    c=("并发提交线程池任务并观察耗时", r"""import { pbkdf2 } from 'node:crypto'
import { performance } from 'node:perf_hooks'
import { promisify } from 'node:util'

const hash = promisify(pbkdf2)
const N = 8
const t0 = performance.now()
await Promise.all(Array.from({ length: N }, (_, i) =>
  hash('pw', 'salt', 120000, 32, 'sha256').then(() => `job${i}`)))
console.log('并发任务数:', N)
console.log('总耗时(ms):', +(performance.now() - t0).toFixed(1))
console.log('线程池大小:', process.env.UV_THREADPOOL_SIZE || 4, '(默认)')
console.log('提示：分别用 UV_THREADPOOL_SIZE=1 / 4 / 8 运行对比')""", "并发任务数: 8\n总耗时(ms): 视机器与迭代次数而定\n线程池大小: 4 (默认)\n提示：分别用 UV_THREADPOOL_SIZE=1 / 4 / 8 运行对比"),
    cm=("同步与异步，占用完全不同", [
        ("同步 API", "const v = crypto.pbkdf2Sync('pw','salt',1e5,32,'sha256')", "直接在 JS 主线程执行，会阻塞事件循环。"),
        ("异步 API", "await promisify(crypto.pbkdf2)('pw','salt',1e5,32,'sha256')", "提交线程池，主线程可继续处理请求，但池会排队。"),
    ]),
    t=[("API 归属", ["操作", "承担者", "是否占主线程"], [
        ["http 请求等待", "内核 + libuv 轮询", "否"],
        ["fs.promises.readFile", "线程池", "否"],
        ["crypto.pbkdf2", "线程池", "否"],
        ["crypto.pbkdf2Sync", "JS 主线程", "是"],
        ["dns.lookup", "线程池", "否"],
    ])],
    p="线程池是「把无法用就绪通知表达的阻塞操作挪出主线程」的折中方案。它解决的是响应性，不是算力上限：N 个 CPU 密集任务在 4 个线程上仍是排队执行，只是主循环不被卡住。真正的 CPU 扩展要靠 worker_threads 或多进程。",
    pf=[
        ("把线程池当成 CPU 扩容手段", "它只是排队搬运任务", "CPU 密集任务用 worker/进程并控制并发"),
        ("UV_THREADPOOL_SIZE 调得过大", "上下文切换与内存上升", "按实际并发与核数压测取值"),
        ("把文件 IO 变慢误判为网络故障", "线程池排队会拖慢所有同类任务", "同时看池大小、任务数与事件循环延迟"),
    ],
    q=[
        ("下列哪项不占 libuv 线程池？", ["fs.readFile", "dns.lookup", "等待 HTTP 响应", "crypto.pbkdf2"], 2,
         "socket 就绪由内核通知，libuv 只负责轮询与回调分发。"),
        ("UV_THREADPOOL_SIZE 增大后，CPU 密集任务总耗时不一定下降，因为？", ["线程有上限", "任务仍在争抢 CPU，池只影响排队与响应性", "V8 限制", "Node 会忽略该变量"], 1,
         "池解决的是主线程不被阻塞，不是凭空增加算力。"),
    ],
    pr=("把 pbkdf2Sync 换成异步 pbkdf2 后，事件循环延迟会？", ["升高", "降低，但线程池可能排队", "不变", "变为 0"], 1,
        "降低，但线程池可能排队", "主线程不再被占住，代价是任务在池里等待调度。"),
    f=("# 调整 libuv 线程池大小\n___=8 node app.mjs", ["UV_THREADPOOL_SIZE"], "控制异步阻塞型 API 的并行度。",
       "必须在进程启动前设置，运行中修改无效；取值要压测，不是越大越好。"),
    e=[
        ("基础：做三组对比实验", "用 UV_THREADPOOL_SIZE=1/4/8 跑同一段 pbkdf2 压测，记录总耗时与事件循环延迟。", ["每次都在新进程里设置环境变量", "记录 CPU 核数"], "UV_THREADPOOL_SIZE=1 node bench.mjs", "对比结果会显示「响应性」与「总吞吐」不是同一件事。"),
        ("进阶：识别误判", "设计一个文件 IO 打满线程池、同时有健康检查接口的场景，说明为什么健康检查会超时，以及怎么改。", ["健康检查不要依赖线程池 API", "文件任务限速"], "// 健康检查只读内存状态，不做同步文件读取", "把关键路径从共享池里摘出来，是高可用设计里很实用的一招。"),
    ],
    c4=["文件/DNS/部分 crypto 与 zlib 走默认 4 线程的 libuv 池", "socket 等待由内核就绪通知承担，不占线程池", "池解决主线程响应性，不增加 CPU 算力", "UV_THREADPOOL_SIZE 需启动前设置并按压测取值"],
    tm=("UV_THREADPOOL_SIZE", "启动时读取的环境变量，决定 libuv 用于异步阻塞型任务的工作线程数量，默认 4。"),
    sm="线程池清楚了，下一讲回到 Promise 本身：thenable、组合器与未处理拒绝的细节。",
)

C[30] = dict(
    o="Promise 的基本状态机在 L1 讲过，这里补工程里真正会咬人的部分：thenable 的展开规则、组合器在失败与取消时的行为差异、以及 unhandledRejection 的检测时机。这些细节决定了批量任务、超时与重试是否可靠。",
    l="一个返回 { then(resolve) { ... } } 的对象能不能被 await？Promise.race 里超时之后原请求还在跑吗？为什么有的 rejection 只在下一轮循环才报未处理？把这三个问题答清，才算真的会用 Promise。",
    s=[
        ("thenable 与展开规则", "await / Promise.resolve 遇到带 then 方法的对象会异步调用它，把 resolve/reject 交给对方决定，并且防重入。这是跨库互操作的基础，也意味着一个「看起来像 Promise」的第三方对象可能永远不 settle——所以超时与取消必须自己加。"),
        ("组合器与未处理拒绝", "race 只取第一个 settled，其它任务仍在运行；any 忽略失败直到全部失败；allSettled 永远等全部完成。unhandledRejection 在「某轮循环结束时仍无 handler」才判定，晚一拍挂 catch 有时能消除告警，但这不该成为写法依赖。"),
    ],
    c=("thenable、race 超时与兜底", r"""const thenable = {
  then(resolve) { queueMicrotask(() => resolve('来自 thenable')) },
}
console.log('await thenable:', await thenable)

const slow = new Promise(r => setTimeout(() => r('慢请求完成'), 50))
const timeout = new Promise((_, j) =>
  setTimeout(() => j(new Error('timeout')), 10))
try {
  console.log(await Promise.race([slow, timeout]))
} catch (e) {
  console.log('race 结果:', e.message)
}
slow.then(v => console.log('原任务仍在跑:', v))

const settled = await Promise.allSettled([Promise.resolve(1), Promise.reject('x')])
console.log('allSettled:', settled.map(x => x.status).join(','))

process.on('unhandledRejection', r => console.log('兜底:', r))
Promise.reject('未挂 catch')""", "await thenable: 来自 thenable\nrace 结果: timeout\nallSettled: fulfilled,rejected\n兜底: 未挂 catch\n原任务仍在跑: 慢请求完成"),
    cm=("超时控制的两种写法", [
        ("race 包装", "await Promise.race([doWork(), timeout(10)])", "简单，但被放弃的任务仍在后台运行，可能写库或扣配额。"),
        ("AbortSignal", "await doWork({ signal: AbortSignal.timeout(10) })", "能把取消一路传到 IO 层，真正停止工作。"),
    ]),
    t=[("组合器对照", ["组合器", "成功条件", "其它任务"], [
        ["all", "全部成功", "失败后其余仍继续"],
        ["allSettled", "永远成功", "等全部结束"],
        ["race", "第一个 settled", "其余仍继续"],
        ["any", "第一个成功", "全部失败才 AggregateError"],
    ])],
    p="Promise 没有内建取消：一个 Promise 一旦开始，除非它自己响应外部信号，否则无法从外部终止。因此 race 实现的是「不再等待」，不是「取消」。生产里应把 AbortSignal 透传到 fetch、定时器、数据库驱动与业务循环，让取消成为协作式协议。",
    pf=[
        ("用 race 做超时就以为请求被取消", "原任务继续执行，可能产生副作用", "透传 AbortSignal 到 IO 层"),
        ("依赖「晚挂 catch」消除告警", "unhandledRejection 判定时机微妙", "创建时就挂 catch，或立即 await"),
        ("thenable 永不 settle 导致挂死", "第三方对象不调用 resolve", "一律加超时兜底"),
    ],
    q=[
        ("Promise.race 超时后，被放弃的任务会？", ["被自动取消", "继续运行直至完成", "抛 AbortError", "转为 allSettled"], 1,
         "race 只是不再等待它；取消需要 AbortSignal 协作。"),
        ("unhandledRejection 在什么时候被判定？", ["reject 的瞬间", "某轮循环结束时仍无处理器的 Promise", "进程退出时", "第一次 await 时"], 1,
         "晚一拍补 catch 可能消除告警，但依赖这个时序是脆弱写法。"),
    ],
    pr=("await { then(r) { r(1) } } 的结果是？", ["对象本身", "1", "undefined", "报错"], 1,
        "1", "await 会把 thenable 异步展开，由对方调用 resolve 决定最终值。"),
    f=("const signal = AbortSignal.___(1000)\nawait fetch(url, { signal })", ["timeout"], "生成会在指定时间后自动 abort 的信号。",
       "它让超时从「不再等待」变成「请求真的被中止」，且能一路传到下游。"),
    e=[
        ("基础：写一个可取消的超时", "实现 withTimeout(promise, ms)，要求超时后既能抛错又能让传入的 AbortController 触发取消。", ["race + controller.abort()", "finally 清理定时器"], "async function withTimeout(p, ms) {\n  const c = new AbortController()\n  const t = setTimeout(() => c.abort(), ms)\n  try { return await p(c.signal) } finally { clearTimeout(t) }\n}", "关键是把 signal 交给任务本身，而不是只包一层 race。"),
        ("进阶：对比四种组合器", "用同一组「成功/失败/慢」任务跑 all/allSettled/race/any，记录结果与耗时。", ["注意 all 的快速失败", "注意 any 的 AggregateError"], "console.log(await Promise.allSettled([ok(), bad(), slow()]))", "结果形态与耗时差异，决定了它们在批量接口里的适用场景。"),
    ],
    c4=["await 会异步展开 thenable，需防不 settle 的第三方对象", "race/any 放弃的任务仍在运行，取消必须靠 AbortSignal", "allSettled 保留部分结果，适合报表与批量导入", "unhandledRejection 在轮次末尾判定，创建时就该挂 catch"],
    tm=("协作式取消", "任务主动检查 AbortSignal 并自行停止，而不是被外部强制终止；这是 JS 异步取消的主流模型。"),
    sm="到这里，事件循环阶段的四块基石（循环、微任务、定时器、线程池）与 Promise 细节都齐了。下一讲进入全站最实用的一节：跨异步调用的上下文透传。",
)
