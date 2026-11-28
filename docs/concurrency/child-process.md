---
title: 第 054 讲 spawn / exec / fork 与 stdio 管道
description: 能按场景选对子进程 API 并安全处理输出；多进程、线程与并发 · 进阶 · 约 50 分钟
---

# 第 054 讲 · spawn / exec / fork 与 stdio 管道

child_process 提供四种不同的启动方式，选错会直接导致命令注入、输出截断或子进程僵死。这一讲把 spawn/exec/fork/execFile 的差别、stdio 管道与退出码处理讲清。

<StageHeader stage='多进程、线程与并发' level='进阶' time='50 分钟' goal='能按场景选对子进程 API 并安全处理输出' prereq='第 024 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/054-child-process.mjs`，在仓库根目录执行 `node examples/lessons/054-child-process.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## exec 的便利性正是注入风险的来源

child_process 提供四种启动方式，选错会直接导致命令注入、输出截断或子进程僵死。exec 的便利性来自 shell，而 shell 也正是风险来源。

为什么 `exec('ls ' + userInput)` 是危险的？为什么输出很多时 exec 会报错而 spawn 不会？为什么 fork 能直接发消息？

exec 的便利性来自 shell，但 shell 也正是注入风险的来源：分号、管道、反引号都会被解释。参数化调用（execFile/spawn + 数组参数）让每个参数保持独立，不经过字符串拼接，这是子进程安全的分界线。

exec 走 shell 且把输出攒在缓冲区，有 maxBuffer 上限；execFile 直接执行文件不经 shell；spawn 返回流式 stdio 适合大量输出；fork 是 spawn 的特例并自带 IPC。exit 与 close 不同，后者表示 stdio 全部关闭。

**安全地启动子进程并消费输出**

```js
import { spawn, execFile } from 'node:child_process'
import { promisify } from 'node:util'

const run = promisify(execFile)
const { stdout } = await run(process.execPath, ['--version'])
console.log('execFile 输出:', stdout.trim())

const ps = spawn(process.execPath, ['-e', "console.log('a');console.error('e')"])
let out = '', err = ''
ps.stdout.on('data', c => out += c)
ps.stderr.on('data', c => err += c)
const { code, signal } = await new Promise(resolve => ps.on('close', (...a) =>
  resolve({ code: a[0], signal: a[1] })))
console.log('stdout:', JSON.stringify(out.trim()))
console.log('stderr:', JSON.stringify(err.trim()))
console.log('退出码/信号:', code, signal)
console.log('注入风险提示：永远不要把用户输入拼进 shell 命令字符串')
```

<OutputBox title='安全地启动子进程并消费输出 · 运行结果' output='execFile 输出: v20.x.x\nstdout: &quot;a&quot;\nstderr: &quot;e&quot;\n退出码/信号: 0 null\n注入风险提示：永远不要把用户输入拼进 shell 命令字符串' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 四个启动 API 的边界

「四种 API」按「API」列出 4 项；「是否经 shell」一列依次是 是、否、否（可配），对应的「API」是 exec、execFile、spawn。

填空处要补的是 `spawn`。以流式 stdio 启动子进程。数组参数不会被 shell 解释，是避免命令注入的关键写法。

命令注入的根因是 shell 元字符：分号、管道、反引号、`$()` 都会被解释。把用户输入拼进 exec 的字符串，等于把命令行的控制权交出去。execFile/spawn 加数组参数让每个参数保持独立，是唯一可靠的默认做法。

「不消费 stdout 流」的根因：缓冲区满导致子进程阻塞。按背压读取或继承 stdio。

动手验证时，「基础：对比 exec 与 spawn」对应的是：用两种方式跑输出 1MB 的命令，观察 maxBuffer 报错与流式处理的差别。

**四种 API**

| API | 是否经 shell | 输出形态 |
| --- | --- | --- |
| exec | 是 | 缓冲字符串，有上限 |
| execFile | 否 | 缓冲字符串，有上限 |
| spawn | 否（可配） | 流，适合大量输出 |
| fork | 否 | 流 + IPC 消息通道 |


### 四种 API 的边界


