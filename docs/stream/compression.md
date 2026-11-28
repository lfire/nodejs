---
title: 第 043 讲 zlib、字符集与编码陷阱
description: 能正确压缩流式数据并处理字符集与 BOM；Stream、Buffer 与网络 IO · 基础 · 约 40 分钟
---

# 第 043 讲 · zlib、字符集与编码陷阱

压缩能把传输体积压下来，也能把流式链路悄悄变成内存黑洞：一次性 gzip 整个大文件就等于取消背压。这一讲把 zlib 的流式用法、字符集与 BOM 的坑一起处理掉。

<StageHeader stage='Stream、Buffer 与网络 IO' level='基础' time='40 分钟' goal='能正确压缩流式数据并处理字符集与 BOM' prereq='第 023 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/043-compression.mjs`，在仓库根目录执行 `node examples/lessons/043-compression.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 40 分钟，建议 12 分钟读讲义、20 分钟跑与改示例、8 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 压缩也能把流式链路变成内存黑洞

压缩能减小传输体积，也能把流式链路悄悄变成内存黑洞：一次性 gzip 整个大文件就等于取消背压。字符集问题同样隐蔽，用错编码不报错，只会静默产生错误内容。

「压缩与编码要点」按「项」划分：gzip 大文件 对应 pipeline + createGzip；内容协商 对应 查 Accept-Encoding + Vary；BOM 对应 解析前剥离 EF BB BF。后面几项同样落在这套划分里：二进制持久化 对应 base64/hex 可逆编码。最后一列「常见错误」依次是 gzipSync 整体载入内存；对所有请求无差别压缩；直接 `JSON.parse`；用 utf8 存任意字节。

填空处要补的是 `createGzip`。把压缩作为流的一段串进管道。它同时保留背压与错误传播，是服务端压缩的标准写法。

**流式压缩与 BOM 处理**

```js
import { createGzip, createGunzip } from 'node:zlib'
import { Readable } from 'node:stream'
import { pipeline } from 'node:stream/promises'
import { Buffer } from 'node:buffer'

const source = Readable.from(['第一行\n', '第二行\n', '第三行\n'])
const chunks = []
await pipeline(
  source,
  createGzip(),
  createGunzip(),
  async function* (it) { for await (const c of it) chunks.push(c) },
)
console.log('往返结果:', Buffer.concat(chunks).toString('utf8').trim().split('\n').length, '行')

const withBom = Buffer.concat([Buffer.from([0xef, 0xbb, 0xbf]), Buffer.from('{"a":1}')])
console.log('直接 parse:', (() => { try { JSON.parse(withBom.toString()) ; return '成功' } catch { return '失败' } })())
const clean = withBom[0] === 0xef ? withBom.subarray(3).toString('utf8') : withBom.toString('utf8')
console.log('剥离 BOM 后:', JSON.parse(clean).a)
```

<OutputBox title='流式压缩与 BOM 处理 · 运行结果' output='往返结果: 3 行\n直接 parse: 失败\n剥离 BOM 后: 1' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**压缩与编码要点**

| 项 | 正确做法 | 常见错误 |
| --- | --- | --- |
| gzip 大文件 | pipeline + createGzip | gzipSync 整体载入内存 |
| 内容协商 | 查 Accept-Encoding + Vary | 对所有请求无差别压缩 |
| BOM | 解析前剥离 EF BB BF | 直接 `JSON.parse` |
| 二进制持久化 | base64/hex 可逆编码 | 用 utf8 存任意字节 |


### Accept-Encoding 与 Vary 要成对

**流式压缩与内容协商**

`zlib.createGzip` 是 Transform，可直接放进 pipeline；是否压缩要依据请求头 Accept-Encoding 与资源类型（文本可压、已压缩的图片不必再压），并设置 Vary: Accept-Encoding 让缓存正确区分。

内容协商要看 Accept-Encoding 与资源类型：文本可压，已经压缩的 JPEG/PNG/WebP 不必再压。设置 Vary: Accept-Encoding 是缓存正确性的前提，否则 CDN 可能把 gzip 版发给不支持解压的客户端。压缩级别与窗口大小会同时影响 CPU 与压缩率。

是否压缩要看 Accept-Encoding 与资源类型，并设置 Vary: Accept-Encoding 让缓存按客户端能力区分。任意字节用 base64 或 Buffer 保存，别用 utf8；解析前剥离 BOM，可用 TextDecoder 的 fatal 模式把乱码变成可定位的失败。


## BOM 让 JSON.parse 直接失败

