---
title: 第 061 讲 阶段综合：多进程任务调度器
description: 能把 CPU 密集任务分发到进程池并稳定回收；多进程、线程与并发 · 资深 · 约 65 分钟
---

# 第 061 讲 · 阶段综合：多进程任务调度器

把 cluster/worker/IPC/守护/优雅退出拼成一个多进程任务调度器：主进程接任务、分发到 worker 池、汇总结果，并支持受限重启与平滑关闭。这是 L6 的验收点，也是后面部署阶段的前置。

<StageHeader stage='多进程、线程与并发' level='资深' time='65 分钟' goal='能把 CPU 密集任务分发到进程池并稳定回收' prereq='第 056 讲；需综合本阶段全部讲次' />

**动手前先看这里**

- **示例**：`examples/lessons/061-capstone.mjs`，在仓库根目录执行 `node examples/lessons/061-capstone.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 65 分钟，建议 20 分钟读讲义、32 分钟跑与改示例、13 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 任务分发给谁、结果怎么回传

任务分发给谁、结果怎么回传、worker 崩了任务怎么办、主进程收到 SIGTERM 时如何保证不丢任务？这些问题必须一起解决。

把队列、worker、IPC、守护与优雅退出拼成一个多进程调度器，核心不变量只有一个：在途数量不超上限。

「验收点」按「项」划分：并发上限 对应 同时在途不超过 worker 数；结果顺序 对应 按任务 id 写回；崩溃恢复 对应 在途任务重入队。后面几项同样落在这套划分里：平滑关闭 对应 队列与在途都清空才退出。最后一列「机制」依次是 固定 worker 循环取任务；预分配数组；pending Map + 幂等；accepting 标志。

重启限频与在途重入队要配合：崩溃后先判断该 worker 的重启是否达阈值，再把它的在途任务放回队列；否则一个持续崩溃的 worker 会让同一批任务反复重放，把下游打满。

**验收点**

| 项 | 判据 | 机制 |
| --- | --- | --- |
| 并发上限 | 同时在途不超过 worker 数 | 固定 worker 循环取任务 |
| 结果顺序 | 按任务 id 写回 | 预分配数组 |
| 崩溃恢复 | 在途任务重入队 | pending Map + 幂等 |
| 平滑关闭 | 队列与在途都清空才退出 | accepting 标志 |

<CheckList id='L061' title='第 061 讲 · 落地自检' :items='["验证「把任务状态放在 worker 本地内存」不会复现：主进程持有在途状态","验证「worker 崩溃直接丢弃任务」不会复现：重入队 + 幂等键","完成练习「基础：加入崩溃模拟」"]' />


## 队列、在途 Map、worker 列表

多进程调度器的状态全部显式化：任务队列、在途 Map、worker 列表、结果数组。主进程持有状态，worker 只执行单任务并回传 {id, result, error}；任务不依赖 worker 本地状态，崩溃后才能迁移。

主进程持有任务队列、在途 Map 与 worker 列表；worker 只执行单任务并回传 {id, result, error}。任务必须可重试且不依赖 worker 本地状态，崩溃后才能在途重入队；重启要限频。

填空处要补的是 `pending`。在途任务表是平滑关闭的判据。只要还有在途任务，worker 就不能提前退出。

「把任务状态放在 worker 本地内存」的根因：崩溃后无法恢复。主进程持有在途状态。

关于「示例中 results 数组的顺序由什么保证？」，先自己给出判断再往下看：并发完成顺序与提交顺序无关，按下标写回才稳定。


### 主进程持有全部状态

**架构与状态**

主进程持有任务队列、在途 Map 与 worker 列表；worker 只执行单个任务并回传 { id, result, error }。任务必须可重试且不依赖 worker 本地状态，否则崩溃后无法迁移。


### 故障与关闭


worker 异常退出时把它上面的在途任务重新入队（注意幂等）；重启要限频。关闭时先停止接新任务、等在途清空、再给 worker 发 shutdown 并等待退出，最后主进程退出。


## 崩溃恢复靠重入队，前提是幂等

崩溃恢复靠重入队，前提是幂等：重复执行同一任务不能产生重复副作用。工程上用 idempotencyKey 加唯一约束兜并发，而不是只靠应用层先查后写。

「崩溃后能把在途任务重入队的前提是？」的正确答案是「任务幂等，重放不产生额外副作用」：没有幂等保证，重放可能造成重复扣款或重复写库。

「worker 崩溃直接丢弃任务」的根因：静默丢数据。重入队 + 幂等键。

「平滑关闭的正确顺序是？」的正确答案是「停接新 → 等在途清空 → 关 worker → 退出」：先摘流再排空，是优雅退出在多进程场景里的具体化。

收束时把这一讲与第 35 讲单进程调度器对照：多出的复杂度全在 IPC、句柄分发与崩溃迁移。

**进程池 + 重入队 + 平滑关闭**

```js
const queue = Array.from({ length: 12 }, (_, i) => ({ id: i, n: i }))
const pending = new Map()
const results = new Array(queue.length)
let accepting = true

