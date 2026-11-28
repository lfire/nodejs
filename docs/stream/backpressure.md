---
title: 第 037 讲 highWaterMark、pipe 与背压传播
description: 能解释背压如何沿管道向上游传递；Stream、Buffer 与网络 IO · 进阶 · 约 55 分钟
---

# 第 037 讲 · highWaterMark、pipe 与背压传播

背压是流设计里最容易被跳过、也最容易在大数据量下出事的部分：生产快、消费慢时，不减速就会让缓冲区无限膨胀。这一讲把 highWaterMark、`write()` 返回值、drain 事件与 pipe 的传播链串成一条闭环。

<StageHeader stage='Stream、Buffer 与网络 IO' level='进阶' time='55 分钟' goal='能解释背压如何沿管道向上游传递' prereq='第 036 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/037-backpressure.mjs`，在仓库根目录执行 `node examples/lessons/037-backpressure.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 生产快、消费慢时谁该减速

生产快、消费慢时，不减速就会让缓冲区无限膨胀。背压就是把「速度匹配」下沉到流协议：每一段都能向上游表达自己的处理能力，无需中心调度。

为什么 `fastProducer.pipe`(slowConsumer) 不会把内存撑爆？手写循环里什么时候该停下等 drain？为什么 `read()` 返回 null 不代表数据结束？

背压把「速度匹配」从应用层下沉到流协议：每一段都能向上游表达自己的处理能力，无需中心调度。它的代价是协议必须被遵守——只要有一环忽略 `write()` 返回值继续狂写，内存就会被这一环的缓冲吃光。

**手写一次带背压的写入**

```js
import { Writable } from 'node:stream'
import { once } from 'node:events'

const slow = new Writable({
  highWaterMark: 4,
  write(chunk, _enc, cb) { setTimeout(cb, 5) },  // 模拟慢消费
})

let written = 0, waits = 0
for (let i = 0; i < 20; i++) {
  const ok = slow.write(`row-${i}\n`)
  written++
  if (!ok) { waits++; await once(slow, 'drain') }
}
slow.end()
await once(slow, 'finish')
console.log('写入行数:', written)
console.log('等待 drain 次数:', waits)
console.log('水位线:', slow.writableHighWaterMark)
```

<OutputBox title='手写一次带背压的写入 · 运行结果' output='写入行数: 20\n等待 drain 次数: 若干次（取决于写入节奏）\n水位线: 4' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## highWaterMark 是阈值不是硬上限

**水位线与写返回值**

highWaterMark 是缓冲区的目标上限（字节或对象数），不是硬上限。`Writable.write()` 在缓冲超过水位时返回 false，这是一个「请暂停生产」的信号，不是错误。收到 false 后应停止写入，等 drain 事件再继续。

highWaterMark 是触发写暂停的阈值，不是缓冲区的硬上限。`Writable.write()` 在缓冲超过水位时返回 false，这是「请暂停生产」的信号，不是错误；收到后停止写入，等 drain 事件再继续。`read()` 返回 null 只是当前无数据，要等 readable 事件。

「把 highWaterMark 当硬上限」的根因：它只是触发 false 的阈值。按信号协作，不依赖精确容量。

对象模式的 highWaterMark 按对象个数计，字节模式按字节数计，语义不同。Transform 的 readableHighWaterMark 与 writableHighWaterMark 可以分别设置，处理大小差异大的对象时应分别调，而不是共用一个默认值。

把背压和上层能力连起来：HTTP 上传、SSE、文件复制、压缩、数据库批量导出，本质都是「生产快于消费」。只要有一环忽略 `write()` 返回值，前面所有环节的流式设计都会失效，所以背压是链路级约束而不是单个 API 的技巧。

**背压关键信号**

| 信号 | 含义 | 该做什么 |
| --- | --- | --- |
| `write()` 返回 false | 缓冲超过水位 | 暂停生产，等 drain |
| drain 事件 | 缓冲已回落到可继续 | 恢复生产 |
| `read()` 返回 null | 当前暂无数据，不代表结束 | 等 readable 事件 |
| end / finish | 数据生产/消费完毕 | 收尾与关闭资源 |


## write() 返回 false 与 drain 事件

