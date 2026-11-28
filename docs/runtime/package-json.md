---
title: 第 020 讲 package.json 全字段与发布清单
description: 能写清包的入口、文件白名单与发布元数据；运行时、模块与包 · 基础 · 约 40 分钟
---

# 第 020 讲 · package.json 全字段与发布清单

`package.json` 不只是依赖清单，它同时决定模块类型、入口、哪些文件会被发布、脚本如何执行、以及安装时的兼容性提示。这一讲按「解析 / 发布 / 运行」三组把关键字段过一遍，避免发布后才发现漏了文件或装不上。

<StageHeader stage='运行时、模块与包' level='基础' time='40 分钟' goal='能写清包的入口、文件白名单与发布元数据' prereq='第 019 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/020-package-json.mjs`，在仓库根目录执行 `node examples/lessons/020-package-json.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 40 分钟，建议 12 分钟读讲义、20 分钟跑与改示例、8 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## package.json 同时管解析、发布与运行

`package.json` 不只是依赖清单，它同时决定模块类型、入口、哪些文件会被发布、脚本如何执行以及安装时的兼容性提示。按「解析 / 发布 / 运行」三组去记，比逐条背字段更不容易漏。

为什么本地能跑，npm publish 之后别人 require 不到？为什么 files 白名单写了却把 README 漏掉？为什么某些依赖装到了 devDependencies 结果线上缺包？都是配置问题而不是代码问题。

「字段分组速查」按「组」列出 4 项；「字段」一列依次是 type / exports / main / imports、files / bin / private、scripts / engines / packageManager，对应的「组」是 解析、发布、运行。

`package.json` 可以按三组读：解析组（type、main、module、exports、imports）、发布组（files、bin、private、publishConfig）、运行组（scripts、engines、packageManager、dependencies 谱系）。分组之后，字段之间的优先级才容易记。

type 决定 .js 被当 ESM 还是 CJS；exports 优先于 main；imports 定义包内私有别名；engines 声明运行时约束。files 是发布白名单，但 `package.json`、README、LICENSE 与 main 指向的文件始终包含。dependencies 与 devDependencies 决定 npm ci --omit=dev 之后还剩什么。

示例读取本仓库的 `package.json`，打印 name、type、scripts、devDependencies、files 与 bin，并提示用 --dry-run 复核清单。它同时演示了读配置时应该关注哪几组字段。

bin 字段把文件注册成命令，安装时 npm 在 .bin 目录创建链接；入口首行必须有 shebang（#!/usr/bin/env node），否则系统不知道用哪个解释器。全局安装时链接到全局可执行目录，本地安装时放在 node_modules/.bin 供 scripts 调用。

**用 npm 自带能力检查发布清单**

```js
import { readFileSync } from 'node:fs'
import { createRequire } from 'node:module'

const require = createRequire(import.meta.url)
const pkg = JSON.parse(readFileSync(new URL('../../package.json', import.meta.url)))

console.log('name/version:', pkg.name, pkg.version)
console.log('type:', pkg.type || '(默认 commonjs)')
console.log('scripts:', Object.keys(pkg.scripts || {}).join(', '))
console.log('devDependencies:', Object.keys(pkg.devDependencies || {}).join(', '))
console.log('files 白名单:', (pkg.files || ['(未声明，按 .gitignore 排除)']).join(', '))
console.log('bin 指令:', Object.keys(pkg.bin || {}).join(', ') || '(无)')
console.log('提示：用 npm publish --dry-run 查看真实发布文件列表')
```

<OutputBox title='用 npm 自带能力检查发布清单 · 运行结果' output='name/version: nodejs-zero-to-builder 1.0.0\ntype: module\nscripts: dev, build, preview\ndevDependencies: vitepress\nfiles 白名单: (未声明，按 .gitignore 排除)\nbin 指令: (无)\n提示：用 npm publish --dry-run 查看真实发布文件列表' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


### type 与 exports 谁说了算

**解析相关字段**

type 决定 .js 被当 ESM 还是 CJS；main/module/exports 决定入口（exports 优先）；imports 定义包内私有别名；engines 声明运行时约束。字段之间是有优先级的，混用时要以解析器的规则为准。

**字段分组速查**

| 组 | 字段 | 作用 |
| --- | --- | --- |
| 解析 | type / exports / main / imports | 决定入口与模块制式 |
| 发布 | files / bin / private | 决定带上哪些文件、是否注册命令 |
| 运行 | scripts / engines / packageManager | 统一命令与版本约束 |
| 依赖 | dependencies / peerDependencies / devDependencies | 决定生产环境装什么 |


### 发布与运行相关字段


files 是发布白名单，package.json/README/LICENSE 会始终包含；bin 把命令注册成可执行文件；scripts 提供统一入口；dependencies 与 devDependencies 决定 npm ci --omit=dev 之后还剩什么。

