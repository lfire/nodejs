---
title: 第 004 讲 工具链全景：包管理、调试、格式化与质量门禁
description: 能搭起一套可复用的本地开发与检查工具链；导学 · 建立地图 · 入门 · 约 50 分钟
---

# 第 004 讲 · 工具链全景：包管理、调试、格式化与质量门禁

写教程代码和交付工程代码之间，还隔着一层「门禁」：格式、静态检查、类型、测试、提交前钩子。这一讲不引入新语法，只把本地开发会反复用到的工具串成一条可复用的流水线，并说明每道门禁究竟在防哪一类错误。

<StageHeader stage='导学 · 建立地图' level='入门' time='50 分钟' goal='能搭起一套可复用的本地开发与检查工具链' prereq='第 002 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/004-toolchain.mjs`，在仓库根目录执行 `node examples/lessons/004-toolchain.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **环境**：先跑一次 `node -v`，输出 `v20` 或更高即可；如果提示找不到命令，先按[第 002 讲](/guide/setup)装好环境。这一讲的概念部分可以先读，代码等环境就绪再跑也不迟。
- **零基础提示**：若 `import`、`async`、对象字面量或终端命令看着陌生，先花 30 分钟读[编程地基](/foundation/)并做完页尾六道自测，再回来继续；主线 132 讲假定你会 JS 基本语法，那一页补的正是这段前提。
- **陌生名词**：这一讲会先遇到 TypeScript 等名字，它们都是后面阶段的主题，现在既不用记、也不用查。L0 只需要记住三件事：语言是 JavaScript、执行它的是引擎、给这门语言补上文件与网络能力的是运行时。
- **怎么练**：先跑通示例，按代码里 `console.log` 的先后顺序对照输出框；再按讲义里的小练习只改一处（数值、路径或开关），看是哪一行输出跟着变。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 四道门禁分别防住哪一类错误

很多人把 ESLint 当成排版工具、把 TypeScript 当成编译工具，结果配置越加越多却没解决实际问题。更有效的思路是：先列出你会犯的错，再决定由哪一层拦住它。

「同一条规则，放在哪一层」不是两种可以互换的写法：格式化层这一侧，只管排版，不判断语义，适合自动修复；静态检查层这一侧，能发现未使用变量、悬空 Promise 等语义问题。

「门禁与它防住的错误」按「门禁」划分：格式化 对应 风格漂移、无意义 diff；Linter 对应 未使用变量、危险 API、悬空 Promise；类型检查 对应 接口契约、可空性、拼写错误。后面几项同样落在这套划分里：单元/集成测试 对应 行为回归、边界条件；提交前钩子 / CI 对应 忘记跑检查、环境不一致。最后一列「不防什么」依次是 逻辑错误；跨模块类型不匹配；运行时行为与性能；没写到的分支。

四道门禁的分工可以按「错误类型」记：格式化防风格漂移与无意义 diff，linter 防未使用变量、悬空 Promise、危险 API 这类语义问题，类型检查防跨模块契约不匹配，测试防行为回归。它们检查的对象不同，把格式规则塞进 linter 或指望类型检查挡住运行时数据，都会失效。

ESLint 9 起默认扁平配置 `eslint.config.js`，按 files 匹配规则，可以为 src、test、脚本分别写不同规则集；旧 .eslintrc 与之不能混用。Prettier 只处理排版，正确做法是关掉 linter 里所有格式类规则，避免两个工具对同一处反复改写。

npm 执行 scripts 时会把 node_modules/.bin 临时加入 PATH，并注入 npm_package_* 环境变量，所以局部安装的 CLI 可以直接写名字调用。pre/post 钩子按脚本名自动成对触发，prepare 在 install 与 publish 前运行。CI 之所以要坚持 npm ci，是因为它会先清空 node_modules 并严格按锁文件安装，锁文件与 `package.json` 不一致时直接失败。

**门禁与它防住的错误**

| 门禁 | 防什么 | 不防什么 |
| --- | --- | --- |
| 格式化 | 风格漂移、无意义 diff | 逻辑错误 |
| Linter | 未使用变量、危险 API、悬空 Promise | 跨模块类型不匹配 |
| 类型检查 | 接口契约、可空性、拼写错误 | 运行时行为与性能 |
| 单元/集成测试 | 行为回归、边界条件 | 没写到的分支 |
| 提交前钩子 / CI | 忘记跑检查、环境不一致 | 需求本身写错 |

<CodeTabs title='同一条规则，放在哪一层' :tabs='[{"label":"格式化层","code":"// .prettierrc\n{ \"singleQuote\": true, \"semi\": false }","note":"只管排版，不判断语义，适合自动修复。"},{"label":"静态检查层","code":"// eslint.config.js\nexport default [{ rules: { &#39;no-unused-vars&#39;: &#39;error&#39; } }]","note":"能发现未使用变量、悬空 Promise 等语义问题。"}]' />