「背压关键信号」按「信号」划分：`write()` 返回 false 对应 缓冲超过水位；drain 事件 对应 缓冲已回落到可继续；`read()` 返回 null 对应 当前暂无数据，不代表结束。后面几项同样落在这套划分里：end / finish 对应 数据生产/消费完毕。最后一列「该做什么」依次是 暂停生产，等 drain；恢复生产；等 readable 事件；收尾与关闭资源。

highWaterMark 是触发写暂停的阈值而非硬上限。`Writable.write()` 在缓冲超过水位时返回 false，这是「请暂停生产」的信号；收到后停止写入，等 drain 事件再继续。pipe 内部按这个返回值对源流 pause/resume，整条链路自动按最慢一段运行。

pipe 内部监听 data，把 `dest.write()` 的返回值作为暂停/恢复依据：返回 false 就 `src.pause()`，dest 触发 drain 再 `src.resume()`。整条链路因此自动按最慢的一段速度运行，无需中心调度，内存保持有界。

「忽略 `write()` 返回值」的根因：缓冲无限增长，最终 OOM。检查返回值并 await drain。

动手验证时，「基础：把示例改成流式管道」对应的是：用 `Readable.from` 生成数据、Transform 转换、Writable 慢消费，验证整条链路内存稳定。


## pipe 如何把背压一路传回源流

pipe 把背压一路传回源流，靠的是一条逆向信号链：`Writable.write()` 返回 false，说明目标缓冲已经超过 highWaterMark；pipe 收到这个返回值就调用源流的 `pause()`，停止继续生产数据；等目标把缓冲排空并触发 drain 事件，再调用 `resume()` 恢复。于是「消费得慢」会逐级变成「生产得慢」，内存占用稳定在水位附近，而不是随数据总量增长。手写管道时最常见的错误是忽略 `write()` 的返回值，只顾着 for await 往里推，背压链就断在这一行。

<ConceptDiagram type='flow4' title='背压如何从消费端传回生产端' labels='write 假值::目标缓冲超过水位|调用 pause::源流停止生产|目标排空::触发 drain 事件|resume 恢复::按消费速度继续生产' caption='背压是一条从下游传回上游的逆向信号链；忽略 write() 的返回值，这条链就断了，内存会随数据总量而不是水位增长。' />

「`Writable.write()` 返回 false 表示？」的正确答案是「缓冲超过水位，应暂停生产」：它不是错误，是背压信号；错误通过 error 事件或回调传递。

「把 `read()` === null 当成结束」的根因：提前终止读取，丢数据。等 readable 或用 for await。

「基础：把示例改成流式管道」要验证的是：用 `Readable.from` 生成数据、Transform 转换、Writable 慢消费，验证整条链路内存稳定。动手时把 「用 pipeline 串联」、「观察 peak 内存」 作为观察点。链路里任一环遵守背压，整条管道就按最慢者速度推进。


## 忽略背压信号的内存曲线

忽略背压信号的后果可以直接量化：写一个不检查返回值的循环，持续记录 writableLength，会看到它单调上涨；加上 await `once(dest,'drain')` 后，曲线稳定在水位附近。前者就是流式处理里最常见的 OOM 根因。

关于「`read()` 返回 null 说明？」，先自己给出判断再往下看：应等待 readable 事件或改用异步迭代，end 事件才表示真正结束。

手写循环必须检查 `write()` 返回值并 await `once(dest,'drain')`，忽略它是最常见的 OOM 根因。`read()` 返回 null 只是当前无数据，要等 readable 或改用异步迭代，不能当成结束。

本讲的核心结论：highWaterMark 是触发写暂停的阈值，不是硬容量；`write()` === false 时暂停，等 drain 再恢复；pipe 通过 pause/resume 自动传播背压；忽略背压信号是流式处理里最常见的 OOM 根因。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 忽略 `write()` 返回值 | 缓冲无限增长，最终 OOM | 检查返回值并 await drain |
| 把 `read()` === null 当成结束 | 提前终止读取，丢数据 | 等 readable 或用 for await |
| 把 highWaterMark 当硬上限 | 它只是触发 false 的阈值 | 按信号协作，不依赖精确容量 |


## 手写一次带 drain 等待的写入

填空处要补的是 `once`。等待目标缓冲回落后恢复生产。once 来自 `node:events`，把事件转成一次性的 Promise，写循环里非常常用。

「进阶：制造一次无背压的 OOM 风险」要验证的是：写一个忽略 write 返回值的循环，记录可写缓冲长度变化，再改成等待 drain 对比。动手时把 「观察 writableLength」、「数据块加大更明显」 作为观察点。writableLength 会持续上涨；加 drain 等待后保持有界。