「本地能跑但发布后缺文件」通常是构建产物没进 files 白名单，或 main 指向了 dist 却忘了打包。用 npm publish --dry-run 查看真实文件列表，再在干净目录里 npm install --omit=dev 跑一次入口，是发布前最省事的两道检查。


## 发布白名单与 bin 指令

files 是发布白名单，但 `package.json`、README、LICENSE 与 main 指向的文件会始终包含。npm 打包时还会叠加 .npmignore 与 .gitignore 的规则。常见事故是构建产物在 dist/ 却没进白名单，本地能跑、发布后缺文件。

npm 在打包时会按 files 白名单与 .npmignore / .gitignore 取交集，但 `package.json`、README、LICENSE、main 指向的文件永远包含。因此「本地能跑但发布后缺文件」通常是构建产物没进白名单，或者 main 指向了 dist/ 却没把 dist/ 列进去。

先把「files」的范围划清楚：`package.json` 中声明的发布白名单；未声明时按 .npmignore/.gitignore 排除，但核心元数据文件始终包含。后面凡是用到这个词的判断，都以此处定义为准。

填空处要补的是 `node`。shebang 让系统知道用哪个解释器执行。npm 在安装包时会为 bin 字段创建可执行链接，缺 shebang 会导致脚本无法直接运行。

「bin 指令装了不能执行」的根因：入口文件缺 shebang 或未声明 bin。首行加 #!/usr/bin/env node 并配置 bin。

「线上缺依赖」的根因：把运行时依赖误装成 devDependencies。生产依赖放 dependencies，CI 用 --omit=dev 验证。

本讲的核心结论：exports 优先于 main，且是包的公开边界；files 决定发布白名单，务必包含构建产物；运行时依赖必须在 dependencies，用 --omit=dev 验证；bin 入口要有 shebang，发布前跑 npm publish --dry-run。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 发布后缺少 dist 产物 | files 白名单没包含构建目录 | 把 dist 列入 files，并用 --dry-run 验证 |
| 线上缺依赖 | 把运行时依赖误装成 devDependencies | 生产依赖放 dependencies，CI 用 --omit=dev 验证 |
| bin 指令装了不能执行 | 入口文件缺 shebang 或未声明 bin | 首行加 #!/usr/bin/env node 并配置 bin |

<StepBox title='package.json 全字段与发布清… · 排查顺序' :steps='[{"title":"排查：发布后缺少 dist 产物","body":"根因：files 白名单没包含构建目录。修正：把 dist 列入 files，并用 --dry-run 验证。"},{"title":"排查：线上缺依赖","body":"根因：把运行时依赖误装成 devDependencies。修正：生产依赖放 dependencies，CI 用 --omit=dev 验证。"},{"title":"排查：bin 指令装了不能执行","body":"根因：入口文件缺 shebang 或未声明 bin。修正：首行加 #!/usr/bin/env node 并配置 bin。"}]' startLabel='从第一步开始' />


## 用 --dry-run 核对真实文件清单

发布前两道检查最省事：npm publish --dry-run 看真实文件清单与包体积；在临时目录 npm install 生成的 .tgz 并用 --omit=dev 运行入口。再配 engines 与 packageManager 锁定运行时与包管理器版本，整条发布链才可复现。

「npm publish --dry-run 的主要价值是？」的正确答案是「在真正发布前查看实际会上传的文件列表」：它能提前暴露 files/白名单配置错误。

关于「把运行时依赖放进 devDependencies，生产用 npm ci --omit=dev 会？」，先自己给出判断再往下看：--omit=dev 会跳过开发依赖；生产依赖必须放在 dependencies。

验证发布清单：npm publish --dry-run 看文件列表，npm pack 生成 tarball 在临时目录安装并运行入口。前者查清单，后者查安装后的真实行为。

「基础：给包补发布配置」要验证的是：为一个 CLI 包写 type、bin、files、engines 与 scripts，并用 --dry-run 检查清单。动手时把 「bin 指向带 shebang 的文件」、「files 包含 dist」 作为观察点。发布前检查清单比发布后补版本更省事。

「进阶：验证生产依赖完整」要验证的是：用 npm ci --omit=dev 装一遍，再运行入口，确认没有误放到 devDependencies 的运行时依赖。动手时把 「在干净目录或容器里做」、「观察 MODULE_NOT_FOUND」 作为观察点。这是发布前最容易被跳过、上线后最致命的一步检查。

**在本机复现这一讲**