exec 走 shell 且把输出攒在缓冲区（有 maxBuffer 上限）；execFile 直接执行文件、不经 shell，能避免命令注入；spawn 返回流式 stdio，适合大量输出与长任务；fork 是 spawn 的特例，自动建立 IPC 通道。


### stdio 必须按背压消费

**stdio 与生命周期**

子进程的 stdout/stderr 是 Readable，要按背压消费；exit 与 close 不同——close 表示 stdio 全部关闭。父进程要处理 error（启动失败）、非零 code 与 signal（被杀），并在必要时设置 timeout 与 kill。

永远用参数数组而不是字符串拼接，避免分号与管道被解释。三条分支都要处理：error（启动失败）、非零 code、signal（被杀），并给长任务设 timeout 与 kill 兜底。


## exit 与 close 不是同一个时机

「只监听 exit 不监听 close」的根因：stdio 可能还没读完，输出丢失。收尾等 close。

关于「spawn 启动一个不存在的文件会先触发？」，先自己给出判断再往下看：启动失败时可能不会走正常的 exit 流程，必须单独处理。

「exit 与 close 事件的区别是？」的正确答案是「close 表示 stdio 流全部关闭」：要拿到完整输出应等 close。

「基础：对比 exec 与 spawn」要验证的是：用两种方式跑输出 1MB 的命令，观察 maxBuffer 报错与流式处理的差别。动手时把 「设置较小的 maxBuffer」、「统计收到的字节数」 作为观察点。报错信息本身就是「为什么长任务要用流」的答案。

把 exit 与 close 连起来：只监听 exit 可能截断尾部输出，要拿完整 stdio 应等 close。


## error、非零 code、signal 都要兜

exit 与 close 不同：exit 是子进程结束，close 表示 stdio 流全部关闭。要拿完整输出应等 close；只监听 exit 可能截断尾部日志。错误处理要覆盖 error（启动失败）、非零 code 与 signal（被杀）三条分支。

「把用户输入拼进 exec 命令」的根因：shell 元字符导致任意命令执行。用 execFile/spawn 加数组参数。

本讲的核心结论：exec 经 shell、execFile/spawn 参数化，后者才能避免注入；大输出用 spawn 流式消费，收尾等 close；fork 自带 IPC 通道，适合 Node 子进程；错误处理要覆盖 error、非零 code 与 signal。

把子进程和后面章节连起来：fork 的 IPC 是第 58 讲协议的基础，cluster 的主从模型建立在 fork 之上，优雅退出要处理子进程的信号传播。选错 API 的影响会沿整条链放大。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 把用户输入拼进 exec 命令 | shell 元字符导致任意命令执行 | 用 execFile/spawn 加数组参数 |
| 只监听 exit 不监听 close | stdio 可能还没读完，输出丢失 | 收尾等 close |
| 不消费 stdout 流 | 缓冲区满导致子进程阻塞 | 按背压读取或继承 stdio |


## 写带超时与杀进程的封装

「输出量很大时应选？」的正确答案是「spawn + 流式消费」：exec/execFile 有 maxBuffer，超出会报错甚至杀掉子进程。

长任务要设 timeout 与 kill 兜底，并考虑子进程自己又起了孙进程的情况（SIGTERM 后可能需要 SIGKILL）。stdio 管道必须按背压消费，不读 stdout 会让缓冲区填满并阻塞子进程。

「进阶：写带超时与杀进程的封装」要验证的是：实现 `run(cmd, args, { timeout })`，超时后 kill 并返回明确错误，避免僵尸进程。动手时把 「用 setTimeout + `ps.kill`」、「区分 code 与 signal」 作为观察点。超时后还要考虑 SIGKILL 兜底与子进程的子进程。

把超时与孙进程连起来：SIGTERM 后可能需要 SIGKILL 兜底；stdio 不消费会让缓冲区填满并阻塞子进程。

动手验证时，「进阶：写带超时与杀进程的封装」对应的是：实现 `run(cmd, args, { timeout })`，超时后 kill 并返回明确错误，避免僵尸进程。

**在本机复现这一讲**



