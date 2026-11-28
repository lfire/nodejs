# -*- coding: utf-8 -*-
"""真正的「编程零基础」地基课。

132 讲主线假设读者已经会 JavaScript 基本语法：L1 讲的是闭包、原型、this、
Promise 这类语言语义进阶，不是语法入门。若读者从没写过代码，直接进 001 讲
会卡在 import / async / 对象字面量上。本页补的就是这段被跳过的假设。
"""

PAGE = """---
title: 编程地基 · 从没写过代码到能读第 001 讲
description: 终端、变量、函数、数组对象、条件循环、模块、异步直觉与排错方法，零基础读者的第一课。
---

# 编程地基：从没写过代码，到能读第 001 讲

正式 132 讲假设你已经会 JavaScript 的基本语法。L1「JavaScript 语言地基」讲的是作用域、闭包、原型、this、Promise 这些**语言语义的进阶部分**，不是从「变量是什么」开始教。如果你从没写过代码，直接翻到第 001 讲会同时撞上 `import`、`createServer`、`async`、对象字面量四个陌生东西，然后误以为自己不适合学后端。

这一页补的就是那段被跳过的假设。它不占讲次编号，也不用先装任何东西。读完并能做对最后的六道自测，再回[第 001 讲](/guide/what-is-nodejs)就会顺畅很多。已经写过前端 JS 的读者可以跳过这一页，直接看[开始之前](/guide/before-you-start)选路线。

## 1. 先认识终端：代码是怎么被跑起来的

程序不是「写在文档里就会发生」。你在文件里写代码，再用一条命令让 Node 去执行它，屏幕上打印出来的文字就是程序的结果。

打开终端（也叫命令行窗口：macOS 用「终端」App，Windows 用 PowerShell），先确认 Node 在不在：

```bash
node -v
```

看到 `v20.x.x` 或更高就够了。如果提示「找不到命令」，按[第 002 讲](/guide/setup)装好环境再回来。接着认识三条最常用的命令：

| 命令 | 作用 | 例子 |
| --- | --- | --- |
| `pwd` | 显示当前在哪个目录 | `pwd` |
| `cd 目录名` | 切换到某个目录 | `cd Documents` |
| `ls` | 列出当前目录里的文件 | `ls` |

本站的示例都在仓库的 `examples` 目录里，文件名以 `.mjs` 结尾。在仓库根目录执行：

```bash
node examples/foundation/first-steps.mjs
```

`node` 是执行者，`examples/foundation/first-steps.mjs` 是要执行的文件路径，合起来就是「用 Node 跑这个文件」。屏幕上每出现一行文字，基本都对应代码里的一句 `console.log(...)`——**顺着输出倒推代码，是读程序最快的方法**。

命令报错时先别慌，看最后几行：它会告诉你文件名、行号，以及错误类型。`SyntaxError` 多半是漏了括号或引号，`ReferenceError` 通常是变量名拼错，`Cannot find module` 是路径写错了。

## 2. 变量与数据类型：给值起个名字

`const` 和 `let` 都用来「给一个值起名字」，区别是 `const` 起完不许改指向，`let` 可以改。初学一律先用 `const`，需要重新赋值时再换 `let`。

```js
const name = 'Ada'        // 字符串：文字，用引号包起来
const age = 36            // 数字：可以直接参与运算
const isActive = true     // 布尔：只有 true / false 两个值
let count = 0             // let 允许后面改
count = count + 1
console.log(name, age, isActive, count)
console.log(typeof name, typeof age)   // typeof 告诉你这个值是什么类型
```

反引号包起来的叫模板字符串，可以用 `${...}` 把变量嵌进去，比用 `+` 拼接清楚：

```js
const label = `用户 ${name} 今年 ${age} 岁`
console.log(label)
```

零基础最容易混的一件事：`'0'`（字符串）和 `0`（数字）不是同一个东西，`console.log('1' + 1)` 会得到 `11` 而不是 `2`。第 009 讲会专门把这类转换规则讲透，这里只要记住「引号会改变类型」。

## 3. 函数：把一段动作包起来重复用

函数就是「给一段代码起名字，以后喊这个名字就能执行它」。括号里是参数（输入），`return` 是结果（输出）。

```js
function add(a, b) {
  return a + b
}
console.log(add(2, 3))     // 5

// 箭头函数是更短的写法，后半段的 (x) => ... 就是一个函数
const double = (x) => x * 2
console.log(double(4))     // 8
```

读函数时分三步：① 看它接收什么参数；② 看它 `return` 什么；③ 看谁在调用它、传了什么实参。看到 `add(2, 3)` 就去找 `function add`，把 `a=2`、`b=3` 代进去，结果自然就算出来了。

`async` 函数先按普通函数理解，只是它的结果会被包成 Promise；第 012 讲会把这层拆开。现在你只要知道 `await` 是「等这个结果回来」。

## 4. 数组与对象：一组值，与带名字的一组值

数组用方括号，按位置取；对象用花括号，按名字取。它们是后面每一讲都会出现的基本容器。

```js
const scores = [88, 92, 75]
console.log(scores[0], scores.length)        // 88 3，位置从 0 开始数

const user = { name: 'Ada', age: 36 }
console.log(user.name)                       // Ada

// map：对数组里每一项做同一件事，得到一个新数组
console.log(scores.map(s => s + 2))          // [ 90, 94, 77 ]
// filter：只留下满足条件的项
console.log(scores.filter(s => s >= 90))     // [ 92 ]
// 解构：直接从对象里取出同名字段
const { name, age } = user
console.log(name, age)
// 展开：把数组里的每一项摊开，常用于复制或合并
console.log([...scores, 100])        // [ 88, 92, 75, 100 ]
```

`...` 读作「展开」：放在数组字面量里，就把另一个数组的每一项摊开填进来。它在后面讲迭代协议、函数参数与对象合并时会反复出现，现在只要能看懂 `[...scores, 100]` 是把三个分数再加一个 100 就够了。

`map` 里的 `s => s + 2` 就是一个箭头函数：`s` 依次代表数组里的每一项，返回值组成新数组。看到 `map`、`filter`、`join`、`forEach`，先别背用法，记住「它们都在对数组里的每一项做同一件事」就够了。

## 5. 条件与循环：让代码会判断、会重复

```js
const scores2 = [88, 92, 75]
for (const s of scores2) {
  if (s >= 90) console.log('优秀', s)
  else console.log('继续', s)
}
```

`for...of` 是「把数组里每一项依次交给变量 `s`，然后执行花括号里的内容」。`if` 后面的条件成立就走第一支，否则走 `else`。初学读循环时，拿一张纸把变量每一项的值代进去手写一遍输出，比盯着代码猜快得多。

还有一个常见写法是提前返回，能少嵌套一层：

```js
function level(s) {
  if (s >= 90) return '优秀'
  return '继续'
}
console.log(level(92), level(75))
```

## 6. 模块与 import：为什么代码第一行不写逻辑

真实项目会把代码拆成很多文件，用到别人写好的能力时，第一行先「导入」。`import ... from 'node:...'` 里的 `node:` 前缀表示这是 **Node 内置模块**，不需要安装任何东西。

```js
import { readFile } from 'node:fs/promises'
const text = await readFile('package.json', 'utf8')
console.log(text.slice(0, 20))
```

读这一行的方法：花括号里是你要用的能力名，`from` 后面是它来自哪里，下面就可以直接调用 `readFile(...)`。第 016–020 讲会把 CommonJS / ESM 两套模块系统讲清楚，现在只要知道「导入 → 使用」这个顺序。

顺带记住 `.mjs`：它告诉 Node「这个文件按 ES 模块处理，可以用 `import` 和顶层 `await`」。本站示例统一用 `.mjs`，就是为了让零基础读者不用先建项目、不用写 `package.json`。

## 7. 异步的第一直觉：为什么输出顺序和代码顺序不一样

同步代码一行接一行立刻执行；异步代码是「先登记，等结果回来再执行」。

```js
console.log('1 开始')
setTimeout(() => console.log('3 定时器回来了'), 0)
console.log('2 同步结束')
```

实跑顺序是 `1 开始 → 2 同步结束 → 3 定时器回来了`：哪怕延时写成 0，回调也要等当前这段同步代码跑完才有机会执行。这就是 Node 的核心脾气，第 003 讲和第 026–028 讲会从进程启动一直讲到事件循环六阶段。

`await` 则是「等一个异步结果回来，再往下走」，它让异步代码读起来像同步代码：

```js
import { setTimeout as sleep } from 'node:timers/promises'
console.log('A')
await sleep(50)
console.log('B（50ms 之后）')
```

## 8. 读不懂时怎么办：一套固定的排查顺序

1. **先跑通**，不要只读。把示例文件原样跑一次，确认屏幕上确实有输出。
2. **按 `console.log` 倒推**。每打印一行，就在代码里找到对应的那句，搞清楚它打印的是哪个变量。
3. **只改一处**。改一个数字、一个字符串或一个 `true/false`，再跑一次，看是哪一行变了。同时改五处就永远不知道是谁起作用。
4. **看报错的行号**，先查那一行的括号、引号、变量名拼写。
5. **再看讲义**。讲义里的「为什么」是用来解释你已经观察到的现象，不是用来替代动手的。

## 9. 连起来跑一遍

把下面这段存成 `first-steps.mjs`（或直接跑 `node examples/foundation/first-steps.mjs`），它把这一页的东西串成了一条完整链路：定义数据 → 用函数加工 → 按条件判断 → 等一下异步结果 → 打印。

```js
const users = [
  { name: 'Ada', score: 92 },
  { name: 'Lin', score: 75 },
]
const level = (s) => s >= 90 ? '优秀' : '继续'
for (const u of users) {
  console.log(`${u.name}: ${level(u.score)}`)
}
await new Promise(r => setTimeout(r, 20))
console.log('异步步骤完成，共', users.length, '人')
```

输出应当是三行：两个人的等级，再加一行汇总。**顺序和文字都对得上，才说明你真的读懂了这段代码。**

## 10. 进入正式课程前的自测

能不看答案独立完成这六件事，就可以去[第 001 讲](/guide/what-is-nodejs)了：

| # | 自测 | 达标判据 |
| --- | --- | --- |
| 1 | 在终端跑 `node -v` 和 `node examples/foundation/first-steps.mjs` | 两条命令都正常输出，没有报错 |
| 2 | 说出 `const` / `let` 的区别，以及 `'0'` 与 `0` 的区别 | 能举出一个会出错的例子 |
| 3 | 写一个接收两个参数、返回相加结果的函数并调用它 | 打印出正确结果 |
| 4 | 用 `map` 把 `[1, 2, 3]` 变成 `[2, 4, 6]` | 不用手写循环 |
| 5 | 解释上面第 7 节为什么 `3 定时器回来了` 最后打印 | 能说出「同步代码先跑完」 |
| 6 | 看到一个 `SyntaxError`，定位到具体行并修好 | 能说出报错信息里哪三个字段有用 |

<Callout type='tip' title='这页没讲什么' text='这页刻意不讲闭包、原型、this、Promise 状态机、事件循环六阶段——它们是 L1 与 L3 的主题，属于「会写基本代码之后」才需要弄清的语言语义。先能把代码跑起来、看懂输出，再去追原理，是这套教程安排的缓坡。' />

[读「开始之前」](/guide/before-you-start) · [直接从第 001 讲开始](/guide/what-is-nodejs) · [完整课程总目录](/guide/curriculum)
"""
