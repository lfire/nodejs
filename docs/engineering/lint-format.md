---
title: 第 065 讲 ESLint / Prettier / editorconfig 与门禁
description: 能把规范固化成提交前自动检查；工程化、TypeScript 与测试 · 基础 · 约 40 分钟
---

# 第 065 讲 · ESLint / Prettier / editorconfig 与门禁

代码规范的价值在于「不需要讨论」：格式由工具自动决定，可疑写法由 linter 拦下，规则随仓库走而不是靠口头约定。这一讲把 ESLint 扁平配置、Prettier 与提交前钩子配成一条最小可用的门禁。

<StageHeader stage='工程化、TypeScript 与测试' level='基础' time='40 分钟' goal='能把规范固化成提交前自动检查' prereq='第 062 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/065-lint-format.mjs`，在仓库根目录执行 `node examples/lessons/065-lint-format.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 40 分钟，建议 12 分钟读讲义、20 分钟跑与改示例、8 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 规范的价值是不需要讨论

规范的价值是不需要讨论：排版交给格式化工具，语义问题交给 linter，规则随仓库走而不是靠口头约定。

为什么格式化规则不该同时出现在 linter 里？为什么 CI 通过了但同事提交的代码还是没格式化？为什么 flat config 和 .eslintrc 不能混用？

「三层规范」按「层」划分：编辑器一致性 对应 .editorconfig；排版 对应 Prettier；语义问题 对应 ESLint flat config。后面几项同样落在这套划分里：聚合门禁 对应 npm run check。最后一列「执行时机」依次是 打开文件即生效；保存时 / 提交前；提交前 / CI；CI 与本地统一。

ESLint 9 起默认扁平配置 `eslint.config.js`，按 files 匹配规则，可为 src、test、脚本分别写不同集合；旧 .eslintrc 不能与之混用。Prettier 只管排版，正确做法是关掉 linter 里所有格式类规则，避免两个工具对同一处反复改写。

填空处要补的是 `typecheck`。把静态类型检查并入聚合门禁。&& 保证前一步失败即停止，且本地与 CI 顺序完全一致。

**一条命令检查格式与规范**

```js
import { readFileSync } from 'node:fs'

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
console.log('提交前只跑快检查，重测试留给 CI')
```

<OutputBox title='一条命令检查格式与规范 · 运行结果' output='扁平配置示例: export default [\n规则数: 4\n现有 scripts: dev, build, preview\n建议聚合命令: &quot;check&quot;: &quot;npm run lint &amp;&amp; npm run typecheck &amp;&amp; npm run test&quot;\n提交前只跑快检查，重测试留给 CI' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**三层规范**

| 层 | 工具 | 执行时机 |
| --- | --- | --- |
| 编辑器一致性 | .editorconfig | 打开文件即生效 |
| 排版 | Prettier | 保存时 / 提交前 |
| 语义问题 | ESLint flat config | 提交前 / CI |
| 聚合门禁 | npm run check | CI 与本地统一 |


### 两套规则都管引号就会打架

**职责分离**

Prettier 只管排版（引号、分号、换行），ESLint 管语义问题（未使用变量、悬空 Promise、危险 API）。两者重叠会互相打架，正确做法是关掉 linter 里所有格式类规则，让格式化独占排版。


### 扁平配置按文件匹配

**配置与执行点**

ESLint 9 起默认用 `eslint.config.js` 扁平配置，按文件匹配规则；Prettier 用 .prettierrc；editorconfig 保证编辑器行为一致。执行点至少有两个：编辑器保存时自动修、提交前或 CI 强制检查，后者才是真正的门禁。

关掉 linter 里的格式类规则，提交前只跑秒级检查，重测试留给 CI。CI 里加 --check 才能真正成为约束，编辑器插件只是体验。

本讲的核心结论：Prettier 管排版、ESLint 管语义，职责必须分离；ESLint 9 用 `eslint.config.js` 扁平配置，按 files 匹配；本地/钩子/CI 调用同一条 npm run check；提交前只跑秒级检查，重测试交给 CI。


## 编辑器是体验，CI 才是约束

