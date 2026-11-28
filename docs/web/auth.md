---
title: 第 080 讲 Session / JWT / OAuth2 与鉴权中间件
description: 能按场景选择会话方案并正确校验令牌；Web 服务与主流框架 · 进阶 · 约 55 分钟
---

# 第 080 讲 · Session / JWT / OAuth2 与鉴权中间件

认证回答「你是谁」，授权回答「你能做什么」。这一讲把 Session、JWT、OAuth2 三种方案的信任模型讲清，并给出令牌校验里最常见的几个致命误用。

<StageHeader stage='Web 服务与主流框架' level='进阶' time='55 分钟' goal='能按场景选择会话方案并正确校验令牌' prereq='第 079 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/080-auth.mjs`，在仓库根目录执行 `node examples/lessons/080-auth.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。
- **进阶练习**：本讲有练习会用到 redis 等外部服务或框架；主示例仍然零依赖可跑。没有环境时先跳过进阶练习，按讲义思路用内置模块做等价推演，不必为了这一讲去搭一套集群。


## 认证回答是谁，授权回答能做什么

认证回答「你是谁」，授权回答「你能做什么」。Session、JWT、OAuth2 是三种不同的信任模型，混用会产生看似登录成功却越权的漏洞。

为什么把 JWT 存在 localStorage 有风险？为什么服务端必须校验签名、过期与签发者？为什么「注销」对无状态令牌不天然成立？

Session 把状态放服务端、Cookie 只带 id，天然可撤销但需共享存储；JWT 把声明签名后交给客户端，无状态易扩展但撤销麻烦；OAuth2 解决第三方在用户授权下访问资源，不是登录协议本身。

填空处要补的是 `timingSafeEqual`。用恒定时间比较签名。普通 === 的比较时间随首个不同字节变化，可能被计时攻击利用。

**签名、过期与签发者校验**

```js
import { createHmac, timingSafeEqual } from 'node:crypto'

const secret = 'demo-secret'
const b64 = o => Buffer.from(JSON.stringify(o)).toString('base64url')
function sign(payload) {
  const head = b64({ alg: 'HS256', typ: 'JWT' })
  const body = b64(payload)
  const sig = createHmac('sha256', secret).update(head + '.' + body).digest('base64url')
  return `${head}.${body}.${sig}`
}
function verify(token, { issuer = 'demo', now = Date.now() / 1000 } = {}) {
  const [h, p, s] = token.split('.')
  const meta = JSON.parse(Buffer.from(h, 'base64url').toString())
  if (meta.alg !== 'HS256') throw new Error('算法不被允许')
  const expected = createHmac('sha256', secret).update(h + '.' + p).digest()
  if (!timingSafeEqual(expected, Buffer.from(s, 'base64url'))) throw new Error('签名不符')
  const claims = JSON.parse(Buffer.from(p, 'base64url').toString())
  if (claims.iss !== issuer) throw new Error('签发者不符')
  if (claims.exp <= now) throw new Error('已过期')
  return claims
}
const now = Math.floor(Date.now() / 1000)
const token = sign({ sub: 'u1', iss: 'demo', exp: now + 60, role: 'user' })
console.log('校验通过:', JSON.stringify(verify(token)))
console.log('过期令牌:', (() => { try { verify(sign({ sub:'u1', iss:'demo', exp: now - 1 })); return '通过' } catch (e) { return e.message } })())
console.log('提示：生产用成熟库，且始终用 timingSafeEqual 比较签名')
```

<OutputBox title='签名、过期与签发者校验 · 运行结果' output='校验通过: {&quot;sub&quot;:&quot;u1&quot;,&quot;iss&quot;:&quot;demo&quot;,&quot;exp&quot;:...,&quot;role&quot;:&quot;user&quot;}\n过期令牌: 已过期\n提示：生产用成熟库，且始终用 timingSafeEqual 比较签名' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## Session、JWT、OAuth2 三种信任模型

三种信任模型的差别在状态放哪：Session 放服务端、Cookie 只带 id；JWT 把签名声明交给客户端；OAuth2 由授权服务器在用户同意后向第三方发放令牌，本身不是登录协议。

「方案对照」按「方案」划分：Session 对应 服务端；JWT 对应 客户端；OAuth2 对应 授权服务器。最后一列「适用」依次是 传统 Web、需要即时下线；微服务、无状态 API；第三方授权与 SSO。

JWT 的安全性完全依赖「服务端真的验签并核对声明」。只 base64 解码就信任 payload、接受客户端指定的 alg、或不校验 aud，都等于把身份交给调用方自报。签名比较必须用恒定时间函数，避免计时侧信道。

「把 JWT 放 localStorage」的根因：XSS 可直接读取。优先 HttpOnly + SameSite Cookie。