### 四道门禁各管什么


格式化管一致性与无意义 diff；linter 管可疑写法与潜在 bug；类型检查管跨模块的契约；测试管行为回归。它们检查的对象不同，不能互相替代，也不该重复配置同一条规则。


### 把门禁固化到提交前


`package.json` 的 scripts 是统一入口，pre-commit 钩子或 CI 工作流负责调用。关键是让「本地能跑的那条命令」和「CI 跑的那条命令」完全一样，否则门禁只在一半场景生效。


## 让本地、钩子与 CI 跑同一条命令

填空处要补的是 `check`。给这条聚合命令起一个所有工具都认识的名字。常见命名是 check / verify / ci；关键是本地、钩子、CI 都调用同一个名字。

示例先读取 `package.json` 里已有的 scripts，再演示一条聚合检查命令的结构。它刻意不引入额外依赖，用 Node 自带能力读文件，说明门禁本身也可以是一段普通脚本。真正落地时把注释里的 execFileSync 打开即可，失败会以非零退出码中断后续钩子。

npm scripts 的执行环境值得展开：node_modules/.bin 被临时加入 PATH，npm_package_name/version 等变量被注入，pre&lt;name&gt;、post&lt;name&gt; 自动成对触发，prepare 在 install 与 publish 前运行。把耗时构建放进 prepare 会拖慢每次本地安装，重构建更适合 prepublishOnly。

「让门禁真正生效的关键是？」的正确答案是「本地与 CI 执行同一条命令」：命令统一后，编辑器、钩子、CI 三处行为才一致。

提交前钩子与 CI 应该是同一条命令的不同触发点：钩子只跑 lint/typecheck 这类秒级检查，E2E、压测、覆盖率门禁留给 CI。钩子太慢一定会被 --no-verify 绕过，那时门禁就名存实亡。命令写在 scripts 里，避免 CI 复制粘贴出一份逐渐漂移的版本。

「基础：补齐 scripts」要验证的是：给项目加上 lint、typecheck、test、check 四条脚本，并说明 check 为什么放最后。动手时把 「用 && 串联」、「保证失败即停止」 作为观察点。&& 保证前一步失败就不继续，也保证 CI 与本地顺序一致。

**一条命令跑完所有检查**

```js
import { execFileSync } from 'node:child_process'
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
console.log('check complete')
```

<LineByLine title='逐行拆解 · 一条命令跑完所有检查' code='import { execFileSync } from &#39;node:child_process&#39;\nimport { readFileSync } from &#39;node:fs&#39;\n\nconst pkg = JSON.parse(readFileSync(new URL(&#39;../../package.json&#39;, import.meta.url)))\nconst steps = [&#39;lint&#39;, &#39;typecheck&#39;, &#39;test&#39;]\n\nfor (const step of steps) {\n  if (!pkg.scripts?.[step]) {\n    console.log(`skip  ${step}（未配置脚本）`)\n    continue\n  }\n  console.log(`run   ${step} -&gt; npm run ${step}`)\n  // 真实项目里换成：execFileSync(&#39;npm&#39;, [&#39;run&#39;, step], { stdio: &#39;inherit&#39; })\n}\nconsole.log(&#39;check complete&#39;)' :notes='["从 node:child_process 取到后面要用的能力；这是宿主提供的模块，不是语言内置。","从 node:fs 取到后面要用的能力；这是宿主提供的模块，不是语言内置。","空行，把前后两段逻辑分开。","声明 pkg，保存后面步骤要用的值。","声明 steps，保存后面步骤要用的值。","空行，把前后两段逻辑分开。","开始一轮循环，循环体里的代码会重复执行。","判断条件，决定是否进入这个分支。","把 `skip  ${step}（未配置脚本）`) 打印到终端，用来核对这一步是否符合预期。","推进当前这一步的处理。","闭合上一段结构。","把 `run   ${step} -> npm run ${ 打印到终端，用来核对这一步是否符合预期。","注释：真实项目里换成：execFileSync(&#39;npm&#39;, [&#39;run&#39;, step], { stdio: &#39;inherit&#39; })。","闭合上一段结构。","把 &#39;check complete&#39;) 打印到终端，用来核对这一步是否符合预期。"]' />

<OutputBox title='一条命令跑完所有检查 · 运行结果' output='skip  lint（未配置脚本）\nskip  typecheck（未配置脚本）\nskip  test（未配置脚本）\ncheck complete' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 把检查放到成本最低的环节

先把「门禁」的范围划清楚：在代码进入仓库或发布前自动执行的一组检查，目标是让错误在成本最低的环节被发现。后面凡是用到这个词的判断，都以此处定义为准。

「钩子太慢被同事跳过」的根因：提交前跑了全量 E2E。pre-commit 只跑快速检查，重测试留给 CI。

