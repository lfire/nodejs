---
title: 第 086 讲 Redis 数据结构与 Node 客户端
description: 能为计数、排行、去重选对数据结构；数据持久化与中间件 · 基础 · 约 50 分钟
---

# 第 086 讲 · Redis 数据结构与 Node 客户端

Redis 常被当成「更快的 Map」，但它的价值在数据结构：String、Hash、List、Set、Sorted Set 各自对应一类问题。这一讲按场景选型，并说明原子性与过期策略为什么决定正确性。

<StageHeader stage='数据持久化与中间件' level='基础' time='50 分钟' goal='能为计数、排行、去重选对数据结构' prereq='第 083 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/086-redis-core.mjs`，在仓库根目录执行 `node examples/lessons/086-redis-core.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## Redis 的价值在数据结构，不在更快

Redis 常被当成「更快的 Map」，但它的价值在数据结构：String、Hash、List、Set、Sorted Set 各自对应一类问题。

热度榜该用 List 还是 ZSet？去重/签到用什么？为什么计数器要用 INCR 而不是「读出来加一再写回」？

「结构选型」按「场景」划分：计数/限流 对应 String；对象字段 对应 Hash；去重/签到 对应 Set / Bitmap。后面几项同样落在这套划分里：排行榜/延迟队列 对应 Sorted Set；简单队列 对应 List / Stream。最后一列「命令」依次是 INCR / EXPIRE；HSET / HGETALL；SADD / SETBIT；ZINCRBY / ZRANGEBYSCORE。

五类结构各对应一类问题：String 做计数与锁基础值，Hash 存对象字段，List 做简单队列，Set 做去重与集合运算，Sorted Set 按 score 排序适合排行榜与延迟队列。选错结构会让业务层自己做低效排序。

**用内存结构模拟 Redis 语义**

```js
// 模拟原子计数、去重集合与有序集合排行榜
class MiniRedis {
  constructor() { this.kv = new Map(); this.sets = new Map(); this.zsets = new Map() }
  incr(k, by = 1) { const v = (this.kv.get(k) ?? 0) + by; this.kv.set(k, v); return v } // 原子
  sadd(k, v) {
    if (!this.sets.has(k)) this.sets.set(k, new Set())
    const before = this.sets.get(k).size
    this.sets.get(k).add(v)
    return this.sets.get(k).size - before          // 1 表示新增，0 表示重复
  }
  zincrby(k, by, member) {
    if (!this.zsets.has(k)) this.zsets.set(k, new Map())
    const m = this.zsets.get(k)
    m.set(member, (m.get(member) ?? 0) + by)
  }
  top(k, n = 3) {
    return [...this.zsets.get(k).entries()].sort((a, b) => b[1] - a[1]).slice(0, n)
  }
}
const r = new MiniRedis()
console.log('计数:', r.incr('views'), r.incr('views'))
console.log('去重:', r.sadd('seen:u1', 'v1'), r.sadd('seen:u1', 'v1'))
for (const [v, s] of [['a', 3], ['b', 9], ['c', 5], ['a', 4]]) r.zincrby('hot', s, v)
console.log('热度榜:', JSON.stringify(r.top('hot')))
console.log('真实命令: INCR / SADD / ZINCRBY / ZREVRANGE / EXPIRE')
```

<OutputBox title='用内存结构模拟 Redis 语义 · 运行结果' output='计数: 1 2\n去重: 1 0\n热度榜: [[&quot;b&quot;,9],[&quot;a&quot;,7],[&quot;c&quot;,5]]\n真实命令: INCR / SADD / ZINCRBY / ZREVRANGE / EXPIRE' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**结构选型**

| 场景 | 结构 | 命令 |
| --- | --- | --- |
| 计数/限流 | String | INCR / EXPIRE |
| 对象字段 | Hash | HSET / HGETALL |
| 去重/签到 | Set / Bitmap | SADD / SETBIT |
| 排行榜/延迟队列 | Sorted Set | ZINCRBY / ZRANGEBYSCORE |
| 简单队列 | List / Stream | LPUSH / BRPOP / XADD |


### 排行榜天然属于有序集合

**数据结构选型**

String 做计数与分布式锁基础值；Hash 存对象字段（用户资料）；List 做简单队列与最新列表；Set 做去重与集合运算；Sorted Set 按 score 排序，天然适合排行榜与延迟队列。选错结构往往会导致业务层自己做低效排序。


