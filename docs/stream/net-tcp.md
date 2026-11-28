---
title: 第 040 讲 net 模块、TCP 粘包与协议帧设计
description: 能设计长度前缀帧解决粘包与半包；Stream、Buffer 与网络 IO · 进阶 · 约 55 分钟
---

# 第 040 讲 · net 模块、TCP 粘包与协议帧设计

TCP 是字节流，没有「消息」概念：一次 send 可能被拆成多次 data，也可能几次 send 被合并成一次 data。所有基于 TCP 的协议都必须自己定义帧边界。这一讲实现长度前缀帧，并用它把粘包与半包一次性解决。

<StageHeader stage='Stream、Buffer 与网络 IO' level='进阶' time='55 分钟' goal='能设计长度前缀帧解决粘包与半包' prereq='第 036 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/040-net-tcp.mjs`，在仓库根目录执行 `node examples/lessons/040-net-tcp.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## TCP 是字节流，没有消息边界

TCP 是字节流，没有消息概念：一次 send 可能被拆成多次 data，几次 send 也可能合并成一次 data。所有基于 TCP 的协议都必须自己定义帧边界，这是协议设计的起点。

客户端连发两条 JSON，服务端 `on('data')` 却只收到一段拼在一起的内容；或者收到半条 JSON 解析失败。这不是 Node 的 bug，而是字节流的本来面目。

TCP 是字节流：内核按 MSS/MTU 与发送时机决定分段，一次 send 可能被拆成多次 data，几次 send 也可能合并成一次 data。因此「消息边界」必须由应用层协议定义，常见方案有固定长度、分隔符（需要转义）、长度前缀、TLV。

填空处要补的是 `writeUInt32BE`。用网络字节序写长度前缀。大端序是网络协议惯例；解析端必须用对应的 readUInt32BE。

**长度前缀帧的编码与解析**

```js
function encode(obj) {
  const body = Buffer.from(JSON.stringify(obj), 'utf8')
  const head = Buffer.alloc(4)
  head.writeUInt32BE(body.length)
  return Buffer.concat([head, body])
}

class FrameDecoder {
  constructor(onFrame) { this.buf = Buffer.alloc(0); this.onFrame = onFrame }
  push(chunk) {
    this.buf = this.buf.length ? Buffer.concat([this.buf, chunk]) : chunk
    while (this.buf.length >= 4) {
      const len = this.buf.readUInt32BE(0)
      if (len > 1 << 20) throw new Error('帧过大')
      if (this.buf.length < 4 + len) return       // 半包：等下一块
      const body = this.buf.subarray(4, 4 + len)
      this.onFrame(JSON.parse(body.toString('utf8')))
      this.buf = this.buf.subarray(4 + len)       // 保留剩余字节
    }
  }
}

const frames = []
const dec = new FrameDecoder(f => frames.push(f))
const wire = Buffer.concat([encode({ id: 1 }), encode({ id: 2 })])
// 模拟粘包 + 半包：先给 7 字节，再给剩下的
dec.push(wire.subarray(0, 7))
dec.push(wire.subarray(7))
console.log('解出的帧:', JSON.stringify(frames))
```

<OutputBox title='长度前缀帧的编码与解析 · 运行结果' output='解出的帧: [{&quot;id&quot;:1},{&quot;id&quot;:2}]' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 粘包与半包是同一个状态机

**状态机式解析**

解析器维护一个累积 buffer 与状态：不足 4 字节头就等；读满头拿到长度后，不足 body 也等；够了就切出一帧交给业务，剩余字节继续下一轮。关键是「不丢剩余、不假设一次 data 恰好一帧」。

帧解析器的本质是一个有限状态机：读头 → 读体 → 产出 → 循环。把「等待更多字节」显式表达成 return，而不是抛错或丢弃，是它能在任意分片下都正确的原因。长度字段必须有上限，否则一个恶意的 4 字节就能让服务申请巨大内存。

分隔符法对文本协议直观（每行一条 JSON），但载荷里出现分隔符就要转义或改用长度前缀；二进制载荷更不适合。固定长度简单但浪费带宽。TLV 在类型字段上可扩展，是很多 RPC 协议的基础。

本讲的核心结论：TCP 是字节流，不保留 write 边界；长度前缀帧 = 定长头 + 变长体 + 剩余缓存；半包等待、粘包循环解析，二者用同一个状态机处理；必须限制最大帧长，防止恶意长度导致内存放大。

**成帧方式**

| 方式 | 优点 | 局限 |
| --- | --- | --- |
| 固定长度 | 解析最简单 | 浪费带宽、不适配变长数据 |
| 分隔符 | 文本协议直观 | 需转义，二进制不友好 |
| 长度前缀 | 通用、可承载二进制 | 要限制最大帧长 |
| TLV | 可扩展类型字段 | 实现更复杂 |


