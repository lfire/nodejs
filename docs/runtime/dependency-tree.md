---
title: 第 021 讲 依赖树、锁文件与 npm / pnpm / yarn
description: 能解释扁平化、幽灵依赖与锁文件的可复现性；运行时、模块与包 · 进阶 · 约 50 分钟
---

# 第 021 讲 · 依赖树、锁文件与 npm / pnpm / yarn

「我这边能跑」最常见的根因不是代码，而是依赖树不一致。锁文件、扁平化安装、幽灵依赖、peer 冲突，决定了同一份 `package.json` 在不同机器上能装出不同结果。这一讲把 npm / pnpm / yarn 的安装模型放到同一张图里比较。

<StageHeader stage='运行时、模块与包' level='进阶' time='50 分钟' goal='能解释扁平化、幽灵依赖与锁文件的可复现性' prereq='第 020 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/021-dependency-tree.mjs`，在仓库根目录执行 `node examples/lessons/021-dependency-tree.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。
- **进阶练习**：本讲有练习会用到 express 等外部服务或框架；主示例仍然零依赖可跑。没有环境时先跳过进阶练习，按讲义思路用内置模块做等价推演，不必为了这一讲去搭一套集群。


## 「我这边能跑」多数不是代码问题

「我这边能跑」多半不是代码问题，而是依赖树不一致。`package.json` 里的 ^1.2.3 描述的是范围，锁文件才记录这一次的确定结果。先分清「范围」与「结果」，才能理解为什么换台机器或换个包管理器就出错。

为什么明明没在 dependencies 里声明，代码却能 require 到某个包？为什么换了包管理器就报错？为什么 npm ci 比 npm install 更适合 CI？

「CI 里的一条命令之差」不是两种可以互换的写法：npm install这一侧，适合本地新增依赖，不适合可复现构建；npm ci这一侧，锁文件不一致直接失败，保证每次构建同一棵树。

先把「幽灵依赖」的范围划清楚：代码使用了未在 `package.json` 声明、但因依赖提升而恰好可解析的包，换环境即失效。后面凡是用到这个词的判断，都以此处定义为准。

**读出本机依赖树的形状**

```js
import { readFileSync, existsSync } from 'node:fs'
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
catch (e) { console.log('未安装时的错误码:', e.code) }
```

<OutputBox title='读出本机依赖树的形状 · 运行结果' output='锁文件版本: 3\n记录包数: 127\n根包: nodejs-zero-to-builder\n内置模块解析: node:fs\n未安装时的错误码: MODULE_NOT_FOUND' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 扁平化安装与提升的副作用

npm 的扁平化把兼容版本尽量提升到顶层 node_modules，减少重复安装；不兼容的留在嵌套目录。副作用是幽灵依赖：代码里用了未声明的包，因为被别人提升恰好能解析到。pnpm 用内容寻址仓库加符号链接，默认隔离，换工具后这类代码立刻暴露。

「三种包管理器」按「工具」划分：npm 对应 扁平化 node_modules；pnpm 对应 内容寻址仓库 + 符号链接；yarn 对应 Plug'n'Play 或 node_modules。最后一列「对幽灵依赖」依次是 可能暴露（被提升的包）；默认隔离，未声明不可见；PnP 模式严格隔离。

npm 把兼容版本尽量提升到顶层 node_modules，好处是少重复，副作用是幽灵依赖：没声明的包因被别人提升也恰好能解析到。pnpm 用内容寻址仓库加符号链接，默认不暴露未声明的包。锁文件里的 integrity 是内容哈希，保证下载内容未被替换。

锁文件里的 integrity 是内容哈希，配合 resolved 字段保证下载内容未被替换。lockfileVersion 3 只保留 packages 映射，比 v1 的树状结构更紧凑。评审 PR 时看锁文件变化，能发现「只改了一行代码却偷偷升了十几个间接依赖」。

「依赖了未声明的幽灵包」的根因：被其它依赖提升到了顶层。显式写进 dependencies，或换 pnpm 暴露问题。


### 兼容版本为什么被放到顶层

**依赖树与扁平化**

npm 会把兼容版本的依赖尽量提升到顶层 node_modules，减少重复；不兼容的留在嵌套目录。提升带来的副作用是「幽灵依赖」：你没声明的包因为被别人提升，恰好也能被解析到。pnpm 用内容寻址仓库 + 符号链接，默认不暴露未声明的包。


### 锁文件与可复现


package-lock.json / pnpm-lock.yaml / `yarn.lock` 记录精确版本、解析地址与完整性哈希。npm ci 按锁文件严格安装并先清空 node_modules，失败即报错；npm install 可能更新锁文件。CI 与生产构建应该只用 ci。

