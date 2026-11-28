---
title: 第 058 讲 进程间通信、序列化与协议设计
description: 能设计带请求应答关联的多进程消息协议；多进程、线程与并发 · 进阶 · 约 50 分钟
---

# 第 058 讲 · 进程间通信、序列化与协议设计

进程间通信不只是「发个消息」：请求与应答要能对上、错误要能传回、超时要能取消、序列化要能承载业务数据。这一讲在 child_process 的 IPC 上实现一套最小但完整的 RPC 协议。

<StageHeader stage='多进程、线程与并发' level='进阶' time='50 分钟' goal='能设计带请求应答关联的多进程消息协议' prereq='第 054 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/058-ipc.mjs`，在仓库根目录执行 `node examples/lessons/058-ipc.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 没有 id 的协议无法支持并发

进程间通信不只是发消息：请求与应答要能对上、错误要能传回、超时要能取消。没有 id 的协议无法支持并发。

两个请求几乎同时发出，回来的结果怎么知道属于谁？子进程抛错时父进程怎么拿到堆栈？消息里能传哪些类型？

**消息协议三要素**

每条请求带唯一 id、方法与参数；应答带同一个 id、结果或结构化错误；父进程用 Map&lt;id, {resolve, reject, timer}&gt; 管理在途请求，超时后拒绝并清理。没有 id 的协议无法支持并发。

**带 id 关联与超时的最小 RPC**

```js
import { fork } from 'node:child_process'
import { fileURLToPath } from 'node:url'

if (process.send) {
  // 子进程分支：按 method 分派并回传结构化结果或错误
  const handlers = {
    sum: (xs) => xs.reduce((a, b) => a + b, 0),
    boom: () => { throw new Error('boom: 故意失败') },
  }
  process.on('message', ({ id, method, params }) => {
    try { process.send({ id, result: handlers[method](params) }) }
    catch (e) { process.send({ id, error: e.message }) }
  })
} else {
  const child = fork(fileURLToPath(new URL(import.meta.url)), [], {
    stdio: ['ignore', 'inherit', 'inherit', 'ipc'],
  })
  const pending = new Map()
  let seq = 0
  child.on('message', ({ id, result, error }) => {
    const p = pending.get(id)
    if (!p) return
    clearTimeout(p.timer); pending.delete(id)
    error ? p.reject(new Error(error)) : p.resolve(result)
  })
  function call(method, params, ms = 1000) {
    const id = ++seq
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        pending.delete(id); reject(new Error('timeout ' + id))
      }, ms)
      pending.set(id, { resolve, reject, timer })
      child.send({ id, method, params })
    })
  }
  console.log('RPC sum:', await call('sum', [1, 2, 3]))
  console.log('RPC 错误:', await call('boom', []).catch(e => e.message))
  child.disconnect()
}
```

<OutputBox title='带 id 关联与超时的最小 RPC · 运行结果' output='RPC sum: 6\nRPC 错误: boom: 故意失败' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 请求、应答、错误、超时四要素

「协议要素」按「字段」划分：id 对应 关联请求与应答；error 对应 结构化传回错误；timeout 对应 清理在途请求。后面几项同样落在这套划分里：schema 对应 约束可序列化类型。最后一列「缺失后果」依次是 并发下结果错配；子进程错误被吞；Map 无限增长；运行时类型意外。

跨进程消息协议的最小要素是 id、方法、参数、结果或结构化错误、超时。没有 id 无法支持并发请求，因为应答可能乱序；没有超时则进程崩溃后在途记录永远留在 Map 里。

结构化克隆能传普通对象、数组、Buffer、Map/Set、Date 等，传不了函数、类实例方法与系统句柄。跨语言或跨主机时要显式定义 schema（JSON、protobuf、MessagePack），并把错误编码成可判别的字段而不是字符串。

「进阶：加取消与重试」要验证的是：给 call 增加 AbortSignal，取消时从 pending 移除；对超时请求按策略重试一次。动手时把 「区分取消与超时」、「重试要用新 id」 作为观察点。取消与重试是分布式调用里最容易写错的两条分支。

动手验证时，「基础：补全子进程分支」对应的是：把示例拆成两个文件，子进程根据 method 分派并回传 result/error。

**协议要素**

