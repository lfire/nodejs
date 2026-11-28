---
title: 第 126 讲 实战一：打造自己的脚手架工具
description: 能用参数解析与交互式问答做出可发布的脚手架；工程实战贯穿线 · 进阶 · 约 60 分钟
---

# 第 126 讲 · 实战一：打造自己的脚手架工具

贯穿线第一个里程碑：从零打造一个可发布的脚手架工具。它把参数解析、交互式问答、远程模板下载、进度反馈、npm bin 与发布清单串成一次完整交付，也是第 022/025 讲的工程化升级版。

<StageHeader stage='工程实战贯穿线' level='进阶' time='60 分钟' goal='能用参数解析与交互式问答做出可发布的脚手架' prereq='第 025 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/126-scaffold-cli.mjs`，在仓库根目录执行 `node examples/lessons/126-scaffold-cli.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **贯穿项目落点**：这一讲是七个里程碑之一，示例是同一套系统的一次快照，不是独立小脚本。按[L14 阶段导览](/projects/)的目录约定把它搬进自己的仓库，再用同一组契约测试证明行为没变。
- **时间怎么分配**：这一讲标注约 60 分钟，建议 18 分钟读讲义、30 分钟跑与改示例、12 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 第一个里程碑：把 Node 工具做成可发布的包

第一个里程碑：把 Node 工具做成可发布的脚手架包。它把参数解析、交互式问答、远程模板下载、进度反馈与发布清单串成一次完整交付。

命令怎么注册成全局指令？参数与交互式问答怎么分工？模板下载失败后目录里留下半个项目怎么办？

脚手架是「用 Node 写 Node 工具」的完整闭环：每一个知识点都能在这个小项目里找到落点。它同时也是后面六个里程碑的入口——后续项目都用这个脚手架初始化。

**里程碑验收**

| 项 | 判据 | 对应能力 |
| --- | --- | --- |
| 全局可用 | npm link 后命令可执行 | bin + shebang |
| 参数与帮助 | --help 完整、缺参数有提示 | argv 解析 |
| 失败无残留 | 下载失败清理临时目录 | 原子写入 |
| 可发布 | dry-run 含 bin/src | 发布清单 |

<CheckList id='L126' title='第 126 讲 · 落地自检' :items='["验证「直接在目标目录写文件」不会复现：临时目录 + rename","验证「把逻辑全写进 bin」不会复现：拆核心模块","完成练习「基础：补交互式问答」"]' />


## bin 管 argv，核心拆四个模块

**命令结构**

bin 只负责解析 argv 与退出码；核心拆成 args（参数）、prompt（问答）、fetchTemplate（下载）、render（渲染）四个模块。commander 之类负责 help/version 与选项，缺必填参数时进入问答而不是直接报错。

bin 只管 argv 与退出码，核心拆成 args、prompt、fetchTemplate、render 四个模块。模板先下载到临时目录、校验后再 rename 到目标，同目录重命名是原子操作，失败不会留下半个项目。

脚手架四模块的分工：bin 管 argv 与退出码，args 做纯解析，prompt 负责交互补缺，core 执行下载与渲染。核心逻辑不引用 process，才能被单测直接 import；--yes 让脚本场景完全非交互。

「bin 入口缺少 shebang 会？」的正确答案是「全局命令无法被系统直接执行」：系统不知道用哪个解释器。


## 参数与 --help 是主路径

「里程碑验收」按「项」列出 4 项；「判据」一列依次是 npm link 后命令可执行、--help 完整、缺参数有提示、下载失败清理临时目录，对应的「项」是 全局可用、参数与帮助、失败无残留。

关于「`parseArgs(['demo','--template','ts'])` 的 template 是？」，先自己给出判断再往下看：--template 的下一个参数被读入 template 字段。

验证模板校验：下载后校 hash 再渲染，模板变量注入要防路径穿越（文件名来自模板而非用户输入）。

本讲的核心结论：脚手架分层：bin 管 argv/退出码，核心管问答/下载/渲染；临时目录 + rename 保证失败无残留；bin/files/engines + --dry-run 保证可发布；参数是主路径，问答补缺，--yes 支持自动化。

动手验证时，「基础：补交互式问答」对应的是：缺少项目名或模板时进入问答，并支持 --yes 跳过全部提问。


## 可靠性与发布

发布清单验证分两步：npm publish --dry-run 看 bin 与 src 是否在清单里，npm link 后换到另一个目录执行命令，验证 PATH 与 shebang 真的生效。两步分别覆盖包内容与安装后可运行。

「直接在目标目录写文件」的根因：中途失败留下半个项目。临时目录 + rename。

