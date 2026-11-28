---
title: 第 070 讲 版本语义、变更日志与发布 npm
description: 能完成语义化版本、变更日志与发布前自检；工程化、TypeScript 与测试 · 进阶 · 约 50 分钟
---

# 第 070 讲 · 版本语义、变更日志与发布 npm

发布是工程化的最后一道门禁：版本号、变更日志、构建产物、生产依赖与发布清单必须对得上。这一讲把语义化版本与 npm 发布流程写成可重复执行的清单。

<StageHeader stage='工程化、TypeScript 与测试' level='进阶' time='50 分钟' goal='能完成语义化版本、变更日志与发布前自检' prereq='第 025 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/070-release.mjs`，在仓库根目录执行 `node examples/lessons/070-release.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 版本号是给依赖解析器看的契约

版本号是给依赖解析器与使用者看的契约：semver 范围依赖它决定能升级到哪个版本。改了行为却不升 MAJOR，等于把破坏性变更悄悄推给下游。

为什么改了个错别字也要发版本？为什么 1.0.0 之后不能随便改 API？为什么 npm publish 之后才发现 dist 没打进去？

「版本与动作」按「变更」划分：破坏性 API 改动 对应 MAJOR；新增兼容功能 对应 MINOR；修复缺陷 对应 PATCH。后面几项同样落在这套划分里：预发布验证 对应 -rc.N。最后一列「必须做」依次是 写迁移指南；更新文档与示例；补回归用例；限定 tag 分发。

semver 的三段各有契约含义：MAJOR 是不兼容变更、MINOR 是向后兼容新增、PATCH 是修复；预发布用 -rc.1、构建元数据用 +sha。^ 与 ~ 的范围差异决定下游能不能自动升级到你的新版本。

**发布前自检脚本**

```js
import { readFileSync, existsSync } from 'node:fs'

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
console.log('发布后验证：在临时目录 npm install <pkg> 并运行入口')
```

<OutputBox title='发布前自检脚本 · 运行结果' output='PASS 版本号符合语义化\nFAIL 声明了入口或 exports\nFAIL private 未误开\nFAIL 声明了 engines\nFAIL 有 check 脚本\nPASS 锁文件存在\n当前版本: 1.0.0\n发布前执行：npm publish --dry-run 查看真实文件清单\n发布后验证：在临时目录 npm install &lt;pkg&gt; 并运行入口' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**版本与动作**

| 变更 | 版本位 | 必须做 |
| --- | --- | --- |
| 破坏性 API 改动 | MAJOR | 写迁移指南 |
| 新增兼容功能 | MINOR | 更新文档与示例 |
| 修复缺陷 | PATCH | 补回归用例 |
| 预发布验证 | -rc.N | 限定 tag 分发 |


### 破坏性变更不能只升 PATCH

**语义化版本与变更日志**

MAJOR 表示不兼容变更、MINOR 表示向后兼容的新功能、PATCH 表示修复；预发布用 -rc.1 等后缀。变更日志按「用户能感知的变化」组织，而不是按 commit 罗列，并标注破坏性变更与迁移方式。


### 发布流程


check（lint/typecheck/test）→ build → npm publish --dry-run 核对清单 → npm version 打标签 → npm publish → 验证从干净目录安装并运行。每一步都应是脚本，避免手动漏步。

流程固化为 check → build → --dry-run → version → publish → 干净目录 --omit=dev 验证。自动化到 dry-run 为止，最终 publish 保留人工确认点。


## 发布流程每一步都该是脚本

配套示例是一份「发布前自检脚本」，它对当前这个教学仓库的 `package.json` 逐条打 PASS/FAIL。看到四行 FAIL **不要以为程序坏了**——那正是检查器发现「还没声明 exports / engines / check 脚本」等待补项，是脚本该有的输出。把本讲练习里的 `exports`、`bin`、`files`、`engines` 与 `check` 脚本补齐后再跑，这些 FAIL 应逐条变成 PASS；最后仍要执行 `npm publish --dry-run` 看真实文件清单，因为自检清单不能代替发布清单。

发布流程固化为 check → build → 生成 SBOM 与签名 → npm version 打 tag → publish → 干净目录安装验证。npm version 会更新版本、提交并打 git tag；publish 前保留人工确认点，避免自动化误发。

