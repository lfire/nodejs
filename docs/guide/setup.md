---
title: 第 002 讲 环境与版本：Node LTS、版本管理与第一行代码
description: 能装好多版本 Node 并跑通第一个程序与调试器；导学 · 建立地图 · 入门 · 约 50 分钟
---

# 第 002 讲 · 环境与版本：Node LTS、版本管理与第一行代码

环境这一步最容易被跳过，也最容易在三个月后回来咬人：本机是 22，线镜像是 18，某个 API 行为不一致；或者全局装了一堆包，换台机器就复现不了。这一讲把版本管理、第一个程序和调试器一次配好，并说明为什么教程主线选 Node 20+ 的 LTS。

<StageHeader stage='导学 · 建立地图' level='入门' time='50 分钟' goal='能装好多版本 Node 并跑通第一个程序与调试器' prereq='第 001 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/002-setup.mjs`，在仓库根目录执行 `node examples/lessons/002-setup.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **环境**：先跑一次 `node -v`，输出 `v20` 或更高即可；如果提示找不到命令，先按[第 002 讲](/guide/setup)装好环境。这一讲的概念部分可以先读，代码等环境就绪再跑也不迟。
- **零基础提示**：若 `import`、`async`、对象字面量或终端命令看着陌生，先花 30 分钟读[编程地基](/foundation/)并做完页尾六道自测，再回来继续；主线 132 讲假定你会 JS 基本语法，那一页补的正是这段前提。
- **陌生名词**：这一讲会先遇到 事件循环、Isolate 等名字，它们都是后面阶段的主题，现在既不用记、也不用查。L0 只需要记住三件事：语言是 JavaScript、执行它的是引擎、给这门语言补上文件与网络能力的是运行时。
- **怎么练**：先跑通示例，按代码里 `console.log` 的先后顺序对照输出框；再按讲义里的小练习只改一处（数值、路径或开关），看是哪一行输出跟着变。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 为什么生产环境只认 LTS

版本这件事看起来只是装个软件，实际上决定了半年后你的项目还能不能被复现。Node 每年四月发布偶数主版本，十月进入 LTS，之后有约三十个月的维护窗口。生产环境选 LTS 而不是最新的 Current，是因为依赖的原生插件、监控探针和安全补丁都按 LTS 节奏验证。先把版本固定下来，再谈写代码，能省掉大量「在我机器上能跑」的排查。

「版本固定：两种粒度」不是两种可以互换的写法：机器级这一侧，切换本机默认版本，适合同时维护多个项目；项目级这一侧，声明约束与包管理器版本，CI 与协作者能对齐。

先把「LTS」的范围划清楚：Long-Term Support：偶数主版本进入长期维护窗口，持续获得安全与缺陷修复，适合生产环境。后面凡是用到这个词的判断，都以此处定义为准。

Node 的版本节奏是每年四月发一个偶数主版本，十月进入 LTS，之后约三十个月持续收到安全与缺陷修复。Current 版本能尝鲜但生态未必跟得上：原生插件要按 ABI 重编，APM 探针与部分 npm 包往往滞后。生产环境选 LTS 的本质是让依赖链与运维体系有稳定的验证窗口。

「常用启动参数」按「参数」划分：--watch 对应 文件变化后自动重启进程；--inspect / --inspect-brk 对应 打开 Inspector，后者在首行暂停；--env-file=.env 对应 从文件注入环境变量。后面几项同样落在这套划分里：--experimental-strip-types 对应 直接运行带类型注解的 TS（新版本）。最后一列「适用场景」依次是 本地开发迭代；断点、堆快照、CPU 剖析；本地配置，避免硬编码；轻量脚本，不引入编译链。

`process.versions` 里不只有 node，还有 v8、uv、openssl、zlib、ares 等依赖版本。排查兼容性时只看 `process.version` 往往不够：TLS 行为可能来自 openssl，DNS 行为来自 c-ares，事件循环行为来自 libuv。把这份指纹打进启动日志，线上对照能省掉大量猜测。

**常用启动参数**