### 原子性与过期


INCR、HINCRBY、ZINCRBY、SET NX EX 都是原子操作，避免读改写竞态；所有键都要设 TTL 并打散过期时间，防止同时失效造成缓存雪崩。大 key 与无界集合会让单次操作变慢，需要拆分。

所有键都要设 TTL 并打散过期时间，防止同时失效造成雪崩；大 key 会让单次操作变慢，需要拆分。计数用 INCR、去重签到用 Set/Bitmap、排行榜用 ZSet。


## INCR 与读改写的竞态

填空处要补的是 `incr`。把计数逻辑压进一条原子命令。并发场景下，GET + 加一 + SET 会互相覆盖。

Redis 单线程执行命令，单条命令原子；但「读 + 改 + 写」三步组合在并发下仍会丢失更新，要用 INCR 或 Lua 合并。Sorted Set 按 score 排序，天然适合排行榜与延迟队列。

Redis 单线程执行命令，所以单条命令原子；但「GET → 加一 → SET」三步组合在并发下仍会丢失更新。用 INCR/HINCRBY/ZINCRBY，或把逻辑写进 Lua 脚本一次执行。SET NX EX 是带租约锁的原子获取方式。

「GET 后加一再 SET 做计数」的根因：并发下丢失更新。用 INCR/HINCRBY。

验证原子性：并发 GET+SET 与 INCR 对比结果；再把判断+自增写进 Lua 脚本观察竞态消失。

把 TTL 与雪崩连起来：同一时刻大批 key 失效会压到数据库，过期时间要打散。

动手验证时，「基础：实现滑动窗口限流」对应的是：用 Sorted Set 存时间戳，去掉窗口外的成员后按数量判断是否放行。


## 所有键都要有 TTL 与大 key 边界

所有键都要有 TTL 并打散过期时间：同一时刻大批 key 失效会造成缓存雪崩，请求瞬间压到数据库。大 key（超大 List/Hash）会让单次操作变慢并阻塞其它命令，需要拆分或改用增量读取。

Redis 单线程执行命令，因此单条命令具备原子性；但「读 + 改 + 写」三步组合在并发下仍会丢失更新，需要用 INCR 或 Lua 脚本把逻辑合并成一次执行。TTL 则是内存有界的前提，所有缓存键都要有明确生命周期。

「把大对象塞进单个 String」的根因：大 key 阻塞与网络放大。拆 Hash 或分片。

「排行榜最适合？」的正确答案是「Sorted Set」：按 score 排序与范围查询都是 ZSet 的原生能力。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| GET 后加一再 SET 做计数 | 并发下丢失更新 | 用 INCR/HINCRBY |
| 缓存键不设 TTL | 内存单调增长 | 设过期并打散 |
| 把大对象塞进单个 String | 大 key 阻塞与网络放大 | 拆 Hash 或分片 |


## 实现滑动窗口限流与时间衰减榜单

滑动窗口限流可以用 ZSet：score 存时间戳，先 ZREMRANGEBYSCORE 清窗口外成员，再 ZCARD 判断是否放行，整套放进 Lua 保证原子。固定窗口在边界会放行两倍流量，滑动窗口更平滑。

关于「示例中 `r.sadd`('seen:u1','v1') 第二次返回？」，先自己给出判断再往下看：成员已存在，Set 不新增，返回新增数量为 0。

「基础：实现滑动窗口限流」要验证的是：用 Sorted Set 存时间戳，去掉窗口外的成员后按数量判断是否放行。动手时把 「score 用时间戳」、「ZREMRANGEBYSCORE 清理」 作为观察点。滑动窗口比固定窗口更平滑，边界不会突然放行两倍流量。

「进阶：做时间衰减热度榜」要验证的是：让 score 随时间衰减，设计公式并说明如何避免每次读都重算全榜。动手时把 「用 ZINCRBY 累加 + 周期重算」、「对数缩放防头部垄断」 作为观察点。衰减放在写入或定时任务里，读路径保持 `O(log N)`。

把五类结构与场景一一对应：计数 String、对象 Hash、队列 List/Stream、去重 Set/Bitmap、排行 ZSet。

动手验证时，「进阶：做时间衰减热度榜」对应的是：让 score 随时间衰减，设计公式并说明如何避免每次读都重算全榜。

**在本机复现这一讲**



