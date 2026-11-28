---
title: 第 051 讲 句柄、请求与异步资源的生命周期
description: 能解释为什么某个句柄会阻止进程自然退出；V8、内存与 libuv 底层 · 高阶 · 约 50 分钟
---

# 第 051 讲 · 句柄、请求与异步资源的生命周期

上一讲在 libuv 层认识了句柄与请求，这一讲回到 Node API：async_hooks 如何观测异步资源的创建与销毁，为什么一个 handle 会让进程不退出，以及为什么清理必须发生在 close 回调之后。

<StageHeader stage='V8、内存与 libuv 底层' level='高阶' time='50 分钟' goal='能解释为什么某个句柄会阻止进程自然退出' prereq='第 050 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/051-handles.mjs`，在仓库根目录执行 `node examples/lessons/051-handles.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## destroy 迟迟不来说明资源还在

为什么 `fs.watch` 关掉服务后进程还活着？为什么 async_hooks 的 destroy 回调有时迟迟不触发？为什么 setTimeout 的 Timeout 对象同时具备 ref/unref？

每个异步资源有 asyncId、type、triggerAsyncId。createHook 的 init 在创建时触发、before/after 围绕回调执行、destroy 在资源真正回收时触发、promiseResolve 专用于 Promise。句柄若没 close，destroy 可能一直不来。

「async_hooks 回调」按「钩子」划分：init 对应 异步资源创建；before / after 对应 回调执行前后；destroy 对应 资源回收。后面几项同样落在这套划分里：promiseResolve 对应 Promise 完成。最后一列「用途」依次是 建立上下文、统计资源；ALS、追踪 span；确认清理完成；Promise 资源专用。

AsyncLocalStorage 就是建立在 async_hooks 之上的：init 时把当前 store 记到资源上，before 时恢复它。这也解释了它的开销来源——每一个异步资源的创建和回调切换都要多走一层钩子，所以不应在极热的循环里无意义地创建大量资源。

**用 async_hooks 观察资源生命周期**

```js
import { createHook } from 'node:async_hooks'
import { getActiveResourcesInfo } from 'node:process'
import { createServer } from 'node:net'

const seen = new Map()
const hook = createHook({
  init(id, type, triggerId) { seen.set(type, (seen.get(type) || 0) + 1) },
  destroy() { /* 资源真正回收时才触发 */ },
})
hook.enable()

const server = createServer(s => s.end('bye'))
await new Promise(r => server.listen(0, '127.0.0.1', r))
console.log('监听后活跃资源类型:', getActiveResourcesInfo().join(','))
console.log('已创建的异步资源类型 Top5:',
  [...seen.entries()].sort((a, b) => b[1] - a[1]).slice(0, 5).map(([k, v]) => `${k}:${v}`).join(' '))

server.close(() => console.log('close 回调：句柄已回收'))
hook.disable()
```

<OutputBox title='用 async_hooks 观察资源生命周期 · 运行结果' output='监听后活跃资源类型: &lt;…&gt;\n已创建的异步资源类型 Top5: &lt;…&gt;\nclose 回调：句柄已回收' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## asyncId、type 与 triggerAsyncId

每个异步资源都有 asyncId、type 与 triggerAsyncId，生命周期由 async_hooks 暴露。资源追踪有开销，但它是 ALS 与全链路诊断的地基。

填空处要补的是 `createHook`。注册一组异步资源生命周期钩子。用完要 disable，否则每个异步资源都会多走一层回调。

AsyncLocalStorage 正是建立在 async_hooks 上：init 时把当前 store 记到资源，before 时恢复。这也解释了它的开销来源——每个异步资源的创建与回调切换都多走一层钩子，所以热路径上要克制。

「AsyncLocalStorage 基于哪项能力？」的正确答案是「async_hooks 的异步资源追踪」：它正是利用 init/before 把 store 挂到异步资源树上。

「长期开着 hook 做监控」的根因：每个异步资源都有额外开销。采样开启，或改用内置指标。

动手验证时，「基础：列出活跃资源」对应的是：写一个同时含 server、timer、watch 的脚本，打印 getActiveResourcesInfo 并逐个清理到能退出。

**async_hooks 回调**

