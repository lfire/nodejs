---
title: 第 039 讲 大文件处理、逐行解析与内存边界
description: 能用恒定内存处理远超内存大小的日志文件；Stream、Buffer 与网络 IO · 进阶 · 约 55 分钟
---

# 第 039 讲 · 大文件处理、逐行解析与内存边界

「文件比内存大」是服务端常态。这一讲把逐行读取、编码、写入与内存边界放到同一套实验里：用流 + 异步迭代把处理内存压到与文件总量无关，并解释 readline、StringDecoder 与 pipeline 各自负责什么。

<StageHeader stage='Stream、Buffer 与网络 IO' level='进阶' time='55 分钟' goal='能用恒定内存处理远超内存大小的日志文件' prereq='第 037 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/039-large-files.mjs`，在仓库根目录执行 `node examples/lessons/039-large-files.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 4GB 日志不能用 readFile

一个 4GB 日志要统计 ERROR 数量，readFile 显然不行；那 createReadStream 就一定安全吗？如果某一行有 200MB 呢？如果编码是多字节中文呢？

「大文件处理选型」按「方案」划分：readFile + split 对应 与文件大小成正比；createReadStream + readline 对应 单行长度 + 缓冲；pipeline + Transform 对应 水位线 + 单块。后面几项同样落在这套划分里：按字节随机访问 对应 固定。最后一列「适用」依次是 小文件；逐行日志；转换/压缩/脱敏；有索引的二进制格式。

readline 的 crlfDelay: Infinity 能正确处理 CRLF 跨 chunk；StringDecoder 处理多字节字符被切断。统计用累加器而不是结果数组，转换逐块输出，写入遵守背压，峰值内存就只与单行长度和水位线有关。

填空处要补的是 `crlfDelay`。避免 CRLF 被拆到两个 chunk 时误判成两个换行。readline 会暂存末尾的 \r，等下一块确认是否是 \r\n。

**流式统计一个大文件**

```js
import { createReadStream, createWriteStream } from 'node:fs'
import { createInterface } from 'node:readline'
import { Transform } from 'node:stream'
import { pipeline } from 'node:stream/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { writeFile } from 'node:fs/promises'

const src = join(tmpdir(), 'big-lines-demo.log')
await writeFile(src, Array.from({ length: 5000 }, (_, i) =>
  `${i % 7 === 0 ? 'ERROR' : 'INFO'} line ${i}`).join('\n'))

const rl = createInterface({ input: createReadStream(src), crlfDelay: Infinity })
let errors = 0, total = 0
for await (const line of rl) {
  total++
  if (line.startsWith('ERROR')) errors++
}
console.log('总行数:', total, 'ERROR:', errors)
console.log('峰值内存只与单行长度相关，不随总行数增长')

const out = join(tmpdir(), 'big-lines-summary.txt')
await pipeline(
  createReadStream(src),
  new Transform({ transform(c, _e, cb) { cb(null, String(c).toUpperCase()) } }),
  createWriteStream(out),
)
console.log('转换写出完成')
```

<OutputBox title='流式统计一个大文件 · 运行结果' output='总行数: 5000 ERROR: 715\n峰值内存只与单行长度相关，不随总行数增长\n转换写出完成' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 恒定内存的三个条件

「文件比内存大」是服务端常态。恒定内存不是靠更大的机器，而是靠三个条件同时成立：流式读取、按记录边界解析、背压感知写出。缺一个都会退化成全量载入。

恒定内存的三个条件是流式读取、按记录边界解析、背压感知写出。缺一个都会退化成全量载入：readFile 把整个文件读进 Buffer，`split('\n')` 再复制一份数组，统计结果攒数组，写出时一次性 writeFile——每一步都在放大内存。

Node 的流把「读取」变成拉取模型，readline 再把字节流还原成记录流。内存有界的前提是任何一层都不做全量聚合：统计用累加器而不是数组，转换逐块输出，写入遵守背压。一旦某层 collect 成数组，前面的努力就全部作废。

「用 readFile 再 split」的根因：整文件进内存且再复制一份数组。改流式逐行处理。

关于「示例中 total 与 errors 的数量关系是？」，先自己给出判断再往下看：每 7 行有一条 ERROR，从 0 开始计数。