「基础：补交互式问答」要验证的是：缺少项目名或模板时进入问答，并支持 --yes 跳过全部提问。动手时把 「用 readline 提问」、「--yes 用默认值」 作为观察点。问答是补缺而不是替代参数，脚本场景仍要能全自动。


## 临时目录 + rename 保证失败无残留

临时目录 + rename 是失败无残留的关键：下载到 tmp、校验完整性与模板变量、再原子替换到目标目录。失败时递归清理 tmp 并以非零码退出；直接往目标目录写，中途失败会留下半个项目。

填空处要补的是 `rename`。把准备好的临时目录一次性替换到目标位置。它与第 024 讲的原子写是同一套思路。

把临时文件命名与并发连起来：多个进程同时初始化时，tmp 名要含 pid 与随机串，否则互相覆盖。

动手验证时，「进阶：接远程模板」对应的是：从 Git 仓库下载模板，校验校验和后渲染变量，失败清理临时目录。

**脚手架的参数与模板落地流程**

```js
import { mkdtemp, rename, rm, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

function parseArgs(argv) {
  const out = { name: '', template: 'basic', force: false }
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--template') out.template = argv[++i]
    else if (argv[i] === '--force') out.force = true
    else if (!argv[i].startsWith('-') && !out.name) out.name = argv[i]
  }
  if (!out.name) throw new Error('缺少项目名；用法: create-app <name> [--template t]')
  return out
}
async function scaffold(argv, targetRoot = tmpdir()) {
  const opt = parseArgs(argv)
  const temp = await mkdtemp(join(targetRoot, 'scaffold-'))
  try {
    await writeFile(join(temp, 'package.json'), JSON.stringify({ name: opt.name, template: opt.template }, null, 2))
    await writeFile(join(temp, 'README.md'), '# ' + opt.name + '\n')
    const target = join(targetRoot, opt.name)
    await rename(temp, target)
    console.log('已创建:', target, '模板:', opt.template)
    return target
  } catch (e) {
    await rm(temp, { recursive: true, force: true })
    console.log('失败已清理临时目录:', e.message)
    throw e
  }
}
console.log(parseArgs(['demo', '--template', 'ts']))
console.log('流程: 参数 -> 问答补缺 -> 临时目录下载 -> 校验 -> rename -> 清理')
```

<OutputBox title='脚手架的参数与模板落地流程 · 运行结果' output='{ name: &#39;demo&#39;, template: &#39;ts&#39;, force: false }\n流程: 参数 -&gt; 问答补缺 -&gt; 临时目录下载 -&gt; 校验 -&gt; rename -&gt; 清理' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 远程模板要超时、校验与清理

远程模板要处理超时、校验和与重试：用 `AbortSignal.timeout` 控制下载窗口，校验 hash 后再渲染，模板里的变量注入要防路径穿越（文件名来自模板而非用户输入）。

「下载失败只打印错误不清理」的根因：临时文件累积。catch 里递归清理。

「进阶：接远程模板」要验证的是：从 Git 仓库下载模板，校验校验和后渲染变量，失败清理临时目录。动手时把 「下载到临时目录」、「超时与重试」 作为观察点。网络是不可靠输入，超时、校验与清理缺一不可。

收束时把这一讲与第 25 讲 CLI 包、第 127 讲基线服务器连起来：第一块基石决定后面每次重构的成本。

关于「命令结构」：bin 只负责解析 argv 与退出码；核心拆成 args（参数）、prompt（问答）、fetchTemplate（下载）、render（渲染）四个模块。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 直接在目标目录写文件 | 中途失败留下半个项目 | 临时目录 + rename |
| 把逻辑全写进 bin | 无法测试与复用 | 拆核心模块 |
| 下载失败只打印错误不清理 | 临时文件累积 | catch 里递归清理 |


## 跑 npm link 与 publish --dry-run

发布前做两步验证，分别覆盖「包里有什么」和「装完能不能跑」。先执行 npm publish --dry-run，逐行核对打印出的文件清单：bin 指向的入口、src 或 dist 目录、README 与 LICENSE 都要在列，而测试、缓存与本地配置应被 files 或 .npmignore 排除。再执行 npm link，换到一个与项目无关的空目录里运行全局命令，确认 shebang 被系统识别、PATH 解析到正确的可执行文件、缺参数时能打印帮助而不是堆栈。只做第一步会发现不了 shebang 缺失，只做第二步会发现不了漏发布的文件。


下载到临时目录、校验后再原子移动到目标目录；失败清理临时文件并给出非零退出码。配置 bin/files/engines、补 --help 与 --dry-run，最后用 npm link 与 publish --dry-run 双验证。

