---
title: 第 057 讲 SharedArrayBuffer、Atomics 与数据竞争
description: 能用 Atomics 实现无锁计数并说明内存序；多进程、线程与并发 · 高阶 · 约 50 分钟
---

# 第 057 讲 · SharedArrayBuffer、Atomics 与数据竞争

SharedArrayBuffer 让多条线程看到同一块内存，性能很好，但也把数据竞争带进了 JS。这一讲用 Atomics 写出正确的并发计数，并说明内存序、锁与「为什么普通 ++ 不安全」。

<StageHeader stage='多进程、线程与并发' level='高阶' time='50 分钟' goal='能用 Atomics 实现无锁计数并说明内存序' prereq='第 056 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/057-shared-memory.mjs`，在仓库根目录执行 `node examples/lessons/057-shared-memory.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 普通 ++ 在共享内存上会丢更新

SharedArrayBuffer 让线程看到同一块内存，也把数据竞争带进 JS。普通 ++ 是读改写三步，交错执行会丢失更新。

四个 worker 各对同一个计数器加一百万次，结果会等于四百万吗？为什么需要 `Atomics.add` 而不是 ++？`Atomics.wait` 又适合什么场景？

**共享内存与竞争**

SAB 是可在 worker 间共享的线性内存视图，TypedArray 在上面读写。普通 ++ 是「读-改-写」三步，多个线程交错执行会丢失更新；Atomics 提供不可分割的读改写操作与内存序保证。

填空处要补的是 `Atomics`。对共享内存做不可分割的加法。它同时提供可见性保证，是跨线程计数的标准写法。

**对比普通累加与 Atomics 原子累加**

```js
import { Worker, isMainThread, workerData } from 'node:worker_threads'

if (isMainThread) {
  const N = 4, LOOP = 20000
  const sab = new SharedArrayBuffer(4)
  const view = new Int32Array(sab)
  const workers = Array.from({ length: N }, () => new Worker(new URL(import.meta.url), {
    workerData: { sab, loop: LOOP },
  }))
  await Promise.all(workers.map(w => new Promise((res, rej) => {
    w.on('exit', res)
    w.on('error', rej)
  })))
  console.log('原子累加结果:', Atomics.load(view, 0), '期望:', N * LOOP)

  const plain = new Int32Array(new SharedArrayBuffer(4))
  for (let i = 0; i < N * LOOP; i++) plain[0]++   // 单线程对照
  console.log('单线程普通累加:', plain[0])
  console.log('多线程普通累加会丢失更新，故这里用 Atomics 保证正确')
} else {
  const { sab, loop } = workerData
  const v = new Int32Array(sab)
  for (let i = 0; i < loop; i++) Atomics.add(v, 0, 1)
}
```

<OutputBox title='对比普通累加与 Atomics 原子累加 · 运行结果' output='原子累加结果: 80000 期望: 80000\n单线程普通累加: 80000\n多线程普通累加会丢失更新，故这里用 Atomics 保证正确' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 读-改-写三步被线程交错

普通 ++ 是读-改-写三步，多线程交错会丢失更新：两个线程都读到同一个旧值再各自写回，结果只加了一次。`Atomics.add` 把这三步合成不可分割的操作，Atomics.load/store 保证可见性，`Atomics.compareExchange` 提供 CAS。

`Atomics.add` 等提供不可分割的读改写与顺序一致的内存序；load/store 管可见性，compareExchange 做 CAS，wait/notify 做阻塞等待（主线程不允许 wait）。原子操作有额外成本且阻止部分优化。

「为什么跨线程 v[0]++ 不安全？」的正确答案是「读-改-写三步可能被其它线程交错」：交错执行会让两次更新基于同一个旧值。

「用普通 ++ 做跨线程计数」的根因：读改写交错导致丢失更新。用 `Atomics.add`。

动手验证时，「基础：验证丢失更新」对应的是：用普通 ++ 让 4 个 worker 各加 20000 次，重复跑几次记录结果分布。

**Atomics 常用操作**

| 操作 | 用途 | 备注 |
| --- | --- | --- |
| add / sub | 原子增减 | 计数器、序号分配 |
| load / store | 保证可见性的读写 | 配合内存序 |
| compareExchange | CAS 无锁更新 | 实现自旋锁/状态机 |
| wait / notify | 阻塞等待与唤醒 | 主线程不能 wait |