```bash

node examples/lessons/086-redis-core.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/086-redis-core.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：实现滑动窗口限流' task='用 Sorted Set 存时间戳，去掉窗口外的成员后按数量判断是否放行。' :hints='["score 用时间戳","ZREMRANGEBYSCORE 清理"]' solution='await zadd(key, now, `${now}-${rand}`)\nawait zremrangebyscore(key, 0, now - 60000)' explain='滑动窗口比固定窗口更平滑，边界不会突然放行两倍流量。' />

<Exercise title='进阶：做时间衰减热度榜' task='让 score 随时间衰减，设计公式并说明如何避免每次读都重算全榜。' :hints='["用 ZINCRBY 累加 + 周期重算","对数缩放防头部垄断"]' solution='score = log10(views + 1) + hotness / (ageHours + 2)' explain='衰减放在写入或定时任务里，读路径保持 O(log N)。' />

<Predict no='086-1' q='示例中 r.sadd(&#39;seen:u1&#39;,&#39;v1&#39;) 第二次返回？' :options='["0","1","2","报错"]' answer='0' output='0' explain='成员已存在，Set 不新增，返回新增数量为 0。' />

<FillBlank no='086-2' tpl='await redis.___(&#39;views&#39;)  // 原子自增，避免读改写竞态' :answers='["incr"]' hint='把计数逻辑压进一条原子命令。' explain='并发场景下，GET + 加一 + SET 会互相覆盖。' />

<Quiz no='086-3' q='排行榜最适合？' :options='["List","Sorted Set","String","Hash"]' answer='1' explain='按 score 排序与范围查询都是 ZSet 的原生能力。' />

<Quiz no='086-4' q='为什么 INCR 比读改写安全？' :options='["更快","占用更少内存","单条命令原子执行，不会被并发交错","自动持久化"]' answer='2' explain='原子性来自 Redis 单线程执行命令的模型。' />


## 单条命令原子性来自单线程执行模型

「为什么 INCR 比读改写安全？」的正确答案是「单条命令原子执行，不会被并发交错」：原子性来自 Redis 单线程执行命令的模型。

数据结构清楚了，下一讲处理缓存与数据库之间最容易出事的三种现象。

本讲的核心结论：Redis 的价值在数据结构：String/Hash/List/Set/ZSet 各对应一类问题；单条命令原子，读改写组合不安全，用 INCR 或 Lua；所有键设 TTL 并打散，防止雪崩与内存无界；排行榜用 ZSet，去重签到用 Set/Bitmap。

把数据结构和场景连起来：计数排行用 ZSet、去重签到用 Set/Bitmap、简单队列用 List 或 Stream（XADD/XREADGROUP 支持消费组与 ACK）、对象缓存用 Hash。结构选对，业务代码能少一半。

收束时把这一讲与第 87 讲缓存三兄弟、第 91 讲热度榜连起来：结构选对，业务代码能少一半。

关于「数据结构选型」：String 做计数与分布式锁基础值；Hash 存对象字段（用户资料）；List 做简单队列与最新列表；Set 做去重与集合运算；Sorted Set 按 score 排序，天然适合排行榜与延迟队列。

<KnowledgeCard title='第 086 讲 · 一页纸速记' :points='["Redis 的价值在数据结构：String/Hash/List/Set/ZSet 各对应一类问题","单条命令原子，读改写组合不安全，用 INCR 或 Lua","所有键设 TTL 并打散，防止雪崩与内存无界","排行榜用 ZSet，去重签到用 Set/Bitmap"]' :pitfalls='["GET 后加一再 SET 做计数","缓存键不设 TTL","把大对象塞进单个 String"]' summary='数据结构清楚了，下一讲处理缓存与数据库之间最容易出事的三种现象。' />


<CheckList id='LESSON-086' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「Redis 的价值在数据结构：String/Hash/List/Set/ZSet 各对应一类问题」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/086-redis-core.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：实现滑动窗口限流」：用 Sorted Set 存时间戳，去掉窗口外的成员后按数量判断是否放行。","遇到「GET 后加一再 SET 做计数」时，能说出原因并给出修正：用 INCR/HINCRBY"]' />

---

配套示例：`examples/lessons/086-redis-core.mjs`，运行 `node examples/lessons/086-redis-core.mjs` 即可复现本讲主示例。

[上一讲](/data/mongodb) · [返回课程总目录](/guide/curriculum) · [下一讲](/data/cache-pattern)
