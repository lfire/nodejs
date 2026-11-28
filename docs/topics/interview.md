---
title: 高频面试与异步执行逻辑
description: 事件循环输出题、Promise 链、async/await、闭包与 this 的系统拆解
---

# 高频面试与异步执行逻辑

异步执行顺序、Promise 链、闭包与 this 是面试里最高频也最容易背错答案的四组题。这里不背结论，全部用可运行代码推一遍。

<Callout type='idea' title='专题与主线的关系' text='本专题把主线里 8 讲的相关知识收束到一处，便于按问题查；每节都给出回到主线的链接，不会脱节。' />

## 对应的主线讲次

| 讲次 | 主题 | 难度 | 在这里补什么 |
| --- | --- | --- | --- |
| 007 | [作用域、词法环境与闭包的真实代价](/basics/scope-closure) | 基础 | 词法环境在编译期就确定了结构，运行期填值；内部函数的 [[Environment]] 指向创建它的环境。GC 判定的是可… |
| 008 | [this 绑定规则、原型链与 class 语法糖](/basics/this-prototype) | 基础 | 每个函数内部有 [[ThisMode]]：箭头函数是 lexical，普通函数是 global/strict。原型链查找… |
| 012 | [Promise 状态机与 then 的调度语义](/basics/promise-state) | 基础 | Promise 的核心是「把一次未来结果的订阅与执行解耦」：executor 同步运行，回调异步调度；状态锁定保证订阅时… |
| 013 | [async / await、错误传播与并发组合](/basics/async-await) | 基础 | async 函数返回 Promise，await 相当于把后续代码注册为续体。引擎在 await 处暂停的是函数帧而非线… |
| 026 | [事件循环六阶段与一次 tick 的完整路径](/async/event-loop) | 进阶 | poll 阶段是唯一可能「停下来等」的地方：队列为空时，若有 setImmediate 就进入 check，若有定时器快… |
| 027 | [微任务队列、nextTick 与饥饿问题](/async/microtasks) | 进阶 | nextTickQueue 在同一个宏任务回调内先于 microTaskQueue 排空，因此常说「nextTick 比… |
| 028 | [setTimeout / setInterval / setImmediate 的真实语义](/async/timers) | 进阶 | 定时器在 libuv 里按到期时间组织成最小堆，timers 阶段只取出已到期的那批。所谓「不精确」有两层原因：系统时钟… |
| 030 | [Promise 深入：thenable、聚合器与 unhandledRejection](/async/promise-internals) | 进阶 | Promise 没有内建取消：一个 Promise 一旦开始，除非它自己响应外部信号，否则无法从外部终止。因此 race… |

## 关键要点深潜

### 1. 作用域、词法环境与闭包的真实代价

词法环境在编译期就确定了结构，运行期填值；内部函数的 [[Environment]] 指向创建它的环境。GC 判定的是可达性而不是「有没有被调用过」，所以只要闭包还在监听器数组、定时器或模块缓存里，它引用的整条链就都不会被回收。

这一点的完整推导、可运行示例与边界条件见[第 007 讲](/basics/scope-closure)。

### 2. this 绑定规则、原型链与 class 语法糖

每个函数内部有 [[ThisMode]]：箭头函数是 lexical，普通函数是 global/strict。原型链查找发生在 [[Get]] 内部方法里，会一路走到 null；这也是为什么在原型上放可变对象会被所有实例共享——写入看似在实例，实际读到的是原型上同一个引用。

这一点的完整推导、可运行示例与边界条件见[第 008 讲](/basics/this-prototype)。

### 3. Promise 状态机与 then 的调度语义

Promise 的核心是「把一次未来结果的订阅与执行解耦」：executor 同步运行，回调异步调度；状态锁定保证订阅时机不影响结果。微任务队列在每次调用栈清空后被排空，因此链式 then 会在同一个 tick 内连续执行完，排在其后的定时器要等下一轮循环。

这一点的完整推导、可运行示例与边界条件见[第 012 讲](/basics/promise-state)。

### 4. async / await、错误传播与并发组合

async 函数返回 Promise，await 相当于把后续代码注册为续体。引擎在 await 处暂停的是函数帧而非线程，事件循环仍可处理其它回调。理解这一点就能解释「为什么 await 不会阻塞定时器」，也能解释「为什么在循环里 await 会串行」。

这一点的完整推导、可运行示例与边界条件见[第 013 讲](/basics/async-await)。

### 5. 事件循环六阶段与一次 tick 的完整路径

poll 阶段是唯一可能「停下来等」的地方：队列为空时，若有 setImmediate 就进入 check，若有定时器快到期就回到 timers，否则阻塞等待新事件。理解这一点，就能解释「服务空闲时 CPU 为 0 但进程仍活着」以及「为什么一个长回调会推迟所有阶段」。