| 钩子 | 时机 | 用途 |
| --- | --- | --- |
| init | 异步资源创建 | 建立上下文、统计资源 |
| before / after | 回调执行前后 | ALS、追踪 span |
| destroy | 资源回收 | 确认清理完成 |
| promiseResolve | Promise 完成 | Promise 资源专用 |


### init / before / after / destroy

**异步资源的生命周期**

每个异步资源有 asyncId、triggerAsyncId 与 type。init 在创建时触发，before/after 围绕回调执行，destroy 在资源被回收时触发。只有被引用的活跃句柄会让事件循环继续运行；destroy 迟迟不来通常说明资源还没真正关闭。


### 句柄清理的顺序


停止接收新工作 → 结束在途请求 → close 句柄 → 在 close 回调里做最后收尾。跳步会让「已关闭」的假象掩盖仍在途的写操作，也可能让监视器、signal、socket 继续引用住进程。


## 引用中的活跃句柄决定进程退出

init 在创建时触发，before/after 围绕回调执行，destroy 在资源真正回收时才来；句柄若没 close，destroy 可能一直不触发。只有引用中的活跃句柄参与进程退出判定。

清理顺序是停止接收新工作、结束在途请求、close 句柄、在 close 回调里收尾。跳步会让「已关闭」的假象掩盖仍在途的写操作，也可能让 watcher、signal、socket 继续引用住进程。

关于「一个未 close 的 `fs.watcher` 会让进程？」，先自己给出判断再往下看：关闭句柄（或 unref）才会让它退出活跃计数。

排障时 `getActiveResourcesInfo()` 能列出活跃资源类型（Timeout、TCPSERVERWRAP、FSREQCALLBACK 等），配合 lsof 看 fd，能快速区分「定时器没清」与「连接没关」。两类问题的修复位置完全不同。

把 asyncId 与 traceId 连起来：async_hooks 提供资源标识，ALS 在其上绑定业务上下文。两者层级不同但常一起出现。


## 清理顺序：停接、排空、close、收尾

「以为 `close()` 之后资源立刻消失」的根因：close 回调才表示回收。收尾放进 close 回调。

「async_hooks 里打同步日志」的根因：日志本身又创建异步资源导致递归。用 writeSync 或关闭钩子再输出。

在 async_hooks 钩子里打同步日志会递归创建新的异步资源，导致栈溢出或日志爆炸；用 `process._rawDebug` 或直接写文件描述符更安全。长期开启的钩子应采样，而不是在生产全量追踪。

清理顺序是停止接新工作、结束在途请求、close 句柄、在 close 回调里收尾。不要把同步日志写进 async_hooks 钩子，那会递归创建新的异步资源；长期开启的钩子要采样。

动手验证时，「进阶：确认 destroy 时机」对应的是：给 watcher 加 async_hooks，在 close 前后打印 destroy 是否触发，说明为何有延迟。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| async_hooks 里打同步日志 | 日志本身又创建异步资源导致递归 | 用 writeSync 或关闭钩子再输出 |
| 以为 `close()` 之后资源立刻消失 | close 回调才表示回收 | 收尾放进 close 回调 |
| 长期开着 hook 做监控 | 每个异步资源都有额外开销 | 采样开启，或改用内置指标 |


## 逐个关掉 server、timer、watcher

「async_hooks 的 destroy 回调何时触发？」的正确答案是「资源真正被回收时」：句柄若没 close，destroy 可能一直不来。

「基础：列出活跃资源」要验证的是：写一个同时含 server、timer、watch 的脚本，打印 getActiveResourcesInfo 并逐个清理到能退出。动手时把 「一次只关一个观察变化」、「记录类型名」 作为观察点。能把输出里的类型对应到具体 API，排障就快了。

「进阶：确认 destroy 时机」要验证的是：给 watcher 加 async_hooks，在 close 前后打印 destroy 是否触发，说明为何有延迟。动手时把 「hook 输出用异步安全方式」、「对比 close 回调时间戳」 作为观察点。destroy 与 close 回调、GC 共同决定，不是调用 close 的那一瞬间。