动手验证时，「基础：补 aud 与算法白名单」对应的是：给 verify 增加 audience 校验与 alg 白名单，写出针对 alg=none 的拒绝用例。

**方案对照**

| 方案 | 状态 | 撤销 | 适用 |
| --- | --- | --- | --- |
| Session | 服务端 | 容易 | 传统 Web、需要即时下线 |
| JWT | 客户端 | 需黑名单/短过期 | 微服务、无状态 API |
| OAuth2 | 授权服务器 | 令牌可撤销 | 第三方授权与 SSO |


## 无状态换来了撤销难题

无状态令牌的撤销是真实成本：访问令牌短过期（5–15 分钟）、刷新令牌长寿命但可撤销，注销时把 jti 加入黑名单（TTL 设到 exp 为止），或给权限加版本号实时查询。

「JWT 相比 Session 最主要的取舍是？」的正确答案是「服务端无状态易扩展，但撤销与权限变更更麻烦」：无状态是优势也是代价，需要黑名单或短过期补偿。

验证撤销：注销后把 jti 加入黑名单（TTL 到 exp 为止），确认旧访问令牌不能再访问。

动手验证时，「进阶：实现可撤销令牌」对应的是：给 JWT 加 jti 与短过期，用 Redis 黑名单实现即时注销，并说明存储成本。


## 校验清单与存储


验签名（算法固定、拒绝 none）、exp/nbf、iss/aud，密钥要轮换；访问令牌短寿命、刷新令牌长寿命且可撤销。浏览器侧优先 HttpOnly + Secure + SameSite Cookie，避免 XSS 直接读到令牌。

浏览器侧存储优先 HttpOnly + Secure + SameSite Cookie，避免 XSS 直接读到令牌；跨域时配 CORS 白名单与 Vary: Origin。HttpOnly 挡不住 CSRF，两者要一起防。

「不校验 alg 或允许 none」的根因：攻击者可伪造令牌。服务端固定允许的算法白名单。

关于「示例中 exp 为 now-1 的令牌会？」，先自己给出判断再往下看：verify 在签名通过之后仍会核对 exp 与 iss。

关于「三种信任模型」：Session 把状态放服务端、Cookie 只带一个 id，天然可撤销但需共享存储；JWT 把声明签名后交给客户端，服务端无状态、易横向扩展，但撤销与权限变更麻烦；OAuth2 解决的是「第三方在用户授权下访问资源」，不要把它当成登录协议本身。

校验必须覆盖签名、alg 白名单、exp/nbf、iss/aud；签名比较用 timingSafeEqual。访问令牌短过期、刷新令牌可撤销；浏览器侧优先 HttpOnly + Secure + SameSite Cookie。


## 校验清单：签名、exp、iss、aud、alg

「校验 JWT 时必须检查？」的正确答案是「签名、exp、iss/aud 与算法白名单」：少一项都可能让伪造或过期令牌被接受。

把认证与授权分开验证：登录成功后访问他人资源应返回 403 而不是 200；权限降级后旧令牌不能继续访问管理接口。两项分别对应水平越权与权限陈旧。

把校验五项列成清单：签名、alg 白名单、exp/nbf、iss/aud，缺一项就等于把身份交给调用方自报。

关于「校验清单与存储」：验签名（算法固定、拒绝 none）、exp/nbf、iss/aud，密钥要轮换；访问令牌短寿命、刷新令牌长寿命且可撤销。


## timingSafeEqual 与令牌存储

「基础：补 aud 与算法白名单」要验证的是：给 verify 增加 audience 校验与 alg 白名单，写出针对 alg=none 的拒绝用例。动手时把 「白名单写在服务端」、「不要信任 header」 作为观察点。算法来自令牌头，属于不可信输入，必须由服务端限定。

把存储与 CSRF 连起来：HttpOnly 挡 XSS 读取但挡不住 CSRF，SameSite 与 Token 要一起配。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 不校验 alg 或允许 none | 攻击者可伪造令牌 | 服务端固定允许的算法白名单 |
| 令牌长期有效且无刷新机制 | 泄漏后长期可用 | 短过期 + 可撤销刷新令牌 |
| 把 JWT 放 localStorage | XSS 可直接读取 | 优先 HttpOnly + SameSite Cookie |


## 实现短过期 + 可撤销刷新令牌

「令牌长期有效且无刷新机制」的根因：泄漏后长期可用。短过期 + 可撤销刷新令牌。

「进阶：实现可撤销令牌」要验证的是：给 JWT 加 jti 与短过期，用 Redis 黑名单实现即时注销，并说明存储成本。动手时把 「黑名单只保留到 exp 为止」、「刷新令牌单独撤销」 作为观察点。黑名单把无状态方案拉回一点状态，换取可撤销性。

