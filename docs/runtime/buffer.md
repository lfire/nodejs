---
title: 第 023 讲 Buffer、TypedArray 与字符编码
description: 能在二进制与文本之间正确转换且不乱码；运行时、模块与包 · 基础 · 约 45 分钟
---

# 第 023 讲 · Buffer、TypedArray 与字符编码

服务端处理的不只是字符串：上传的文件、网络帧、图片、压缩包都是字节。Buffer 是 Node 在 V8 堆外管理这段内存的容器，理解它与编码、TypedArray 的关系，才能避免乱码、越界与不必要的拷贝。

<StageHeader stage='运行时、模块与包' level='基础' time='45 分钟' goal='能在二进制与文本之间正确转换且不乱码' prereq='第 016 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/023-buffer.mjs`，在仓库根目录执行 `node examples/lessons/023-buffer.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **陌生名词**：这一讲会先遇到 背压、句柄；它们会在 L3、L4 展开，这里按字面理解即可，不必停下来查资料。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 45 分钟，建议 14 分钟读讲义、22 分钟跑与改示例、9 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 服务端处理的是字节，不只是字符串

为什么 `buf.toString`('utf8') 可能解出替换字符？为什么 slice 出来的 Buffer 改了会影响原对象？为什么把大文件全读进 Buffer 会明显抬高内存？

「两种切片语义」不是两种可以互换的写法：共享视图这一侧，零拷贝，但修改会互相影响；独立副本这一侧，多一次分配，适合要长期持有的片段。

填空处要补的是 `StringDecoder`。分块解码时保留未完成的字节序列。它是解决流式中文乱码最直接的方案，不需要自己维护字节边界。

先把「堆外内存」的范围划清楚：由 Node 直接向系统申请、不受 V8 堆上限约束的内存区域，Buffer 就分配在这里。后面凡是用到这个词的判断，都以此处定义为准。

**共享内存与多字节字符截断**

```js
import { StringDecoder } from 'node:string_decoder'

const src = Buffer.from('你好Node', 'utf8')
console.log('字节数:', src.length, '字符数:', src.toString().length)

const view = src.subarray(0, 3)
console.log('前 3 字节直接转字符串:', JSON.stringify(view.toString('utf8')))

const dec = new StringDecoder('utf8')
console.log('StringDecoder 第一段:', JSON.stringify(dec.write(Buffer.from([0xe4, 0xbd]))))
console.log('StringDecoder 补完整:', JSON.stringify(dec.write(Buffer.from([0xa0]))))

const copy = Buffer.from(src.subarray(0, 2))
copy[0] = 0x00
console.log('from 是副本，原 Buffer 不变:', src[0] !== 0)
```

<OutputBox title='共享内存与多字节字符截断 · 运行结果' output='字节数: 11 字符数: 7\n前 3 字节直接转字符串: &quot;你&quot;\nStringDecoder 第一段: &quot;&quot;\nStringDecoder 补完整: &quot;你&quot;\nfrom 是副本，原 Buffer 不变: true' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


### 内存在堆外并池化

**Buffer 与 TypedArray**

Buffer 是 Uint8Array 的子类，但内存由 Node 在堆外分配并池化，小 Buffer 从预分配池里切分。`buf.slice` / subarray 返回的是共享同一段内存的视图，不是拷贝；需要独立副本要用 `Buffer.from`(buf)。

**常见编码**

| 编码 | 特点 | 适用 |
| --- | --- | --- |
| utf8 | 变长 1–4 字节 | 文本、JSON、HTTP 默认 |
| latin1 / binary | 每字节一个码点 | 无损保存任意字节 |
| base64 | 3 字节转 4 字符 | 文本协议里传二进制 |
| hex | 每字节 2 字符 | 校验和、调试 |


### 编码与边界


utf8 是变长编码，按字节截断会把一个多字节字符切坏，解出 U+FFFD。正确的做法是按字符边界处理，或用 StringDecoder 保留不完整的多字节序列，等待下一块数据。

<Compare title='两种切片语义' :panels='[{"label":"共享视图","code":"const a = Buffer.from(&#39;abc&#39;)\nconst b = a.subarray(0, 2)\nb[0] = 0x7a\nconsole.log(a.toString()) // zbc","note":"零拷贝，但修改会互相影响。"},{"label":"独立副本","code":"const a = Buffer.from(&#39;abc&#39;)\nconst b = Buffer.from(a.subarray(0, 2))\nb[0] = 0x7a\nconsole.log(a.toString()) // abc","note":"多一次分配，适合要长期持有的片段。"}]' note='两种写法在成功路径上可能等价，差别通常出现在边界与失败时。' />


## utf8 变长编码被按字节截断

Buffer 是 Uint8Array 子类，小对象从预分配池里切分；subarray 返回共享内存的视图，`Buffer.from` 才产生副本。utf8 是变长编码，按字节截断会把多字节字符切坏，解出替换字符；StringDecoder 会暂存未完成的字节序列等下一块补齐。