## 原子性与可见性不是一回事

原子性与可见性不是一回事：原子性保证操作不被打断，内存序保证其它线程何时看到改动。JS 的 Atomics 提供顺序一致的语义，代价是阻止部分编译器优化；因此只适合计数器、标志位、无锁结构这类小数据同步。

验证原子性可以跑一个对照实验：四个 worker 各对共享计数器加 20000 次，分别用 v[0]++ 与 `Atomics.add`，重复几次看结果分布。前者通常小于期望值，后者恒定等于期望值，差异就是数据竞争的直接证据。

SharedArrayBuffer 的安全边界也值得记：浏览器里需要跨源隔离（COOP/COEP）才可用，Node 里没有这个限制。Spectre 之后共享内存的能力被收紧，说明「能共享」本身就是一个需要显式授权的能力。

把原子性与可见性分开记：`Atomics.add` 保证操作不可分割，load/store 保证其它线程何时看到改动。

共享内存适合计数器、标志位这类高频小数据同步，复杂对象仍用消息传递。主线程不能 wait，忙等会吃满 CPU，长临界区应改用 wait/notify。


## Atomics 的四个常用原语

「Atomics 常用操作」按「操作」划分：add / sub 对应 原子增减；load / store 对应 保证可见性的读写；compareExchange 对应 CAS 无锁更新。后面几项同样落在这套划分里：wait / notify 对应 阻塞等待与唤醒。最后一列「备注」依次是 计数器、序号分配；配合内存序；实现自旋锁/状态机；主线程不能 wait。

「`Atomics.compareExchange` 的典型用途是？」的正确答案是「CAS 实现无锁状态更新」：比较并交换是构建自旋锁与状态机的原子原语。

关于「四个 worker 各用 `Atomics.add` 加 20000 次，结果是？」，先自己给出判断再往下看：原子操作保证每次加一都不可丢失，结果与线程调度无关。

验证对照：四个 worker 各加 20000 次，分别用普通 ++ 与 `Atomics.add`，重复几轮观察结果分布。

动手验证时，「进阶：用 CAS 实现自旋锁」对应的是：用 compareExchange 保护一段临界区，统计等待次数并说明忙等的代价。


## 主线程不能 wait，忙等会吃满 CPU

**同步原语与代价**

Atomics.add/sub/compareExchange 做原子运算，Atomics.load/store 保证可见性，Atomics.wait/notify 可做阻塞等待（主线程不可 wait）。原子操作有额外成本，且忙等会吃满 CPU，通常只在计数器、标志位、无锁结构里使用。

Atomics.wait/notify 可做阻塞等待，但主线程不允许 wait（会卡住事件循环）。忙等自旋会吃满 CPU，临界区较长的场景应改用 wait/notify 或退回消息传递。

「在主线程 `Atomics.wait`」的根因：主线程不允许阻塞等待。只在 worker 里 wait。

关于「共享内存与竞争」：SAB 是可在 worker 间共享的线性内存视图，TypedArray 在上面读写。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 用普通 ++ 做跨线程计数 | 读改写交错导致丢失更新 | 用 `Atomics.add` |
| 在主线程 `Atomics.wait` | 主线程不允许阻塞等待 | 只在 worker 里 wait |
| 把复杂对象序列化进 SAB | 需要自己管布局与生命周期 | 复杂数据仍用 postMessage |


## 用 compareExchange 写一把自旋锁

「把复杂对象序列化进 SAB」的根因：需要自己管布局与生命周期。复杂数据仍用 postMessage。

「进阶：用 CAS 实现自旋锁」要验证的是：用 compareExchange 保护一段临界区，统计等待次数并说明忙等的代价。动手时把 「状态 0 空闲 1 占用」、「用 `Atomics.wait` 避免忙等」 作为观察点。自旋锁适合临界区极短的场景，长临界区应改用 wait/notify。

「基础：验证丢失更新」要验证的是：用普通 ++ 让 4 个 worker 各加 20000 次，重复跑几次记录结果分布。动手时把 「结果通常小于期望」、「多跑几轮观察波动」 作为观察点。与原子版对比，能直观看到竞争带来的正确性损失。