动手验证时，「基础：统计内存占用」对应的是：对 10 行与 10 万行的文件分别跑示例，打印 `process.memoryUsage()`.rss 峰值并对比。

**大文件处理选型**

| 方案 | 峰值内存 | 适用 |
| --- | --- | --- |
| readFile + split | 与文件大小成正比 | 小文件 |
| createReadStream + readline | 单行长度 + 缓冲 | 逐行日志 |
| pipeline + Transform | 水位线 + 单块 | 转换/压缩/脱敏 |
| 按字节随机访问 | 固定 | 有索引的二进制格式 |


### 按记录拉取而非整体 Buffer


读取用流而不是整体 Buffer；解析按记录边界而不是按 chunk；写出用背压感知的 pipeline 而不是攒数组。三者都满足时，峰值内存主要取决于「单条记录长度 + 水位线缓冲」，与文件总量无关。


### 编码与异常长的行


readline 的 crlfDelay: Infinity 能正确处理 CRLF 跨 chunk；StringDecoder 处理多字节字符被切断的问题。极端长行是内存上限的真实威胁，生产里要设单行长度上限并单独记录，而不是无限拼接。


## crlfDelay 与 StringDecoder 各补哪一半

readline 的 crlfDelay: Infinity 解决 CRLF 跨 chunk：末尾的 \r 会暂存，等下一块确认是否是 \r\n，避免多算一个空行。StringDecoder 解决另一类边界——多字节 utf8 字符被切断。两者处理的是不同层面的「半个单位」，不能互相替代。

「crlfDelay: Infinity 解决什么？」的正确答案是「CRLF 跨 chunk 被拆开导致多算一行」：它让 \r\n 即使分在两个 chunk 里也被识别为一个换行。

「统计结果攒数组最后再算」的根因：结果与输入同量级。用累加器边读边算。

把编码边界连起来：crlfDelay 处理 CRLF 跨 chunk，StringDecoder 处理多字节字符被切断，单行上限处理「记录本身过大」。三者是不同层面的边界。

收束时把这一讲与第 47 讲内存、第 109 讲资源边界串起来：流式设计让峰值内存可控，但仍要知道堆外内存与 fd 上限在哪里。


## 超长行才是真实内存上限

超长行是真实威胁：一次 readline 遇到 200MB 的单行，内存照样会被打满。生产级解析器要设单行长度上限、超限截断并计入 overflow 统计，而不是无限拼接。上限把最坏情况变成可预期的常量。

「忽略超长行」的根因：单行可能吃掉全部内存。设上限、截断并单独记录。

验证超长行：注入 200MB 单行，观察上限是否拦住、是否计入 overflow 且不拖垮进程。

本讲的核心结论：恒定内存 = 流式读 + 按记录解析 + 背压写 + 不全量聚合；readline 的 crlfDelay 处理跨 chunk 换行，StringDecoder 处理多字节；超长行是真实内存风险，要设上限并单独统计；任何一层 collect 成数组都会让前功尽弃。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 用 readFile 再 split | 整文件进内存且再复制一份数组 | 改流式逐行处理 |
| 统计结果攒数组最后再算 | 结果与输入同量级 | 用累加器边读边算 |
| 忽略超长行 | 单行可能吃掉全部内存 | 设上限、截断并单独记录 |


## 采样 rss 验证与总量无关

「流式处理的峰值内存主要取决于？」的正确答案是「单条记录长度与水位缓冲」：只要不做全量聚合，内存与文件总量无关。

验证内存有界可以采样 `process.memoryUsage()`.rss：对 10 行与 10 万行文件跑同一脚本，两条曲线应处于同一量级；再人为加入一行超长数据，观察上限是否把它拦住。数字比原则更有说服力。

「基础：统计内存占用」要验证的是：对 10 行与 10 万行的文件分别跑示例，打印 `process.memoryUsage()`.rss 峰值并对比。动手时把 「在循环里采样」、「注意 GC 时机」 作为观察点。两者应处于同一量级，证明内存与总量无关。

「进阶：加单行长度上限」要验证的是：给逐行处理加 1MB 上限，超长行截断并计入 overflow 统计，说明为什么不能无限拼接。动手时把 「记录当前行长度」、「超限后丢弃剩余片段」 作为观察点。上限把最坏情况变成可预期的常量，是生产级解析器的必要防线。

**在本机复现这一讲**



