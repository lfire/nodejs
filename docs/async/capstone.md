---
title: 第 035 讲 阶段综合：带并发上限与取消能力的任务队列
description: 能把限流、取消、重试与结果汇总整合成一个调度器；事件循环与异步编程 · 高阶 · 约 60 分钟
---

# 第 035 讲 · 阶段综合：带并发上限与取消能力的任务队列

把 L3 的四块能力——微任务调度、并发上限、可重试错误、协作式取消——压进一个调度器。验收标准不是「能跑完」，而是：并发不超上限、结果顺序稳定、取消后不再启动新任务、失败任务按分类重试且不影响其它任务。

<StageHeader stage='事件循环与异步编程' level='高阶' time='60 分钟' goal='能把限流、取消、重试与结果汇总整合成一个调度器' prereq='第 034 讲；需综合本阶段全部讲次' />

**动手前先看这里**

- **示例**：`examples/lessons/035-capstone.mjs`，在仓库根目录执行 `node examples/lessons/035-capstone.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 60 分钟，建议 18 分钟读讲义、30 分钟跑与改示例、12 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 调度器的不变量是并发上限

把限流、取消、重试和结果汇总压进一个调度器，验收标准不是能跑完，而是并发不超上限、结果顺序稳定、取消后不再启动新任务、失败按分类重试且不影响他人。

如果队列里有 20 个任务、并发上限 3，中途收到 abort，调度器应该在多久内停下？已经启动的任务要不要等它完成？重试次数怎么计入统计？

调度器的核心不变量是在途数量不超上限。队列、在途 Map、固定数量 worker 与预分配结果数组构成状态；取消与重试都必须围绕这个不变量设计——重试会延长在途时间，取消要防止队列继续被消费，否则上限会被间接突破。

「验收用例」按「场景」列出 4 项；「期望」一列依次是 峰值并发 3，顺序不乱、不再启动新任务，在途自行退出、重试成功且计入 retries，对应的「场景」是 20 任务 / limit 3、中途 abort、偶发失败 1 次。

**验收用例**

| 场景 | 期望 | 考的能力 |
| --- | --- | --- |
| 20 任务 / limit 3 | 峰值并发 3，顺序不乱 | 并发池 |
| 中途 abort | 不再启动新任务，在途自行退出 | 取消传播 |
| 偶发失败 1 次 | 重试成功且计入 retries | 错误分类 |
| 持续失败 | 计入 failed，不影响其它任务 | 错误隔离 |

<CheckList id='L035' title='第 035 讲 · 落地自检' :items='["验证「abort 后继续取任务」不会复现：worker 取任务前也要检查 signal.aborted","验证「把取消计入失败率」不会复现：分开统计 cancelled 与 failed","完成练习「基础：补取消测试」"]' />


## 队列、worker 与结果数组

用游标指向下一个任务，固定数量 worker 循环取值；每个任务包一层 withRetry；用统一 signal 控制整体取消；结果写回预分配数组。重试会延长在途时间，取消要防止队列继续被消费，否则上限会被间接突破。

平滑关闭的顺序是先停接新任务、等在途清空、再给 worker 发 shutdown 并等待退出，最后主进程退出。把 SIGTERM 与 in-flight 处理写进同一条流程，才能避免「进程退了但任务结果丢了」。

填空处要补的是 `signal`。取消后停止消费队列。它与任务内部的 throwIfAborted 配合，才能让取消既及时又不留尾巴。

动手验证时，「基础：补取消测试」对应的是：给调度器加 AbortController，在中途 abort，打印 stats 并说明在途任务的命运。


## 游标指向下一个任务

**结构：队列 + worker + 状态**

用一个游标指向下一个任务，固定数量 worker 循环取值；每个任务的执行包一层 withRetry；用统一 signal 控制整体取消；结果写回预分配数组，统计成功/失败/重试次数。

任务可重放且幂等是崩溃恢复的前提：worker 异常退出时主进程把它的在途任务重新入队，若任务依赖 worker 本地状态或有副作用且无幂等键，重放就会出错。重启限频同样重要，否则崩溃循环会打满 CPU 与日志。

关于「limit=3 且 8 个任务时，峰值在途数是？」，先自己给出判断再往下看：只有 3 个 worker 循环取任务，与队列长度无关。

「abort 后继续取任务」的根因：只在任务内部检查了信号。worker 取任务前也要检查 `signal.aborted`。

动手验证时，「进阶：加优先级与超时」对应的是：给任务加 priority 与单次超时，要求高优先级先入队、超时按取消处理。


## 取消与收尾语义


abort 后不再从队列取新任务，已在途任务收到同一个 signal 自行退出；不要把「被取消」计入失败率，但要在结果里显式标记，便于上层区分「没做」和「做错了」。

压测这个调度器要覆盖三个变体：并发上限下的峰值在途数、注入崩溃后的结果完整性、中途 abort 后队列是否停止消费。三项分别验证容量、恢复与取消语义。

「调度器里取消检查应该放在？」的正确答案是「取任务前与任务内部都要」：只查任务内部会导致已取消后仍不断从队列取新任务。

「为什么结果要写回预分配数组？」的正确答案是「保证输出顺序与输入一致」：并发完成顺序与提交顺序无关，按下标写回才稳定。


## 取消与重试都不能突破上限

「重试无上限」的根因：故障期间在途任务持续积压。设重试预算与退避。

把调度器和可观测连起来：队列长度、在途数、worker 数、重试次数、取消数分别打点，才能区分「积压」与「失败」两类完全不同的异常。

关于「结构：队列 + worker + 状态」：用一个游标指向下一个任务，固定数量 worker 循环取值；每个任务的执行包一层 withRetry；用统一 signal 控制整体取消；结果写回预分配数组，统计成功/失败/重试次数。

**带上限、重试与取消的调度器**

```js
const delay = ms => new Promise(r => setTimeout(r, ms))