为什么对响应做 gzip 前要先判断 Accept-Encoding？为什么同一个文件用 utf8 和 latin1 读出来长度不同？为什么 BOM 会让 `JSON.parse` 失败？

`zlib.createGzip` 是 Transform，能直接放进 pipeline，输入一块输出一块，内存与水位相关；gzipSync 会把输入与输出同时放在内存并阻塞主线程。带 BOM 的 UTF-8 文件开头有 EF BB BF，直接 `JSON.parse` 会失败。

**字符集与 BOM**

utf8、latin1、base64 是不同的字节↔字符映射；用错编码不会报错，只会静默产生错误内容。带 BOM 的 UTF-8 文件开头有 EF BB BF，直接 `JSON.parse` 会失败，解析前要剥离。

BOM 是 UTF-8 文件开头的 EF BB BF，直接 `JSON.parse` 会失败；解析前要剥离。用 `TextDecoder('utf-8', { fatal: true })` 能把非法字节变成可定位的失败，而不是静默替换成 U+FFFD——把静默数据损坏改成显式错误，是编码处理的关键原则。

关于「带 BOM 的 UTF-8 JSON 直接 `JSON.parse` 会？」，先自己给出判断再往下看：BOM 的 U+FEFF 出现在 JSON 文本开头，不是合法 JSON 空白。

「忘记 Vary: Accept-Encoding」的根因：缓存把压缩版发给不支持的客户端。响应头显式声明 Vary。

「用 utf8 保存任意字节」的根因：非法序列被替换成 U+FFFD，数据不可逆。用 base64 或直接存 Buffer。

<Callout type='warn' title='当心：用 gzipSync 压缩大响应' text='内存与文件大小成正比且阻塞主线程。修正：改流式 createGzip + pipeline。' />

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 用 gzipSync 压缩大响应 | 内存与文件大小成正比且阻塞主线程 | 改流式 createGzip + pipeline |
| 忘记 Vary: Accept-Encoding | 缓存把压缩版发给不支持的客户端 | 响应头显式声明 Vary |
| 用 utf8 保存任意字节 | 非法序列被替换成 U+FFFD，数据不可逆 | 用 base64 或直接存 Buffer |


## 严格解码与流式压缩往返

「流式压缩相对 gzipSync 的核心优势是？」的正确答案是「纳入背压体系，内存有界且不阻塞主线程」：Transform 流让输入/输出按块推进，与文件总量无关。

验证往返正确性：把一段含中文与 BOM 的文本经 gzip/gunzip 后还原，断言字节完全相等；再分别用 utf8 与 latin1 处理 0xff 字节，观察是否可逆。两个实验分别覆盖流式压缩与字符集选择。

「用 gzipSync 压缩大响应」的根因：内存与文件大小成正比且阻塞主线程。改流式 createGzip + pipeline。

字符集问题的共同点是「不报错」：用 utf8 读 latin1 文件、把任意字节转成字符串、在代码 span 里误转义 HTML 实体，都会产出看似正常但内容已变的结果。无损传输任意字节用 base64/hex 或直接 Buffer。

「进阶：修复乱码文件」要验证的是：写一个函数，检测 BOM、尝试 utf8 严格解码、失败时给出明确错误而不是静默替换字符。动手时把 「用 TextDecoder fatal: true」、「剥离 BOM」 作为观察点。严格解码能把「静默数据损坏」变成「可定位的失败」。

「基础：给静态响应加协商」要验证的是：根据 Accept-Encoding 决定是否 gzip，并设置 Content-Encoding 与 Vary。动手时把 「检查请求头包含 gzip」、「图片类跳过」 作为观察点。协商与 Vary 必须成对出现，否则缓存会串味。

验证往返：含中文与 BOM 的文本经 gzip/gunzip 后断言字节相等；再分别用 utf8 与 latin1 处理 0xff 观察可逆性。

本讲的核心结论：zlib 的流接口纳入背压，gzipSync 只适合小数据；压缩要配合 Accept-Encoding 与 Vary；BOM 需在解析前剥离，utf8 严格解码可暴露乱码；任意字节用 base64/Buffer，不要用文本编码。

动手验证时，「基础：给静态响应加协商」对应的是：根据 Accept-Encoding 决定是否 gzip，并设置 Content-Encoding 与 Vary。

**在本机复现这一讲**