| 字段 | 作用 | 缺失后果 |
| --- | --- | --- |
| id | 关联请求与应答 | 并发下结果错配 |
| error | 结构化传回错误 | 子进程错误被吞 |
| timeout | 清理在途请求 | Map 无限增长 |
| schema | 约束可序列化类型 | 运行时类型意外 |


## Map 保存在途请求的终态回调

填空处要补的是 `Map`。保存所有在途请求的终态回调。它是 RPC 客户端的核心状态，必须随应答或超时同步清理。

关于「超时后若不清理 pending Map 会？」，先自己给出判断再往下看：每个在途请求都要有明确的终态：成功、失败或超时。

「IPC 协议里 id 的核心作用是？」的正确答案是「把乱序应答关联到原请求」：只要存在并发请求，没有 id 就无法正确配对。

「不带 id 直接按顺序配对」的根因：并发请求结果错配。每条消息带唯一 id。

动手验证时，「进阶：加取消与重试」对应的是：给 call 增加 AbortSignal，取消时从 pending 移除；对超时请求按策略重试一次。


## 结构化克隆传不了函数与句柄

**序列化与边界**

IPC 默认用结构化克隆（Node 内部用 JSON 序列化进阶版），能传普通对象、数组、Buffer、Map/Set，但不能传函数、类实例方法或循环引用之外的复杂句柄。跨语言/跨进程时建议显式用 JSON 或 protobuf 定义 schema。

「结构化克隆不能传递的是？」的正确答案是「函数与类实例方法」：可序列化数据才能跨进程，行为与句柄不能。

把序列化边界列清：函数、类实例方法、系统句柄都传不了；跨语言要显式定义 schema。

关于「消息协议三要素」：每条请求带唯一 id、方法与参数；应答带同一个 id、结果或结构化错误；父进程用 Map&lt;id, {resolve, reject, timer}&gt; 管理在途请求，超时后拒绝并清理。

这一步本质上是最小分布式模型：应答可能乱序、进程可能崩溃、错误需要显式编码。子进程分支要按 method 分派，catch 里把错误结构化回传，别让父进程只能等超时。


## 跨进程通信就是最小分布式模型

跨进程通信本质上是分布式系统的最小模型：网络不可靠（这里是消息可能延迟或进程崩溃）、应答可能乱序、错误需要显式编码。把 id、超时、结构化错误这三件事做对，后面理解 RPC、消息队列与 gRPC 都会顺畅。

把这套模型和后面的队列、RPC、分布式追踪连起来：id 关联 → traceId 传播 → 幂等键 → 重试预算，是一条清晰的演进路径。理解最小模型之后，gRPC、消息队列与任务系统的很多设计就不再是新概念。

把 id 与 traceId 连起来：应答关联靠 id，链路追踪靠消息头里的 traceId；两者解决不同问题但要一起设计。


## 超时只 reject 不清理会泄漏

父进程用 Map&lt;id, {resolve, reject, timer}&gt; 管理在途请求，应答到达时清理定时器；超时或取消时同步 delete。只 reject 不清理会造成另一类内存泄漏，且失败重试可能撞上旧 id。

「超时只 reject 不清理 Map」的根因：在途记录泄漏。定时器里同步 delete。

「子进程抛错不回传」的根因：父进程只能等超时。catch 后 send 结构化 error。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 不带 id 直接按顺序配对 | 并发请求结果错配 | 每条消息带唯一 id |
| 子进程抛错不回传 | 父进程只能等超时 | catch 后 send 结构化 error |
| 超时只 reject 不清理 Map | 在途记录泄漏 | 定时器里同步 delete |


## 拆出子进程分支并验证并发关联

子进程分支要按 method 分派并在 catch 里把错误结构化回传；fork 同一个文件时必须用 `process.send` 是否存在来区分父子分支，否则会无限递归 fork。这是写最小 RPC 示例最容易踩的坑。

「基础：补全子进程分支」要验证的是：把示例拆成两个文件，子进程根据 method 分派并回传 result/error。动手时把 「用 `process.on`('message')」、「catch 里 send error」 作为观察点。协议两端都实现后，才能真正验证并发 id 关联。

验证超时清理：故意让子进程不回包，检查 pending Map 是否被定时器清空，避免条目无限累积。