「脚手架先写临时目录再 rename 的主要收益是？」的正确答案是「失败不污染目标目录，落地是原子操作」：同目录 rename 是原子替换，读者只看到完整结果。

「把逻辑全写进 bin」的根因：无法测试与复用。拆核心模块。

关于「可靠性与发布」：下载到临时目录、校验后再原子移动到目标目录；失败清理临时文件并给出非零退出码。

**在本机复现这一讲**



```bash

node examples/lessons/126-scaffold-cli.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/126-scaffold-cli.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<StepBox title='打造自己的脚手架工具 · 排查顺序' :steps='[{"title":"排查：直接在目标目录写文件","body":"根因：中途失败留下半个项目。修正：临时目录 + rename。"},{"title":"排查：把逻辑全写进 bin","body":"根因：无法测试与复用。修正：拆核心模块。"},{"title":"排查：下载失败只打印错误不清理","body":"根因：临时文件累积。修正：catch 里递归清理。"}]' startLabel='从第一步开始' />

<Exercise title='基础：补交互式问答' task='缺少项目名或模板时进入问答，并支持 --yes 跳过全部提问。' :hints='["用 readline 提问","--yes 用默认值"]' solution='if (!opt.name &amp;&amp; !opt.yes) opt.name = await ask(&#39;项目名?&#39;)' explain='问答是补缺而不是替代参数，脚本场景仍要能全自动。' />

<Exercise title='进阶：接远程模板' task='从 Git 仓库下载模板，校验校验和后渲染变量，失败清理临时目录。' :hints='["下载到临时目录","超时与重试"]' solution='await download(url, temp, { signal: AbortSignal.timeout(10000) })' explain='网络是不可靠输入，超时、校验与清理缺一不可。' />

<Predict no='126-1' q='parseArgs([&#39;demo&#39;,&#39;--template&#39;,&#39;ts&#39;]) 的 template 是？' :options='["ts","basic","undefined","demo"]' answer='0' output='ts' explain='--template 的下一个参数被读入 template 字段。' />

<FillBlank no='126-2' tpl='await ___(temp, target)  // 同目录原子落地' :answers='["rename"]' hint='把准备好的临时目录一次性替换到目标位置。' explain='它与第 024 讲的原子写是同一套思路。' />

<Quiz no='126-3' q='脚手架先写临时目录再 rename 的主要收益是？' :options='["更快","失败不污染目标目录，落地是原子操作","少写代码","自动压缩"]' answer='1' explain='同目录 rename 是原子替换，读者只看到完整结果。' />

<Quiz no='126-4' q='bin 入口缺少 shebang 会？' :options='["只是警告","自动降级","全局命令无法被系统直接执行","安装失败"]' answer='2' explain='系统不知道用哪个解释器。' />


## 后面六个里程碑都用这个脚手架初始化

参数为主路径、问答补缺、--yes 支持自动化；下载要超时、校验与清理。配 bin/files/engines 后用 --dry-run 与 npm link 双验证。后面六个里程碑都用这个脚手架初始化。

把这个 CLI 和后面六个里程碑连起来：它是每次初始化项目的入口，脚手架的输出结构决定后续 server/router/service 的目录约定。第一块基石画歪，后面每次重构都要多付一次代价。

把 CLI 与后续里程碑连起来：脚手架输出的目录约定决定 server/router/service 的结构。

<KnowledgeCard title='第 126 讲 · 一页纸速记' :points='["脚手架分层：bin 管 argv/退出码，核心管问答/下载/渲染","临时目录 + rename 保证失败无残留","bin/files/engines + --dry-run 保证可发布","参数是主路径，问答补缺，--yes 支持自动化"]' :pitfalls='["直接在目标目录写文件","把逻辑全写进 bin","下载失败只打印错误不清理"]' summary='第二个里程碑：不用框架，用原生模块搭出 Web 服务器。' />


<CheckList id='LESSON-126' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「脚手架分层：bin 管 argv/退出码，核心管问答/下载/渲染」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/126-scaffold-cli.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：补交互式问答」：缺少项目名或模板时进入问答，并支持 --yes 跳过全部提问。","遇到「直接在目标目录写文件」时，能说出原因并给出修正：临时目录 + rename"]' />

---

配套示例：`examples/lessons/126-scaffold-cli.mjs`，运行 `node examples/lessons/126-scaffold-cli.mjs` 即可复现本讲主示例。

[上一讲](/advanced/capstone) · [返回课程总目录](/guide/curriculum) · [下一讲](/projects/native-http)