<Compare title='CI 里的一条命令之差' :panels='[{"label":"npm install","code":"# 可能按 semver 更新依赖并改写锁文件\nnpm install","note":"适合本地新增依赖，不适合可复现构建。"},{"label":"npm ci","code":"# 严格按锁文件安装，先清空 node_modules\nnpm ci","note":"锁文件不一致直接失败，保证每次构建同一棵树。"}]' note='两种写法在成功路径上可能等价，差别通常出现在边界与失败时。' />

**三种包管理器**

| 工具 | 存储模型 | 对幽灵依赖 |
| --- | --- | --- |
| npm | 扁平化 node_modules | 可能暴露（被提升的包） |
| pnpm | 内容寻址仓库 + 符号链接 | 默认隔离，未声明不可见 |
| yarn | Plug'n'Play 或 node_modules | PnP 模式严格隔离 |


## package.json 是范围，锁文件才是结果

semver 的范围写法决定了依赖树能不能漂移：^1.2.3 允许升到 &lt;2.0.0，~1.2.3 只允许 &lt;1.3.0，精确版本与锁文件才是确定结果。`package.json` 描述「可以接受什么」，package-lock.json 或 pnpm-lock.yaml 描述「这次实际装了什么」，两者不能互相替代。

语义化版本 ^1.2.3 允许安装到 &lt;2.0.0 的任意新版，所以 `package.json` 描述的是「范围」，锁文件描述的才是「这一次的确定结果」。完整性哈希还保证下载内容未被替换，是供应链安全的第一道校验。

填空处要补的是 `ci`。CI 与生产构建应使用的严格安装命令。ci 要求锁文件存在且与 `package.json` 匹配，安装结果与锁文件逐项一致。

关于「在 CI 里执行 npm ci，若锁文件与 `package.json` 不一致会？」，先自己给出判断再往下看：这是刻意设计：把不一致暴露在构建阶段，而不是留到运行时。

CI 与生产构建只用 npm ci，它会清空 node_modules 并严格按锁文件安装，不一致直接失败。不要靠 --force 绕过 peer 冲突，那只是把运行时风险往后推。把锁文件纳入版本控制并在 PR 里评审它的变化，是供应链安全的第一道闸。

动手验证时，「基础：读懂锁文件」对应的是：打开 package-lock.json，找出某个间接依赖的版本、resolved 与 integrity 字段，说明各自作用。


## npm ci 为什么不改写锁文件

npm ci 与 npm install 的差别是流程性的：ci 先清空 node_modules、严格按锁文件安装、锁文件与 `package.json` 不一致直接失败且不改写锁文件；install 会按 semver 求解并可能更新锁文件。CI 与生产构建只用 ci，本地新增依赖时才用 install。

「npm ci 与 npm install 的关键区别是？」的正确答案是「ci 严格按锁文件且不改写它」：ci 会先清空 node_modules，锁文件与 `package.json` 不一致时直接失败。

「CI 用 npm install 导致行为漂移」的根因：锁文件被更新。统一 npm ci，并把锁文件纳入版本控制。

供应链控制不止锁文件：审查新依赖的维护者、发布历史与 install 脚本（postinstall 会执行任意代码）、警惕名称近似包、定期生成 SBOM 并跑审计。遇到 peer 冲突用 overrides 显式声明版本，不要用 --force 把不兼容硬压进依赖树。

「peer 冲突靠 --force 硬装」的根因：版本约束被绕过，运行时才崩。调整依赖版本或用 overrides 显式声明。

动手验证时，「进阶：制造并修复幽灵依赖」对应的是：在一个临时项目里只装 A，却在代码里 require 它的某个子依赖，观察能否解析；再换 pnpm 重试。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 依赖了未声明的幽灵包 | 被其它依赖提升到了顶层 | 显式写进 dependencies，或换 pnpm 暴露问题 |
| CI 用 npm install 导致行为漂移 | 锁文件被更新 | 统一 npm ci，并把锁文件纳入版本控制 |
| peer 冲突靠 --force 硬装 | 版本约束被绕过，运行时才崩 | 调整依赖版本或用 overrides 显式声明 |


## 制造并修复一次幽灵依赖

「幽灵依赖是怎么产生的？」的正确答案是「扁平化提升让未声明的包也能被解析」：它能在当前树上跑通，但换包管理器或依赖升级后立刻失效。

「进阶：制造并修复幽灵依赖」要验证的是：在一个临时项目里只装 A，却在代码里 require 它的某个子依赖，观察能否解析；再换 pnpm 重试。动手时把 「对比两种 node_modules 结构」、「最后显式补声明」 作为观察点。能解析说明 qs 被提升；pnpm 下会 MODULE_NOT_FOUND，这正是它更严格的地方。

验证幽灵依赖：在临时项目里只装 A，却在代码里 require 它的某个子依赖，观察能否解析；再换 pnpm 重试，差异会直观显示扁平化的副作用。

「基础：读懂锁文件」要验证的是：打开 package-lock.json，找出某个间接依赖的版本、resolved 与 integrity 字段，说明各自作用。动手时把 「packages 键是安装路径」、「integrity 是内容哈希」 作为观察点。resolved 决定下载源，integrity 决定下载内容是否可信。