utf8 一个汉字通常 3 字节，按字节截断到一半就解出替换字符。StringDecoder 的做法是把末尾不完整的多字节序列暂存，等下一块到来再拼；流式解码必须用它，而不是对每块直接 `toString('utf8')`。readline 的 crlfDelay 处理的是另一类跨 chunk 边界（CRLF）。

Buffer 是 Uint8Array 的子类，但内存由 Node 在 V8 堆外分配并池化：小于约 8KB 的 Buffer 从预分配的 Slab 里切分，大块直接向系统申请。因此 `Buffer.alloc` 与 `Buffer.from` 的成本不同，且 subarray 视图会让整块 Slab 保持可达——这既是性能设计，也是内存隐患。

「按字节切分后中文变乱码」的根因：utf8 字符被截断。用 StringDecoder 或按字符边界处理。

「改了 slice 结果污染原数据」的根因：subarray 共享底层内存。需要独立副本就 `Buffer.from`。

「把整个上传文件 `Buffer.alloc`」的根因：堆外内存随文件大小线性增长。改用流 + 背压。

关于「`Buffer.from`('你').length 是？」，先自己给出判断再往下看：「你」在 utf8 里占 3 个字节；字符数与字节数不是同一个概念。

工程上还有两点：`Buffer.concat` 会把所有片段复制进新缓冲，大文件场景应改流式；TypedArray 的字节序（DataView 的 getUint32BE 等）在网络协议里必须显式指定，不能依赖平台默认。字符集与字节序问题都不会报错，只会静默给出错误数据。

<Callout type='warn' title='当心：按字节切分后中文变乱码' text='utf8 字符被截断。修正：用 StringDecoder 或按字符边界处理。' />

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 按字节切分后中文变乱码 | utf8 字符被截断 | 用 StringDecoder 或按字符边界处理 |
| 改了 slice 结果污染原数据 | subarray 共享底层内存 | 需要独立副本就 `Buffer.from` |
| 把整个上传文件 `Buffer.alloc` | 堆外内存随文件大小线性增长 | 改用流 + 背压 |


## 无损保存一段任意二进制

Node 内建编码的语义要分清：utf8 变长、latin1（binary）每字节对应一个码点可无损保存任意字节、base64 把 3 字节编成 4 字符适合文本协议、hex 每字节 2 字符常用于校验和。用 utf8 存任意二进制会把非法序列替换成 U+FFFD，且不可逆。

「常见编码」按「编码」划分：utf8 对应 变长 1–4 字节；latin1 / binary 对应 每字节一个码点；base64 对应 3 字节转 4 字符。后面几项同样落在这套划分里：hex 对应 每字节 2 字符。最后一列「适用」依次是 文本、JSON、HTTP 默认；无损保存任意字节；文本协议里传二进制；校验和、调试。

「处理分块 utf8 数据时应使用？」的正确答案是「StringDecoder」：StringDecoder 会暂存不完整的多字节序列，等下一块补齐再输出字符。

「`Buffer.from`(buf.subarray(...)) 与 `buf.subarray`(...) 的区别是？」的正确答案是「前者复制内存，后者共享内存」：共享视图省一次拷贝，但生命周期与写入会互相牵连。

subarray/slice 返回共享底层内存的视图，修改会互相影响；`Buffer.from`(buf) 才产生独立副本。判断是否需要副本看生命周期：要长期持有一小段、或要把数据交给异步任务，就显式复制；只在本轮解析中临时读，用视图更省一次分配。

「基础：无损保存任意字节」要验证的是：把一段含 0xff 的二进制数据转成可打印字符串再还原，比较 base64 与 utf8 的结果。动手时把 「utf8 会引入替换字符」、「base64 可逆」 作为观察点。文本协议里承载二进制必须用可逆编码。

流式分块解码一律用 StringDecoder，不要对每块直接 `toString('utf8')`。长期持有 subarray 会让整块池内存保持可达，需要独立副本就显式复制。文本协议里承载二进制用 base64 或 hex，utf8 存任意字节会静默损坏数据。

验证池化：创建两个小 Buffer，打印它们的 `buffer.byteLength` 与 byteOffset，观察是否共享同一块 Slab；再对其中一个做 `Buffer.from` 副本，确认改动不再互相影响。

动手验证时，「基础：无损保存任意字节」对应的是：把一段含 0xff 的二进制数据转成可打印字符串再还原，比较 base64 与 utf8 的结果。

<Exercise title='基础：无损保存任意字节' task='把一段含 0xff 的二进制数据转成可打印字符串再还原，比较 base64 与 utf8 的结果。' :hints='["utf8 会引入替换字符","base64 可逆"]' solution='const b = Buffer.from([0xff, 0x00, 0x80])\nconsole.log(b.toString(&#39;base64&#39;))\nconsole.log(Buffer.from(b.toString(&#39;base64&#39;), &#39;base64&#39;).equals(b))' explain='文本协议里承载二进制必须用可逆编码。' />