门禁的有效性取决于「是否无法绕过」。编辑器插件是体验，pre-commit 是习惯，CI 才是约束。三者调用同一条 npm script，能保证规则升级时不会出现「本地过了线上挂」的漂移。

ESLint 9 起用 `eslint.config.js` 扁平配置按文件匹配规则；Prettier 只管排版，两者重叠会互相改写。editorconfig 保证编辑器行为一致，npm scripts 是编辑器、钩子与 CI 共同认识的入口。

editorconfig 统一缩进、换行符与末尾换行，是编辑器和格式化工具共同认识的最低层约定。规则写进配置文件随仓库走，才不会变成口头约定；升级时只改一处，所有人下次拉取即生效。

「只在编辑器里配格式化」的根因：没装插件的同事提交未格式化代码。CI 里加 --check。

「ESLint 与 Prettier 都管引号」的根因：规则冲突、反复改写。linter 关闭格式类规则。

「把全量 E2E 放进 pre-commit」的根因：提交变慢，钩子被跳过。钩子只跑秒级检查。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| ESLint 与 Prettier 都管引号 | 规则冲突、反复改写 | linter 关闭格式类规则 |
| 只在编辑器里配格式化 | 没装插件的同事提交未格式化代码 | CI 里加 --check |
| 把全量 E2E 放进 pre-commit | 提交变慢，钩子被跳过 | 钩子只跑秒级检查 |


## 给 .mjs 与测试文件写两段规则

关于「ESLint 9 的默认配置文件是？」，先自己给出判断再往下看：flat config 按文件匹配规则，与旧 .eslintrc 不能混用。

「ESLint 与 Prettier 的正确分工是？」的正确答案是「Prettier 管排版、ESLint 管语义问题」：职责分离才能避免规则互相覆盖。

提交前钩子只跑秒级检查，重的 E2E、压测、覆盖率门禁留给 CI。钩子太慢一定会被绕过；用 git diff --cached --name-only 只检查暂存文件，能把它保持在秒级。

「基础：写一份扁平配置」要验证的是：为 .mjs 与 .ts 分别配置规则，并说明 files 匹配的作用。动手时把 「按文件类型分块」、「测试文件可放宽规则」 作为观察点。按文件匹配比全局一把梭更贴合真实项目。

「进阶：搭提交前钩子」要验证的是：用简单脚本实现 pre-commit：只对暂存文件跑格式检查，失败则拒绝提交。动手时把 「用 git diff --cached --name-only」、「避免全量扫描」 作为观察点。只检查暂存文件能让钩子保持在秒级。

验证三类问题：未使用变量、类型不匹配、行为回归，确认分别被 linter/typecheck/test 拦下。

把扁平配置与文件匹配连起来：src、test、脚本可以各有一套规则，避免测试文件被生产规则误伤。

动手验证时，「基础：写一份扁平配置」对应的是：为 .mjs 与 .ts 分别配置规则，并说明 files 匹配的作用。

**在本机复现这一讲**