| 参数 | 作用 | 适用场景 |
| --- | --- | --- |
| --watch | 文件变化后自动重启进程 | 本地开发迭代 |
| --inspect / --inspect-brk | 打开 Inspector，后者在首行暂停 | 断点、堆快照、CPU 剖析 |
| --env-file=.env | 从文件注入环境变量 | 本地配置，避免硬编码 |
| --experimental-strip-types | 直接运行带类型注解的 TS（新版本） | 轻量脚本，不引入编译链 |


### 版本节奏与 .nvmrc

**为什么是 LTS，以及版本怎么锁**

Node 每年 4 月发偶数主版本，10 月进入 LTS，维护约 30 个月。生产环境选 LTS 而不是 Current，是因为 ABI、依赖生态与安全补丁都按 LTS 节奏走。项目里用 .nvmrc 或 .node-version 固定版本，再在 `package.json` 写 engines 做提示。

<CodeTabs title='版本固定：两种粒度' :tabs='[{"label":"机器级","code":"# .nvmrc\n20.18.0\n\n# 使用：nvm use  # 读取当前目录的 .nvmrc","note":"切换本机默认版本，适合同时维护多个项目。"},{"label":"项目级","code":"{\n  \"engines\": { \"node\": \">=20 <23\" },\n  \"packageManager\": \"npm@10.8.2\"\n}","note":"声明约束与包管理器版本，CI 与协作者能对齐。"}]' />


### 第一行代码与调试入口


node 既能执行文件也能用 --eval 跑片段；--watch 会在文件变化后重启，--inspect 打开 Inspector 协议，让 Chrome DevTools 或编辑器接进来打断点。调试器不是出错才用，观察一次事件循环的调用栈比读十篇解释更快。

**打印环境指纹并验证调试协议可用**

```js
import os from 'node:os'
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
console.log('inspect 参数：node --inspect examples/lessons/002-setup.mjs')
```

<LineByLine title='逐行拆解 · 打印环境指纹并验证调试协议可用' code='import os from &#39;node:os&#39;\nimport { versions, platform, arch, execPath } from &#39;node:process&#39;\n\nconst info = {\n  node: versions.node,\n  v8: versions.v8,\n  uv: versions.uv,\n  platform: `${platform}/${arch}`,\n  cpus: os.availableParallelism(),\n  totalMemGB: +(os.totalmem() / 1024 ** 3).toFixed(1),\n  execPath,\n}\nconsole.log(JSON.stringify(info, null, 2))\nconsole.log(&#39;inspect 参数：node --inspect examples/lessons/002-setup.mjs&#39;)' :notes='["从 node:os 取到后面要用的能力；这是宿主提供的模块，不是语言内置。","从 node:process 取到后面要用的能力；这是宿主提供的模块，不是语言内置。","空行，把前后两段逻辑分开。","声明 info，保存后面步骤要用的值。","给对象填上 node 这个字段，值来自 versions.node。","给对象填上 v8 这个字段，值来自 versions.v8。","给对象填上 uv 这个字段，值来自 versions.uv。","给对象填上 platform 这个字段，值来自 `${platform}/${arch}`。","给对象填上 cpus 这个字段，值来自 os.availableParallelism(。","给对象填上 totalMemGB 这个字段，值来自 +(os.totalmem() / 1024 *。","给数组或对象填上这一项数据。","闭合上一段结构。","把 JSON.stringify(info, null, 2 打印到终端，用来核对这一步是否符合预期。","把 &#39;inspect 参数：node --inspect e 打印到终端，用来核对这一步是否符合预期。"]' />

<OutputBox title='打印环境指纹并验证调试协议可用 · 运行结果' output='{\n  &quot;node&quot;: &quot;20.x.x&quot;,\n  &quot;v8&quot;: &quot;11.x.x&quot;,\n  &quot;uv&quot;: &quot;1.x.x&quot;,\n  &quot;platform&quot;: &quot;darwin/arm64&quot;,\n  &quot;cpus&quot;: 8,\n  &quot;totalMemGB&quot;: 16.0,\n  &quot;execPath&quot;: &quot;&lt;Node 可执行文件路径&gt;&quot;\n}\ninspect 参数：node --inspect examples/lessons/002-setup.mjs' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 调试器不是出错才用