关于「序列化与边界」：IPC 默认用结构化克隆（Node 内部用 JSON 序列化进阶版），能传普通对象、数组、Buffer、Map/Set，但不能传函数、类实例方法或循环引用之外的复杂句柄。

<StepBox title='进程间通信、序列化与协议设计 · 排查顺序' :steps='[{"title":"排查：不带 id 直接按顺序配对","body":"根因：并发请求结果错配。修正：每条消息带唯一 id。"},{"title":"排查：子进程抛错不回传","body":"根因：父进程只能等超时。修正：catch 后 send 结构化 error。"},{"title":"排查：超时只 reject 不清理 Map","body":"根因：在途记录泄漏。修正：定时器里同步 delete。"}]' startLabel='从第一步开始' />

<Exercise title='基础：补全子进程分支' task='把示例拆成两个文件，子进程根据 method 分派并回传 result/error。' :hints='["用 process.on(&#39;message&#39;)","catch 里 send error"]' solution='process.on(&#39;message&#39;, ({ id, method, params }) =&gt; {\n  try { process.send({ id, result: handlers[method](params) }) }\n  catch (e) { process.send({ id, error: e.message }) }\n})' explain='协议两端都实现后，才能真正验证并发 id 关联。' />

<Exercise title='进阶：加取消与重试' task='给 call 增加 AbortSignal，取消时从 pending 移除；对超时请求按策略重试一次。' :hints='["区分取消与超时","重试要用新 id"]' solution='const p = pending.get(id); clearTimeout(p.timer); pending.delete(id)' explain='取消与重试是分布式调用里最容易写错的两条分支。' />

<Predict no='058-1' q='超时后若不清理 pending Map 会？' :options='["条目持续累积造成内存泄漏","无影响","自动重发","进程退出"]' answer='0' output='条目持续累积造成内存泄漏' explain='每个在途请求都要有明确的终态：成功、失败或超时。' />

<FillBlank no='058-2' tpl='const pending = new ___( )\npending.set(id, { resolve, reject, timer })' :answers='["Map"]' hint='保存所有在途请求的终态回调。' explain='它是 RPC 客户端的核心状态，必须随应答或超时同步清理。' />

<Quiz no='058-3' q='IPC 协议里 id 的核心作用是？' :options='["加密","把乱序应答关联到原请求","压缩消息","限流"]' answer='1' explain='只要存在并发请求，没有 id 就无法正确配对。' />

<Quiz no='058-4' q='结构化克隆不能传递的是？' :options='["普通对象","Buffer","函数与类实例方法","Map"]' answer='2' explain='可序列化数据才能跨进程，行为与句柄不能。' />


## 这套模型是理解 RPC 与队列的原型

本讲的核心结论：IPC 协议必须有 id、结构化 error 与超时清理；在途请求用 Map 管理，超时/取消都要显式终态；结构化克隆可传数据但传不了行为与句柄；这套模型是理解 RPC 与消息队列的最小原型。

协议能自己写了，下一讲看生产环境怎么把进程守住：守护与重启策略。

收束时把这一讲与第 88 讲消息队列、第 106 讲追踪连起来：最小 RPC 协议是分布式系统的原型。

<KnowledgeCard title='第 058 讲 · 一页纸速记' :points='["IPC 协议必须有 id、结构化 error 与超时清理","在途请求用 Map 管理，超时/取消都要显式终态","结构化克隆可传数据但传不了行为与句柄","这套模型是理解 RPC 与消息队列的最小原型"]' :pitfalls='["不带 id 直接按顺序配对","子进程抛错不回传","超时只 reject 不清理 Map"]' summary='协议能自己写了，下一讲看生产环境怎么把进程守住：守护与重启策略。' />


<CheckList id='LESSON-058' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「IPC 协议必须有 id、结构化 error 与超时清理」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/058-ipc.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：补全子进程分支」：把示例拆成两个文件，子进程根据 method 分派并回传 result/error。","遇到「不带 id 直接按顺序配对」时，能说出原因并给出修正：每条消息带唯一 id"]' />

---

配套示例：`examples/lessons/058-ipc.mjs`，运行 `node examples/lessons/058-ipc.mjs` 即可复现本讲主示例。

[上一讲](/concurrency/shared-memory) · [返回课程总目录](/guide/curriculum) · [下一讲](/concurrency/daemon)