「格式化与 lint 互相打架」的根因：两套规则都管同一处排版。让 linter 关闭格式类规则，格式化只由 Prettier 负责。

「本地通过、CI 失败」的根因：两边命令或 Node 版本不同。统一 npm ci + 同一个 npm run check，固定 engines。

可复现性还要延伸到编辑器：.editorconfig 统一缩进与换行符，`settings.json` 里的格式化插件指向同一个 Prettier 版本，CI 用 npm ci 而不是 npm install。把这些约定写进仓库，新人克隆下来就能得到一致的检查结果，不需要口头交接。

规则升级要可回滚：把 ESLint/Prettier 版本写进 lock，升级时单独提 PR 并跑一次全量 --fix 预览 diff。规则一次性大改会产生海量无意义 diff，掩盖真实变更。

动手验证时，「基础：补齐 scripts」对应的是：给项目加上 lint、typecheck、test、check 四条脚本，并说明 check 为什么放最后。

<CheckList id='L004' title='第 004 讲 · 落地自检' :items='["项目里有一条聚合检查命令","该命令在本地与 CI 完全一致","能说清每道门禁各防哪类错误"]' />

<StepBox title='包管理、调试、格式化与质量门禁 · 排查顺序' :steps='[{"title":"排查：本地通过、CI 失败","body":"根因：两边命令或 Node 版本不同。修正：统一 npm ci + 同一个 npm run check，固定 engines。"},{"title":"排查：格式化与 lint 互相打架","body":"根因：两套规则都管同一处排版。修正：让 linter 关闭格式类规则，格式化只由 Prettier 负责。"},{"title":"排查：钩子太慢被同事跳过","body":"根因：提交前跑了全量 E2E。修正：pre-commit 只跑快速检查，重测试留给 CI。"}]' startLabel='从第一步开始' />

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 本地通过、CI 失败 | 两边命令或 Node 版本不同 | 统一 npm ci + 同一个 npm run check，固定 engines |
| 格式化与 lint 互相打架 | 两套规则都管同一处排版 | 让 linter 关闭格式类规则，格式化只由 Prettier 负责 |
| 钩子太慢被同事跳过 | 提交前跑了全量 E2E | pre-commit 只跑快速检查，重测试留给 CI |

**在本机复现这一讲**



