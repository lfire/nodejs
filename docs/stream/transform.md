---
title: 第 038 讲 自定义 Transform 与对象模式
description: 能实现可复用的转换流并支持对象模式；Stream、Buffer 与网络 IO · 进阶 · 约 50 分钟
---

# 第 038 讲 · 自定义 Transform 与对象模式

业务里真正有价值的流，往往是自己写的那一段：逐行解析、字段脱敏、格式转换、聚合窗口。Transform 把「读进来 → 改一下 → 写出去」标准化，对象模式还让流能直接传对象而不必编码成字节。

<StageHeader stage='Stream、Buffer 与网络 IO' level='进阶' time='50 分钟' goal='能实现可复用的转换流并支持对象模式' prereq='第 036 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/038-transform.mjs`，在仓库根目录执行 `node examples/lessons/038-transform.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## chunk 边界不等于业务记录边界

业务里真正有价值的流往往是你自己写的 Transform：逐行解析、字段脱敏、格式转换、聚合窗口。它把「读进来、改一下、写出去」标准化，难点全在跨 chunk 的状态。

日志行是不定长的，为什么不能简单按 chunk 切？对象模式下 highWaterMark 的单位是什么？为什么 _transform 里必须调用 callback 且只能调一次？

流的 chunk 边界由生产者决定，与业务记录边界（行、帧、JSON 对象）没有对应关系。因此任何「按记录解析」的 Transform 都必须自己维护跨 chunk 的残留状态，这也是 _flush 存在的意义——否则最后一条不带分隔符的记录会被静默丢掉。

**一个逐行解析 + 过滤的 Transform**

```js
import { Transform, Readable } from 'node:stream'
import { pipeline } from 'node:stream/promises'

class LineFilter extends Transform {
  constructor(keyword) {
    super({ readableObjectMode: true })
    this.keyword = keyword
    this.rest = ''
  }
  _transform(chunk, _enc, cb) {
    this.rest += String(chunk)
    const lines = this.rest.split('\n')
    this.rest = lines.pop()          // 保留最后一段不完整的行
    for (const line of lines) {
      if (line.includes(this.keyword)) this.push({ line, length: line.length })
    }
    cb()
  }
  _flush(cb) {
    if (this.rest.includes(this.keyword)) this.push({ line: this.rest, length: this.rest.length })
    cb()
  }
}

const src = Readable.from(['INFO ok\nERROR ', 'disk full\nWARN low\nERROR end'])
const out = []
await pipeline(
  src,
  new LineFilter('ERROR'),
  async function* (iterable) { for await (const x of iterable) out.push(x) },
)
console.log(JSON.stringify(out))
```

<OutputBox title='一个逐行解析 + 过滤的 Transform · 运行结果' output='[{&quot;line&quot;:&quot;ERROR disk full&quot;,&quot;length&quot;:15},{&quot;line&quot;:&quot;ERROR end&quot;,&quot;length&quot;:9}]' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## _transform 的三个动作

「Transform 契约」按「钩子」划分：_transform 对应 每收到一段数据；_flush 对应 输入结束前；_destroy 对应 销毁时。后面几项同样落在这套划分里：`callback(err)` 对应 任意时刻出错。最后一列「必须做」依次是 push 结果并调用 cb 一次；输出残留缓冲；释放外部资源；让 pipeline 统一销毁链路。

`_transform(chunk, enc, cb)` 用 `this.push` 输出零个或多个结果，最后必须调用 cb；`cb(err)` 表示失败。`_flush(cb)` 在输入结束前调用，用来输出残留缓冲区。对象模式下 chunk 是任意 JS 对象，highWaterMark 按对象个数计。

「_transform 忘记调 callback」的根因：流永久挂起。所有分支都要走到 cb。

动手验证时，「基础：写字段脱敏 Transform」对应的是：接收对象流，把 phone 字段中间四位替换成 ****，保持对象模式输出。

**Transform 契约**

| 钩子 | 何时调用 | 必须做 |
| --- | --- | --- |
| _transform | 每收到一段数据 | push 结果并调用 cb 一次 |
| _flush | 输入结束前 | 输出残留缓冲 |
| _destroy | 销毁时 | 释放外部资源 |
| `callback(err)` | 任意时刻出错 | 让 pipeline 统一销毁链路 |