验证 drain：手写不检查返回值的循环记录 writableLength，再加 await `once(dest,'drain')` 对比曲线。

把背压和指标连起来：writableLength 持续上涨是「忽略 false」的直接证据；把它做成监控项，能在 OOM 之前发现问题。

动手验证时，「进阶：制造一次无背压的 OOM 风险」对应的是：写一个忽略 write 返回值的循环，记录可写缓冲长度变化，再改成等待 drain 对比。

<Exercise title='基础：把示例改成流式管道' task='用 Readable.from 生成数据、Transform 转换、Writable 慢消费，验证整条链路内存稳定。' :hints='["用 pipeline 串联","观察 peak 内存"]' solution='await pipeline(Readable.from(data), transform, slow)' explain='链路里任一环遵守背压，整条管道就按最慢者速度推进。' />

<Exercise title='进阶：制造一次无背压的 OOM 风险' task='写一个忽略 write 返回值的循环，记录可写缓冲长度变化，再改成等待 drain 对比。' :hints='["观察 writableLength","数据块加大更明显"]' solution='while (i &lt; 1e5) dest.write(Buffer.alloc(1024))' explain='writableLength 会持续上涨；加 drain 等待后保持有界。' />

<Predict no='037-1' q='read() 返回 null 说明？' :options='["数据已全部结束","当前缓冲区没有可用数据","发生错误","流被销毁"]' answer='1' output='当前缓冲区没有可用数据' explain='应等待 readable 事件或改用异步迭代，end 事件才表示真正结束。' />

<FillBlank no='037-2' tpl='if (!dest.write(chunk)) await ___(dest, &#39;drain&#39;)' :answers='["once"]' hint='等待目标缓冲回落后恢复生产。' explain='once 来自 node:events，把事件转成一次性的 Promise，写循环里非常常用。' />

<Quiz no='037-3' q='Writable.write() 返回 false 表示？' :options='["写入失败","流已关闭","缓冲超过水位，应暂停生产","数据类型错误"]' answer='2' explain='它不是错误，是背压信号；错误通过 error 事件或回调传递。' />

<Quiz no='037-4' q='pipe 为什么能自动限速？' :options='["内部限速定时器","丢弃多余数据","压缩数据","按目标 write() 返回值 pause/resume 源流"]' answer='3' explain='最慢的一段决定整条链路的速度。' />


## 最慢的一段决定整条管道速度

「pipe 为什么能自动限速？」的正确答案是「按目标 `write()` 返回值 pause/resume 源流」：最慢的一段决定整条链路的速度。

背压闭环成立，下一讲写自己的 Transform 并支持对象模式。

收束时把背压和 HTTP 上传、SSE、压缩、数据库导出连起来：它们都是「生产快于消费」，只要一环忽略 `write()` 返回值，整条链路的流式设计就失效。

把水位和对象模式连起来：对象模式按个数计，字节模式按字节计；Transform 两端可分别设置，处理大小差异大的对象时应分别调。

关于「水位线与写返回值」：highWaterMark 是缓冲区的目标上限（字节或对象数），不是硬上限。

<KnowledgeCard title='第 037 讲 · 一页纸速记' :points='["highWaterMark 是触发写暂停的阈值，不是硬容量","write() === false 时暂停，等 drain 再恢复","pipe 通过 pause/resume 自动传播背压","忽略背压信号是流式处理里最常见的 OOM 根因"]' :pitfalls='["忽略 write() 返回值","把 read() === null 当成结束","把 highWaterMark 当硬上限"]' summary='背压闭环成立，下一讲写自己的 Transform 并支持对象模式。' />


<CheckList id='LESSON-037' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「highWaterMark 是触发写暂停的阈值，不是硬容量」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/037-backpressure.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：把示例改成流式管道」：用 Readable.from 生成数据、Transform 转换、Writable 慢消费，验证整条链路内存稳定。","遇到「忽略 write() 返回值」时，能说出原因并给出修正：检查返回值并 await drain"]' />

---

配套示例：`examples/lessons/037-backpressure.mjs`，运行 `node examples/lessons/037-backpressure.mjs` 即可复现本讲主示例。

[上一讲](/stream/stream-model) · [返回课程总目录](/guide/curriculum) · [下一讲](/stream/transform)