node 启动时先解析参数与环境变量，创建 V8 Isolate 和 Context，再由引导脚本把 process、Buffer、定时器等宿主对象挂到全局，最后才加载入口模块。所以你在文件第一行就能读 `process.versions`，并不是语言自带，而是宿主提前注入的。--watch 是进程级重启，模块内存状态不会保留；--inspect 则打开 Inspector 协议，让调试器读取调用栈与堆。

示例读取 `process.versions`、`os.availableParallelism` 和内存信息，打印成一份环境指纹。它同时演示了两件事：process 上的版本信息来自 Node 宿主，而 os 模块给出的是进程所在操作系统的能力。最后一行提示用 node --inspect 启动，可以在 DevTools 里看到这些全局对象在用户代码执行之前就已经存在。

node 启动时先创建 V8 Isolate 与 Context，再把 process、Buffer、定时器等宿主对象注入全局，最后加载入口模块。所谓「版本差异」，一部分来自 V8 的 ECMAScript 支持进度，一部分来自 Node 标准库本身的增删。因此 engines 只是约定，真正可复现要靠锁文件与容器镜像。

填空处要补的是 `versions`。process 上有一个汇总各依赖版本的对象。`process.versions` 同时含 node、v8、uv、openssl 等，排查兼容性问题时比只看 `process.version` 更有用。

「npm install 全局包装完，项目仍报找不到模块」的根因：全局包不在项目解析路径里。用本地 devDependencies 与 npx，不要依赖全局安装。

「本地能跑、CI 报错」的根因：Node 版本或锁文件不一致。固定 .nvmrc / engines，CI 用 npm ci 而不是 npm install。

常用启动参数各有边界：--watch 是进程级重启，模块内存状态不会保留，与前端 HMR 不是一回事；--inspect-brk 在首行暂停，适合观察启动期；--env-file 从文件注入配置，但密钥仍不应进仓库；--experimental-strip-types 之类实验标志不要用在生产。

一个项目里最好同时有三种约束：.nvmrc 或 .node-version 供版本管理器切换本机版本，`package.json` 的 engines 向协作者与 CI 声明范围，锁文件保证依赖树可复现。CI 里用 npm ci 而不是 npm install，前者严格按锁文件安装且不会改写它。调试器不要等出错才开，观察一次请求进入时的调用栈，比读十篇解释更能建立对启动过程的直觉。

**在本机复现这一讲**



```bash

node examples/lessons/002-setup.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/002-setup.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<CheckList id='L002' title='第 002 讲 · 落地自检' :items='["本机与项目的 Node 版本都能被明确固定","能用 --inspect 连上调试器并读到调用栈","知道 --watch 重启会清空内存状态"]' />

<StepBox title='Node LTS、版本管理与第一行代码 · 排查顺序' :steps='[{"title":"排查：npm install 全局包装完，项目仍报找不到模块","body":"根因：全局包不在项目解析路径里。修正：用本地 devDependencies 与 npx，不要依赖全局安装。"},{"title":"排查：本地能跑、CI 报错","body":"根因：Node 版本或锁文件不一致。修正：固定 .nvmrc / engines，CI 用 npm ci 而不是 npm install。"},{"title":"排查：--inspect 连不上","body":"根因：只监听了 127.0.0.1 或容器端口未映射。修正：容器内用 --inspect=0.0.0.0:9229 并映射端口。"}]' startLabel='从第一步开始' />

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| npm install 全局包装完，项目仍报找不到模块 | 全局包不在项目解析路径里 | 用本地 devDependencies 与 npx，不要依赖全局安装 |
| 本地能跑、CI 报错 | Node 版本或锁文件不一致 | 固定 .nvmrc / engines，CI 用 npm ci 而不是 npm install |
| --inspect 连不上 | 只监听了 127.0.0.1 或容器端口未映射 | 容器内用 --inspect=0.0.0.0:9229 并映射端口 |


## 验证你真的能切换与调试

这一章要真的动手装一次，而不是只看版本表。最省事的路径：① 从 nodejs.org 下载 LTS 安装包，装完在终端跑 `node -v` 确认；② 需要同时维护多个项目时再装版本管理器（macOS/Linux 用 nvm，Windows 用 nvm-windows），执行 `nvm install 20` 与 `nvm install 22` 各装一个；③ 在项目目录执行 `nvm use 20`，再跑一次 `node -v`，看到版本号变了才算真的切换成功；④ 把 `20.18.0` 写进 `.nvmrc`，以后进目录执行 `nvm use` 就会自动读它。调试器验证用 `node --inspect examples/lessons/002-setup.mjs`，在 Chrome 打开 `chrome://inspect` 能看到调用栈。不做这四步，「能装好多版本」就只是读过，不是会做。

