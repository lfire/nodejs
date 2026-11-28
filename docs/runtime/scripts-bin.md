---
title: 第 022 讲 npm scripts、生命周期与 bin 全局指令
description: 能把命令行工具注册成可全局执行的指令；运行时、模块与包 · 基础 · 约 45 分钟
---

# 第 022 讲 · npm scripts、生命周期与 bin 全局指令

npm scripts 不只是快捷方式，它有一套确定的生命周期与 PATH 规则：pre/post 钩子自动执行，node_modules/.bin 被临时加入 PATH，参数可以用 -- 透传。理解这些，才能把一个脚本变成能全局调用的 bin 指令。

<StageHeader stage='运行时、模块与包' level='基础' time='45 分钟' goal='能把命令行工具注册成可全局执行的指令' prereq='第 020 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/022-scripts-bin.mjs`，在仓库根目录执行 `node examples/lessons/022-scripts-bin.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 45 分钟，建议 14 分钟读讲义、22 分钟跑与改示例、9 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## scripts 不只是快捷方式

npm scripts 不只是快捷方式，它有一套确定的执行环境。理解 PATH 注入、pre/post 钩子和参数透传，才能把脚本变成能全局调用的 bin 命令，而不是一堆散落的字符串。

为什么 npm run build 之前没写 prebuild 却也跑了检查？为什么在 scripts 里能直接写 vitepress 而不用 npx？为什么自己的命令加了 bin 还是提示找不到？

参数透传用 -- 分隔：npm run test -- --grep async 中，-- 之后的 --grep async 交给脚本而不是 npm 自己消费。跨平台脚本避免 shell 特有语法（如 &gt; 重定向、$VAR 展开），改用 Node 脚本或 cross-env 之类工具，否则 Windows 上会失败。

先把「shebang」的范围划清楚：脚本首行的 #!/usr/bin/env node，告诉操作系统用哪个解释器执行该文件。后面凡是用到这个词的判断，都以此处定义为准。

填空处要补的是 `bin`。把包内文件注册成可执行命令。安装时 npm 在 .bin 目录创建链接；全局安装则链到全局可执行目录。

**观察脚本注入的环境与 PATH**

```js
import { execFileSync } from 'node:child_process'

console.log('npm 注入的包变量示例:', process.env.npm_package_name || '(直接运行时为空)')
console.log('PATH 含 .bin:', (process.env.PATH || '').includes('node_modules/.bin'))

const out = execFileSync(process.execPath, ['--version'], { encoding: 'utf8' }).trim()
console.log('子进程 node 版本:', out)
console.log('参数透传示意: npm run test -- --grep async')
console.log('生命周期示意: prebuild -> build -> postbuild')
```

<OutputBox title='观察脚本注入的环境与 PATH · 运行结果' output='npm 注入的包变量示例: (直接运行时为空)\nPATH 含 .bin: false\n子进程 node 版本: v20.x.x\n参数透传示意: npm run test -- --grep async\n生命周期示意: prebuild -&gt; build -&gt; postbuild' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## npm 执行脚本时注入了什么

配套示例是用 `node` **直接**跑的，所以你会看到 `npm 注入的包变量示例: (直接运行时为空)` 与 `PATH 含 .bin: false`。这两行不是说 npm 不注入，而是说「此刻没有经 npm 启动」。把同一段打印放进 `npm run check` 再执行，就能看到 `npm_package_*` 有值、PATH 里多了 `node_modules/.bin`。这也是排查环境变量类问题最直接的办法：先确认执行者是谁，再判断变量该不该有值。

npm 执行脚本时临时把 node_modules/.bin 加进 PATH，并注入 npm_package_* 环境变量，所以局部安装的 CLI 可以直接写名字。pre&lt;name&gt;/post&lt;name&gt; 自动成对触发，prepare 在 install 与 publish 前运行。参数用 -- 与 npm 自己的参数分开。

npm scripts 的执行环境有三条规则：node_modules/.bin 被临时加入 PATH，npm_package_* 变量被注入，pre&lt;name&gt;/post&lt;name&gt; 按名字自动成对触发。局部安装的 CLI 因此可以直接写名字调用，不需要 npx 前缀或全局安装。

