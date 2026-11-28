---
title: 第 071 讲 阶段综合：把脚本重构成可发布的包
description: 能把一次性脚本改造成分层、有测试、可发布的包；工程化、TypeScript 与测试 · 高阶 · 约 65 分钟
---

# 第 071 讲 · 阶段综合：把脚本重构成可发布的包

把一次性脚本重构成分层、有类型、有测试、可发布的包，是工程化阶段的综合验收。这一讲按「先定边界，再抽依赖，最后补门禁」的顺序走完一遍，产物既是库也是 CLI。

<StageHeader stage='工程化、TypeScript 与测试' level='高阶' time='65 分钟' goal='能把一次性脚本改造成分层、有测试、可发布的包' prereq='第 070 讲；需综合本阶段全部讲次' />

**动手前先看这里**

- **示例**：`examples/lessons/071-capstone.mjs`，在仓库根目录执行 `node examples/lessons/071-capstone.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 65 分钟，建议 20 分钟读讲义、32 分钟跑与改示例、13 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 重构的目标是变化被隔离

把一次性脚本重构成分层、有类型、有测试、可发布的包，目标不是文件变多，而是变化被隔离：改数据库不影响业务规则，改输出格式不影响领域层。

一个 200 行的脚本里同时有参数解析、业务规则、文件读写和 `console.log`，要怎么拆才不会拆出一堆互相 import 的模块？测试该从哪里下手？

重构的目标不是文件变多，而是「变化被隔离」：改数据库不影响业务规则，改输出格式不影响领域层，改配置不影响测试。判断分层是否成功，只要看新增一个需求时需要动几个文件。

类型与运行时校验分别约束内部调用与外部数据：TS 保证调用契约，zod 保证请求体合法。把两者混用（给 `req.body` 断言类型）是常见漏洞，边界上必须运行时校验。

**验收清单**

| 项 | 判据 | 对应讲次 |
| --- | --- | --- |
| 依赖方向 | 领域层无 fs/env/fetch | 062 |
| 类型与边界 | strict + 运行时 schema | 063 / 064 |
| 测试 | 核心规则有边界用例 | 066 / 068 |
| 发布 | dry-run 含 bin/src，干净安装可运行 | 070 |


## 先识别外部依赖，再抽纯规则

重构顺序是先识别外部依赖，再抽纯规则，最后补门禁：fs、时间、网络都是注入点；领域层不引用 process；入口只负责装配与输出。每拆一层跑一次行为对照，避免「重构完结果变了」。

「先补工具再定边界」的根因：配置堆了一堆但依赖方向仍乱。先识别外部依赖与纯规则。

「重构时最先应该识别的是？」的正确答案是「外部依赖与纯业务规则的边界」：边界决定分层，工具只是把边界固化下来。

验证依赖方向：换一个输出格式，看是否只动入口层；换数据库，看是否只动 repository。

动手验证时，「基础：抽出领域层」对应的是：把示例的 summarize 单独放一个模块，写 5 个边界用例并跑 node --test。


## fs、时间、网络都是注入点

**重构顺序**

先把外部依赖（fs、时间、网络）识别出来并抽成注入点；再把纯业务规则提到领域层；入口层只负责装配与输出。每拆一步都跑一次现有行为对照，避免「重构完结果变了」。

填空处要补的是 `readLines`。把读取能力作为参数注入应用层。注入点让测试可以传一个返回固定数组的函数，不必碰文件系统。

关于「示例中 summarize 收到 3 行日志，errors 是？」，先自己给出判断再往下看：只有一行以 ERROR 开头，WARN 计入另一个字段。

动手验证时，「进阶：完成发布闭环」对应的是：给包补 exports/bin/files/engines 与 check 脚本，跑 dry-run 与 npm pack + 干净安装。


## 补齐交付物


加类型与 zod 边界校验、为核心规则写单测、把 lint/typecheck/test 合成 check、配置 exports/bin/files/engines，最后用 --dry-run 与干净安装验证。

交付物包含类型声明、单测、check 脚本、exports/bin/files/engines 与发布清单。用 npm pack 生成 tarball，在临时目录安装并运行入口，验证的是「别人装完能不能用」而不是「我本地能不能跑」。

「一次性全部重写」的根因：无法逐步对照行为，容易引入回归。每抽一层就跑一次对照。

「基础：抽出领域层」要验证的是：把示例的 summarize 单独放一个模块，写 5 个边界用例并跑 node --test。动手时把 「空数组」、「大小写与前缀」 作为观察点。纯函数的测试不需要任何替身，这是分层最直接的收益。


## 每拆一层跑一次行为对照

先把 fs、时间、网络识别成注入点，再把纯业务规则提到领域层，入口只负责装配与输出。每拆一层都跑一次行为对照，避免重构完结果变了；类型与运行时校验分别约束内部调用与外部数据。

本讲的核心结论：重构顺序：识别外部依赖 → 抽纯规则 → 装配入口 → 补门禁；领域层无 IO 与全局状态，输出交给入口层；每拆一层跑一次行为对照，避免回归；交付物包含类型、测试、check 脚本与可发布配置。

把行为对照连起来：每拆一层跑一次，确认输出与基线一致；否则「重构」其实是改写。

把这一讲和后面实战里程碑连起来：第 127–132 讲的六次重构都建立在这套分层上。service/repository 保持不变，只换 HTTP 适配层，契约测试全绿才能证明重构成功。

关于「重构顺序」：先把外部依赖（fs、时间、网络）识别出来并抽成注入点；再把纯业务规则提到领域层；入口层只负责装配与输出。

**从脚本到分层包的结构对照**

```js
// 领域层：纯函数，不碰 IO
function summarize(lines) {
  const out = { total: lines.length, errors: 0, warnings: 0 }
  for (const l of lines) {
    if (l.startsWith('ERROR')) out.errors++
    else if (l.startsWith('WARN')) out.warnings++
  }
  return out
}
// 应用层：编排，依赖通过参数注入
async function report(readLines) {
  const lines = await readLines()
  return { ...summarize(lines), generatedAt: '由注入的时钟决定' }
}
// 入口层：装配真实依赖
const demo = await report(async () => ['INFO ok', 'ERROR bad', 'WARN low'])
console.log('汇总:', JSON.stringify(demo))