```bash

node examples/lessons/043-compression.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/043-compression.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：给静态响应加协商' task='根据 Accept-Encoding 决定是否 gzip，并设置 Content-Encoding 与 Vary。' :hints='["检查请求头包含 gzip","图片类跳过"]' solution='if (/\bgzip\b/.test(accept)) { res.setHeader(&#39;content-encoding&#39;,&#39;gzip&#39;); res.setHeader(&#39;vary&#39;,&#39;accept-encoding&#39;) }' explain='协商与 Vary 必须成对出现，否则缓存会串味。' />

<Exercise title='进阶：修复乱码文件' task='写一个函数，检测 BOM、尝试 utf8 严格解码、失败时给出明确错误而不是静默替换字符。' :hints='["用 TextDecoder fatal: true","剥离 BOM"]' solution='new TextDecoder(&#39;utf-8&#39;, { fatal: true }).decode(buf)' explain='严格解码能把「静默数据损坏」变成「可定位的失败」。' />

<Predict no='043-1' q='带 BOM 的 UTF-8 JSON 直接 JSON.parse 会？' :options='["成功","返回 null","自动忽略 BOM","抛语法错误"]' answer='3' output='抛语法错误' explain='BOM 的 U+FEFF 出现在 JSON 文本开头，不是合法 JSON 空白。' />

<FillBlank no='043-2' tpl='await pipeline(src, ___( ), res)' :answers='["createGzip"]' hint='把压缩作为流的一段串进管道。' explain='它同时保留背压与错误传播，是服务端压缩的标准写法。' />

<Quiz no='043-3' q='流式压缩相对 gzipSync 的核心优势是？' :options='["纳入背压体系，内存有界且不阻塞主线程","压缩率更高","不需要请求头","自动加密"]' answer='0' explain='Transform 流让输入/输出按块推进，与文件总量无关。' />

<Quiz no='043-4' q='为什么响应要加 Vary: Accept-Encoding？' :options='["提升压缩率","让缓存按客户端能力区分不同表示","防止 XSS","减少头大小"]' answer='1' explain='否则缓存可能把 gzip 内容发给不支持解压的客户端。' />


## 同步压缩只适合小片段

zlib 的流接口把压缩也纳入背压体系：输入一块、输出一块，内存与水位相关。同步 API（gzipSync）会把整个输入与输出同时放在内存里，只适合小片段。内容协商则是缓存正确性的前提：同一 URL 的压缩与未压缩版本必须被 Vary 区分。

zlib 的流接口（createGzip/createGunzip）是 Transform，可直接放进 pipeline，输入一块输出一块，内存与水位相关；同步 API（gzipSync）把整个输入与输出同时放在内存并阻塞主线程，只适合小片段。大响应压缩必须走流。

「为什么响应要加 Vary: Accept-Encoding？」的正确答案是「让缓存按客户端能力区分不同表示」：否则缓存可能把 gzip 内容发给不支持解压的客户端。

L4 最后用一个可背压的日志 ETL 管道把四个知识点收束。

把流式压缩和背压连起来：zlib 是 Transform，必须进 pipeline；gzipSync 把整个输入输出放内存并阻塞主线程，只适合小片段。

把协商和缓存连起来：Vary: Accept-Encoding 缺失时，CDN 可能把 gzip 版发给不支持解压的客户端。压缩不是只配一个 gzip on 就完事。

收束时把编码问题与第 23 讲 Buffer、第 40 讲字节序、第 94 讲 XSS 转义串起来：它们都在处理「字节如何被解释」，而错误通常不报错。

动手验证时，「进阶：修复乱码文件」对应的是：写一个函数，检测 BOM、尝试 utf8 严格解码、失败时给出明确错误而不是静默替换字符。

<KnowledgeCard title='第 043 讲 · 一页纸速记' :points='["zlib 的流接口纳入背压，gzipSync 只适合小数据","压缩要配合 Accept-Encoding 与 Vary","BOM 需在解析前剥离，utf8 严格解码可暴露乱码","任意字节用 base64/Buffer，不要用文本编码"]' :pitfalls='["用 gzipSync 压缩大响应","忘记 Vary: Accept-Encoding","用 utf8 保存任意字节"]' summary='L4 最后用一个可背压的日志 ETL 管道把四个知识点收束。' />


<CheckList id='LESSON-043' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「zlib 的流接口纳入背压，gzipSync 只适合小数据」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/043-compression.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：给静态响应加协商」：根据 Accept-Encoding 决定是否 gzip，并设置 Content-Encoding 与 Vary。","遇到「用 gzipSync 压缩大响应」时，能说出原因并给出修正：改流式 createGzip + pipeline"]' />

---

配套示例：`examples/lessons/043-compression.mjs`，运行 `node examples/lessons/043-compression.mjs` 即可复现本讲主示例。

[上一讲](/stream/http-core) · [返回课程总目录](/guide/curriculum) · [下一讲](/stream/capstone)