关于「同步原语与代价」：Atomics.add/sub/compareExchange 做原子运算，Atomics.load/store 保证可见性，Atomics.wait/notify 可做阻塞等待（主线程不可 wait）。

<Exercise title='基础：验证丢失更新' task='用普通 ++ 让 4 个 worker 各加 20000 次，重复跑几次记录结果分布。' :hints='["结果通常小于期望","多跑几轮观察波动"]' solution='new Worker(file, { workerData: { sab, loop } })' explain='与原子版对比，能直观看到竞争带来的正确性损失。' />

<Exercise title='进阶：用 CAS 实现自旋锁' task='用 compareExchange 保护一段临界区，统计等待次数并说明忙等的代价。' :hints='["状态 0 空闲 1 占用","用 Atomics.wait 避免忙等"]' solution='while (Atomics.compareExchange(lock, 0, 0, 1) !== 0) {}' explain='自旋锁适合临界区极短的场景，长临界区应改用 wait/notify。' />

<Predict no='057-1' q='四个 worker 各用 Atomics.add 加 20000 次，结果是？' :options='["一定小于 80000","恰好 80000","随机","取决于 CPU 核数"]' answer='1' output='恰好 80000' explain='原子操作保证每次加一都不可丢失，结果与线程调度无关。' />

<FillBlank no='057-2' tpl='const v = new Int32Array(sab)\n___.add(v, 0, 1)' :answers='["Atomics"]' hint='对共享内存做不可分割的加法。' explain='它同时提供可见性保证，是跨线程计数的标准写法。' />

<Quiz no='057-3' q='Atomics.compareExchange 的典型用途是？' :options='["格式化字符串","压缩数据","CAS 实现无锁状态更新","创建 worker"]' answer='2' explain='比较并交换是构建自旋锁与状态机的原子原语。' />

<Quiz no='057-4' q='为什么跨线程 v[0]++ 不安全？' :options='["TypedArray 不支持","V8 禁止","内存不够","读-改-写三步可能被其它线程交错"]' answer='3' explain='交错执行会让两次更新基于同一个旧值。' />


## 共享内存适合小数据同步，不替代消息

原子性解决「操作不可分割」，可见性解决「改动何时被别的线程看到」，两者不是一回事。Atomics 在 JS 里提供顺序一致的内存序，代价是阻止部分优化；因此共享内存适合高频小数据同步，而不是替代消息队列传递复杂对象。

本讲的核心结论：SAB 让线程共享同一块内存，也引入数据竞争；普通 ++ 会丢失更新，`Atomics.add` 保证原子性；load/store 管可见性，compareExchange 管 CAS，wait/notify 管阻塞；共享内存适合小数据同步，复杂对象仍用消息传递。

收束时把共享内存与第 56 讲 worker 通信、第 89 讲分布式锁连起来：进程内用 Atomics，跨进程用 Redis 锁。

把 wait 与忙等连起来：主线程不能 wait，长临界区应改用 wait/notify 或退回消息传递。

<KnowledgeCard title='第 057 讲 · 一页纸速记' :points='["SAB 让线程共享同一块内存，也引入数据竞争","普通 ++ 会丢失更新，Atomics.add 保证原子性","load/store 管可见性，compareExchange 管 CAS，wait/notify 管阻塞","共享内存适合小数据同步，复杂对象仍用消息传递"]' :pitfalls='["用普通 ++ 做跨线程计数","在主线程 Atomics.wait","把复杂对象序列化进 SAB"]' summary='共享内存讲完，下一讲把进程间通信做成有请求应答关联的协议。' />


<CheckList id='LESSON-057' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「SAB 让线程共享同一块内存，也引入数据竞争」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/057-shared-memory.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：验证丢失更新」：用普通 ++ 让 4 个 worker 各加 20000 次，重复跑几次记录结果分布。","遇到「用普通 ++ 做跨线程计数」时，能说出原因并给出修正：用 Atomics.add"]' />

---

配套示例：`examples/lessons/057-shared-memory.mjs`，运行 `node examples/lessons/057-shared-memory.mjs` 即可复现本讲主示例。

[上一讲](/concurrency/worker-threads) · [返回课程总目录](/guide/curriculum) · [下一讲](/concurrency/ipc)