「生命周期钩子」按「钩子」划分：pre&lt;name&gt; 对应 同名脚本之前；post&lt;name&gt; 对应 同名脚本之后；prepare 对应 npm install / publish 前。后面几项同样落在这套划分里：prepublishOnly 对应 仅 publish 前。最后一列「典型用途」依次是 预检查、生成代码；产物校验、通知；构建 dist；最终校验。

生命周期钩子的触发点不同：prepublishOnly 只在 publish 前，prepare 在 install 与 publish 前，prepack/postpack 围绕打包。把重构建放进 prepare 会让每次 npm install 都变慢；把 E2E 放进 pre-commit 会让钩子被绕过。按耗时分配到不同执行点。

关于「npm run test -- --grep async 里的 -- 作用是？」，先自己给出判断再往下看：npm 会把自己消费的参数与传给脚本的参数用 -- 分开。

动手验证时，「基础：写一组带钩子的脚本」对应的是：给项目加 precheck / check / postcheck，观察执行顺序并说明失败时后续钩子是否运行。


### PATH 里的 node_modules/.bin

**scripts 的执行环境**

npm 执行脚本时会把 node_modules/.bin 加到 PATH，注入 npm_package_* 环境变量，并用 shell 执行字符串。因此局部安装的 CLI 可以直接调用；跨平台要避免依赖 shell 特有语法，或用 Node 脚本代替。


### pre / post 钩子自动成对

**生命周期与 bin**

pre&lt;name&gt; / post&lt;name&gt; 会成对自动触发；prepare 在打包与本地安装时运行，适合构建。bin 字段把文件注册成命令，安装时生成软链接；入口首行必须有 shebang，且文件需有可执行权限语义。

<CodeTabs title='把脚本暴露成全局指令' :tabs='[{"label":"package.json","code":"{\n  \"bin\": { \"hello\": \"./bin/cli.mjs\" }\n}","note":"安装时生成指向该文件的命令链接。"},{"label":"入口文件","code":"#!/usr/bin/env node\nconsole.log(&#39;hello from&#39;, process.argv.slice(2))","note":"shebang 决定用哪个解释器执行，缺了就无法直接运行。"}]' />

**生命周期钩子**

| 钩子 | 触发时机 | 典型用途 |
| --- | --- | --- |
| pre&lt;name&gt; | 同名脚本之前 | 预检查、生成代码 |
| post&lt;name&gt; | 同名脚本之后 | 产物校验、通知 |
| prepare | npm install / publish 前 | 构建 dist |
| prepublishOnly | 仅 publish 前 | 最终校验 |


## bin 字段与 shebang 的分工

npm scripts 的价值在于「所有工具都认识同一个入口」：编辑器、CI、钩子调用的是同一条命令。bin 则把入口从项目内提升到系统 PATH，解析靠 `package.json` 的 bin 字段与 npm 创建的链接，和 Node 模块解析是两套机制。

bin 注册成命令需要三件事同时成立：`package.json` 的 bin 字段指向入口、入口首行 shebang、文件在 files 白名单里被发布。npm link 会在全局创建指向当前目录的链接，适合开发期验证；改代码后无需重新 link，但入口路径变了要重新声明。

「入口文件缺少 shebang 会导致？」的正确答案是「bin 命令无法被系统直接执行」：系统不知道该用哪个解释器；npm 只会创建链接，不会补解释器声明。

「scripts 里能直接调用局部 CLI 的原因是？」的正确答案是「npm 临时把 node_modules/.bin 加入 PATH」：这是 npm 的执行环境注入，不是 Node 的模块解析能力。

收束时把 CLI 与第 25 讲的综合实战连起来：scripts 解决项目内命令组织，bin 解决对外发布可执行命令。两者都依赖 PATH 与 shebang 这两个基础机制。

动手验证时，「进阶：发布一个最小 CLI」对应的是：写带 shebang 的入口、配置 bin 与 files，用 npm link 在全局验证命令可用。


## Windows 上的 shell 语法陷阱

「scripts 里写 shell 专属语法，Windows 上失败」的根因：跨平台 shell 差异。改用 Node 脚本或 cross-env 之类工具。