填空处要补的是 `publish`。预演一次发布而不真正上传。它会打印将包含的文件与包体积，是发布检查里最省事的一步。

MAJOR 表示不兼容、MINOR 表示兼容新增、PATCH 表示修复，预发布用 -rc.N。变更日志按用户可感知的变化组织，而不是按 commit 罗列，并标注迁移方式。

变更日志按「用户能感知的变化」组织，而不是按 commit 罗列：新增能力、行为变更、废弃与移除、修复、迁移方式。破坏性变更要单独标注并给出替换路径，否则下游升级后只能靠报错反推。

「跳过 --dry-run」的根因：发布后才发现漏了 dist 或 bin。把 dry-run 写进发布脚本。

「破坏性变更只升 PATCH」的根因：下游自动升级后崩溃。按 semver 升 MAJOR 并写迁移说明。

本讲的核心结论：semver 是给依赖解析器与使用者看的兼容契约；发布流程：check → build → dry-run → version → publish → 干净安装验证；--dry-run 提前暴露 files/bin/dist 遗漏；破坏性变更必须升 MAJOR 并写迁移说明。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 破坏性变更只升 PATCH | 下游自动升级后崩溃 | 按 semver 升 MAJOR 并写迁移说明 |
| 跳过 --dry-run | 发布后才发现漏了 dist 或 bin | 把 dry-run 写进发布脚本 |
| 只验证本地能跑 | 生产依赖可能装在 devDependencies | 干净目录 npm install --omit=dev 验证 |


## 干净目录 --omit=dev 验证生产依赖

「只验证本地能跑」的根因：生产依赖可能装在 devDependencies。干净目录 npm install --omit=dev 验证。

「npm publish --dry-run 的主要作用是？」的正确答案是「发布前核对真实文件清单」：它能提前暴露 files/白名单与构建产物遗漏。

「新增一个向后兼容的 API 应该升？」的正确答案是「MINOR」：MINOR 表示兼容的新能力，下游 ^ 范围内可以安全升级。

关于「`package.json` 里 private: true 时执行 npm publish 会？」，先自己给出判断再往下看：private 是防止误发布应用仓库的保护开关。

private: true 是防误发的保护开关；publishConfig 可指定 registry 与 access。包体积与文件清单用 npm publish --dry-run 核对，别等到用户报 MODULE_NOT_FOUND 才发现 dist 没进 files。

「进阶：验证干净安装」要验证的是：在临时目录里 npm install 本地 tarball（npm pack 产物），用 --omit=dev 运行入口。动手时把 「用 npm pack 生成 .tgz」、「检查 MODULE_NOT_FOUND」 作为观察点。这一步能抓出「依赖放错组」和「files 漏文件」两类发布事故。

验证发布清单：--dry-run 看文件列表，npm pack 在临时目录安装并运行入口；两者缺一都可能漏掉 dist。

动手验证时，「基础：写发布脚本」对应的是：把 check/build/dry-run/version/publish 串成 npm scripts，并说明哪一步需要人工确认。

**在本机复现这一讲**