把 peer 冲突和 overrides 连起来：显式声明版本比 --force 更可维护。把决策写进 `package.json` 并附一句理由，后来者才知道为什么钉在这个版本。

关于「依赖树与扁平化」：npm 会把兼容版本的依赖尽量提升到顶层 node_modules，减少重复；不兼容的留在嵌套目录。

**在本机复现这一讲**



```bash

node examples/lessons/021-dependency-tree.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/021-dependency-tree.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：读懂锁文件' task='打开 package-lock.json，找出某个间接依赖的版本、resolved 与 integrity 字段，说明各自作用。' :hints='["packages 键是安装路径","integrity 是内容哈希"]' solution='// 用 JSON.parse 后打印 lock.packages[&#39;node_modules/xxx&#39;]' explain='resolved 决定下载源，integrity 决定下载内容是否可信。' />

<Exercise title='进阶：制造并修复幽灵依赖' task='在一个临时项目里只装 A，却在代码里 require 它的某个子依赖，观察能否解析；再换 pnpm 重试。' :hints='["对比两种 node_modules 结构","最后显式补声明"]' solution='npm install express\nnode -e &quot;console.log(require.resolve(&#39;qs&#39;))&quot;' explain='能解析说明 qs 被提升；pnpm 下会 MODULE_NOT_FOUND，这正是它更严格的地方。' />

<Predict no='021-1' q='在 CI 里执行 npm ci，若锁文件与 package.json 不一致会？' :options='["自动修复并继续","报错退出","只打印警告","忽略差异安装"]' answer='1' output='报错退出' explain='这是刻意设计：把不一致暴露在构建阶段，而不是留到运行时。' />

<FillBlank no='021-2' tpl='# 保证可复现构建\nnpm ___' :answers='["ci"]' hint='CI 与生产构建应使用的严格安装命令。' explain='ci 要求锁文件存在且与 package.json 匹配，安装结果与锁文件逐项一致。' />

<Quiz no='021-3' q='npm ci 与 npm install 的关键区别是？' :options='["ci 更快","ci 只装开发依赖","ci 严格按锁文件且不改写它","install 不能用于本地"]' answer='2' explain='ci 会先清空 node_modules，锁文件与 package.json 不一致时直接失败。' />

<Quiz no='021-4' q='幽灵依赖是怎么产生的？' :options='["npm 自动安装","V8 缓存","锁文件损坏","扁平化提升让未声明的包也能被解析"]' answer='3' explain='它能在当前树上跑通，但换包管理器或依赖升级后立刻失效。' />


## 完整性哈希是可复现与供应链的交叉点

本讲的核心结论：锁文件记录精确版本与完整性哈希，是可复现构建的依据；npm ci 严格按锁文件安装，CI/生产只用它；扁平化提升会产生幽灵依赖，pnpm 默认隔离；不要靠 --force 绕过 peer 冲突，用版本或 overrides 解决。

依赖可复现了，下一讲把 scripts、生命周期与全局指令串成一个可发布的命令行工具。

收束时把依赖树和第 96 讲的供应链、第 117 讲的 SBOM 连起来：锁文件是可复现的起点，SBOM 是全局视图，短期凭据是发布端防线。三层共同构成可信交付链。

把锁文件和评审流程连起来：PR 里若只改一行代码却带动十几个间接依赖升级，应先停下来看原因。锁文件 diff 是供应链审计最便宜的入口。

<KnowledgeCard title='第 021 讲 · 一页纸速记' :points='["锁文件记录精确版本与完整性哈希，是可复现构建的依据","npm ci 严格按锁文件安装，CI/生产只用它","扁平化提升会产生幽灵依赖，pnpm 默认隔离","不要靠 --force 绕过 peer 冲突，用版本或 overrides 解决"]' :pitfalls='["依赖了未声明的幽灵包","CI 用 npm install 导致行为漂移","peer 冲突靠 --force 硬装"]' summary='依赖可复现了，下一讲把 scripts、生命周期与全局指令串成一个可发布的命令行工具。' />


<CheckList id='LESSON-021' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「锁文件记录精确版本与完整性哈希，是可复现构建的依据」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/021-dependency-tree.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：读懂锁文件」：打开 package-lock.json，找出某个间接依赖的版本、resolved 与 integrity 字段，说明各自作用。","遇到「依赖了未声明的幽灵包」时，能说出原因并给出修正：显式写进 dependencies，或换 pnpm 暴露问题"]' />

---

配套示例：`examples/lessons/021-dependency-tree.mjs`，运行 `node examples/lessons/021-dependency-tree.mjs` 即可复现本讲主示例。

[上一讲](/runtime/package-json) · [返回课程总目录](/guide/curriculum) · [下一讲](/runtime/scripts-bin)