你需要同时解决三件事：能在一台机器上切换多个 Node 版本、能让项目自己声明所需版本、能在代码跑偏时看到调用栈而不是靠 `console.log` 猜。这三件事对应版本管理器、`package.json` 的 engines 与 Inspector 调试协议。

「项目里同时有 .nvmrc 和 engines，各自解决什么？」的正确答案是「.nvmrc 给版本管理器切换本机版本，engines 向协作者/CI 声明约束」：engines 默认只是警告（可用 engine-strict 变强制），不会替你安装运行时。

调试器真正的能力不止打断点：Inspector 协议还能采 CPU profile、抓堆快照、看异步调用栈。建议在启动期设一个断点，观察 process、Buffer、全局定时器是在哪一层注入的；再对比直接运行时与 --inspect 下的行为差异，能建立对「宿主先于用户代码」的直观认识。

关于「node --watch `app.mjs` 修改文件后会发生什么？」，先自己给出判断再往下看：--watch 是进程级重启，模块状态不会保留；这点和前端 HMR 不同，写长连接服务时要特别注意。

「--inspect 连不上」的根因：只监听了 127.0.0.1 或容器端口未映射。容器内用 --inspect=0.0.0.0:9229 并映射端口。

「基础：给项目加版本约束」要验证的是：新建 .nvmrc 与 `package.json` 的 engines 字段，说明两者分别在哪一步生效。动手时把 「用 node -v 验证」、「engines 可用 npm 的 engine-strict 配置」 作为观察点。.nvmrc 影响本机版本管理器；engines 影响安装时的兼容性提示与 CI 校验。

版本切换的验证不止 node -v：还要跑一次 npm ci、一次原生模块加载、一次 APM 探针初始化。三者分别对应依赖树、ABI 与监控链路，任一失败都说明版本切换没有真正完成。

「进阶：用 Inspector 观察调用栈」要验证的是：在示例代码里设一个断点，查看 process 对象是在哪一层注入的，并截一张调用栈。动手时把 「node --inspect-brk」、「Chrome 打开 chrome://inspect」 作为观察点。调用栈会经过模块加载与 C++ 绑定的边界，能直观看到宿主对象先于用户代码存在。

<Exercise title='基础：给项目加版本约束' task='新建 .nvmrc 与 package.json 的 engines 字段，说明两者分别在哪一步生效。' :hints='["用 node -v 验证","engines 可用 npm 的 engine-strict 配置"]' solution='echo &#39;20.18.0&#39; &gt; .nvmrc' explain='.nvmrc 影响本机版本管理器；engines 影响安装时的兼容性提示与 CI 校验。' />

<Exercise title='进阶：用 Inspector 观察调用栈' task='在示例代码里设一个断点，查看 process 对象是在哪一层注入的，并截一张调用栈。' :hints='["node --inspect-brk","Chrome 打开 chrome://inspect"]' solution='// 在 DevTools 的 Sources 面板打断点\nconsole.log(process.versions.node)' explain='调用栈会经过模块加载与 C++ 绑定的边界，能直观看到宿主对象先于用户代码存在。' />

<Predict no='002-1' q='node --watch app.mjs 修改文件后会发生什么？' :options='["重启整个进程","热替换内存里的模块","只重新编译改动的函数","没有任何变化"]' answer='0' output='重启整个进程' explain='--watch 是进程级重启，模块状态不会保留；这点和前端 HMR 不同，写长连接服务时要特别注意。' />