本讲的核心结论：认证与授权是两件事，JWT 只解决前者的一部分；Session 易撤销、JWT 易扩展、OAuth2 管第三方授权；必须验签名、alg 白名单、exp/nbf、iss/aud；短过期 + 可撤销刷新令牌 + HttpOnly Cookie 是浏览器侧默认组合。

<StepBox title='Session / JWT /… · 排查顺序' :steps='[{"title":"排查：不校验 alg 或允许 none","body":"根因：攻击者可伪造令牌。修正：服务端固定允许的算法白名单。"},{"title":"排查：令牌长期有效且无刷新机制","body":"根因：泄漏后长期可用。修正：短过期 + 可撤销刷新令牌。"},{"title":"排查：把 JWT 放 localStorage","body":"根因：XSS 可直接读取。修正：优先 HttpOnly + SameSite Cookie。"}]' startLabel='从第一步开始' />

<Exercise title='基础：补 aud 与算法白名单' task='给 verify 增加 audience 校验与 alg 白名单，写出针对 alg=none 的拒绝用例。' :hints='["白名单写在服务端","不要信任 header"]' solution='if (![&#39;HS256&#39;,&#39;RS256&#39;].includes(meta.alg)) throw new Error(&#39;bad alg&#39;)' explain='算法来自令牌头，属于不可信输入，必须由服务端限定。' />

<Exercise title='进阶：实现可撤销令牌' task='给 JWT 加 jti 与短过期，用 Redis 黑名单实现即时注销，并说明存储成本。' :hints='["黑名单只保留到 exp 为止","刷新令牌单独撤销"]' solution='await redis.set(`revoked:${jti}`, &#39;1&#39;, { EX: ttl })' explain='黑名单把无状态方案拉回一点状态，换取可撤销性。' />

<Predict no='080-1' q='示例中 exp 为 now-1 的令牌会？' :options='["校验通过","被自动续期","抛「已过期」","返回 undefined"]' answer='2' output='抛「已过期」' explain='verify 在签名通过之后仍会核对 exp 与 iss。' />

<FillBlank no='080-2' tpl='if (!___(expected, actualSig)) throw new Error(&#39;签名不符&#39;)' :answers='["timingSafeEqual"]' hint='用恒定时间比较签名。' explain='普通 === 的比较时间随首个不同字节变化，可能被计时攻击利用。' />

<Quiz no='080-3' q='JWT 相比 Session 最主要的取舍是？' :options='["一定更安全","不需要 HTTPS","体积更小","服务端无状态易扩展，但撤销与权限变更更麻烦"]' answer='3' explain='无状态是优势也是代价，需要黑名单或短过期补偿。' />

<Quiz no='080-4' q='校验 JWT 时必须检查？' :options='["签名、exp、iss/aud 与算法白名单","只要能 base64 解码","只要长度","只要 sub"]' answer='0' explain='少一项都可能让伪造或过期令牌被接受。' />


## 少校验一项，身份就交给调用方自报

JWT 校验清单有五项：签名、alg 白名单（拒绝 none 与算法混淆）、exp/nbf、iss、aud。少校验一项就等于把身份交给调用方自报；签名比较用 timingSafeEqual 避免计时侧信道。

鉴权闭环完成，下一讲处理实时通信：WebSocket、SSE 与长轮询。

收束时把这一讲与第 95 讲授权、第 129 讲注册登录链路连起来：认证只是第一道门。

<KnowledgeCard title='第 080 讲 · 一页纸速记' :points='["认证与授权是两件事，JWT 只解决前者的一部分","Session 易撤销、JWT 易扩展、OAuth2 管第三方授权","必须验签名、alg 白名单、exp/nbf、iss/aud","短过期 + 可撤销刷新令牌 + HttpOnly Cookie 是浏览器侧默认组合"]' :pitfalls='["不校验 alg 或允许 none","令牌长期有效且无刷新机制","把 JWT 放 localStorage"]' summary='鉴权闭环完成，下一讲处理实时通信：WebSocket、SSE 与长轮询。' />


<CheckList id='LESSON-080' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「认证与授权是两件事，JWT 只解决前者的一部分」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/080-auth.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：补 aud 与算法白名单」：给 verify 增加 audience 校验与 alg 白名单，写出针对 alg=none 的拒绝用例。","遇到「不校验 alg 或允许 none」时，能说出原因并给出修正：服务端固定允许的算法白名单"]' />

---

配套示例：`examples/lessons/080-auth.mjs`，运行 `node examples/lessons/080-auth.mjs` 即可复现本讲主示例。

[上一讲](/web/rest-openapi) · [返回课程总目录](/guide/curriculum) · [下一讲](/web/realtime)
