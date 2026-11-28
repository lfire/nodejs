---
title: 第 129 讲 实战四：持久化、校验与 JWT 鉴权
description: 能把注册登录、校验与令牌串成完整闭环；工程实战贯穿线 · 高阶 · 约 65 分钟
---

# 第 129 讲 · 实战四：持久化、校验与 JWT 鉴权

把内存 repository 换成 MongoDB，补上边界校验、密码哈希与 JWT 鉴权。这一步把 L8/L9/L10 的能力接进同一条业务链路，并第一次面对「外部依赖失败」的真实处理。

<StageHeader stage='工程实战贯穿线' level='高阶' time='65 分钟' goal='能把注册登录、校验与令牌串成完整闭环' prereq='第 085 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/129-data-layer.mjs`，在仓库根目录执行 `node examples/lessons/129-data-layer.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **贯穿项目落点**：这一讲是七个里程碑之一，示例是同一套系统的一次快照，不是独立小脚本。按[L14 阶段导览](/projects/)的目录约定把它搬进自己的仓库，再用同一组契约测试证明行为没变。
- **时间怎么分配**：这一讲标注约 65 分钟，建议 20 分钟读讲义、32 分钟跑与改示例、13 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。
- **进阶练习**：本讲有练习会用到 redis 等外部服务或框架；主示例仍然零依赖可跑。没有环境时先跳过进阶练习，按讲义思路用内置模块做等价推演，不必为了这一讲去搭一套集群。


## 第四个里程碑：把不可信输入变成可信身份

第四个里程碑：把不可信输入变成可信身份。注册、登录、校验、密码哈希与令牌校验要串成一条完整链路。

密码为什么不能只做一次哈希？注册与登录的错误信息为什么要统一？令牌校验该放在哪一层？数据库连接失败时服务应该启动吗？

这条链路把「不可信输入 → 可信身份 → 受保护资源」串起来：校验在最外层，密码比较用恒定时间，令牌短过期，授权按资源归属。每一层都不能被上一层替代——例如登录成功只证明身份，不代表能访问他人订单。

密码存储不能用快速哈希：MD5/SHA 系列适合校验完整性，不适合抗暴力破解。scrypt/argon2 有内存与迭代成本参数，登录比对用 timingSafeEqual 避免计时侧信道。

**里程碑验收**

| 项 | 判据 | 能力 |
| --- | --- | --- |
| 边界校验 | 非法输入 400 且不进业务层 | zod |
| 密码存储 | 加盐慢哈希，库中无明文 | crypto |
| 重复注册 | 唯一索引兜底返回 409 | MongoDB |
| 鉴权 + 授权 | 401/403 区分、越权被拒 | JWT + 归属 |


## 边界校验、加盐慢哈希、唯一索引

「里程碑验收」按「项」划分：边界校验 对应 非法输入 400 且不进业务层；密码存储 对应 加盐慢哈希，库中无明文；重复注册 对应 唯一索引兜底返回 409。后面几项同样落在这套划分里：鉴权 + 授权 对应 401/403 区分、越权被拒。最后一列「能力」依次是 zod；crypto；MongoDB；JWT + 归属。

并发注册的最终防线是 email 唯一索引：应用层「先查有没有」在两个请求同时到达时都会通过。捕获唯一冲突后返回 409，而不是把数据库错误直接抛给客户端。

填空处要补的是 `timingSafeEqual`。恒定时间比较密码摘要。普通比较的时间差可能构成计时侧信道。

本讲的核心结论：边界校验 → 加盐慢哈希 → 唯一索引 → 短过期 JWT → 按资源授权；登录错误文案统一，密码比较用恒定时间；401 与 403 语义分开，认证不等于授权；启动期校验依赖，失败快速退出。

动手验证时，「基础：补刷新令牌」对应的是：实现短过期访问令牌 + 可撤销刷新令牌，并说明注销时如何即时失效。


## 注册并发靠唯一约束兜底

**持久化与边界**

用 Mongoose 定义用户模型并对 email 建唯一索引；zod 在控制器边界校验输入；密码用 scrypt/argon2 加盐哈希（不用快速哈希），登录时恒定时间比对。唯一索引是并发注册不产生重复账号的最后防线。

关于「示例中 `authorize(token, 2)` 会？」，先自己给出判断再往下看：`token.sub` 是 1，与资源归属 2 不一致。

「进阶：加注册幂等」要验证的是：为注册接口加 Idempotency-Key，模拟重复提交只创建一个用户。动手时把 「唯一索引兜底」、「冲突返回首次结果」 作为观察点。接口幂等与数据唯一约束要一起做。

验证并发注册：两个请求同一 email 同时到达，捕获唯一冲突返回 409，而不是抛数据库错误。


### 鉴权链路