```bash

node examples/lessons/065-lint-format.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/065-lint-format.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<CheckList id='L065' title='第 065 讲 · 落地自检' :items='["验证「ESLint 与 Prettier 都管引号」不会复现：linter 关闭格式类规则","验证「只在编辑器里配格式化」不会复现：CI 里加 --check","完成练习「基础：写一份扁平配置」"]' />

<StepBox title='ESLint / Prettier /… · 排查顺序' :steps='[{"title":"排查：ESLint 与 Prettier 都管引号","body":"根因：规则冲突、反复改写。修正：linter 关闭格式类规则。"},{"title":"排查：只在编辑器里配格式化","body":"根因：没装插件的同事提交未格式化代码。修正：CI 里加 --check。"},{"title":"排查：把全量 E2E 放进 pre-commit","body":"根因：提交变慢，钩子被跳过。修正：钩子只跑秒级检查。"}]' startLabel='从第一步开始' />

<Exercise title='基础：写一份扁平配置' task='为 .mjs 与 .ts 分别配置规则，并说明 files 匹配的作用。' :hints='["按文件类型分块","测试文件可放宽规则"]' solution='export default [{ files: [&#39;**/*.mjs&#39;], rules: {...} }, { files: [&#39;test/**&#39;], rules: {...} }]' explain='按文件匹配比全局一把梭更贴合真实项目。' />

<Exercise title='进阶：搭提交前钩子' task='用简单脚本实现 pre-commit：只对暂存文件跑格式检查，失败则拒绝提交。' :hints='["用 git diff --cached --name-only","避免全量扫描"]' solution='const files = execSync(&#39;git diff --cached --name-only&#39;).toString().trim()' explain='只检查暂存文件能让钩子保持在秒级。' />

<Predict no='065-1' q='ESLint 9 的默认配置文件是？' :options='[".eslintrc.json","eslint.config.js 扁平配置","package.json 的 eslint 字段",".eslintrc.js"]' answer='1' output='eslint.config.js 扁平配置' explain='flat config 按文件匹配规则，与旧 .eslintrc 不能混用。' />

<FillBlank no='065-2' tpl='&quot;check&quot;: &quot;npm run lint &amp;&amp; npm run ___ &amp;&amp; npm run test&quot;' :answers='["typecheck"]' hint='把静态类型检查并入聚合门禁。' explain='&amp;&amp; 保证前一步失败即停止，且本地与 CI 顺序完全一致。' />

<Quiz no='065-3' q='ESLint 与 Prettier 的正确分工是？' :options='["都管格式","都管语义","Prettier 管排版、ESLint 管语义问题","由 TypeScript 代替"]' answer='2' explain='职责分离才能避免规则互相覆盖。' />

<Quiz no='065-4' q='让规范真正成为门禁的关键是？' :options='["装更多插件","只在发布前检查","写进 README","本地与 CI 执行同一条 check 命令"]' answer='3' explain='同一入口才不会随环境漂移。' />


## 同一条 check 命令不能随环境漂移

npm scripts 是唯一被 npm、编辑器插件、pre-commit 与 CI 共同认识的入口。把 lint、typecheck、test 串成 check，用 && 保证失败即停，本地与 CI 调用同一条命令，规则不会随环境漂移。

「让规范真正成为门禁的关键是？」的正确答案是「本地与 CI 执行同一条 check 命令」：同一入口才不会随环境漂移。

验证门禁有效性可以故意提交一处未使用变量与一处格式错误，确认 pre-commit 拦下前者、Prettier 修好后者、CI 的 --check 对未格式化代码失败。三项分别对应语义、排版与强制约束。

门禁立住了，下一讲用 `node:test` 把行为回归也纳入同一条命令。

收束时把这一讲与第 70 讲发布、第 117 讲流水线连起来：check 是全流程共用的唯一入口。

把钩子与 CI 连起来：钩子只跑秒级检查，重的 E2E 留给 CI；用 git diff --cached 只查暂存文件。

动手验证时，「进阶：搭提交前钩子」对应的是：用简单脚本实现 pre-commit：只对暂存文件跑格式检查，失败则拒绝提交。

<KnowledgeCard title='第 065 讲 · 一页纸速记' :points='["Prettier 管排版、ESLint 管语义，职责必须分离","ESLint 9 用 eslint.config.js 扁平配置，按 files 匹配","本地/钩子/CI 调用同一条 npm run check","提交前只跑秒级检查，重测试交给 CI"]' :pitfalls='["ESLint 与 Prettier 都管引号","只在编辑器里配格式化","把全量 E2E 放进 pre-commit"]' summary='门禁立住了，下一讲用 node:test 把行为回归也纳入同一条命令。' />


<CheckList id='LESSON-065' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「Prettier 管排版、ESLint 管语义，职责必须分离」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/065-lint-format.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：写一份扁平配置」：为 .mjs 与 .ts 分别配置规则，并说明 files 匹配的作用。","遇到「ESLint 与 Prettier 都管引号」时，能说出原因并给出修正：linter 关闭格式类规则"]' />

---

配套示例：`examples/lessons/065-lint-format.mjs`，运行 `node examples/lessons/065-lint-format.mjs` 即可复现本讲主示例。

[上一讲](/engineering/type-design) · [返回课程总目录](/guide/curriculum) · [下一讲](/engineering/node-test)