## 固定长度、分隔符、长度前缀

<ConceptDiagram type='flow3' title='从字节流到完整消息' labels='字节流::TCP 不保留消息边界|按帧协议切分::长度、分隔符或长度前缀|完整消息::读满一块再交给业务' caption='粘包与半包是同一件事的两面：一次 data 可能含多条消息，也可能只有半条；只有先约定帧边界，才能把连续字节还原成消息。' />

**为什么必须成帧**

内核按 MSS/MTU 与发送时机决定分段，TCP 只保证字节顺序与可靠到达，不保证写入边界。常见成帧方式有三种：固定长度、分隔符（如 \n，需转义）、长度前缀（最通用，可承载二进制）。

固定长度、分隔符和长度前缀是三种成帧方式，长度前缀最通用且能承载二进制。解析器维护累积 buffer 与状态：不足 4 字节头就等，读满头拿到长度但 body 不足也等，够了就切出一帧并把剩余字节留给下一轮。

「成帧方式」按「方式」划分：固定长度 对应 解析最简单；分隔符 对应 文本协议直观；长度前缀 对应 通用、可承载二进制。后面几项同样落在这套划分里：TLV 对应 可扩展类型字段。最后一列「局限」依次是 浪费带宽、不适配变长数据；需转义，二进制不友好；要限制最大帧长；实现更复杂。

「TCP 保证的是？」的正确答案是「字节顺序与可靠到达」：消息边界必须由应用层协议自己定义。

动手验证时，「基础：换成分隔符协议」对应的是：用 \n 分帧实现同样的解析，并说明 JSON 里含换行时为什么要转义或改用长度前缀。


## 读满头但 body 不足时等下一块

长度前缀帧的解析器是一个有限状态机：不足 4 字节头就等；读满头拿到长度，不足 body 也等；够了就切出一帧交给业务，剩余字节继续下一轮。把「等待更多字节」显式表达成 return 而不是抛错或丢弃，是它能在任意分片下都正确的原因。

「长度前缀解析里，读满头但 body 不足时应该？」的正确答案是「保留缓冲并返回，等下一块」：这是半包的正常状态，不是异常。

关于「示例中第一次只 push 了 7 字节，会解出帧吗？」，先自己给出判断再往下看：4 字节头给出的长度大于当前剩余，解析器返回等待下一块。

把协议和真实分片连起来：客户端把 wire 切成 3 字节 + 剩余两次 write，服务端仍应解出全部帧；真实 socket 分片不可预测。

动手验证时，「进阶：用 net 跑真实连接」对应的是：写一个 net 服务端与客户端，客户端连发 100 帧并故意拆分 write，验证服务端全部解出。


## 帧长度必须设上限

长度字段必须有上限（如 1MB），否则一个恶意的 4 字节就能让服务申请巨大内存；超限直接 destroy 连接。还要处理字节序（网络惯例大端 readUInt32BE/writeUInt32BE）与累积缓冲的增长策略，避免 `Buffer.concat` 无限复制。

「长度字段不设上限」的根因：恶意长度导致巨额内存分配。设 MAX_FRAME 并断开连接。

验证上限：发一个声明 1GB 长度的恶意头，观察服务是否立即拒绝并 destroy 连接，而不是尝试分配内存。

关于「为什么必须成帧」：内核按 MSS/MTU 与发送时机决定分段，TCP 只保证字节顺序与可靠到达，不保证写入边界。


## Buffer.concat 无限累积的攻击面

「用 `Buffer.concat` 无限累积」的根因：攻击下内存持续增长。超过上限直接 destroy。

「假设一次 data 就是一条消息」的根因：TCP 没有消息边界。必须自己成帧并缓存剩余字节。

把协议放到真实 socket 上验证：客户端连发 100 帧并人为把 wire 切成 3 字节 + 剩余字节两次 write，服务端应完整解出 100 帧。真实分片不可预测，协议绝不能假设一次 data 恰好一帧。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 假设一次 data 就是一条消息 | TCP 没有消息边界 | 必须自己成帧并缓存剩余字节 |
| 长度字段不设上限 | 恶意长度导致巨额内存分配 | 设 MAX_FRAME 并断开连接 |
| 用 `Buffer.concat` 无限累积 | 攻击下内存持续增长 | 超过上限直接 destroy |


## 用 net 真实连接验证分片

「进阶：用 net 跑真实连接」要验证的是：写一个 net 服务端与客户端，客户端连发 100 帧并故意拆分 write，验证服务端全部解出。动手时把 「用 `net.createServer`」、「人为切分 Buffer」 作为观察点。真实 socket 上的分片不可预测，协议必须不依赖它。

