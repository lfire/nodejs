---
title: 第 130 讲 实战五：视频上传、VoD 与 Redis 热度
description: 能实现上传、分页、订阅、评论与热度推荐；工程实战贯穿线 · 高阶 · 约 70 分钟
---

# 第 130 讲 · 实战五：视频上传、VoD 与 Redis 热度

这一步把系统从「用户 + 鉴权」扩展到内容平台：频道、视频上传、分页列表、订阅、评论、点赞与热度推荐。它刻意复刻参考课程的业务范围，但补上背压、幂等与缓存一致性视角。

<StageHeader stage='工程实战贯穿线' level='高阶' time='70 分钟' goal='能实现上传、分页、订阅、评论与热度推荐' prereq='第 091 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/130-media-platform.mjs`，在仓库根目录执行 `node examples/lessons/130-media-platform.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **贯穿项目落点**：这一讲是七个里程碑之一，示例是同一套系统的一次快照，不是独立小脚本。按[L14 阶段导览](/projects/)的目录约定把它搬进自己的仓库，再用同一组契约测试证明行为没变。
- **时间怎么分配**：这一讲标注约 70 分钟，建议 21 分钟读讲义、35 分钟跑与改示例、14 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 第五个里程碑：业务复杂度落到数据路径

第五个里程碑：业务复杂度落到数据路径。大文件、分页、订阅、互动与热度都要按读写模式设计，而不是照搬 CRUD。

大文件直传还是经由应用？分页用 offset 还是游标？点赞重复提交怎么去重？热度榜怎么避免老视频霸榜？

「业务与能力映射」按「功能」划分：视频上传 对应 预签名直传、类型与体积校验；列表分页 对应 游标而非深 offset；订阅/评论/点赞 对应 归属鉴权 + 去重。后面几项同样落在这套划分里：热度推荐 对应 异步计分 + 衰减 + ZSet。最后一列「对应讲次」依次是 073；083；095 / 089；091。

**业务与能力映射**

| 功能 | 工程要点 | 对应讲次 |
| --- | --- | --- |
| 视频上传 | 预签名直传、类型与体积校验 | 073 |
| 列表分页 | 游标而非深 offset | 083 |
| 订阅/评论/点赞 | 归属鉴权 + 去重 | 095 / 089 |
| 热度推荐 | 异步计分 + 衰减 + ZSet | 091 |


## 上传、分页、订阅、互动、热度五条线

五条数据路径各有约束：上传走预签名直传（大字节流不穿过应用）、列表用 createdAt+id 组合游标（深 offset 随偏移量变慢）、订阅关系用集合结构、互动事件异步入队、热度在写入侧算好。

上传走预签名直传对象存储，应用只存元数据与凭证；列表用 createdAt+id 组合游标而非深 offset；互动事件异步入队按事件 id 幂等累加 ZSet score，读路径只取 TopN 再批量补详情。

填空处要补的是 `likes`。记录已点赞的组合键。生产里用数据库唯一约束或 Set，进程内集合只在单实例有效。

验证组合游标：createdAt+id 翻页，确认新增内容不重复不漏项；对比深 offset 的扫描成本。

动手验证时，「基础：验证游标边界」对应的是：让两条视频的 createdAt 相同，再翻页验证组合游标不重复、不漏项；给游标做可校验的编码。


## 预签名直传不让大文件穿过应用

**内容与上传**

上传走预签名直传对象存储/VoD，应用只保存元数据与凭证，避免大文件穿过 Node 进程；必须用 multipart 时走流式解析与体积上限。列表用游标分页（按 createdAt+id）而不是深 offset；订阅、评论、点赞按资源归属鉴权。

「大文件上传更合理的架构是？」的正确答案是「预签名直传对象存储，应用只存元数据」：让大字节流不穿过 Node 进程。

「应用进程接收并转发整个视频文件」的根因：内存与带宽被上传打满。预签名直传，应用只管元数据。

「基础：验证游标边界」要验证的是：让两条视频的 createdAt 相同，再翻页验证组合游标不重复、不漏项；给游标做可校验的编码。动手时把 「同时间戳边界」、「游标编码可校验」 作为观察点。组合游标能避免同一时间戳下的边界重复。


## 热度与推荐


互动事件异步入队，消费者按事件 id 幂等累加 ZSet score；周期任务做时间衰减；读路径只取 TopN 再批量补详情。频道订阅关系与粉丝列表用集合结构，注意双向关系的一致性与分页性能。

「热度榜的计分应该放在？」的正确答案是「写入侧异步累加 + 周期衰减」：读路径保持稳定开销。

关于「示例中同一用户对同一视频点赞两次，第二次返回？」，先自己给出判断再往下看：likes 集合按 videoId:userId 去重，热度只加一次。

收束时把这一讲与第 91 讲热度榜、第 132 讲状态外置连起来：单体阶段做对，集群化才不用推倒重来。