async function workerLoop(wid) {
  while (true) {
    if (!accepting && pending.size === 0) return
    const task = queue.shift()
    if (!task) { await new Promise(r => setImmediate(r)); continue }
    pending.set(task.id, { ...task, wid })
    try {
      // 模拟 CPU 密集计算；真实项目里这里换成 worker_threads
      const value = await new Promise(r => setImmediate(() => r(task.n * task.n)))
      results[task.id] = value
    } catch {
      queue.push(task)              // 失败重入队，要求任务幂等
    } finally {
      pending.delete(task.id)
    }
  }
}

const workers = Array.from({ length: 4 }, (_, i) => workerLoop(i))
setTimeout(() => { accepting = false }, 5)   // 模拟收到关闭信号
await Promise.all(workers)
console.log('结果序列:', results.join(','))
console.log('在途任务:', pending.size, '剩余队列:', queue.length)
```

<OutputBox title='进程池 + 重入队 + 平滑关闭 · 运行结果' output='结果序列: 0,1,4,9,16,25,36,49,64,81,100,121\n在途任务: 0 剩余队列: 0' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 平滑关闭先停接新、等 in-flight 清空

平滑关闭的顺序是停接新、等在途清空、给 worker 发 shutdown 并等待退出、主进程退出。cancelled、failed、retries 分开统计，指标才能反映「没做」与「做错了」的区别。

「SIGTERM 时立即 terminate」的根因：在途任务被截断。先停接新，等清空再退出。

平滑关闭先停接新、等在途清空、再给 worker 发 shutdown。被取消与做错了要分开统计，否则指标会误导。这些显式状态管理正是分布式任务系统的最小原型。

本讲的核心结论：调度器 = 队列 + 在途 Map + 固定 worker + 按 id 写回；崩溃恢复靠重入队，前提是任务幂等；平滑关闭先停接新、等 in-flight 清空；这些状态管理正是分布式任务系统的最小原型。

把指标分类连起来：cancelled、failed、retries 分开统计，否则「没做」与「做错了」会混在一起。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 把任务状态放在 worker 本地内存 | 崩溃后无法恢复 | 主进程持有在途状态 |
| worker 崩溃直接丢弃任务 | 静默丢数据 | 重入队 + 幂等键 |
| SIGTERM 时立即 terminate | 在途任务被截断 | 先停接新，等清空再退出 |


## 模拟 worker 崩溃并检查结果完整

压测三个变体：并发上限下的峰值在途数、注入崩溃后的结果完整性、中途 abort 后队列是否停止消费。把结果与第 33 讲的单进程并发池对比，能看出分布式状态管理多出来的复杂度在哪里。

「基础：加入崩溃模拟」要验证的是：让某个 worker 以一定概率抛错，验证任务被重入队且最终结果完整。动手时把 「记录重试次数」、「结果数组不能有空洞」 作为观察点。重放机制的正确性，要靠空洞检查与重试计数验证。

验证三个变体：峰值在途数、崩溃后结果完整性、中途 abort 后队列是否停止消费。

「进阶：接真实 worker_threads」要验证的是：把模拟计算换成 Worker 池，主进程负责分发与汇总，并测量加速比。动手时把 「计算量要足够大」、「对比单线程基线」 作为观察点。通信成本会吃掉部分收益，测量比推测更重要。

<StepBox title='多进程任务调度器 · 排查顺序' :steps='[{"title":"排查：把任务状态放在 worker 本地内存","body":"根因：崩溃后无法恢复。修正：主进程持有在途状态。"},{"title":"排查：worker 崩溃直接丢弃任务","body":"根因：静默丢数据。修正：重入队 + 幂等键。"},{"title":"排查：SIGTERM 时立即 terminate","body":"根因：在途任务被截断。修正：先停接新，等清空再退出。"}]' startLabel='从第一步开始' />

<Exercise title='基础：加入崩溃模拟' task='让某个 worker 以一定概率抛错，验证任务被重入队且最终结果完整。' :hints='["记录重试次数","结果数组不能有空洞"]' solution='if (Math.random() &lt; 0.1) throw new Error(&#39;worker fail&#39;)' explain='重放机制的正确性，要靠空洞检查与重试计数验证。' />

<Exercise title='进阶：接真实 worker_threads' task='把模拟计算换成 Worker 池，主进程负责分发与汇总，并测量加速比。' :hints='["计算量要足够大","对比单线程基线"]' solution='const w = new Worker(url, { workerData: task })' explain='通信成本会吃掉部分收益，测量比推测更重要。' />

<Predict no='061-1' q='示例中 results 数组的顺序由什么保证？' :options='["完成顺序","按 task.id 写回预分配数组","worker 编号","随机"]' answer='1' output='按 task.id 写回预分配数组' explain='并发完成顺序与提交顺序无关，按下标写回才稳定。' />

<FillBlank no='061-2' tpl='if (!accepting &amp;&amp; ___.size === 0) return  // 队列与在途都清空才退出' :answers='["pending"]' hint='在途任务表是平滑关闭的判据。' explain='只要还有在途任务，worker 就不能提前退出。' />

<Quiz no='061-3' q='崩溃后能把在途任务重入队的前提是？' :options='["任务执行很快","用 cluster","任务幂等，重放不产生额外副作用","任务有序"]' answer='2' explain='没有幂等保证，重放可能造成重复扣款或重复写库。' />

<Quiz no='061-4' q='平滑关闭的正确顺序是？' :options='["terminate → 记日志 → 退出","先清队列再接任务","直接退出 → 重启补做","停接新 → 等在途清空 → 关 worker → 退出"]' answer='3' explain='先摘流再排空，是优雅退出在多进程场景里的具体化。' />


## 这些状态管理是分布式任务系统的缩影

多进程调度器把单机多核变成一组可替换的执行单元，代价是所有状态都要显式管理：任务在谁手上、完成了没有、失败后能否重放。把这些状态显式化，正是后面消息队列、分布式任务与幂等设计的缩影。

L6 收束。到这里单机能力齐了，下一阶段把它整理成可交付的工程。

把重启限频与在途重入队连起来：先判断是否达阈值，再重放任务，否则持续崩溃会把同一批任务反复压给下游。

动手验证时，「基础：加入崩溃模拟」对应的是：让某个 worker 以一定概率抛错，验证任务被重入队且最终结果完整。

<KnowledgeCard title='第 061 讲 · 一页纸速记' :points='["调度器 = 队列 + 在途 Map + 固定 worker + 按 id 写回","崩溃恢复靠重入队，前提是任务幂等","平滑关闭先停接新、等 in-flight 清空","这些状态管理正是分布式任务系统的最小原型"]' :pitfalls='["把任务状态放在 worker 本地内存","worker 崩溃直接丢弃任务","SIGTERM 时立即 terminate"]' summary='L6 收束。到这里单机能力齐了，下一阶段把它整理成可交付的工程。' />


<CheckList id='LESSON-061' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「调度器 = 队列 + 在途 Map + 固定 worker + 按 id 写回」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/061-capstone.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：加入崩溃模拟」：让某个 worker 以一定概率抛错，验证任务被重入队且最终结果完整。","遇到「把任务状态放在 worker 本地内存」时，能说出原因并给出修正：主进程持有在途状态"]' />

---

配套示例：`examples/lessons/061-capstone.mjs`，运行 `node examples/lessons/061-capstone.mjs` 即可复现本讲主示例。

[上一讲](/concurrency/graceful-exit) · [返回课程总目录](/guide/curriculum) · [下一讲](/engineering/project-layout)