这一点的完整推导、可运行示例与边界条件见[第 026 讲](/async/event-loop)。

### 6. 微任务队列、nextTick 与饥饿问题

nextTickQueue 在同一个宏任务回调内先于 microTaskQueue 排空，因此常说「nextTick 比 Promise 微任务更早」。但这条结论有前提：ESM 模块顶层求值本身就发生在一个微任务里，此时 nextTick 要等当前微任务结束才轮到，本讲示例里 [3] Promise 反而先于 [2] 打印。想稳定观察 nextTick 优先，应把注册放进 setImmediate 或 IO 回调这类宏任务回调里；递归使用还会无限延长当前操作，使 poll 阶段永远得不到机会。

这一点的完整推导、可运行示例与边界条件见[第 027 讲](/async/microtasks)。

## 一个可以直接跑的最小示例

**闭包持有的是绑定，不是快照**

```js
function makeCounter() {
  let n = 0
  return () => ++n
}
const count = makeCounter()
console.log(count(), count(), count())

function captureLoop() {
  const fns = []
  for (var i = 0; i < 3; i++) fns.push(() => i)
  for (let j = 0; j < 3; j++) fns.push(() => j)
  return fns.map(f => f()).join(',')
}
console.log(captureLoop())

function hold(name) {
  const big = new Array(1000).fill(name)
  return () => big.length
}
console.log(hold('req').call(null))
```

<OutputBox title='运行结果' output='1 2 3\n3,3,3,0,1,2\n1000' note='示例只用 Node 内置模块，完整文件见配套示例代码索引。' />

## 常见误区汇总

| 现象 | 原因 | 修正 |
| --- | --- | --- |
| 把整个 req 塞进回调 | 闭包让请求体与头部持续可达 | 只保留 traceId / userId 等必要字段 |
| 用 var 注册异步回调 | 共享同一个函数作用域绑定 | let 或立即执行函数固化当前值 |
| 把方法当回调传出去后报错 | 隐式绑定丢失，严格模式下 this 为 undefined | 用箭头函数包裹或提前 bind |
| 实例之间共享了数组状态 | 可变对象放在原型上，被所有实例共享 | 在构造函数/字段初始化里为每实例创建 |
| 用 try/catch 接 then 里的异常 | 异常发生在微任务，栈已不同 | 用 .catch 或 async 内 await + try/catch |
| `Promise.all` 里一个失败就以为其它任务取消 | 其它 Promise 仍会继续执行 | 需要取消就配 AbortSignal |
| 循环里逐个 await 导致超时 | 并发度被降到 1 | 分批 `Promise.all` 或并发池 |
| 忘记 await 导致异常丢失 | 旁路 Promise 的 rejection 无人处理 | return / await 每一条分支 |
| 以为 `setTimeout(0)` 精确为 0ms | 它只是最快在下一次 timers 阶段被检查 | 需要精确时序用 hrtime 测量，不要依赖 0 |
| 把 setImmediate 当成「同步之后马上」 | 它固定在 check 阶段 | 在 IO 回调里它先于 timer，在顶层不一定 |
| 递归 nextTick 导致服务无响应 | nextTickQueue 在本轮被反复填满 | 改成 setImmediate 分批，让每轮循环都能推进 |
| 以为 nextTick 是「下一个 tick」 | 它其实在当前操作尾部执行 | 命名误导，按「当前操作结束前」理解 |
| 用 setInterval 做耗时不确定的任务 | 回调堆积、漂移甚至重入 | 改递归 setTimeout 或任务队列 |
| 守护定时器阻止进程退出 | Timeout 仍是引用中的活跃句柄 | `unref()` 或退出流程里 clearTimeout |
| 用 race 做超时就以为请求被取消 | 原任务继续执行，可能产生副作用 | 透传 AbortSignal 到 IO 层 |
| 依赖「晚挂 catch」消除告警 | unhandledRejection 判定时机微妙 | 创建时就挂 catch，或立即 await |

## 自检与检测

<CheckList id='TOPIC-interview' title='高频面试与异步执行逻辑 · 自检' :items='["能说清本专题覆盖的攻击面 / 机制边界，而不只是记住几个工具名","能在自己的项目里复现最小示例并解释输出","能把自检项对应到具体的配置或代码位置"]' />

<Quiz no='T-interview-1' q='闭包捕获的是？' :options='["变量值的拷贝","函数调用栈的副本","变量绑定所在的词法环境","全局对象的快照"]' answer='2' explain='因此后续赋值会被闭包看到，这是「输出 3」与「稍后值变了」的共同原因。' />

<ConceptDiagram type='flow4' title='高频面试与异步执行逻辑 · 四个关键点' labels='执行顺序|Promise 链|闭包与 this|手写验证' caption='不背结论，用可运行代码把每一题推一遍' />

[返回专题导览](/topics/) · [返回课程总目录](/guide/curriculum)
