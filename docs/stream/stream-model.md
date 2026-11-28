---
title: 第 036 讲 四种流、状态机与事件契约
description: 能区分 Readable / Writable / Duplex / Transform 的职责；Stream、Buffer 与网络 IO · 进阶 · 约 50 分钟
---

# 第 036 讲 · 四种流、状态机与事件契约

Node 里的流不是「读文件的另一种写法」，而是一套有状态、有事件契约的抽象：Readable 生产、Writable 消费、Duplex 双向、Transform 边读边改。这一讲先把四种流与它们的两种模式讲清。

<StageHeader stage='Stream、Buffer 与网络 IO' level='进阶' time='50 分钟' goal='能区分 Readable / Writable / Duplex / Transform 的职责' prereq='第 024 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/036-stream-model.mjs`，在仓库根目录执行 `node examples/lessons/036-stream-model.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 流不是读文件的另一种写法

Node 里的流不是读文件的另一种写法，而是一套有状态、有事件契约的抽象。Readable 生产、Writable 消费、Duplex 双向、Transform 边读边改；先分清能力，再谈流动与暂停两种模式。

为什么加了 data 监听后数据就开始自己流出来？为什么 pipe 之后还要监听 error？为什么同一个流不能既用 for await 又用 `on('data')`？

两种消费模式要分清：流动模式由 data 事件主动推送，暂停模式由 `read()` 或 for await 主动拉取。添加 data 监听会把流切到流动模式，之后再混用 `read()` 容易丢数据。一条链路只用一种方式，是流编程的基本纪律。

「四种流」按「类型」划分：Readable 对应 被读取；Writable 对应 被写入；Duplex 对应 读写兼有。后面几项同样落在这套划分里：Transform 对应 读进后改写再输出。最后一列「例子」依次是 `fs.createReadStream`、`http.IncomingMessage`；`fs.createWriteStream`、`http.ServerResponse`；`net.Socket`；`zlib.createGzip`、自定义转换器。

四种流按能力划分：Readable 被读取、Writable 被写入、Duplex 两者兼有、Transform 在读写之间做转换。`net.Socket` 是 Duplex，`zlib.createGzip` 是 Transform，`fs.createReadStream` 是 Readable，`http.ServerResponse` 是 Writable。类型决定它支持哪些事件与方法。

**流动模式与拉取模式**

```js
import { Readable } from 'node:stream'

const flowing = Readable.from(['a', 'b', 'c'])
flowing.on('data', chunk => console.log('flowing:', chunk))
flowing.on('end', () => console.log('flowing end'))
await new Promise(r => flowing.on('end', r))

const paused = Readable.from(['x', 'y', 'z'])
for await (const chunk of paused) console.log('paused:', chunk)

const duplexish = Readable.from([1, 2, 3])
console.log('是否 Readable:', duplexish.readable === true)
console.log('对象模式:', duplexish.readableObjectMode)
```

<OutputBox title='流动模式与拉取模式 · 运行结果' output='flowing: a\nflowing: b\nflowing: c\nflowing end\npaused: x\npaused: y\npaused: z\n是否 Readable: true\n对象模式: true' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**四种流**

| 类型 | 能力 | 例子 |
| --- | --- | --- |
| Readable | 被读取 | `fs.createReadStream`、`http.IncomingMessage` |
| Writable | 被写入 | `fs.createWriteStream`、`http.ServerResponse` |
| Duplex | 读写兼有 | `net.Socket` |
| Transform | 读进后改写再输出 | `zlib.createGzip`、自定义转换器 |


### 流动模式与暂停模式

**四种类型与两种模式**

Readable/Writable/Duplex/Transform 是按能力划分；流动模式（flowing）靠 data 事件主动推送，暂停模式（paused）靠 `read()` 或 for await 主动拉取。切换模式会改变数据消费方式，混用容易丢数据。


### 事件契约与 end / finish

**事件契约**

Readable 有 data/end/readable/error；Writable 有 drain/finish/error；pipe 负责把两者连起来并转发背压，但不会自动转发错误。任何一条管道都要在每一段上处理 error，否则一段失败会让整条链路静默挂住。