```bash

node examples/lessons/004-toolchain.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/004-toolchain.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。


## 搭一条自己的检查流水线

配套示例故意先演示「什么都没配置」的样子：四条检查都打印 `skip`，最后 `check complete`。看到这四行**不要以为工具链已经搭好了**——它只说明检查器会安全跳过缺失的脚本。真正搭好要完成本讲练习：在 `package.json` 的 `scripts` 里补上 `lint`、`typecheck`、`test`，再加一条 `check` 串行调用前三条，然后执行 `npm run check`，看到四项都真正执行而不是 `skip` 才算达标。本地与 CI 必须跑同一条命令，否则「本地通过、CI 失败」会一直重演。

关于「npm scripts 里叫 check 的命令，CI 里直接 npm run check 有什么好处？」，先自己给出判断再往下看：scripts 是共同入口；把命令写进脚本，避免 CI 里复制粘贴出一版逐渐漂移的命令。

「把 no-unused-vars 交给格式化工具合适吗？」的正确答案是「不合适，它需要语义分析，属于 linter」：格式化只看文本排版；识别「变量是否被引用」需要作用域分析。

「进阶：区分快检查与慢检查」要验证的是：设计 pre-commit 与 CI 两条命令，说明哪些检查该放哪边，并给出理由。动手时把 「提交前应在数秒内结束」、「E2E / 压测放 CI」 作为观察点。提交前钩子只做快速反馈；耗时且依赖外部环境的测试放在 CI 的独立阶段。

把 lint、typecheck、test 串成唯一一条 check 命令，让编辑器、提交前钩子和 CI 都调用同一个入口。钩子只跑秒级检查，端到端与压测留给 CI，否则提交变慢就会被绕过。规范写进配置文件随仓库走，才不会变成口头约定；规则升级时也只要改一处。

本讲的核心结论：格式化、lint、类型、测试检查的对象不同，不能互相替代；npm scripts 是编辑器/钩子/CI 共同认识的唯一入口；本地与 CI 必须执行同一条命令；提交前只跑快检查，重测试留给 CI。

把门禁和发布连起来：check 通过才允许 build，build 产出才允许 publish。每一步失败即停，避免「本地没跑测试却发出去了」这类流程性事故。

动手验证时，「进阶：区分快检查与慢检查」对应的是：设计 pre-commit 与 CI 两条命令，说明哪些检查该放哪边，并给出理由。

<Exercise title='基础：补齐 scripts' task='给项目加上 lint、typecheck、test、check 四条脚本，并说明 check 为什么放最后。' :hints='["用 &amp;&amp; 串联","保证失败即停止"]' solution='&quot;check&quot;: &quot;npm run lint &amp;&amp; npm run typecheck &amp;&amp; npm run test&quot;' explain='&amp;&amp; 保证前一步失败就不继续，也保证 CI 与本地顺序一致。' />

<Exercise title='进阶：区分快检查与慢检查' task='设计 pre-commit 与 CI 两条命令，说明哪些检查该放哪边，并给出理由。' :hints='["提交前应在数秒内结束","E2E / 压测放 CI"]' solution='&quot;precommit&quot;: &quot;npm run lint &amp;&amp; npm run typecheck&quot;' explain='提交前钩子只做快速反馈；耗时且依赖外部环境的测试放在 CI 的独立阶段。' />

<Predict no='004-1' q='npm scripts 里叫 check 的命令，CI 里直接 npm run check 有什么好处？' :options='["没有任何好处","会自动修复代码","保证本地与 CI 执行同一套检查","会跳过 TypeScript"]' answer='2' output='保证本地与 CI 执行同一套检查' explain='scripts 是共同入口；把命令写进脚本，避免 CI 里复制粘贴出一版逐渐漂移的命令。' />

<FillBlank no='004-2' tpl='// package.json\n&quot;scripts&quot;: { &quot;___&quot;: &quot;npm run lint &amp;&amp; npm run test&quot; }' :answers='["check"]' hint='给这条聚合命令起一个所有工具都认识的名字。' explain='常见命名是 check / verify / ci；关键是本地、钩子、CI 都调用同一个名字。' />

<Quiz no='004-3' q='把 no-unused-vars 交给格式化工具合适吗？' :options='["合适，所有工具都能做","只能交给 CI","只能交给 TypeScript","不合适，它需要语义分析，属于 linter"]' answer='3' explain='格式化只看文本排版；识别「变量是否被引用」需要作用域分析。' />

<Quiz no='004-4' q='让门禁真正生效的关键是？' :options='["本地与 CI 执行同一条命令","装尽可能多的插件","把规则写成文档","只在大版本发布前跑"]' answer='0' explain='命令统一后，编辑器、钩子、CI 三处行为才一致。' />


## 工具链只解决「不记得也会发生」

工具链的目的不是把命令配得更多，而是让「不记得也会发生」。格式化只管排版一致，linter 负责发现未使用变量、悬空 Promise 这类语义问题，类型检查约束跨模块契约，测试验证行为没有回归。四者检查的对象不同，重叠配置反而会互相打架。先把每道门禁要防的错误列清楚，再决定由谁负责，比照抄一份配置有用得多。

工具链本质上是把「人每次都要记得做的事」变成「不记得也会发生的事」。Node 工程里 scripts 之所以重要，是因为它是唯一被 npm、编辑器插件、CI 共同认识的入口；把命令散落在文档里，等于没有门禁。

工具链到这里就够了：后面每一讲都可以把注意力放在知识本身，而不是反复收拾环境。下一讲把十五个阶段的关系摊开。

把工具链和团队约定连起来：配置文件随仓库走，编辑器设置用 .editorconfig 统一，CI 用 npm ci 固定依赖。新人克隆下来就能得到一致的检查结果，不需要额外交接。

验证门禁有效性可以故意引入三类问题：未使用变量（linter 拦）、类型不匹配（typecheck 拦）、行为回归（test 拦）。三类都能被对应层拦下，才说明四道门禁没有互相顶替或漏项。

<KnowledgeCard title='第 004 讲 · 一页纸速记' :points='["格式化、lint、类型、测试检查的对象不同，不能互相替代","npm scripts 是编辑器/钩子/CI 共同认识的唯一入口","本地与 CI 必须执行同一条命令","提交前只跑快检查，重测试留给 CI"]' :pitfalls='["本地通过、CI 失败","格式化与 lint 互相打架","钩子太慢被同事跳过"]' summary='工具链到这里就够了：后面每一讲都可以把注意力放在知识本身，而不是反复收拾环境。下一讲把十五个阶段的关系摊开。' />


<CheckList id='LESSON-004' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「格式化、lint、类型、测试检查的对象不同，不能互相替代」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/004-toolchain.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：补齐 scripts」：给项目加上 lint、typecheck、test、check 四条脚本，并说明 check 为什么放最后。","遇到「本地通过、CI 失败」时，能说出原因并给出修正：统一 npm ci + 同一个 npm run check，固定 engines"]' />

---

配套示例：`examples/lessons/004-toolchain.mjs`，运行 `node examples/lessons/004-toolchain.mjs` 即可复现本讲主示例。

[上一讲](/guide/execution-model) · [返回课程总目录](/guide/curriculum) · [下一讲](/guide/roadmap)