## push 输出与 callback 收尾

填空处要补的是 `push`。把残留数据输出到下游。`push(null)` 表示结束，但 Transform 的结束由框架处理，这里只需 push 普通值。

**_transform 与 _flush**

`_transform(chunk, enc, cb)` 收到一段数据，用 `this.push`(...) 输出零个或多个结果，最后调用 `cb()` 表示这段处理完；`cb(err)` 表示失败。`_flush(cb)` 在流结束前调用，用来输出残留缓冲区（如最后一行没换行的数据）。

「_flush 的典型用途是？」的正确答案是「输出最后一段不带分隔符的残留数据」：它是保证不丢最后一条记录的关键钩子。

动手验证时，「进阶：实现滑动窗口聚合」对应的是：写一个 Transform，按每 100 条记录输出一次统计（数量、平均值），并在 _flush 里输出不足 100 的尾批。


## 对象模式与状态


设置 readableObjectMode / writableObjectMode 为 true 后，chunk 是任意 JS 对象，highWaterMark 按对象个数计。跨 chunk 的状态（半行、半帧、累计计数）要放在实例字段上，而不是闭包局部变量里随用随丢。

常见错有三类：_transform 忘记 cb 会让流永久挂起；同一段 push 多次却没控制下游背压会造成缓冲膨胀；对象模式与字节模式混用会让下游收到非预期类型。三者都不会立刻报错，排查时只能从「流不动了」倒推。

「对象模式混用字节与对象」的根因：下游收到非预期类型。明确设置两端 ObjectMode。

验证状态：喂入跨 chunk 的半行，观察 rest 是否保留；再在 _transform 里故意不调 cb，确认流挂住而不是报错。

关于「_transform 与 _flush」：`_transform(chunk, enc, cb)` 收到一段数据，用 `this.push`(...) 输出零个或多个结果，最后调用 `cb()` 表示这段处理完；`cb(err)` 表示失败。


## 对象模式按对象个数计水位

「对象模式下 highWaterMark 按什么计？」的正确答案是「对象个数」：对象模式下缓冲区按对象数量衡量，与字节模式语义不同。

关于「示例中「ERROR 」跨了两个 chunk，最终会被合并成？」，先自己给出判断再往下看：rest 保留了前半段，与下一 chunk 拼接后才按换行切分。

本讲的核心结论：_transform 处理一段、`this.push` 输出、`cb()` 收尾，三者缺一不可；跨 chunk 的残留状态放实例字段，_flush 里输出；对象模式按对象个数衡量水位；chunk 边界不等于业务记录边界，所有解析器都要自己对齐。


## 逐行解析器必须跨 chunk 保留 rest

chunk 边界由生产者决定，与业务记录边界没有对应关系。逐行解析器必须把不完整的尾段放在实例字段 rest 上，_flush 里再输出；否则最后一条无分隔符的记录会被静默丢掉。有状态转换器的正确性主要在收尾，而不是中间过程。

「按 chunk 直接 split 丢数据」的根因：记录跨 chunk 被切断。实例上保留 rest，_flush 里收尾。

收束时把这一讲和第 44 讲 ETL 连起来：Lines 就是「成帧 + _flush」的具体实例，Aggregator 是「实例状态 + _flush 输出尾批」。理解通用契约后，具体管道只是填空。

关于「对象模式与状态」：设置 readableObjectMode / writableObjectMode 为 true 后，chunk 是任意 JS 对象，highWaterMark 按对象个数计。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 按 chunk 直接 split 丢数据 | 记录跨 chunk 被切断 | 实例上保留 rest，_flush 里收尾 |
| _transform 忘记调 callback | 流永久挂起 | 所有分支都要走到 cb |
| 对象模式混用字节与对象 | 下游收到非预期类型 | 明确设置两端 ObjectMode |


## 写字段脱敏与滑动窗口聚合

把 Transform 用到工程里：字段脱敏（对象模式）、逐行解析（rest + _flush）、滑动窗口聚合（实例累加器 + _flush 输出尾批）。三种形态覆盖了大多数自定义流需求，也说明为什么说 Transform 是流里最有价值的一类。

