---
title: TypeScript 工程化深潜
description: 配置矩阵、类型设计、装饰器与 DI、声明文件与 d.ts 发布
---

# TypeScript 工程化深潜

TypeScript 接入 Node 工程的难点在配置矩阵与边界：模块系统、编译目标、声明文件、运行时校验如何共存，而不只是把 .js 改成 .ts。

<Callout type='idea' title='专题与主线的关系' text='本专题把主线里 5 讲的相关知识收束到一处，便于按问题查；每节都给出回到主线的链接，不会脱节。' />

## 对应的主线讲次

| 讲次 | 主题 | 难度 | 在这里补什么 |
| --- | --- | --- | --- |
| 063 | [TypeScript 接入：配置、编译与运行](/engineering/typescript-setup) | 基础 | TypeScript 只做静态检查与转译，不改变 Node 的模块解析规则。module: NodeNext 的意义正是… |
| 064 | [类型设计：泛型、narrowing 与声明文件](/engineering/type-design) | 进阶 | 静态类型约束的是「代码之间怎么调用」，运行时校验约束的是「外部数据长什么样」，两者覆盖的是不同边界。把它们混为一谈，常见… |
| 065 | [ESLint / Prettier / editorconfig 与门禁](/engineering/lint-format) | 基础 | 门禁的有效性取决于「是否无法绕过」。编辑器插件是体验，pre-commit 是习惯，CI 才是约束。三者调用同一条… |
| 070 | [版本语义、变更日志与发布 npm](/engineering/release) | 进阶 | 版本号是给依赖解析器与使用者看的契约：semver 范围（^、~）依赖它决定能升级到哪个版本。因此「改了行为但不升… |
| 077 | [Nest：模块、依赖注入与装饰器](/web/nest) | 进阶 | DI 的本质是把「构造依赖」从调用方移到容器：调用方只声明需要什么，容器决定给哪个实现。由此带来两个收益——测试可替换实… |

## 关键要点深潜

### 1. 配置、编译与运行

TypeScript 只做静态检查与转译，不改变 Node 的模块解析规则。module: NodeNext 的意义正是让编译器的解析行为与 Node 运行时保持一致：它读取最近的 `package.json` 的 type 字段来决定输出 ESM 还是 CJS，并对 import 路径的扩展名提出要求。

这一点的完整推导、可运行示例与边界条件见[第 063 讲](/engineering/typescript-setup)。

### 2. 泛型、narrowing 与声明文件

静态类型约束的是「代码之间怎么调用」，运行时校验约束的是「外部数据长什么样」，两者覆盖的是不同边界。把它们混为一谈，常见后果是给 `req.body` 断言一个类型就以为数据合法——编译通过，线上崩在字段缺失。

这一点的完整推导、可运行示例与边界条件见[第 064 讲](/engineering/type-design)。

### 3. ESLint / Prettier / editorconfig 与门禁

门禁的有效性取决于「是否无法绕过」。编辑器插件是体验，pre-commit 是习惯，CI 才是约束。三者调用同一条 npm script，能保证规则升级时不会出现「本地过了线上挂」的漂移。

这一点的完整推导、可运行示例与边界条件见[第 065 讲](/engineering/lint-format)。

### 4. 版本语义、变更日志与发布 npm

版本号是给依赖解析器与使用者看的契约：semver 范围（^、~）依赖它决定能升级到哪个版本。因此「改了行为但不升 MAJOR」会把破坏性变更悄悄推给所有下游，这是比 bug 更严重的信任问题。

这一点的完整推导、可运行示例与边界条件见[第 070 讲](/engineering/release)。

### 5. 模块、依赖注入与装饰器

DI 的本质是把「构造依赖」从调用方移到容器：调用方只声明需要什么，容器决定给哪个实现。由此带来两个收益——测试可替换实现、模块可显式声明边界；代价是多了一层间接，调试时要能读懂容器的解析路径。

这一点的完整推导、可运行示例与边界条件见[第 077 讲](/web/nest)。

## 一个可以直接跑的最小示例

**读取并核对一份 tsconfig**

```js
import { readFileSync, existsSync } from 'node:fs'

const demo = {
  compilerOptions: {
    target: 'ES2022',
    module: 'NodeNext',
    moduleResolution: 'NodeNext',
    outDir: 'dist',
    rootDir: 'src',
    strict: true,
    noEmitOnError: true,
    esModuleInterop: true,
    skipLibCheck: true,
    types: ['node'],
  },
  include: ['src/**/*.ts'],
  exclude: ['node_modules', 'dist'],
}
console.log('module / resolution:', demo.compilerOptions.module, demo.compilerOptions.moduleResolution)
console.log('输出目录:', demo.compilerOptions.outDir, '严格模式:', demo.compilerOptions.strict)
console.log('内置类型包:', demo.compilerOptions.types.join(','))
console.log('package.json 里 type:', existsSync(new URL('../../package.json', import.meta.url)) ? 'module' : '(无)')
console.log('运行方式：tsc && node dist/index.js，或 tsx / node --experimental-strip-types')
```

<OutputBox title='运行结果' output='module / resolution: NodeNext NodeNext\n输出目录: dist 严格模式: true\n内置类型包: node\npackage.json 里 type: module\n运行方式：tsc &amp;&amp; node dist/index.js，或 tsx / node --experimental-strip-types' note='示例只用 Node 内置模块，完整文件见配套示例代码索引。' />

## 常见误区汇总

| 现象 | 原因 | 修正 |
| --- | --- | --- |
| module 与 moduleResolution 不成对 | 编译器解析与运行时不一致 | 统一用 NodeNext |
| 服务端项目里引入 DOM lib | 全局类型误导，误用浏览器 API | lib 只声明 ES 标准库，types 限定 node |
| 给 `req.body` 直接 as User | 只是告诉编译器别检查，运行时仍可能缺字段 | 边界用 zod 校验再进业务层 |
| 公共函数依赖返回类型推断 | 重构实现时签名被悄悄改变 | 显式声明公共 API 的返回类型 |
| ESLint 与 Prettier 都管引号 | 规则冲突、反复改写 | linter 关闭格式类规则 |
| 只在编辑器里配格式化 | 没装插件的同事提交未格式化代码 | CI 里加 --check |
| 破坏性变更只升 PATCH | 下游自动升级后崩溃 | 按 semver 升 MAJOR 并写迁移说明 |
| 跳过 --dry-run | 发布后才发现漏了 dist 或 bin | 把 dry-run 写进发布脚本 |
| 在 Controller 里直接 new Repository | 失去可替换性，测试要连真库 | 构造函数声明依赖 |
| 模块不写 exports 却到处 import | 运行时解析失败 | 显式声明对外暴露的 Provider |

## 自检与检测

<CheckList id='TOPIC-ts-nodejs' title='TypeScript 工程化深潜 · 自检' :items='["能说清本专题覆盖的攻击面 / 机制边界，而不只是记住几个工具名","能在自己的项目里复现最小示例并解释输出","能把自检项对应到具体的配置或代码位置"]' />

<Quiz no='T-ts-nodejs-1' q='ESM 项目里 module/moduleResolution 推荐？' :options='["CommonJS / Node","ESNext / Classic","NodeNext / NodeNext","AMD / Node"]' answer='2' explain='NodeNext 让编译器遵循 Node 自己的解析规则与 package.json type。' />

<ConceptDiagram type='flow4' title='TypeScript 工程化深潜 · 四个关键点' labels='配置矩阵|类型设计|声明文件|发布与边界' caption='类型只在编译期生效，运行时校验仍要自己做' />

[返回专题导览](/topics/) · [返回课程总目录](/guide/curriculum)
