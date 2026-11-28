---
title: 脚手架与 CLI 工程
description: commander、inquirer、模板下载、进度样式与发布到 npm
---

# 脚手架与 CLI 工程

脚手架是很多人第一个真正发布的 Node 包：参数解析、交互式问答、远程模板下载、进度反馈、全局指令注册，每一步都会踩到运行时知识。

<Callout type='idea' title='专题与主线的关系' text='本专题把主线里 4 讲的相关知识收束到一处，便于按问题查；每节都给出回到主线的链接，不会脱节。' />

## 对应的主线讲次

| 讲次 | 主题 | 难度 | 在这里补什么 |
| --- | --- | --- | --- |
| 022 | [npm scripts、生命周期与 bin 全局指令](/runtime/scripts-bin) | 基础 | npm scripts 的价值在于「所有工具都认识同一个入口」：编辑器、CI、钩子调用的是同一条命令。bin 则把入口从… |
| 025 | [阶段综合：发布一个可用的 CLI 包](/runtime/capstone) | 进阶 | 这个项目的每一处设计都能回溯到前九讲：ESM 入口与 exports（018/019）、bin 与 shebang… |
| 028 | [setTimeout / setInterval / setImmediate 的真实语义](/async/timers) | 进阶 | 定时器在 libuv 里按到期时间组织成最小堆，timers 阶段只取出已到期的那批。所谓「不精确」有两层原因：系统时钟… |
| 126 | [实战一：打造自己的脚手架工具](/projects/scaffold-cli) | 进阶 | 脚手架是「用 Node 写 Node 工具」的完整闭环：每一个知识点都能在这个小项目里找到落点。它同时也是后面六个里程碑… |

## 关键要点深潜

### 1. npm scripts、生命周期与 bin 全局指令

npm scripts 的价值在于「所有工具都认识同一个入口」：编辑器、CI、钩子调用的是同一条命令。bin 则把入口从项目内提升到系统 PATH，解析靠 `package.json` 的 bin 字段与 npm 创建的链接，和 Node 模块解析是两套机制。

这一点的完整推导、可运行示例与边界条件见[第 022 讲](/runtime/scripts-bin)。

### 2. 发布一个可用的 CLI 包

这个项目的每一处设计都能回溯到前九讲：ESM 入口与 exports（018/019）、bin 与 shebang（022）、fs 异步与原子写（024）、异步迭代（011）、错误兜底（014）。把知识点挂到同一个可运行产物上，比分散记 API 更牢。

这一点的完整推导、可运行示例与边界条件见[第 025 讲](/runtime/capstone)。

### 3. setTimeout / setInterval / setImmediate 的真实语义

定时器在 libuv 里按到期时间组织成最小堆，timers 阶段只取出已到期的那批。所谓「不精确」有两层原因：系统时钟粒度与主线程是否被占住。因此定时任务不能用来做精确节流，也不能假设回调会按声明间隔被调度。

这一点的完整推导、可运行示例与边界条件见[第 028 讲](/async/timers)。

### 4. 打造自己的脚手架工具

脚手架是「用 Node 写 Node 工具」的完整闭环：每一个知识点都能在这个小项目里找到落点。它同时也是后面六个里程碑的入口——后续项目都用这个脚手架初始化。

这一点的完整推导、可运行示例与边界条件见[第 126 讲](/projects/scaffold-cli)。

## 一个可以直接跑的最小示例

**观察脚本注入的环境与 PATH**

```js
import { execFileSync } from 'node:child_process'

console.log('npm 注入的包变量示例:', process.env.npm_package_name || '(直接运行时为空)')
console.log('PATH 含 .bin:', (process.env.PATH || '').includes('node_modules/.bin'))

const out = execFileSync(process.execPath, ['--version'], { encoding: 'utf8' }).trim()
console.log('子进程 node 版本:', out)
console.log('参数透传示意: npm run test -- --grep async')
console.log('生命周期示意: prebuild -> build -> postbuild')
```

<OutputBox title='运行结果' output='npm 注入的包变量示例: (直接运行时为空)\nPATH 含 .bin: false\n子进程 node 版本: v20.x.x\n参数透传示意: npm run test -- --grep async\n生命周期示意: prebuild -&gt; build -&gt; postbuild' note='示例只用 Node 内置模块，完整文件见配套示例代码索引。' />

## 常见误区汇总

| 现象 | 原因 | 修正 |
| --- | --- | --- |
| scripts 里写 shell 专属语法，Windows 上失败 | 跨平台 shell 差异 | 改用 Node 脚本或 cross-env 之类工具 |
| bin 命令安装了却执行不了 | 缺 shebang 或文件未被发布 | 首行加 #!/usr/bin/env node，检查 files 白名单 |
| 把全部逻辑写进 `cli.mjs` | 核心逻辑无法被 import 与测试 | 拆出 src/core.mjs，CLI 只做 I/O 与退出码 |
| 用 readFile 读整个日志 | 内存随文件大小线性增长 | 改用 createReadStream + for await |
| 用 setInterval 做耗时不确定的任务 | 回调堆积、漂移甚至重入 | 改递归 setTimeout 或任务队列 |
| 守护定时器阻止进程退出 | Timeout 仍是引用中的活跃句柄 | `unref()` 或退出流程里 clearTimeout |
| 直接在目标目录写文件 | 中途失败留下半个项目 | 临时目录 + rename |
| 把逻辑全写进 bin | 无法测试与复用 | 拆核心模块 |

## 自检与检测

<CheckList id='TOPIC-cli-scaffold' title='脚手架与 CLI 工程 · 自检' :items='["能说清本专题覆盖的攻击面 / 机制边界，而不只是记住几个工具名","能在自己的项目里复现最小示例并解释输出","能把自检项对应到具体的配置或代码位置"]' />

<Quiz no='T-cli-scaffold-1' q='scripts 里能直接调用局部 CLI 的原因是？' :options='["全局安装过","package.json 自动补全","V8 自动解析","npm 临时把 node_modules/.bin 加入 PATH"]' answer='3' explain='这是 npm 的执行环境注入，不是 Node 的模块解析能力。' />

<ConceptDiagram type='flow4' title='脚手架与 CLI 工程 · 四个关键点' labels='参数解析|交互式问答|模板下载|发布到 npm' caption='一个可发布的 CLI 要覆盖从输入到分发的完整闭环' />

[返回专题导览](/topics/) · [返回课程总目录](/guide/curriculum)