「基础：写字段脱敏 Transform」要验证的是：接收对象流，把 phone 字段中间四位替换成 ****，保持对象模式输出。动手时把 「设置 writableObjectMode」、「不要修改原对象」 作为观察点。对象模式下直接处理 JS 值，避免 JSON 编解码开销。

把对象模式和业务连起来：字段脱敏、窗口聚合、格式转换三类需求都适合 Transform，且能保持内存与数据总量无关。

<Exercise title='基础：写字段脱敏 Transform' task='接收对象流，把 phone 字段中间四位替换成 ****，保持对象模式输出。' :hints='["设置 writableObjectMode","不要修改原对象"]' solution='_transform(obj, _, cb) { this.push({ ...obj, phone: mask(obj.phone) }); cb() }' explain='对象模式下直接处理 JS 值，避免 JSON 编解码开销。' />

<Exercise title='进阶：实现滑动窗口聚合' task='写一个 Transform，按每 100 条记录输出一次统计（数量、平均值），并在 _flush 里输出不足 100 的尾批。' :hints='["实例上保存累加器","尾批处理不能漏"]' solution='_flush(cb) { if (this.count) this.push(this.summary()); cb() }' explain='有状态转换器的正确性主要在收尾，而不是中间过程。' />

<Predict no='038-1' q='示例中「ERROR 」跨了两个 chunk，最终会被合并成？' :options='["ERROR disk full","丢掉","ERROR 与 disk full 两条","报错"]' answer='0' output='ERROR disk full' explain='rest 保留了前半段，与下一 chunk 拼接后才按换行切分。' />

<FillBlank no='038-2' tpl='_flush(cb) {\n  if (this.rest) this.___(this.rest)\n  cb()\n}' :answers='["push"]' hint='把残留数据输出到下游。' explain='push(null) 表示结束，但 Transform 的结束由框架处理，这里只需 push 普通值。' />

<Quiz no='038-3' q='_flush 的典型用途是？' :options='["初始化状态","输出最后一段不带分隔符的残留数据","关闭文件","重置水位线"]' answer='1' explain='它是保证不丢最后一条记录的关键钩子。' />

<Quiz no='038-4' q='对象模式下 highWaterMark 按什么计？' :options='["字节数","字符数","对象个数","行数"]' answer='2' explain='对象模式下缓冲区按对象数量衡量，与字节模式语义不同。' />


## 有状态转换器的正确性主要在收尾

「进阶：实现滑动窗口聚合」要验证的是：写一个 Transform，按每 100 条记录输出一次统计（数量、平均值），并在 _flush 里输出不足 100 的尾批。动手时把 「实例上保存累加器」、「尾批处理不能漏」 作为观察点。有状态转换器的正确性主要在收尾，而不是中间过程。

自定义转换器就绪，下一讲把它用在真正的大文件上：恒定内存处理。

把 _flush 和正确性连起来：最后一条无分隔符的记录全靠 _flush 输出，漏掉它会静默丢数据。给解析器补一个「不带尾换行」的用例。

<KnowledgeCard title='第 038 讲 · 一页纸速记' :points='["_transform 处理一段、this.push 输出、cb() 收尾，三者缺一不可","跨 chunk 的残留状态放实例字段，_flush 里输出","对象模式按对象个数衡量水位","chunk 边界不等于业务记录边界，所有解析器都要自己对齐"]' :pitfalls='["按 chunk 直接 split 丢数据","_transform 忘记调 callback","对象模式混用字节与对象"]' summary='自定义转换器就绪，下一讲把它用在真正的大文件上：恒定内存处理。' />


<CheckList id='LESSON-038' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「_transform 处理一段、this.push 输出、cb() 收尾，三者缺一不可」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/038-transform.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：写字段脱敏 Transform」：接收对象流，把 phone 字段中间四位替换成 ****，保持对象模式输出。","遇到「按 chunk 直接 split 丢数据」时，能说出原因并给出修正：实例上保留 rest，_flush 里收尾"]' />

---

配套示例：`examples/lessons/038-transform.mjs`，运行 `node examples/lessons/038-transform.mjs` 即可复现本讲主示例。

[上一讲](/stream/backpressure) · [返回课程总目录](/guide/curriculum) · [下一讲](/stream/large-files)