<FillBlank no='002-2' tpl='console.log(process.___.node) // 读取 Node 版本' :answers='["versions"]' hint='process 上有一个汇总各依赖版本的对象。' explain='process.versions 同时含 node、v8、uv、openssl 等，排查兼容性问题时比只看 process.version 更有用。' />

<Quiz no='002-3' q='为什么生产项目优先选 LTS？' :options='["LTS 版本性能一定更高","LTS 有更长的维护窗口与更稳定的 ABI/生态兼容","LTS 不允许使用 ESM","LTS 不需要锁文件"]' answer='1' explain='LTS 的价值在可预期的维护周期与生态兼容，不是性能或语法限制。' />

<Quiz no='002-4' q='项目里同时有 .nvmrc 和 engines，各自解决什么？' :options='["两者完全相同","engines 会自动安装 Node",".nvmrc 给版本管理器切换本机版本，engines 向协作者/CI 声明约束",".nvmrc 只影响 npm"]' answer='2' explain='engines 默认只是警告（可用 engine-strict 变强制），不会替你安装运行时。' />


## 环境这一步的三条底线

nvm、fnm、volta 这类版本管理器的差别在切换粒度与速度：nvm 改 shell 环境变量，fnm 用 Rust 实现更快，volta 会把 Node 与包管理器版本一起钉在项目上。项目里同时放 .nvmrc（或 .node-version）与 `package.json` 的 engines，前者给本机工具读，后者给协作者与 CI 判定，职责不要混。

「为什么生产项目优先选 LTS？」的正确答案是「LTS 有更长的维护窗口与更稳定的 ABI/生态兼容」：LTS 的价值在可预期的维护周期与生态兼容，不是性能或语法限制。

把 .nvmrc、engines、锁文件与 CI 的 setup-node 对齐，是四种约束落在同一版本上的检查。常见漂移是 CI 用 latest 而本机用 LTS，构建产物因此与本地不一致。

环境配好之后，教程里所有示例都默认跑在 Node 20+ 的 ESM 下。下一步我们不再看工具，而是跟着一条命令走进 Node 内部。

环境这层的验收判据可以很朴素：换一台干净机器、只按 README 的步骤操作，能否复现同一个版本、同一棵依赖树、同一份运行结果。做不到就说明约束还留在口头或本机配置里。

本讲的核心结论：偶数版本 10 月进 LTS，生产选 LTS 而不是 Current；.nvmrc 管本机切换，engines 管项目声明，锁文件管依赖可复现；--watch 是进程级重启，不保留模块状态；--inspect 走 Inspector 协议，断点/堆快照/CPU 剖析都从这里进。

调试器的进阶用法：在 CPU profile 里找启动期热点，在堆快照里看引导阶段已分配的对象，在异步栈里看 bootstrap 的调用链。三者把「启动」从黑盒变成可观察的分段过程。

<KnowledgeCard title='第 002 讲 · 一页纸速记' :points='["偶数版本 10 月进 LTS，生产选 LTS 而不是 Current",".nvmrc 管本机切换，engines 管项目声明，锁文件管依赖可复现","--watch 是进程级重启，不保留模块状态","--inspect 走 Inspector 协议，断点/堆快照/CPU 剖析都从这里进"]' :pitfalls='["npm install 全局包装完，项目仍报找不到模块","本地能跑、CI 报错","--inspect 连不上"]' summary='环境配好之后，教程里所有示例都默认跑在 Node 20+ 的 ESM 下。下一步我们不再看工具，而是跟着一条命令走进 Node 内部。' />


<CheckList id='LESSON-002' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「偶数版本 10 月进 LTS，生产选 LTS 而不是 Current」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/002-setup.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：给项目加版本约束」：新建 .nvmrc 与 package.json 的 engines 字段，说明两者分别在哪一步生效。","遇到「npm install 全局包装完，项目仍报找不到模块」时，能说出原因并给出修正：用本地 devDependencies 与 npx，不要依赖全局安装"]' />

---

配套示例：`examples/lessons/002-setup.mjs`，运行 `node examples/lessons/002-setup.mjs` 即可复现本讲主示例。

[上一讲](/guide/what-is-nodejs) · [返回课程总目录](/guide/curriculum) · [下一讲](/guide/execution-model)