动手验证时，「进阶：接 VoD 凭证」对应的是：设计获取上传凭证 → 客户端直传 → 回调确认 → 元数据入库的完整流程，并标注失败补偿。


## 互动事件进队列后按事件 id 去重

互动事件至少一次投递，必须按事件 id 幂等去重；进程内 Set 在多实例下无效，要用 Redis SetNX 或数据库唯一索引。漏去重会让点赞与热度虚高。

「点赞同步写库再返回」的根因：数据库抖动直接影响互动。异步入队 + 幂等去重。

本讲的核心结论：大文件走预签名直传，应用只存元数据与凭证；列表用游标分页，互动按归属鉴权并去重；热度在写入侧异步累加、周期衰减，读路径只取 TopN；订阅关系与分页要按读写模式设计索引。

把幂等去重连起来：多实例下用 Redis SetNX 或唯一索引，进程内 Set 无效。

关于「内容与上传」：上传走预签名直传对象存储/VoD，应用只保存元数据与凭证，避免大文件穿过 Node 进程；必须用 multipart 时走流式解析与体积上限。

**内容平台的核心数据模型**

```js
const videos = new Map()
const subscriptions = new Map()   // channel -> Set<userId>
const likes = new Set()           // `${videoId}:${userId}` 去重
const hot = new Map()             // videoId -> score
let clock = 0                     // 模拟递增时间戳，真实项目用 createdAt 字段

function publish({ id, owner, title }) {
  clock += 1
  videos.set(id, { id, owner, title, createdAt: clock })
  hot.set(id, 0)
  return videos.get(id)
}
function subscribe(channel, user) {
  if (!subscriptions.has(channel)) subscriptions.set(channel, new Set())
  subscriptions.get(channel).add(user)
  return subscriptions.get(channel).size
}
function like(videoId, user, eventId) {
  const key = `${videoId}:${user}`
  if (likes.has(key)) return { duplicate: true }
  likes.add(key)
  hot.set(videoId, (hot.get(videoId) ?? 0) + 1)
  return { duplicate: false, eventId }
}
// 组合游标：先按 createdAt、再按 id 排序；游标是上一页最后一项的 (createdAt, id)
// 只按时间戳过滤会在同一时间戳处漏项或重复，所以排序键必须唯一组合
function page(cursor = null, size = 2) {
  const sorted = [...videos.values()].sort((a, b) =>
    a.createdAt - b.createdAt || a.id.localeCompare(b.id))
  const start = cursor
    ? sorted.findIndex(v => v.createdAt === cursor.createdAt && v.id === cursor.id) + 1
    : 0
  return sorted.slice(start, start + size)
}
publish({ id: 'v1', owner: 'u1', title: 'Node 入门' })
publish({ id: 'v2', owner: 'u1', title: 'Stream 深入' })
publish({ id: 'v3', owner: 'u2', title: '事件循环' })
console.log('订阅数:', subscribe('u1', 'u9'))
console.log('点赞:', JSON.stringify(like('v1', 'u9', 'e1')), JSON.stringify(like('v1', 'u9', 'e1')))
const first = page(null, 2)
const last = first[first.length - 1]
console.log('第一页:', first.map(v => v.id).join(','))
console.log('第二页:', page({ createdAt: last.createdAt, id: last.id }, 2).map(v => v.id).join(','))
console.log('热度:', JSON.stringify([...hot.entries()]))
console.log('生产要点: 预签名直传 / 游标分页 / 事件幂等 / 读路径不算分')
```

<OutputBox title='内容平台的核心数据模型 · 运行结果' output='订阅数: 1\n点赞: {&quot;duplicate&quot;:false,&quot;eventId&quot;:&quot;e1&quot;} {&quot;duplicate&quot;:true}\n第一页: v1,v2\n第二页: v3\n热度: [[&quot;v1&quot;,1],[&quot;v2&quot;,0],[&quot;v3&quot;,0]]\n生产要点: 预签名直传 / 游标分页 / 事件幂等 / 读路径不算分' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 热度不在读路径重算

热度不在读路径重算：写入侧累加 ZSet score，周期任务做时间衰减，读路径只取 TopN 再批量补详情。缓存故障时降级为快照，而不是直穿数据库。

「深分页用 OFFSET 100000」的根因：扫描成本随偏移量增长。用 createdAt+id 游标。

把数据路径和第 132 讲连起来：状态外置、幂等、异步化这几条正是集群化的前提。单体阶段就把它们做对，后面从单体到多副本才不需要推倒重来。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 应用进程接收并转发整个视频文件 | 内存与带宽被上传打满 | 预签名直传，应用只管元数据 |
| 深分页用 OFFSET 100000 | 扫描成本随偏移量增长 | 用 createdAt+id 游标 |
| 点赞同步写库再返回 | 数据库抖动直接影响互动 | 异步入队 + 幂等去重 |


## 接 VoD 凭证与失败补偿状态机