验证 destroy 时机：给 watcher 加 async_hooks，close 前后观察 destroy 是否触发，说明为什么句柄不 close 就看不到销毁。

**在本机复现这一讲**



```bash

node examples/lessons/051-handles.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/051-handles.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：列出活跃资源' task='写一个同时含 server、timer、watch 的脚本，打印 getActiveResourcesInfo 并逐个清理到能退出。' :hints='["一次只关一个观察变化","记录类型名"]' solution='console.log(getActiveResourcesInfo())' explain='能把输出里的类型对应到具体 API，排障就快了。' />

<Exercise title='进阶：确认 destroy 时机' task='给 watcher 加 async_hooks，在 close 前后打印 destroy 是否触发，说明为何有延迟。' :hints='["hook 输出用异步安全方式","对比 close 回调时间戳"]' solution='fs.watch(dir, cb).close()' explain='destroy 与 close 回调、GC 共同决定，不是调用 close 的那一瞬间。' />

<Predict no='051-1' q='一个未 close 的 fs.watcher 会让进程？' :options='["立刻退出","自动 unref","报错退出","继续存活，因为它仍是引用中的活跃句柄"]' answer='3' output='继续存活，因为它仍是引用中的活跃句柄' explain='关闭句柄（或 unref）才会让它退出活跃计数。' />

<FillBlank no='051-2' tpl='const hook = ___( { init(id, type) { /* ... */ } })\nhook.enable()' :answers='["createHook"]' hint='注册一组异步资源生命周期钩子。' explain='用完要 disable，否则每个异步资源都会多走一层回调。' />

<Quiz no='051-3' q='async_hooks 的 destroy 回调何时触发？' :options='["资源真正被回收时","init 时","每次回调后","进程退出时"]' answer='0' explain='句柄若没 close，destroy 可能一直不来。' />

<Quiz no='051-4' q='AsyncLocalStorage 基于哪项能力？' :options='["V8 快照","async_hooks 的异步资源追踪","libuv 线程池","Worker 消息"]' answer='1' explain='它正是利用 init/before 把 store 挂到异步资源树上。' />


## 资源追踪有开销，热路径要克制

本讲的核心结论：异步资源有 asyncId/type/triggerAsyncId，生命周期由 async_hooks 暴露；只有引用中的活跃句柄会阻止进程退出；close 回调才是真正回收点，收尾要放这里；ALS 建立在 async_hooks 上，有额外开销，热路径要克制。

句柄清楚了，下一讲看扩展边界：N-API、原生插件与 WASM 沙箱。

收束时把这一讲与第 32 讲 ALS、第 106 讲追踪连起来：进程内异步资源树是可观测体系的底座。

把 hook 与安全连起来：钩子里打同步日志会递归创建异步资源；用 `process._rawDebug` 或直接写 fd 更安全，长期追踪要采样。

关于「异步资源的生命周期」：每个异步资源有 asyncId、triggerAsyncId 与 type。

<KnowledgeCard title='第 051 讲 · 一页纸速记' :points='["异步资源有 asyncId/type/triggerAsyncId，生命周期由 async_hooks 暴露","只有引用中的活跃句柄会阻止进程退出","close 回调才是真正回收点，收尾要放这里","ALS 建立在 async_hooks 上，有额外开销，热路径要克制"]' :pitfalls='["async_hooks 里打同步日志","以为 close() 之后资源立刻消失","长期开着 hook 做监控"]' summary='句柄清楚了，下一讲看扩展边界：N-API、原生插件与 WASM 沙箱。' />


<CheckList id='LESSON-051' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「异步资源有 asyncId/type/triggerAsyncId，生命周期由 async_hooks 暴露」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/051-handles.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：列出活跃资源」：写一个同时含 server、timer、watch 的脚本，打印 getActiveResourcesInfo 并逐个清理到能退出。","遇到「async_hooks 里打同步日志」时，能说出原因并给出修正：用 writeSync 或关闭钩子再输出"]' />

---

配套示例：`examples/lessons/051-handles.mjs`，运行 `node examples/lessons/051-handles.mjs` 即可复现本讲主示例。

[上一讲](/core/libuv-loop) · [返回课程总目录](/guide/curriculum) · [下一讲](/core/napi)