```bash

node examples/lessons/070-release.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/070-release.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<CheckList id='L070' title='第 070 讲 · 落地自检' :items='["验证「破坏性变更只升 PATCH」不会复现：按 semver 升 MAJOR 并写迁移说明","验证「跳过 --dry-run」不会复现：把 dry-run 写进发布脚本","完成练习「基础：写发布脚本」"]' />

<StepBox title='版本语义、变更日志与发布 npm · 排查顺序' :steps='[{"title":"排查：破坏性变更只升 PATCH","body":"根因：下游自动升级后崩溃。修正：按 semver 升 MAJOR 并写迁移说明。"},{"title":"排查：跳过 --dry-run","body":"根因：发布后才发现漏了 dist 或 bin。修正：把 dry-run 写进发布脚本。"},{"title":"排查：只验证本地能跑","body":"根因：生产依赖可能装在 devDependencies。修正：干净目录 npm install --omit=dev 验证。"}]' startLabel='从第一步开始' />

<Exercise title='基础：写发布脚本' task='把 check/build/dry-run/version/publish 串成 npm scripts，并说明哪一步需要人工确认。' :hints='["version 会打 git tag","publish 前人工复核"]' solution='&quot;release&quot;: &quot;npm run check &amp;&amp; npm run build &amp;&amp; npm publish --dry-run&quot;' explain='自动化到 dry-run 为止，最终 publish 保留人工确认点。' />

<Exercise title='进阶：验证干净安装' task='在临时目录里 npm install 本地 tarball（npm pack 产物），用 --omit=dev 运行入口。' :hints='["用 npm pack 生成 .tgz","检查 MODULE_NOT_FOUND"]' solution='npm pack &amp;&amp; cd /tmp &amp;&amp; npm install /path/pkg.tgz --omit=dev' explain='这一步能抓出「依赖放错组」和「files 漏文件」两类发布事故。' />

<Predict no='070-1' q='package.json 里 private: true 时执行 npm publish 会？' :options='["被拒绝","正常发布","自动改为 false","只发到内网"]' answer='0' output='被拒绝' explain='private 是防止误发布应用仓库的保护开关。' />

<FillBlank no='070-2' tpl='npm ___ --dry-run  # 发布前核对文件清单' :answers='["publish"]' hint='预演一次发布而不真正上传。' explain='它会打印将包含的文件与包体积，是发布检查里最省事的一步。' />

<Quiz no='070-3' q='新增一个向后兼容的 API 应该升？' :options='["MAJOR","MINOR","PATCH","不用发版"]' answer='1' explain='MINOR 表示兼容的新能力，下游 ^ 范围内可以安全升级。' />

<Quiz no='070-4' q='npm publish --dry-run 的主要作用是？' :options='["加速上传","自动生成版本号","发布前核对真实文件清单","压缩产物"]' answer='2' explain='它能提前暴露 files/白名单与构建产物遗漏。' />


## 自动化到 dry-run，最终发布留人工确认

单包发布走到 dry-run 就够了，多包仓库还要多一层拓扑判断：改了底层包，依赖它的每个包都要跟着发版，否则线上会同时跑着新旧两份实现。做法是按依赖关系做拓扑排序，被依赖的先发；用变更集记录每个包的semver 级别而不是人工拍版本号；发布后在干净目录安装产物验证入口与 exports。回滚时必须整组一起回，单独回一个包最容易造成版本组合从未被测试过。完整发布链路见[高级实战手册](/senior/)。

回滚要能回答「回到哪个版本」：tag 与变更日志对应，发布记录里带 commit SHA 与产物摘要。把版本号写进日志与指标标签，线上出问题时才能快速定位是哪次发布引入的。

「基础：写发布脚本」要验证的是：把 check/build/dry-run/version/publish 串成 npm scripts，并说明哪一步需要人工确认。动手时把 「version 会打 git tag」、「publish 前人工复核」 作为观察点。自动化到 dry-run 为止，最终 publish 保留人工确认点。

工程化阶段收束。下一阶段进入最直观的部分：Web 服务与主流框架。

把 tag 与回滚连起来：git tag 对应版本，发布记录带 SHA 与回滚目标。

把 semver 与下游连起来：^ 与 ~ 的范围决定升级策略，破坏性变更不升 MAJOR 等于把风险推给所有使用者。

收束时把这一讲与第 114 讲灰度、第 117 讲流水线连起来：版本号是可复现与可回滚的锚点。

<KnowledgeCard title='第 070 讲 · 一页纸速记' :points='["semver 是给依赖解析器与使用者看的兼容契约","发布流程：check → build → dry-run → version → publish → 干净安装验证","--dry-run 提前暴露 files/bin/dist 遗漏","破坏性变更必须升 MAJOR 并写迁移说明"]' :pitfalls='["破坏性变更只升 PATCH","跳过 --dry-run","只验证本地能跑"]' summary='工程化阶段收束。下一阶段进入最直观的部分：Web 服务与主流框架。' />


<CheckList id='LESSON-070' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「semver 是给依赖解析器与使用者看的兼容契约」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/070-release.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：写发布脚本」：把 check/build/dry-run/version/publish 串成 npm scripts，并说明哪一步需要人工确认。","遇到「破坏性变更只升 PATCH」时，能说出原因并给出修正：按 semver 升 MAJOR 并写迁移说明"]' />

---

配套示例：`examples/lessons/070-release.mjs`，运行 `node examples/lessons/070-release.mjs` 即可复现本讲主示例。

[上一讲](/engineering/benchmark) · [返回课程总目录](/guide/curriculum) · [下一讲](/engineering/capstone)