预签名凭证要短过期并绑定对象键与内容类型；客户端直传后回调必须校验签名，应用再确认元数据入库。每个环节都可能失败，要有可重入的状态机：待上传 → 已上传 → 已确认 → 可发布。

「进阶：接 VoD 凭证」要验证的是：设计获取上传凭证 → 客户端直传 → 回调确认 → 元数据入库的完整流程，并标注失败补偿。动手时把 「凭证短过期」、「回调要做签名校验」 作为观察点。每个环节都可能失败，要有可重入的状态机。

预签名凭证短过期、回调要做签名校验，每个环节都可能失败，要有可重入的状态机。订阅关系与粉丝列表按读写模式建索引，避免双向关系不一致。

关于「热度与推荐」：互动事件异步入队，消费者按事件 id 幂等累加 ZSet score；周期任务做时间衰减；读路径只取 TopN 再批量补详情。

<Exercise title='基础：验证游标边界' task='让两条视频的 createdAt 相同，再翻页验证组合游标不重复、不漏项；给游标做可校验的编码。' :hints='["同时间戳边界","游标编码可校验"]' solution='WHERE (created_at, id) &gt; ($1, $2) ORDER BY created_at, id LIMIT 20' explain='组合游标能避免同一时间戳下的边界重复。' />

<Exercise title='进阶：接 VoD 凭证' task='设计获取上传凭证 → 客户端直传 → 回调确认 → 元数据入库的完整流程，并标注失败补偿。' :hints='["凭证短过期","回调要做签名校验"]' solution='POST /uploads/token -&gt; PUT &lt;signed url&gt; -&gt; POST /uploads/confirm' explain='每个环节都可能失败，要有可重入的状态机。' />

<Predict no='130-1' q='示例中同一用户对同一视频点赞两次，第二次返回？' :options='["duplicate: true","duplicate: false","报错","热度 +1"]' answer='0' output='duplicate: true' explain='likes 集合按 videoId:userId 去重，热度只加一次。' />

<FillBlank no='130-2' tpl='if (___.has(key)) return { duplicate: true }  // 互动去重' :answers='["likes"]' hint='记录已点赞的组合键。' explain='生产里用数据库唯一约束或 Set，进程内集合只在单实例有效。' />

<Quiz no='130-3' q='大文件上传更合理的架构是？' :options='["应用整体读入再转存","预签名直传对象存储，应用只存元数据","存进数据库 BLOB","放内存缓存"]' answer='1' explain='让大字节流不穿过 Node 进程。' />

<Quiz no='130-4' q='热度榜的计分应该放在？' :options='["每次读请求重算","前端计算","写入侧异步累加 + 周期衰减","数据库触发器"]' answer='2' explain='读路径保持稳定开销。' />


## 这些决策和具体框架无关

这些数据路径上的决策与框架无关，因为约束来自字节与读写模式，不来自路由写法：大文件穿过应用进程，Express 和 Koa 一样会吃满内存；深分页让数据库扫描随偏移量增长，换 ORM 也不会改变执行计划；互动事件同步写库，换任何框架都会把数据库抖动直接暴露给用户；热度在读路径重算，请求量涨十倍时一样会拖垮读延迟。判断一条设计是否稳固，可以问「把框架整个换掉，这条结论还成立吗」——成立的是架构决策，不成立的只是某个库的用法。

业务复杂度上来之后，真正决定可用性的是「数据路径」：大文件不穿过应用、分页不随偏移量变慢、互动事件不阻塞主请求、热度不在读路径重算。这些决策和具体框架无关，换任何技术栈都成立。

第六个里程碑：保持接口不变，把同一业务分别重构成 Koa、Egg 与 Nest。

把预签名状态机连起来：待上传 → 已上传 → 已确认 → 可发布，每步可重入；回调必须校验签名。

<KnowledgeCard title='第 130 讲 · 一页纸速记' :points='["大文件走预签名直传，应用只存元数据与凭证","列表用游标分页，互动按归属鉴权并去重","热度在写入侧异步累加、周期衰减，读路径只取 TopN","订阅关系与分页要按读写模式设计索引"]' :pitfalls='["应用进程接收并转发整个视频文件","深分页用 OFFSET 100000","点赞同步写库再返回"]' summary='第六个里程碑：保持接口不变，把同一业务分别重构成 Koa、Egg 与 Nest。' />


<CheckList id='LESSON-130' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「大文件走预签名直传，应用只存元数据与凭证」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/130-media-platform.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：验证游标边界」：让两条视频的 createdAt 相同，再翻页验证组合游标不重复、不漏项；给游标做可校验的编码。","遇到「应用进程接收并转发整个视频文件」时，能说出原因并给出修正：预签名直传，应用只管元数据"]' />

---

配套示例：`examples/lessons/130-media-platform.mjs`，运行 `node examples/lessons/130-media-platform.mjs` 即可复现本讲主示例。

[上一讲](/projects/data-layer) · [返回课程总目录](/guide/curriculum) · [下一讲](/projects/framework-migration)