一条链路只用一种消费方式。多段串联优先用 stream/promises 的 pipeline，它会在任一环节出错时销毁整条链路，避免句柄泄漏。end 只表示数据读完，不等于底层资源已释放。


## pipe 不转发 error

流动模式靠 data 事件主动推送，暂停模式靠 `read()` 或 for await 主动拉取，混用容易丢数据。Readable 有 data/end/readable/error，Writable 有 drain/finish/error；pipe 负责连接两者并转发背压，但不转发 error。

流内部维护一个缓冲区与状态机：生产速度超过消费速度时，缓冲超过 highWaterMark，`write()` 返回 false；下游 drain 事件后再继续。这个「生产者主动询问是否还能写」的机制，就是背压的雏形。

「pipe 后不监听 error」的根因：某段失败无处上报，链路静默挂死。每段都注册 error，或用 `pipeline()`。

「pipe 会自动转发 error 吗？」的正确答案是「不会，需要每段单独处理或用 pipeline」：这正是官方推荐 `stream.pipeline` 的原因：它统一处理错误与销毁。

关于「`Readable.from`(['a','b']) 默认是什么模式？」，先自己给出判断再往下看：只有添加 data 监听、pipe 或 for await 之后才开始真正产出数据。

「以为 end 等于关闭底层资源」的根因：end 只是数据读完。需要时显式 destroy / close。

事件契约：Readable 有 data/end/readable/error，Writable 有 drain/finish/error，Duplex 两边都有。pipe 负责把两者连起来并转发背压，但不转发 error；stream/promises 的 pipeline 会在任一环节出错时销毁整条链路，避免句柄泄漏。

动手验证时，「基础：对比两种消费方式」对应的是：用同一个 Readable 分别以 `on('data')` 与 for await 读取，说明模式切换发生在哪一步。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 混用 `on('data')` 与 for await | 两种模式切换导致数据丢失 | 一条链路只用一种消费方式 |
| pipe 后不监听 error | 某段失败无处上报，链路静默挂死 | 每段都注册 error，或用 `pipeline()` |
| 以为 end 等于关闭底层资源 | end 只是数据读完 | 需要时显式 destroy / close |


## 用 pipeline 串起三段并制造一次失败

填空处要补的是 `pipeline`。把多段流串起来并统一处理错误与销毁。pipeline 在任一环节出错时销毁整条链路，比手写 pipe 链安全得多。

把四种流串成实验：用 `Readable.from` 生成数据、Transform 做一次转换、Writable 慢消费，用 pipeline 连接；再在中间注入一次错误，对比 pipe 与 pipeline 的清理行为。两项分别验证类型契约与错误传播。

「Transform 流的特点是？」的正确答案是「读入数据、转换后输出」：它是 Duplex 的特例，_transform 里把输入写成输出。

「进阶：用 pipeline 处理错误」要验证的是：构造一段中途抛错的 Transform，验证 pipeline 会销毁上下游且 Promise 被拒绝。动手时把 「对比手写 pipe」、「检查 destroy 是否被调用」 作为观察点。错误传播与资源销毁，是流链路里最容易被漏掉的两件事。

「基础：对比两种消费方式」要验证的是：用同一个 Readable 分别以 `on('data')` 与 for await 读取，说明模式切换发生在哪一步。动手时把 「不要在同一实例上混用」、「观察 end 事件」 作为观察点。for await 走异步迭代器接口，属于主动拉取语义。

验证模式切换：先注册 data 监听，再调用 `read()`，观察是否丢数据；改成纯 for await 后对比。一条链路只用一种消费方式。

动手验证时，「进阶：用 pipeline 处理错误」对应的是：构造一段中途抛错的 Transform，验证 pipeline 会销毁上下游且 Promise 被拒绝。

<Exercise title='基础：对比两种消费方式' task='用同一个 Readable 分别以 on(&#39;data&#39;) 与 for await 读取，说明模式切换发生在哪一步。' :hints='["不要在同一实例上混用","观察 end 事件"]' solution='const r = Readable.from([1,2,3])\nfor await (const v of r) console.log(v)' explain='for await 走异步迭代器接口，属于主动拉取语义。' />