登录成功后签发短过期 JWT，鉴权中间件校验签名/exp/iss 后把用户信息挂到请求上下文；受保护路由再按资源归属做授权。启动阶段校验数据库连通性，失败即退出而不是带病运行。


## 签发的短过期令牌怎么校验

zod 在边界校验输入，密码用 scrypt/argon2 加盐慢哈希，登录时恒定时间比对，email 唯一索引兜住并发注册。登录成功签发短过期 JWT，鉴权中间件校验签名/exp/iss 后把身份挂到上下文。

边界校验到可信身份的链路：zod 校验输入 → scrypt/argon2 加盐慢哈希 → 恒定时间比对 → 签发短过期 JWT → 鉴权中间件校验签名/exp/iss → 按资源归属授权。每一环都不能被上一环替代。

「数据库连不上仍启动服务」的根因：请求进来才大面积失败。启动期校验并快速失败。

把鉴权和后续连起来：第 95 讲的授权边界在这里落地（认证 ≠ 授权）；第 130 讲的上传凭证走同一套校验链。身份体系一旦留洞，后面所有模块的防线都要打折。

**注册 / 登录 / 鉴权的状态机**

```js
import { scryptSync, timingSafeEqual, randomUUID } from 'node:crypto'

const users = new Map()          // 真实项目换成 MongoDB + 唯一索引
// 用带迭代与内存成本的慢哈希；MD5/SHA 这类快速哈希不能用来存密码
function hash(pw, salt) { return scryptSync(pw, salt, 32) }
function register(email, pw) {
  if (!/^[^@]+@[^@]+\.[^@]+$/.test(email)) throw Object.assign(new Error('bad email'), { status: 400 })
  if (!pw || pw.length < 8) throw Object.assign(new Error('weak password'), { status: 400 })
  if (users.has(email)) throw Object.assign(new Error('email exists'), { status: 409 })
  const salt = randomUUID()
  users.set(email, { salt, digest: hash(pw, salt), id: users.size + 1 })
  return { id: users.size }
}
function login(email, pw) {
  const u = users.get(email)
  if (!u) throw Object.assign(new Error('invalid credentials'), { status: 401 })
  const ok = timingSafeEqual(u.digest, hash(pw, u.salt))
  if (!ok) throw Object.assign(new Error('invalid credentials'), { status: 401 })
  // 最小模型：只演示 sub/iss/exp 三个字段，没有签名；真实 JWT 必须签名并校验签名
  return { sub: String(u.id), iss: 'demo', exp: Math.floor(Date.now() / 1000) + 60 }
}
function authorize(token, resourceOwner) {
  if (!token || token.exp <= Date.now() / 1000 || token.iss !== 'demo')
    throw Object.assign(new Error('unauthorized'), { status: 401 })
  if (token.sub !== String(resourceOwner)) throw Object.assign(new Error('forbidden'), { status: 403 })
  return true
}
console.log('注册:', JSON.stringify(register('a@x.com', 'password123')))
const token = login('a@x.com', 'password123')
console.log('登录签发:', token.iss, 'exp 有效:', token.exp > Date.now() / 1000)
console.log('同资源授权:', authorize(token, 1))
console.log('他人资源:', (() => { try { authorize(token, 2); return '通过' } catch (e) { return e.message } })())
console.log('统一错误文案可避免账号枚举；唯一索引兜并发注册')
```

<OutputBox title='注册 / 登录 / 鉴权的状态机 · 运行结果' output='注册: {&quot;id&quot;:1}\n登录签发: demo exp 有效: true\n同资源授权: true\n他人资源: forbidden\n统一错误文案可避免账号枚举；唯一索引兜并发注册' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 认证通过不等于有权访问资源

「用户不存在与密码错误给不同提示」的根因：账号枚举漏洞。统一 401 文案。

「登录成功后访问他人资源应返回？」的正确答案是「403」：身份已确认但不具备该资源的权限，应返回 403。

用户不存在与密码错误给统一 401 文案，避免账号枚举。启动期校验数据库连通性，失败快速退出；认证通过之后还要按资源归属做授权。

把启动校验连起来：数据库连不上即退出，避免带病运行后请求大面积失败。

动手验证时，「进阶：加注册幂等」对应的是：为注册接口加 Idempotency-Key，模拟重复提交只创建一个用户。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 用快速哈希存密码 | 暴力破解成本过低 | 用 scrypt/argon2 加盐 |
| 用户不存在与密码错误给不同提示 | 账号枚举漏洞 | 统一 401 文案 |
| 数据库连不上仍启动服务 | 请求进来才大面积失败 | 启动期校验并快速失败 |


## 补刷新令牌与注册幂等

「并发重复注册最终靠什么兜底？」的正确答案是「数据库唯一索引」：先查后写在并发下不可靠。

「用快速哈希存密码」的根因：暴力破解成本过低。用 scrypt/argon2 加盐。