```bash

node examples/lessons/020-package-json.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/020-package-json.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<CheckList id='L020' title='第 020 讲 · 落地自检' :items='["验证「发布后缺少 dist 产物」不会复现：把 dist 列入 files，并用 --dry-run 验证","验证「线上缺依赖」不会复现：生产依赖放 dependencies，CI 用 --omit=dev 验证","完成练习「基础：给包补发布配置」"]' />

<Exercise title='基础：给包补发布配置' task='为一个 CLI 包写 type、bin、files、engines 与 scripts，并用 --dry-run 检查清单。' :hints='["bin 指向带 shebang 的文件","files 包含 dist"]' solution='&quot;bin&quot;: { &quot;mytool&quot;: &quot;./bin/cli.mjs&quot; },\n&quot;files&quot;: [&quot;bin&quot;, &quot;dist&quot;]' explain='发布前检查清单比发布后补版本更省事。' />

<Exercise title='进阶：验证生产依赖完整' task='用 npm ci --omit=dev 装一遍，再运行入口，确认没有误放到 devDependencies 的运行时依赖。' :hints='["在干净目录或容器里做","观察 MODULE_NOT_FOUND"]' solution='npm ci --omit=dev &amp;&amp; node dist/index.mjs' explain='这是发布前最容易被跳过、上线后最致命的一步检查。' />

<Predict no='020-1' q='把运行时依赖放进 devDependencies，生产用 npm ci --omit=dev 会？' :options='["正常安装","自动移到 dependencies","该依赖不会被安装，运行时报找不到模块","只警告"]' answer='2' output='该依赖不会被安装，运行时报找不到模块' explain='--omit=dev 会跳过开发依赖；生产依赖必须放在 dependencies。' />

<FillBlank no='020-2' tpl='// 可执行入口首行\n#!/usr/bin/env ___\nconsole.log(&#39;cli&#39;)' :answers='["node"]' hint='shebang 让系统知道用哪个解释器执行。' explain='npm 在安装包时会为 bin 字段创建可执行链接，缺 shebang 会导致脚本无法直接运行。' />

<Quiz no='020-3' q='package.json 里 exports 存在时，入口以谁为准？' :options='["main","module","index.js","exports"]' answer='3' explain='exports 优先级最高，且会限制未列出的子路径。' />

<Quiz no='020-4' q='npm publish --dry-run 的主要价值是？' :options='["在真正发布前查看实际会上传的文件列表","加速发布","自动修复版本号","自动生成文档"]' answer='0' explain='它能提前暴露 files/白名单配置错误。' />


## 字段分组比逐条记 API 更有用

「发布后缺少 dist 产物」的根因：files 白名单没包含构建目录。把 dist 列入 files，并用 --dry-run 验证。

依赖分组直接决定生产镜像内容：dependencies 是运行时所需，devDependencies 在 npm ci --omit=dev 后被跳过，peerDependencies 由宿主提供，optionalDependencies 失败不阻断安装。把运行时依赖误放进 devDependencies，本地无感、线上 MODULE_NOT_FOUND。

「`package.json` 里 exports 存在时，入口以谁为准？」的正确答案是「exports」：exports 优先级最高，且会限制未列出的子路径。

包的配置讲完了，下一讲进入依赖树与锁文件：可复现构建到底靠什么。

把字段分组和排障连起来：找不到模块查 exports/type，缺文件查 files，装不上查 engines/packageManager，生产缺依赖查 dependencies 分组。按组定位比逐字段翻文档快得多。

收束时把 `package.json` 与第 21 讲的锁文件、第 22 讲的生命周期串起来：入口、依赖树、执行入口三份配置共同决定一个包能否被正确安装与运行。

把 bin 和 scripts 连起来：局部安装时 bin 在 node_modules/.bin 供 scripts 调用，全局安装时链到全局可执行目录；入口 shebang 决定系统用哪个解释器。三处对齐命令才可用。

动手验证时，「基础：给包补发布配置」对应的是：为一个 CLI 包写 type、bin、files、engines 与 scripts，并用 --dry-run 检查清单。

<KnowledgeCard title='第 020 讲 · 一页纸速记' :points='["exports 优先于 main，且是包的公开边界","files 决定发布白名单，务必包含构建产物","运行时依赖必须在 dependencies，用 --omit=dev 验证","bin 入口要有 shebang，发布前跑 npm publish --dry-run"]' :pitfalls='["发布后缺少 dist 产物","线上缺依赖","bin 指令装了不能执行"]' summary='包的配置讲完了，下一讲进入依赖树与锁文件：可复现构建到底靠什么。' />


<CheckList id='LESSON-020' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「exports 优先于 main，且是包的公开边界」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/020-package-json.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：给包补发布配置」：为一个 CLI 包写 type、bin、files、engines 与 scripts，并用 --dry-run 检查清单。","遇到「发布后缺少 dist 产物」时，能说出原因并给出修正：把 dist 列入 files，并用 --dry-run 验证"]' />

---

配套示例：`examples/lessons/020-package-json.mjs`，运行 `node examples/lessons/020-package-json.mjs` 即可复现本讲主示例。

[上一讲](/runtime/dual-package) · [返回课程总目录](/guide/curriculum) · [下一讲](/runtime/dependency-tree)