<Exercise title='进阶：验证池化与共享' task='创建两个小 Buffer，观察它们的 buffer/byteOffset，并说明为什么长期持有 subarray 有内存风险。' :hints='["打印 buf.buffer.byteLength","对比 Buffer.from 副本"]' solution='const a = Buffer.from(&#39;hello&#39;)\nconst v = a.subarray(0, 2)\nconsole.log(v.buffer === a.buffer, v.byteOffset)' explain='视图让整块底层 ArrayBuffer 保持可达，大池 + 小视图会放大驻留内存。' />

<Predict no='023-1' q='Buffer.from(&#39;你&#39;).length 是？' :options='["1","2","4","3"]' answer='3' output='3' explain='「你」在 utf8 里占 3 个字节；字符数与字节数不是同一个概念。' />

<FillBlank no='023-2' tpl='const dec = new ___( &#39;utf8&#39;)\ndec.write(chunk)' :answers='["StringDecoder"]' hint='分块解码时保留未完成的字节序列。' explain='它是解决流式中文乱码最直接的方案，不需要自己维护字节边界。' />

<Quiz no='023-3' q='Buffer.from(buf.subarray(...)) 与 buf.subarray(...) 的区别是？' :options='["前者复制内存，后者共享内存","完全一样","前者只支持 utf8","后者会抛错"]' answer='0' explain='共享视图省一次拷贝，但生命周期与写入会互相牵连。' />

<Quiz no='023-4' q='处理分块 utf8 数据时应使用？' :options='["直接 toString","StringDecoder","JSON.parse","Buffer.alloc"]' answer='1' explain='StringDecoder 会暂存不完整的多字节序列，等下一块补齐再输出字符。' />


## 视图让整块池内存继续可达

Buffer 的池化分配让大量小对象不必频繁向系统申请内存，但也意味着 subarray 出来的视图会让整块池内存保持可达——这和闭包捕获大对象是同一类问题。处理大文件时应该流式分块，而不是把它变成一个巨大的 Buffer。

「进阶：验证池化与共享」要验证的是：创建两个小 Buffer，观察它们的 buffer/byteOffset，并说明为什么长期持有 subarray 有内存风险。动手时把 「打印 `buf.buffer.byteLength`」、「对比 `Buffer.from` 副本」 作为观察点。视图让整块底层 ArrayBuffer 保持可达，大池 + 小视图会放大驻留内存。

字节层清楚了，下一讲把它们落到文件系统：句柄、原子写与监听。

本讲的核心结论：Buffer 是 Uint8Array 子类，内存在 V8 堆外并池化；subarray 是共享视图，`Buffer.from` 才是副本；utf8 变长，分块解码要用 StringDecoder；大文件不要整体 Buffer 化，交给流与背压。

收束时把字节层和第 40 讲的 TCP 帧、第 43 讲的压缩、第 109 讲的堆外内存串起来：它们都在处理同一件事——字节如何在不进入 JS 堆的情况下被可靠搬运。

把 Buffer 和内存指标连起来：大量 Buffer 分配会让 external 与 arrayBuffers 上涨，而 used_heap_size 几乎不动。rss 超堆上限时先查这里，而不是调 GC 参数。

把编码和协议连起来：网络协议里的长度字段要固定字节序，文本字段要固定编码。字符集与字节序问题都不会报错，只会静默给出错误数据，因此必须在协议层就写死。

<KnowledgeCard title='第 023 讲 · 一页纸速记' :points='["Buffer 是 Uint8Array 子类，内存在 V8 堆外并池化","subarray 是共享视图，Buffer.from 才是副本","utf8 变长，分块解码要用 StringDecoder","大文件不要整体 Buffer 化，交给流与背压"]' :pitfalls='["按字节切分后中文变乱码","改了 slice 结果污染原数据","把整个上传文件 Buffer.alloc"]' summary='字节层清楚了，下一讲把它们落到文件系统：句柄、原子写与监听。' />


<CheckList id='LESSON-023' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「Buffer 是 Uint8Array 子类，内存在 V8 堆外并池化」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/023-buffer.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：无损保存任意字节」：把一段含 0xff 的二进制数据转成可打印字符串再还原，比较 base64 与 utf8 的结果。","遇到「按字节切分后中文变乱码」时，能说出原因并给出修正：用 StringDecoder 或按字符边界处理"]' />

---

配套示例：`examples/lessons/023-buffer.mjs`，运行 `node examples/lessons/023-buffer.mjs` 即可复现本讲主示例。

[上一讲](/runtime/scripts-bin) · [返回课程总目录](/guide/curriculum) · [下一讲](/runtime/fs)