「基础：补刷新令牌」要验证的是：实现短过期访问令牌 + 可撤销刷新令牌，并说明注销时如何即时失效。动手时把 「刷新令牌持久化」、「黑名单或版本号」 作为观察点。无状态访问令牌的撤销需要一点状态。

把慢哈希参数连起来：scrypt/argon2 的内存与迭代成本决定抗爆破能力，登录比对用 timingSafeEqual。

关于「持久化与边界」：用 Mongoose 定义用户模型并对 email 建唯一索引；zod 在控制器边界校验输入；密码用 scrypt/argon2 加盐哈希（不用快速哈希），登录时恒定时间比对。

<StepBox title='持久化、校验与 JWT 鉴权 · 排查顺序' :steps='[{"title":"排查：用快速哈希存密码","body":"根因：暴力破解成本过低。修正：用 scrypt/argon2 加盐。"},{"title":"排查：用户不存在与密码错误给不同提示","body":"根因：账号枚举漏洞。修正：统一 401 文案。"},{"title":"排查：数据库连不上仍启动服务","body":"根因：请求进来才大面积失败。修正：启动期校验并快速失败。"}]' startLabel='从第一步开始' />

<CheckList id='L129' title='第 129 讲 · 落地自检' :items='["验证「用快速哈希存密码」不会复现：用 scrypt/argon2 加盐","验证「用户不存在与密码错误给不同提示」不会复现：统一 401 文案","完成练习「基础：补刷新令牌」"]' />

<Exercise title='基础：补刷新令牌' task='实现短过期访问令牌 + 可撤销刷新令牌，并说明注销时如何即时失效。' :hints='["刷新令牌持久化","黑名单或版本号"]' solution='await redis.set(`refresh:${jti}`, &#39;1&#39;, { EX: ttl })' explain='无状态访问令牌的撤销需要一点状态。' />

<Exercise title='进阶：加注册幂等' task='为注册接口加 Idempotency-Key，模拟重复提交只创建一个用户。' :hints='["唯一索引兜底","冲突返回首次结果"]' solution='CREATE UNIQUE INDEX ON users(email)' explain='接口幂等与数据唯一约束要一起做。' />

<Predict no='129-1' q='示例中 authorize(token, 2) 会？' :options='["通过","抛 forbidden","抛 unauthorized","返回 undefined"]' answer='1' output='抛 forbidden' explain='token.sub 是 1，与资源归属 2 不一致。' />

<FillBlank no='129-2' tpl='if (!___(u.digest, hash(pw, u.salt))) throw ...' :answers='["timingSafeEqual"]' hint='恒定时间比较密码摘要。' explain='普通比较的时间差可能构成计时侧信道。' />

<Quiz no='129-3' q='并发重复注册最终靠什么兜底？' :options='["应用层先查一次","更长的密码","数据库唯一索引","限流"]' answer='2' explain='先查后写在并发下不可靠。' />

<Quiz no='129-4' q='登录成功后访问他人资源应返回？' :options='["200","401","404","403"]' answer='3' explain='身份已确认但不具备该资源的权限，应返回 403。' />


## 启动期校验依赖，失败快速退出

登录错误文案要统一为「账号或密码错误」，否则响应差异会变成账号枚举接口。启动期校验数据库连通性，失败快速退出，避免带病运行后请求大面积失败。

第五个里程碑：把业务扩展成视频平台，引入上传、VoD 与 Redis 热度。

收束时把这一讲与第 95 讲授权、第 130 讲上传凭证连起来：身份体系留洞，后面所有模块防线都打折。

<KnowledgeCard title='第 129 讲 · 一页纸速记' :points='["边界校验 → 加盐慢哈希 → 唯一索引 → 短过期 JWT → 按资源授权","登录错误文案统一，密码比较用恒定时间","401 与 403 语义分开，认证不等于授权","启动期校验依赖，失败快速退出"]' :pitfalls='["用快速哈希存密码","用户不存在与密码错误给不同提示","数据库连不上仍启动服务"]' summary='第五个里程碑：把业务扩展成视频平台，引入上传、VoD 与 Redis 热度。' />


<CheckList id='LESSON-129' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「边界校验 → 加盐慢哈希 → 唯一索引 → 短过期 JWT → 按资源授权」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/129-data-layer.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：补刷新令牌」：实现短过期访问令牌 + 可撤销刷新令牌，并说明注销时如何即时失效。","遇到「用快速哈希存密码」时，能说出原因并给出修正：用 scrypt/argon2 加盐"]' />

---

配套示例：`examples/lessons/129-data-layer.mjs`，运行 `node examples/lessons/129-data-layer.mjs` 即可复现本讲主示例。

[上一讲](/projects/express-refactor) · [返回课程总目录](/guide/curriculum) · [下一讲](/projects/media-platform)