「bin 命令安装了却执行不了」的根因：缺 shebang 或文件未被发布。首行加 #!/usr/bin/env node，检查 files 白名单。

把门禁串成一条 check 命令（npm run lint && npm run typecheck && npm run test），让编辑器、提交前钩子与 CI 共用。&& 保证失败即停；命令写在 scripts 里，避免 CI 复制粘贴出一版逐渐漂移的脚本列表。

「prepare 里做了重构建导致安装很慢」的根因：prepare 在每次本地 install 都跑。重构建放 prepublishOnly，本地用显式 build。

验证参数透传：npm run test -- --grep async 中，-- 之后的内容应到达脚本；再在 Windows 与 macOS 各跑一次含环境变量的脚本，确认没有 shell 语法依赖。

关于「scripts 的执行环境」：npm 执行脚本时会把 node_modules/.bin 加到 PATH，注入 npm_package_* 环境变量，并用 shell 执行字符串。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| scripts 里写 shell 专属语法，Windows 上失败 | 跨平台 shell 差异 | 改用 Node 脚本或 cross-env 之类工具 |
| bin 命令安装了却执行不了 | 缺 shebang 或文件未被发布 | 首行加 #!/usr/bin/env node，检查 files 白名单 |
| prepare 里做了重构建导致安装很慢 | prepare 在每次本地 install 都跑 | 重构建放 prepublishOnly，本地用显式 build |


## 把脚本发布成全局命令

「把脚本暴露成全局指令」不是两种可以互换的写法：`package.json这一侧`，安装时生成指向该文件的命令链接；入口文件这一侧，shebang 决定用哪个解释器执行，缺了就无法直接运行。

「进阶：发布一个最小 CLI」要验证的是：写带 shebang 的入口、配置 bin 与 files，用 npm link 在全局验证命令可用。动手时把 「npm link 会创建全局链接」、「改代码后无需重新 link」 作为观察点。验证重点是 PATH 与 shebang，而不是 Node 能否解析模块。

跨平台脚本不要依赖 shell 特有语法，改用 Node 脚本或专用工具。bin 入口首行必须有 shebang，且文件要进 files 白名单；prepare 里不宜放重构建，那会拖慢每次本地安装。聚合一条 check 命令让编辑器、钩子与 CI 共用。

「基础：写一组带钩子的脚本」要验证的是：给项目加 precheck / check / postcheck，观察执行顺序并说明失败时后续钩子是否运行。动手时把 「用 && 或独立脚本」、「注意 pre 失败会中断」 作为观察点。任一环节非零退出会中断后续钩子，这正是门禁期望的行为。

把钩子和发布流程连起来：prepare 会在本地 install 与 publish 前都触发，重构建放这里会拖慢日常开发；prepublishOnly 只在发布前，更适合打包产物。

关于「生命周期与 bin」：pre&lt;name&gt; / post&lt;name&gt; 会成对自动触发；prepare 在打包与本地安装时运行，适合构建。

**在本机复现这一讲**



