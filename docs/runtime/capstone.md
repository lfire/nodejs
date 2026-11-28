---
title: 第 025 讲 阶段综合：发布一个可用的 CLI 包
description: 能完成从脚手架到 npm publish 的完整闭环；运行时、模块与包 · 进阶 · 约 60 分钟
---

# 第 025 讲 · 阶段综合：发布一个可用的 CLI 包

把前九讲拼起来：一个能读文件、解析参数、输出统计、还能被全局调用的 CLI 包。这个项目的价值不在功能，而在于它会迫使你同时处理模块制式、bin 注册、异步错误、原子写与发布清单——正是运行时阶段的全部出口能力。

<StageHeader stage='运行时、模块与包' level='进阶' time='60 分钟' goal='能完成从脚手架到 npm publish 的完整闭环' prereq='第 022 讲；需综合本阶段全部讲次' />

**动手前先看这里**

- **示例**：`examples/lessons/025-capstone.mjs`，在仓库根目录执行 `node examples/lessons/025-capstone.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **陌生名词**：这一讲会先遇到 事件循环；它们会在 L3 展开，这里按字面理解即可，不必停下来查资料。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 60 分钟，建议 18 分钟读讲义、30 分钟跑与改示例、12 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 验收点是能发布、能全局调用

把模块制式、参数解析、异步错误、原子写与发布清单拼成一个可发布的 CLI 包，价值不在功能，而在它迫使你同时处理工程交付的每个环节。验收点是别人装完能直接运行。

「验收清单」按「项」划分：可全局执行 对应 bin + shebang + npm link 后命令可用；参数与退出码 对应 缺参数时 stderr + exit 2；大文件 对应 逐行流式读取，内存不随文件增长。后面几项同样落在这套划分里：崩溃安全 对应 临时文件 + rename 写报告；可发布 对应 --dry-run 能看到 bin 与 src。最后一列「对应讲次」依次是 022；014 / 022；011 / 023 / 024；024。

先把「退出码」的范围划清楚：进程结束时返回给调用方的整数，0 成功、非 0 失败；是 CLI 被自动化消费的接口。后面凡是用到这个词的判断，都以此处定义为准。

退出码是有语义的接口：0 成功、1 运行时失败、2 用法错误，写 stderr 的是诊断信息、写 stdout 的是结果，方便管道与 CI 消费。用 `process.exitCode` 而不是 `process.exit()`，让事件循环有机会排空未完成的异步写日志与连接。

**验收清单**

| 项 | 判据 | 对应讲次 |
| --- | --- | --- |
| 可全局执行 | bin + shebang + npm link 后命令可用 | 022 |
| 参数与退出码 | 缺参数时 stderr + exit 2 | 014 / 022 |
| 大文件 | 逐行流式读取，内存不随文件增长 | 011 / 023 / 024 |
| 崩溃安全 | 临时文件 + rename 写报告 | 024 |
| 可发布 | --dry-run 能看到 bin 与 src | 019 / 020 |

<CheckList id='L025' title='第 025 讲 · 落地自检' :items='["验证「把全部逻辑写进 cli.mjs」不会复现：拆出 src/core.mjs，CLI 只做 I/O 与退出码","验证「用 readFile 读整个日志」不会复现：改用 createReadStream + for await","完成练习「基础：补参数解析」"]' />


## 目录与入口怎么分层

**目录与入口设计**

把解析、核心逻辑、CLI 输出分成三个模块：bin/cli.mjs 只负责参数与退出码，src/core.mjs 是纯逻辑（便于测试），src/args.mjs 处理 argv。这样的分层让核心逻辑不依赖 process，也方便后面补单测。

这个项目的每一处设计都能回溯到前九讲：ESM 入口与 exports（018/019）、bin 与 shebang（022）、fs 异步与原子写（024）、异步迭代（011）、错误兜底（014）。把知识点挂到同一个可运行产物上，比分散记 API 更牢。

大文件处理必须用 createReadStream 配 readline 的 for await，内存只与单行长度相关。统计用累加器而不是把行存进数组，写报告走临时文件加 rename。任何一层 collect 成数组，都会让「能处理任意大小文件」这个承诺失效。

「把核心逻辑拆成纯模块的主要收益是？」的正确答案是「可独立 import 做单元测试，不依赖 process」：可测试性与依赖方向，是分层真正的目的。


## bin 只管 argv 与退出码

bin/cli.mjs 只管 argv 与退出码，src/core.mjs 放纯逻辑，src/args.mjs 管参数。核心逻辑不依赖 process 才能被单测直接 import；逐行读取用 createReadStream 配 readline，内存只与单行长度相关；写报告用临时文件加 rename。

CLI 的分层不按功能数量而按可测试性：bin/cli.mjs 解析 argv 与决定退出码，`args.mjs` 做纯参数解析，`prompt.mjs` 负责交互补缺，`core.mjs` 放业务逻辑。core 不引用 process，才能被 `node:test` 直接 import 测试，不必启动子进程。

填空处要补的是 `exitCode`。设置退出码而不是立即退出，让清理有机会完成。`process.exitCode` 允许事件循环排空；`process.exit()` 会截断未完成的异步写操作。

把退出码和 CI 连起来：CLI 被脚本调用时，非零退出码是唯一的失败信号。把「参数错 2 / 运行错 1 / 成功 0」写进 README，调用方才能正确分支。


## 错误与退出码


参数错误用 exit code 2，运行时错误用 1，成功 0；错误信息写 stderr，结果写 stdout。CLI 的所有异步分支都要 await，顶层 `main()` 用 catch 统一兜底，避免 unhandledRejection。

「把全部逻辑写进 `cli.mjs`」的根因：核心逻辑无法被 import 与测试。拆出 src/core.mjs，CLI 只做 I/O 与退出码。

「catch 里只 `console.log` 就继续」的根因：退出码仍是 0，CI 无法判定失败。设置 `process.exitCode` 并给出明确错误。

参数设计要兼顾人与自动化：--help 输出完整用法与示例，--yes 跳过所有问答使用默认值，缺必填参数时给明确提示而不是抛栈。问答是补缺而不是替代参数，脚本场景必须能完全非交互运行。

动手验证时，「基础：补参数解析」对应的是：给 CLI 加 --filter 与 --help，缺文件参数时打印用法并退出码 2。


## 参数错误与运行时错误分开

「CLI 里参数错误更合理的退出码是？」的正确答案是「2」：惯例是 2 表示用法错误，1 表示运行时失败，0 表示成功。

参数错误用退出码 2、运行时错误用 1、成功用 0；错误写 stderr，结果写 stdout。异步分支都要 await，顶层 main 用 catch 兜底。配置 bin/files/engines 后用 --dry-run 检查清单，再用 npm link 从另一个目录验证全局执行。

收束时把这一讲当成 L2 的出口验收：模块制式、包配置、异步错误、文件处理、发布清单五条线第一次汇到一起。能独立跑通，说明运行时阶段的知识已经能交付。

动手验证时，「进阶：发布并验证」对应的是：配置 bin/files/engines，跑 npm publish --dry-run 与 npm link，从另一个目录执行命令。

**一个可运行的最小 CLI 核心**

```js
import { createReadStream } from 'node:fs'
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
console.log('提示：把 main() 包进 try/catch，参数错误用 process.exitCode = 2')
```

<OutputBox title='一个可运行的最小 CLI 核心 · 运行结果' output='统计: { total: 3, matched: 1, filter: &#39;node&#39; }\n报告: /var/folders/.../T/line-report.json\n提示：把 main() 包进 try/catch，参数错误用 process.exitCode = 2' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 大文件不能整体载入内存

验收标准很具体：npx 或全局命令能执行；参数错误时给出非零退出码与用法；处理大文件不整体载入内存；写入结果崩溃安全；npm publish --dry-run 里能看到入口文件。

关于「for await (const line of rl) 读取大文件时内存占用主要取决于？」，先自己给出判断再往下看：逐行拉取，一次只持有一行；极端长行才是内存风险点。

「基础：补参数解析」要验证的是：给 CLI 加 --filter 与 --help，缺文件参数时打印用法并退出码 2。动手时把 「解析 `process.argv.slice`(2)」、「帮助写 stdout，错误写 stderr」 作为观察点。退出码是脚本被 CI 与其它工具消费的接口。

关于「目录与入口设计」：把解析、核心逻辑、CLI 输出分成三个模块：bin/cli.mjs 只负责参数与退出码，src/core.mjs 是纯逻辑（便于测试），src/args.mjs 处理 argv。


## 报告写入要崩溃安全

报告写入要崩溃安全，意思是「中途断电或进程被杀，也不能留下半个文件」。做法是先把完整报告写进同目录的临时文件，必要时 fsync，再用 rename 一次性替换目标文件——同一文件系统内的重命名是原子操作，读者要么看到旧报告，要么看到新报告。若直接往目标文件里追加，写到一半崩溃就会留下只有前半段的 JSON，下一次运行解析它时反而会二次失败。退出码也要区分「生成失败」与「生成成功但有告警」，否则 CI 无法据此决定是否继续。

「用 readFile 读整个日志」的根因：内存随文件大小线性增长。改用 createReadStream + for await。

验证发布：npm link 之后切到另一个目录执行命令，检查 PATH 与 shebang；再用 npm pack 在干净目录安装，确认 files 白名单没有漏掉 core 目录。

关于「错误与退出码」：参数错误用 exit code 2，运行时错误用 1，成功 0；错误信息写 stderr，结果写 stdout。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 把全部逻辑写进 `cli.mjs` | 核心逻辑无法被 import 与测试 | 拆出 src/core.mjs，CLI 只做 I/O 与退出码 |
| 用 readFile 读整个日志 | 内存随文件大小线性增长 | 改用 createReadStream + for await |
| catch 里只 `console.log` 就继续 | 退出码仍是 0，CI 无法判定失败 | 设置 `process.exitCode` 并给出明确错误 |

<StepBox title='发布一个可用的 CLI 包 · 排查顺序' :steps='[{"title":"排查：把全部逻辑写进 cli.mjs","body":"根因：核心逻辑无法被 import 与测试。修正：拆出 src/core.mjs，CLI 只做 I/O 与退出码。"},{"title":"排查：用 readFile 读整个日志","body":"根因：内存随文件大小线性增长。修正：改用 createReadStream + for await。"},{"title":"排查：catch 里只 console.log 就继续","body":"根因：退出码仍是 0，CI 无法判定失败。修正：设置 process.exitCode 并给出明确错误。"}]' startLabel='从第一步开始' />


## 跑完 dry-run 与 npm link

发布闭环的验证分两步：npm publish --dry-run 确认 bin 与 src 都在清单里，npm link 之后换到另一个目录执行命令，验证 PATH 与 shebang 真的生效。这两步分别覆盖「包内容正确」与「安装后可运行」，缺一都可能在线上才发现。

「进阶：发布并验证」要验证的是：配置 bin/files/engines，跑 npm publish --dry-run 与 npm link，从另一个目录执行命令。动手时把 「检查 shebang」、「确认 src 在发布清单」 作为观察点。发布前检查清单 + 全局链接验证，是这个项目最后两道验收。

**在本机复现这一讲**



```bash