长度字段必须有上限，否则一个恶意的 4 字节就能让服务申请巨大内存；超限直接销毁连接。真实 socket 上的分片不可预测，协议绝不能假设一次 data 恰好一帧。后面 HTTP/2、RPC、WebSocket 的分帧思路都与此同源。

「基础：换成分隔符协议」要验证的是：用 \n 分帧实现同样的解析，并说明 JSON 里含换行时为什么要转义或改用长度前缀。动手时把 「维护 rest」、「处理最后无换行的一段」 作为观察点。分隔符法对文本友好，但对任意二进制载荷不安全。

关于「状态机式解析」：解析器维护一个累积 buffer 与状态：不足 4 字节头就等；读满头拿到长度后，不足 body 也等；够了就切出一帧交给业务，剩余字节继续下一轮。

<Exercise title='基础：换成分隔符协议' task='用 \n 分帧实现同样的解析，并说明 JSON 里含换行时为什么要转义或改用长度前缀。' :hints='["维护 rest","处理最后无换行的一段"]' solution='const lines = (rest + chunk).split(&#39;\n&#39;)\nrest = lines.pop()' explain='分隔符法对文本友好，但对任意二进制载荷不安全。' />

<Exercise title='进阶：用 net 跑真实连接' task='写一个 net 服务端与客户端，客户端连发 100 帧并故意拆分 write，验证服务端全部解出。' :hints='["用 net.createServer","人为切分 Buffer"]' solution='socket.write(wire.subarray(0, 3))\nsetImmediate(() =&gt; socket.write(wire.subarray(3)))' explain='真实 socket 上的分片不可预测，协议必须不依赖它。' />

<Predict no='040-1' q='示例中第一次只 push 了 7 字节，会解出帧吗？' :options='["会解出 1 帧","报错","不会，等待剩余字节","解出空帧"]' answer='2' output='不会，等待剩余字节' explain='4 字节头给出的长度大于当前剩余，解析器返回等待下一块。' />

<FillBlank no='040-2' tpl='head.___(body.length)  // 写入 4 字节大端长度' :answers='["writeUInt32BE"]' hint='用网络字节序写长度前缀。' explain='大端序是网络协议惯例；解析端必须用对应的 readUInt32BE。' />

<Quiz no='040-3' q='TCP 保证的是？' :options='["每次 write 对应一次 data","固定延迟","消息边界","字节顺序与可靠到达"]' answer='3' explain='消息边界必须由应用层协议自己定义。' />

<Quiz no='040-4' q='长度前缀解析里，读满头但 body 不足时应该？' :options='["保留缓冲并返回，等下一块","丢弃已有数据","抛解析错误","按 0 长度处理"]' answer='0' explain='这是半包的正常状态，不是异常。' />


## 后面 HTTP/2、RPC、WebSocket 都沿用这套思路

字节边界立住之后，后面 HTTP/2、RPC、WebSocket 的分帧思路都与此同源。

把成帧方式与载荷连起来：文本协议可用分隔符但要转义，二进制用长度前缀或 TLV；HTTP/2 的帧、RPC 的协议头、WebSocket 的分片都沿用同一套思路。

收束时把这一讲与第 42 讲 HTTP 流、第 58 讲 IPC、第 88 讲消息队列连起来：任何「消息」都要有边界，边界定义方式决定了解析器的状态机。

<KnowledgeCard title='第 040 讲 · 一页纸速记' :points='["TCP 是字节流，不保留 write 边界","长度前缀帧 = 定长头 + 变长体 + 剩余缓存","半包等待、粘包循环解析，二者用同一个状态机处理","必须限制最大帧长，防止恶意长度导致内存放大"]' :pitfalls='["假设一次 data 就是一条消息","长度字段不设上限","用 Buffer.concat 无限累积"]' summary='字节边界立住之后，后面 HTTP/2、RPC、WebSocket 的分帧思路都与此同源。' />


<CheckList id='LESSON-040' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「TCP 是字节流，不保留 write 边界」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/040-net-tcp.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：换成分隔符协议」：用 \\n 分帧实现同样的解析，并说明 JSON 里含换行时为什么要转义或改用长度前缀。","遇到「假设一次 data 就是一条消息」时，能说出原因并给出修正：必须自己成帧并缓存剩余字节"]' />

---

配套示例：`examples/lessons/040-net-tcp.mjs`，运行 `node examples/lessons/040-net-tcp.mjs` 即可复现本讲主示例。

[上一讲](/stream/large-files) · [返回课程总目录](/guide/curriculum) · [下一讲](/stream/udp)