```bash

node examples/lessons/039-large-files.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/039-large-files.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<CheckList id='L039' title='第 039 讲 · 落地自检' :items='["验证「用 readFile 再 split」不会复现：改流式逐行处理","验证「统计结果攒数组最后再算」不会复现：用累加器边读边算","完成练习「基础：统计内存占用」"]' />

<Exercise title='基础：统计内存占用' task='对 10 行与 10 万行的文件分别跑示例，打印 process.memoryUsage().rss 峰值并对比。' :hints='["在循环里采样","注意 GC 时机"]' solution='console.log(Math.round(process.memoryUsage().rss / 1e6) + &#39;MB&#39;)' explain='两者应处于同一量级，证明内存与总量无关。' />

<Exercise title='进阶：加单行长度上限' task='给逐行处理加 1MB 上限，超长行截断并计入 overflow 统计，说明为什么不能无限拼接。' :hints='["记录当前行长度","超限后丢弃剩余片段"]' solution='if (line.length &gt; 1e6) { overflow++; continue }' explain='上限把最坏情况变成可预期的常量，是生产级解析器的必要防线。' />

<Predict no='039-1' q='示例中 total 与 errors 的数量关系是？' :options='["errors 恒为 total/7","随机","二者相等","大约 total/7 向上取整"]' answer='3' output='大约 total/7 向上取整' explain='每 7 行有一条 ERROR，从 0 开始计数。' />

<FillBlank no='039-2' tpl='const rl = createInterface({ input: createReadStream(p), ___: Infinity })' :answers='["crlfDelay"]' hint='避免 CRLF 被拆到两个 chunk 时误判成两个换行。' explain='readline 会暂存末尾的 \r，等下一块确认是否是 \r\n。' />

<Quiz no='039-3' q='流式处理的峰值内存主要取决于？' :options='["单条记录长度与水位缓冲","文件总大小","磁盘剩余空间","CPU 核数"]' answer='0' explain='只要不做全量聚合，内存与文件总量无关。' />

<Quiz no='039-4' q='crlfDelay: Infinity 解决什么？' :options='["压缩率","CRLF 跨 chunk 被拆开导致多算一行","编码问题","背压"]' answer='1' explain='它让 \r\n 即使分在两个 chunk 里也被识别为一个换行。' />


## 任何一层 collect 成数组都会前功尽弃

统计用累加器而不是结果数组，转换逐块输出，写入遵守背压。任何一层 collect 成数组（包括把结果 push 进一个「待会一起写」的列表），都会让前面的流式努力作废。

超长行是真实威胁，生产级解析器要设单行长度上限并单独计数。任何一层偷偷 collect 成数组都会让前面的努力作废。用 rss 采样对比 10 行与 10 万行文件，是验证内存有界最直接的实验。

把内存有界和验证连起来：10 行与 10 万行文件的 rss 峰值应处于同一量级；若随行数增长，说明某一层做了全量聚合。

动手验证时，「进阶：加单行长度上限」对应的是：给逐行处理加 1MB 上限，超长行截断并计入 overflow 统计，说明为什么不能无限拼接。

<KnowledgeCard title='第 039 讲 · 一页纸速记' :points='["恒定内存 = 流式读 + 按记录解析 + 背压写 + 不全量聚合","readline 的 crlfDelay 处理跨 chunk 换行，StringDecoder 处理多字节","超长行是真实内存风险，要设上限并单独统计","任何一层 collect 成数组都会让前功尽弃"]' :pitfalls='["用 readFile 再 split","统计结果攒数组最后再算","忽略超长行"]' summary='文件层讲完，下一讲下到字节边界：TCP 粘包与协议帧设计。' />


<CheckList id='LESSON-039' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「恒定内存 = 流式读 + 按记录解析 + 背压写 + 不全量聚合」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/039-large-files.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：统计内存占用」：对 10 行与 10 万行的文件分别跑示例，打印 process.memoryUsage().rss 峰值并对比。","遇到「用 readFile 再 split」时，能说出原因并给出修正：改流式逐行处理"]' />

---

配套示例：`examples/lessons/039-large-files.mjs`，运行 `node examples/lessons/039-large-files.mjs` 即可复现本讲主示例。

[上一讲](/stream/transform) · [返回课程总目录](/guide/curriculum) · [下一讲](/stream/net-tcp)