<Exercise title='进阶：用 pipeline 处理错误' task='构造一段中途抛错的 Transform，验证 pipeline 会销毁上下游且 Promise 被拒绝。' :hints='["对比手写 pipe","检查 destroy 是否被调用"]' solution='await pipeline(src, badTransform, dest)' explain='错误传播与资源销毁，是流链路里最容易被漏掉的两件事。' />

<Predict no='036-1' q='Readable.from([&#39;a&#39;,&#39;b&#39;]) 默认是什么模式？' :options='["流动","关闭","暂停，需消费才流动","错误"]' answer='2' output='暂停，需消费才流动' explain='只有添加 data 监听、pipe 或 for await 之后才开始真正产出数据。' />

<FillBlank no='036-2' tpl='import { pipeline } from &#39;node:stream/promises&#39;\nawait ___(readable, transform, writable)' :answers='["pipeline"]' hint='把多段流串起来并统一处理错误与销毁。' explain='pipeline 在任一环节出错时销毁整条链路，比手写 pipe 链安全得多。' />

<Quiz no='036-3' q='Transform 流的特点是？' :options='["只读","只写","只能处理字符串","读入数据、转换后输出"]' answer='3' explain='它是 Duplex 的特例，_transform 里把输入写成输出。' />

<Quiz no='036-4' q='pipe 会自动转发 error 吗？' :options='["不会，需要每段单独处理或用 pipeline","会","只在对象模式会","由 Node 版本决定"]' answer='0' explain='这正是官方推荐 stream.pipeline 的原因：它统一处理错误与销毁。' />


## 类型契约与状态机决定后面所有流问题

「混用 `on('data')` 与 for await」的根因：两种模式切换导致数据丢失。一条链路只用一种消费方式。

end 只表示数据生产完毕，finish 只表示写入完成，都不等于底层资源已释放。需要时显式 destroy 或 close，并在 close 回调里做收尾。异步迭代器（for await）会在提前 break 时自动 destroy，比手写事件监听更安全。

类型契约清楚了，下一讲把最关键的机制补上：highWaterMark 与背压。

收束时把四种流和第 37 讲背压、第 38 讲 Transform、第 44 讲 ETL 串起来：类型契约、速度匹配、状态管理、错误传播四个问题分别解决，管道才可靠。

本讲的核心结论：四种流按能力划分，流动/暂停是按消费方式划分；一条链路只用一种消费模式，避免丢数据；pipe 不转发 error，优先用 stream/promises 的 pipeline；end/finish 表示数据结束，不等于底层句柄已释放。

把 pipeline 和错误处理连起来：pipe 不转发 error，任一环节出错会留下句柄；pipeline 会销毁整条链路并拒绝 Promise。

把流的事件和生命周期连起来：end/finish 只表示数据结束，close 才表示资源释放；异步迭代器在提前 break 时会自动 destroy，比手写监听更安全。

关于「四种类型与两种模式」：Readable/Writable/Duplex/Transform 是按能力划分；流动模式（flowing）靠 data 事件主动推送，暂停模式（paused）靠 `read()` 或 for await 主动拉取。

<KnowledgeCard title='第 036 讲 · 一页纸速记' :points='["四种流按能力划分，流动/暂停是按消费方式划分","一条链路只用一种消费模式，避免丢数据","pipe 不转发 error，优先用 stream/promises 的 pipeline","end/finish 表示数据结束，不等于底层句柄已释放"]' :pitfalls='["混用 on(&#39;data&#39;) 与 for await","pipe 后不监听 error","以为 end 等于关闭底层资源"]' summary='类型契约清楚了，下一讲把最关键的机制补上：highWaterMark 与背压。' />


<CheckList id='LESSON-036' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「四种流按能力划分，流动/暂停是按消费方式划分」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/036-stream-model.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：对比两种消费方式」：用同一个 Readable 分别以 on(&#39;data&#39;) 与 for await 读取，说明模式切换发生在哪一步。","遇到「混用 on(&#39;data&#39;) 与 for await」时，能说出原因并给出修正：一条链路只用一种消费方式"]' />

---

配套示例：`examples/lessons/036-stream-model.mjs`，运行 `node examples/lessons/036-stream-model.mjs` 即可复现本讲主示例。

[上一讲](/async/capstone) · [返回课程总目录](/guide/curriculum) · [下一讲](/stream/backpressure)