node examples/lessons/025-capstone.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/025-capstone.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：补参数解析' task='给 CLI 加 --filter 与 --help，缺文件参数时打印用法并退出码 2。' :hints='["解析 process.argv.slice(2)","帮助写 stdout，错误写 stderr"]' solution='const [file, ...rest] = process.argv.slice(2)\nif (!file) { console.error(&#39;用法: mycli &lt;file&gt; [--filter s]&#39;); process.exitCode = 2 }' explain='退出码是脚本被 CI 与其它工具消费的接口。' />

<Exercise title='进阶：发布并验证' task='配置 bin/files/engines，跑 npm publish --dry-run 与 npm link，从另一个目录执行命令。' :hints='["检查 shebang","确认 src 在发布清单"]' solution='npm publish --dry-run\nnpm link\nmycli ./big.log --filter ERROR' explain='发布前检查清单 + 全局链接验证，是这个项目最后两道验收。' />

<Predict no='025-1' q='for await (const line of rl) 读取大文件时内存占用主要取决于？' :options='["文件总大小","单行长度","CPU 核数","线程池大小"]' answer='1' output='单行长度' explain='逐行拉取，一次只持有一行；极端长行才是内存风险点。' />

<FillBlank no='025-2' tpl='async function main() {\n  try { await run() } catch (e) { console.error(e); process.___ = 1 }\n}' :answers='["exitCode"]' hint='设置退出码而不是立即退出，让清理有机会完成。' explain='process.exitCode 允许事件循环排空；process.exit() 会截断未完成的异步写操作。' />

<Quiz no='025-3' q='CLI 里参数错误更合理的退出码是？' :options='["0","1","2","任意"]' answer='2' explain='惯例是 2 表示用法错误，1 表示运行时失败，0 表示成功。' />

<Quiz no='025-4' q='把核心逻辑拆成纯模块的主要收益是？' :options='["文件更小","自动支持 CJS","启动更快","可独立 import 做单元测试，不依赖 process"]' answer='3' explain='可测试性与依赖方向，是分层真正的目的。' />


## 这个 CLI 是后面六个里程碑的入口

运行时阶段收束。从这里开始进入全站最重要的分水岭：事件循环与异步。

本讲的核心结论：CLI 分三层：bin 管参数与退出码、core 管纯逻辑、args 管解析；大文件用流与异步迭代，内存只与单行长度相关；写报告用临时文件 + rename 保证崩溃安全；发布前用 --dry-run 检查清单，用 npm link 验证全局执行。

把 CLI 和第 126 讲的脚手架连起来：这一讲的四模块分层是后面所有实战项目的模板。第一次就把 core 与 bin 分开，后续换框架时业务代码零改动。

<KnowledgeCard title='第 025 讲 · 一页纸速记' :points='["CLI 分三层：bin 管参数与退出码、core 管纯逻辑、args 管解析","大文件用流与异步迭代，内存只与单行长度相关","写报告用临时文件 + rename 保证崩溃安全","发布前用 --dry-run 检查清单，用 npm link 验证全局执行"]' :pitfalls='["把全部逻辑写进 cli.mjs","用 readFile 读整个日志","catch 里只 console.log 就继续"]' summary='运行时阶段收束。从这里开始进入全站最重要的分水岭：事件循环与异步。' />


<CheckList id='LESSON-025' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「CLI 分三层：bin 管参数与退出码、core 管纯逻辑、args 管解析」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/025-capstone.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：补参数解析」：给 CLI 加 --filter 与 --help，缺文件参数时打印用法并退出码 2。","遇到「把全部逻辑写进 cli.mjs」时，能说出原因并给出修正：拆出 src/core.mjs，CLI 只做 I/O 与退出码"]' />

---

配套示例：`examples/lessons/025-capstone.mjs`，运行 `node examples/lessons/025-capstone.mjs` 即可复现本讲主示例。

[上一讲](/runtime/fs) · [返回课程总目录](/guide/curriculum) · [下一讲](/async/event-loop)