```bash

node examples/lessons/022-scripts-bin.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/022-scripts-bin.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<CheckList id='L022' title='第 022 讲 · 落地自检' :items='["验证「scripts 里写 shell 专属语法，Windows 上失败」不会复现：改用 Node 脚本或 cross-env 之类工具","验证「bin 命令安装了却执行不了」不会复现：首行加 #!/usr/bin/env node，检查 files 白名单","完成练习「基础：写一组带钩子的脚本」"]' />

<StepBox title='npm scripts、生命周期与… · 排查顺序' :steps='[{"title":"排查：scripts 里写 shell 专属语法，Windows 上失败","body":"根因：跨平台 shell 差异。修正：改用 Node 脚本或 cross-env 之类工具。"},{"title":"排查：bin 命令安装了却执行不了","body":"根因：缺 shebang 或文件未被发布。修正：首行加 #!/usr/bin/env node，检查 files 白名单。"},{"title":"排查：prepare 里做了重构建导致安装很慢","body":"根因：prepare 在每次本地 install 都跑。修正：重构建放 prepublishOnly，本地用显式 build。"}]' startLabel='从第一步开始' />

<Exercise title='基础：写一组带钩子的脚本' task='给项目加 precheck / check / postcheck，观察执行顺序并说明失败时后续钩子是否运行。' :hints='["用 &amp;&amp; 或独立脚本","注意 pre 失败会中断"]' solution='&quot;precheck&quot;: &quot;echo prepare&quot;,\n&quot;check&quot;: &quot;node -e \&quot;console.log(&#39;run&#39;)\&quot;&quot;,\n&quot;postcheck&quot;: &quot;echo done&quot;' explain='任一环节非零退出会中断后续钩子，这正是门禁期望的行为。' />

<Exercise title='进阶：发布一个最小 CLI' task='写带 shebang 的入口、配置 bin 与 files，用 npm link 在全局验证命令可用。' :hints='["npm link 会创建全局链接","改代码后无需重新 link"]' solution='#!/usr/bin/env node\nconsole.log(process.argv.slice(2))' explain='验证重点是 PATH 与 shebang，而不是 Node 能否解析模块。' />

<Predict no='022-1' q='npm run test -- --grep async 里的 -- 作用是？' :options='["把后续参数原样透传给脚本","注释掉后面内容","强制重新安装","切换运行模式"]' answer='0' output='把后续参数原样透传给脚本' explain='npm 会把自己消费的参数与传给脚本的参数用 -- 分开。' />

<FillBlank no='022-2' tpl='&quot;___&quot;: { &quot;mycli&quot;: &quot;./bin/cli.mjs&quot; }' :answers='["bin"]' hint='把包内文件注册成可执行命令。' explain='安装时 npm 在 .bin 目录创建链接；全局安装则链到全局可执行目录。' />

<Quiz no='022-3' q='scripts 里能直接调用局部 CLI 的原因是？' :options='["全局安装过","npm 临时把 node_modules/.bin 加入 PATH","V8 自动解析","package.json 自动补全"]' answer='1' explain='这是 npm 的执行环境注入，不是 Node 的模块解析能力。' />

<Quiz no='022-4' q='入口文件缺少 shebang 会导致？' :options='["只是警告","自动降级为 .cjs","bin 命令无法被系统直接执行","安装失败"]' answer='2' explain='系统不知道该用哪个解释器；npm 只会创建链接，不会补解释器声明。' />


## 所有工具都认识同一个入口才有门禁

命令行工具能发布了，接下来进入二进制与文件：Buffer 和 fs 是服务端数据的底层。

把 scripts 和第 65 讲的门禁、第 117 讲的流水线连起来：同一条 check 命令在编辑器、钩子与 CI 三处执行，规则不会漂移。

本讲的核心结论：npm 执行 scripts 时注入 PATH 与 npm_package_* 环境变量；pre/post 自动成对触发，prepare 在 install/publish 前运行；bin 命令需要 shebang 且文件要进发布白名单；-- 用于把参数原样透传给脚本。

<KnowledgeCard title='第 022 讲 · 一页纸速记' :points='["npm 执行 scripts 时注入 PATH 与 npm_package_* 环境变量","pre/post 自动成对触发，prepare 在 install/publish 前运行","bin 命令需要 shebang 且文件要进发布白名单","-- 用于把参数原样透传给脚本"]' :pitfalls='["scripts 里写 shell 专属语法，Windows 上失败","bin 命令安装了却执行不了","prepare 里做了重构建导致安装很慢"]' summary='命令行工具能发布了，接下来进入二进制与文件：Buffer 和 fs 是服务端数据的底层。' />


<CheckList id='LESSON-022' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「npm 执行 scripts 时注入 PATH 与 npm_package_* 环境变量」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/022-scripts-bin.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：写一组带钩子的脚本」：给项目加 precheck / check / postcheck，观察执行顺序并说明失败时后续钩子是否运行。","遇到「scripts 里写 shell 专属语法，Windows 上失败」时，能说出原因并给出修正：改用 Node 脚本或 cross-env 之类工具"]' />

---

配套示例：`examples/lessons/022-scripts-bin.mjs`，运行 `node examples/lessons/022-scripts-bin.mjs` 即可复现本讲主示例。

[上一讲](/runtime/dependency-tree) · [返回课程总目录](/guide/curriculum) · [下一讲](/runtime/buffer)