console.log('交付清单:')
for (const item of ['src/domain', 'src/app', 'bin/cli.mjs', 'test/', 'exports + bin + files', 'npm run check']) {
  console.log(' -', item)
}
```

<OutputBox title='从脚本到分层包的结构对照 · 运行结果' output='汇总: {&quot;total&quot;:3,&quot;errors&quot;:1,&quot;warnings&quot;:1,&quot;generatedAt&quot;:&quot;由注入的时钟决定&quot;}\n交付清单:\n - src/domain\n - src/app\n - bin/cli.mjs\n - test/\n - exports + bin + files\n - npm run check' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 交付物：类型、测试、check、发布清单

「领域层保留 `console.log`」的根因：测试输出被污染、逻辑难复用。输出交给入口层。

「进阶：完成发布闭环」要验证的是：给包补 exports/bin/files/engines 与 check 脚本，跑 dry-run 与 npm pack + 干净安装。动手时把 「检查 bin 首行 shebang」、「确认 src 在清单里」 作为观察点。验证到「别人装完能运行」这一步，才算交付完成。

把交付物连起来：类型声明、单测、check 脚本、exports/bin/files/engines、发布清单缺一不可。

关于「补齐交付物」：加类型与 zod 边界校验、为核心规则写单测、把 lint/typecheck/test 合成 check、配置 exports/bin/files/engines，最后用 --dry-run 与干净安装验证。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 一次性全部重写 | 无法逐步对照行为，容易引入回归 | 每抽一层就跑一次对照 |
| 领域层保留 `console.log` | 测试输出被污染、逻辑难复用 | 输出交给入口层 |
| 先补工具再定边界 | 配置堆了一堆但依赖方向仍乱 | 先识别外部依赖与纯规则 |


## 跑完 dry-run 与干净安装

「验收清单」按「项」划分：依赖方向 对应 领域层无 fs/env/fetch；类型与边界 对应 strict + 运行时 schema；测试 对应 核心规则有边界用例。后面几项同样落在这套划分里：发布 对应 dry-run 含 bin/src，干净安装可运行。最后一列「对应讲次」依次是 062；063 / 064；066 / 068；070。

「判断分层有效的实用标准是？」的正确答案是「新增一个需求时需要改动的文件数」：变化被隔离，才说明依赖方向设计对了。

门禁合成一条 check 命令，配 exports/bin/files/engines，最后用 --dry-run 与干净安装验证。判断分层是否有效，看新增一个需求需要动几个文件。

**在本机复现这一讲**



```bash