```bash

node examples/lessons/054-child-process.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/054-child-process.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：对比 exec 与 spawn' task='用两种方式跑输出 1MB 的命令，观察 maxBuffer 报错与流式处理的差别。' :hints='["设置较小的 maxBuffer","统计收到的字节数"]' solution='execFile(cmd, [], { maxBuffer: 1024 }, cb)' explain='报错信息本身就是「为什么长任务要用流」的答案。' />

<Exercise title='进阶：写带超时与杀进程的封装' task='实现 run(cmd, args, { timeout })，超时后 kill 并返回明确错误，避免僵尸进程。' :hints='["用 setTimeout + ps.kill","区分 code 与 signal"]' solution='const t = setTimeout(() =&gt; ps.kill(&#39;SIGTERM&#39;), ms)\nps.on(&#39;close&#39;, () =&gt; clearTimeout(t))' explain='超时后还要考虑 SIGKILL 兜底与子进程的子进程。' />

<Predict no='054-1' q='spawn 启动一个不存在的文件会先触发？' :options='["error 事件","exit","close","message"]' answer='0' output='error 事件' explain='启动失败时可能不会走正常的 exit 流程，必须单独处理。' />

<FillBlank no='054-2' tpl='const ps = ___(cmd, args)  // 参数用数组，不经 shell' :answers='["spawn"]' hint='以流式 stdio 启动子进程。' explain='数组参数不会被 shell 解释，是避免命令注入的关键写法。' />

<Quiz no='054-3' q='输出量很大时应选？' :options='["exec","spawn + 流式消费","execSync","fork"]' answer='1' explain='exec/execFile 有 maxBuffer，超出会报错甚至杀掉子进程。' />

<Quiz no='054-4' q='exit 与 close 事件的区别是？' :options='["完全相同","exit 只在报错时触发","close 表示 stdio 流全部关闭","close 由 V8 触发"]' answer='2' explain='要拿到完整输出应等 close。' />


## 参数数组是不经 shell 的分界线

四种 API 的差别在 shell 与输出形态：exec 经 shell 且把输出攒在缓冲区（有 maxBuffer），execFile 直接执行文件不经 shell，spawn 返回流式 stdio，fork 是 spawn 的特例并自带 IPC 通道。参数数组是不经 shell 的安全分界。

验证注入根因：用 exec 拼用户输入里的分号与管道，对比 execFile 加数组参数的行为差异。

子进程能安全启动了，下一讲用 cluster 把多核真正用起来。

收束时把这一讲与第 58 讲 IPC、第 55 讲 cluster、第 60 讲优雅退出连起来：fork 是后面所有进程模型的基础。

关于「四种 API 的边界」：exec 走 shell 且把输出攒在缓冲区（有 maxBuffer 上限）；execFile 直接执行文件、不经 shell，能避免命令注入；spawn 返回流式 stdio，适合大量输出与长任务；fork 是 spawn 的特例，自动建立 IPC 通道。

<KnowledgeCard title='第 054 讲 · 一页纸速记' :points='["exec 经 shell、execFile/spawn 参数化，后者才能避免注入","大输出用 spawn 流式消费，收尾等 close","fork 自带 IPC 通道，适合 Node 子进程","错误处理要覆盖 error、非零 code 与 signal"]' :pitfalls='["把用户输入拼进 exec 命令","只监听 exit 不监听 close","不消费 stdout 流"]' summary='子进程能安全启动了，下一讲用 cluster 把多核真正用起来。' />


<CheckList id='LESSON-054' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「exec 经 shell、execFile/spawn 参数化，后者才能避免注入」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/054-child-process.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：对比 exec 与 spawn」：用两种方式跑输出 1MB 的命令，观察 maxBuffer 报错与流式处理的差别。","遇到「把用户输入拼进 exec 命令」时，能说出原因并给出修正：用 execFile/spawn 加数组参数"]' />

---

配套示例：`examples/lessons/054-child-process.mjs`，运行 `node examples/lessons/054-child-process.mjs` 即可复现本讲主示例。

[上一讲](/core/capstone) · [返回课程总目录](/guide/curriculum) · [下一讲](/concurrency/cluster)