async function schedule(tasks, { limit = 3, retries = 1, signal } = {}) {
  const out = new Array(tasks.length).fill(null)
  const stats = { ok: 0, failed: 0, cancelled: 0, retries: 0 }
  let cursor = 0

  async function worker() {
    while (cursor < tasks.length) {
      if (signal?.aborted) return
      const i = cursor++
      let attempt = 0
      while (true) {
        try {
          out[i] = await tasks[i](signal)
          stats.ok++
          break
        } catch (e) {
          if (e.name === 'AbortError' || signal?.aborted) { stats.cancelled++; break }
          if (attempt++ >= retries) { stats.failed++; out[i] = { error: e.message }; break }
          stats.retries++
          await delay(5 * attempt)
        }
      }
    }
  }
  await Promise.all(Array.from({ length: limit }, worker))
  return { out, stats }
}

const tasks = Array.from({ length: 8 }, (_, i) => async () => {
  await delay(10)
  return i * i
})
const { out, stats } = await schedule(tasks, { limit: 3, retries: 1 })
console.log('结果:', out.join(','))
console.log('统计:', JSON.stringify(stats))
```

<OutputBox title='带上限、重试与取消的调度器 · 运行结果' output='结果: 0,1,4,9,16,25,36,49\n统计: {&quot;ok&quot;:8,&quot;failed&quot;:0,&quot;cancelled&quot;:0,&quot;retries&quot;:0}' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 被取消和做错了要分开统计

「把取消计入失败率」的根因：指标语义被污染。分开统计 cancelled 与 failed。

指标要分三类统计：成功、失败、取消，外加重试次数。把 cancelled 与 failed 混在一起会让故障率失真；把重试次数单独打点，才能看出下游是否正在退化。

cancelled、failed、retries 分开统计，指标才有意义。任务必须可重放且不依赖 worker 本地状态，崩溃后才能重入队。进程收到 SIGTERM 时先停接新任务，等在途清空再退出。

把任务幂等和第 89 讲唯一约束连起来：重放安全靠业务键与数据库约束，不靠「应该不会重复」的假设。

关于「取消与收尾语义」：abort 后不再从队列取新任务，已在途任务收到同一个 signal 自行退出；不要把「被取消」计入失败率，但要在结果里显式标记，便于上层区分「没做」和「做错了」。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| abort 后继续取任务 | 只在任务内部检查了信号 | worker 取任务前也要检查 `signal.aborted` |
| 把取消计入失败率 | 指标语义被污染 | 分开统计 cancelled 与 failed |
| 重试无上限 | 故障期间在途任务持续积压 | 设重试预算与退避 |


## 验证崩溃后任务能重入队

验证崩溃恢复：注入 worker 崩溃，检查该 worker 的 in-flight 任务是否全部重入队且最终结果无空洞；再验证重启限频阻止了无限循环。

「进阶：加优先级与超时」要验证的是：给任务加 priority 与单次超时，要求高优先级先入队、超时按取消处理。动手时把 「先排序再调度」、「用 `AbortSignal.timeout` 合并」 作为观察点。优先级改变的是入队顺序，不改变在途上限这个不变量。

「基础：补取消测试」要验证的是：给调度器加 AbortController，在中途 abort，打印 stats 并说明在途任务的命运。动手时把 「观察 cancelled 计数」、「确认 cursor 不再前进」 作为观察点。在途任务收到同一 signal 自行抛 AbortError，队列停止消费。

<StepBox title='带并发上限与取消能力的任务队列 · 排查顺序' :steps='[{"title":"排查：abort 后继续取任务","body":"根因：只在任务内部检查了信号。修正：worker 取任务前也要检查 signal.aborted。"},{"title":"排查：把取消计入失败率","body":"根因：指标语义被污染。修正：分开统计 cancelled 与 failed。"},{"title":"排查：重试无上限","body":"根因：故障期间在途任务持续积压。修正：设重试预算与退避。"}]' startLabel='从第一步开始' />

<Exercise title='基础：补取消测试' task='给调度器加 AbortController，在中途 abort，打印 stats 并说明在途任务的命运。' :hints='["观察 cancelled 计数","确认 cursor 不再前进"]' solution='const c = new AbortController()\nsetTimeout(() =&gt; c.abort(), 25)\nawait schedule(tasks, { limit: 3, signal: c.signal })' explain='在途任务收到同一 signal 自行抛 AbortError，队列停止消费。' />

<Exercise title='进阶：加优先级与超时' task='给任务加 priority 与单次超时，要求高优先级先入队、超时按取消处理。' :hints='["先排序再调度","用 AbortSignal.timeout 合并"]' solution='const s = AbortSignal.any([outer, AbortSignal.timeout(50)])' explain='优先级改变的是入队顺序，不改变在途上限这个不变量。' />

<Predict no='035-1' q='limit=3 且 8 个任务时，峰值在途数是？' :options='["8","不确定","1","3"]' answer='3' output='3' explain='只有 3 个 worker 循环取任务，与队列长度无关。' />

<FillBlank no='035-2' tpl='if (___?.aborted) return  // 取任务前先检查' :answers='["signal"]' hint='取消后停止消费队列。' explain='它与任务内部的 throwIfAborted 配合，才能让取消既及时又不留尾巴。' />

<Quiz no='035-3' q='调度器里取消检查应该放在？' :options='["取任务前与任务内部都要","只在任务内部","只在 finally","不需要"]' answer='0' explain='只查任务内部会导致已取消后仍不断从队列取新任务。' />

<Quiz no='035-4' q='为什么结果要写回预分配数组？' :options='["更省内存","保证输出顺序与输入一致","自动去重","方便 JSON 序列化"]' answer='1' explain='并发完成顺序与提交顺序无关，按下标写回才稳定。' />


## 显式状态管理是分布式任务的原型

异步阶段收束。从这里开始处理「比内存大、比请求久」的数据：流、背压与网络字节。

本讲的核心结论：调度器 = 固定 worker + 队列游标 + 结果按序写回；取消要在取任务前与任务内双重检查；重试需预算与退避，且不能突破并发上限；cancelled / failed / retries 分开统计，指标才有意义。

收束时把这一讲与第 61 讲多进程调度器对照：单进程版管队列与游标，多进程版还要管 IPC、句柄分发与崩溃迁移。状态显式化是两者的共同前提。

<KnowledgeCard title='第 035 讲 · 一页纸速记' :points='["调度器 = 固定 worker + 队列游标 + 结果按序写回","取消要在取任务前与任务内双重检查","重试需预算与退避，且不能突破并发上限","cancelled / failed / retries 分开统计，指标才有意义"]' :pitfalls='["abort 后继续取任务","把取消计入失败率","重试无上限"]' summary='异步阶段收束。从这里开始处理「比内存大、比请求久」的数据：流、背压与网络字节。' />


<CheckList id='LESSON-035' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「调度器 = 固定 worker + 队列游标 + 结果按序写回」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/035-capstone.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：补取消测试」：给调度器加 AbortController，在中途 abort，打印 stats 并说明在途任务的命运。","遇到「abort 后继续取任务」时，能说出原因并给出修正：worker 取任务前也要检查 signal.aborted"]' />

---

配套示例：`examples/lessons/035-capstone.mjs`，运行 `node examples/lessons/035-capstone.mjs` 即可复现本讲主示例。

[上一讲](/async/abort) · [返回课程总目录](/guide/curriculum) · [下一讲](/stream/stream-model)