node examples/lessons/071-capstone.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/071-capstone.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<CheckList id='L071' title='第 071 讲 · 落地自检' :items='["验证「一次性全部重写」不会复现：每抽一层就跑一次对照","验证「领域层保留 console.log」不会复现：输出交给入口层","完成练习「基础：抽出领域层」"]' />

<StepBox title='把脚本重构成可发布的包 · 排查顺序' :steps='[{"title":"排查：一次性全部重写","body":"根因：无法逐步对照行为，容易引入回归。修正：每抽一层就跑一次对照。"},{"title":"排查：领域层保留 console.log","body":"根因：测试输出被污染、逻辑难复用。修正：输出交给入口层。"},{"title":"排查：先补工具再定边界","body":"根因：配置堆了一堆但依赖方向仍乱。修正：先识别外部依赖与纯规则。"}]' startLabel='从第一步开始' />

<Exercise title='基础：抽出领域层' task='把示例的 summarize 单独放一个模块，写 5 个边界用例并跑 node --test。' :hints='["空数组","大小写与前缀"]' solution='assert.deepEqual(summarize([]), { total: 0, errors: 0, warnings: 0 })' explain='纯函数的测试不需要任何替身，这是分层最直接的收益。' />

<Exercise title='进阶：完成发布闭环' task='给包补 exports/bin/files/engines 与 check 脚本，跑 dry-run 与 npm pack + 干净安装。' :hints='["检查 bin 首行 shebang","确认 src 在清单里"]' solution='npm run check &amp;&amp; npm publish --dry-run &amp;&amp; npm pack' explain='验证到「别人装完能运行」这一步，才算交付完成。' />

<Predict no='071-1' q='示例中 summarize 收到 3 行日志，errors 是？' :options='["0","3","2","1"]' answer='3' output='1' explain='只有一行以 ERROR 开头，WARN 计入另一个字段。' />

<FillBlank no='071-2' tpl='async function report(___) { const lines = await readLines() ... }' :answers='["readLines"]' hint='把读取能力作为参数注入应用层。' explain='注入点让测试可以传一个返回固定数组的函数，不必碰文件系统。' />

<Quiz no='071-3' q='重构时最先应该识别的是？' :options='["外部依赖与纯业务规则的边界","目录名","测试框架","版本号"]' answer='0' explain='边界决定分层，工具只是把边界固化下来。' />

<Quiz no='071-4' q='判断分层有效的实用标准是？' :options='["文件数量","新增一个需求时需要改动的文件数","代码行数","构建速度"]' answer='1' explain='变化被隔离，才说明依赖方向设计对了。' />


## 新增一个需求要动几个文件，才是判据

依赖方向决定改动面：改输出格式不该动领域层，换数据库不该动业务规则。判断分层是否成功，看新增一个需求要动几个文件——如果每个需求都要改四五个文件，说明边界画错了。

工程化阶段收束。从这里开始进入最直观的部分：Web 服务与主流框架。

收束时把这一讲与第 62 讲分层、第 128–131 讲实战重构连起来：这一讲是它们的模板。

<KnowledgeCard title='第 071 讲 · 一页纸速记' :points='["重构顺序：识别外部依赖 → 抽纯规则 → 装配入口 → 补门禁","领域层无 IO 与全局状态，输出交给入口层","每拆一层跑一次行为对照，避免回归","交付物包含类型、测试、check 脚本与可发布配置"]' :pitfalls='["一次性全部重写","领域层保留 console.log","先补工具再定边界"]' summary='工程化阶段收束。从这里开始进入最直观的部分：Web 服务与主流框架。' />


<CheckList id='LESSON-071' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「重构顺序：识别外部依赖 → 抽纯规则 → 装配入口 → 补门禁」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/071-capstone.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：抽出领域层」：把示例的 summarize 单独放一个模块，写 5 个边界用例并跑 node --test。","遇到「一次性全部重写」时，能说出原因并给出修正：每抽一层就跑一次对照"]' />

---

配套示例：`examples/lessons/071-capstone.mjs`，运行 `node examples/lessons/071-capstone.mjs` 即可复现本讲主示例。

[上一讲](/engineering/release) · [返回课程总目录](/guide/curriculum) · [下一讲](/web/http-server)
