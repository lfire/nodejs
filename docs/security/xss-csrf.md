---
title: 第 094 讲 XSS / CSRF / CORS / CSP 的防线
description: 能配置响应头与令牌校验形成纵深防御；安全与稳定性 · 进阶 · 约 55 分钟
---

# 第 094 讲 · XSS / CSRF / CORS / CSP 的防线

XSS、CSRF、CORS、CSP 常常被混成一团，其实分别管「脚本能不能执行」「请求是不是用户本意」「谁能读取响应」「允许加载什么资源」。这一讲按职责拆开并给出服务端配置清单。

<StageHeader stage='安全与稳定性' level='进阶' time='55 分钟' goal='能配置响应头与令牌校验形成纵深防御' prereq='第 080 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/094-xss-csrf.mjs`，在仓库根目录执行 `node examples/lessons/094-xss-csrf.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 四种机制管的根本不是同一件事

为什么 HttpOnly Cookie 挡不住 CSRF？为什么 CORS 配 Access-Control-Allow-Origin: * 还带凭证会出错？为什么 CSP 是最后一道而不是第一道防线？

XSS、CSRF、CORS、CSP 常被混成一团，其实分别管脚本能否执行、请求是否用户本意、谁能读取跨源响应、允许加载什么资源。

四种机制管的层次不同：输出转义与 CSP 管脚本能否执行，SameSite/Token 管请求是否出自用户本意，CORS 管浏览器能否读取跨源响应，HttpOnly 管 JS 能否读到 Cookie。把它们混为一谈会互相误替代。

「四者职责」按「机制」划分：输出转义 / CSP 对应 XSS 脚本执行；SameSite / CSRF Token 对应 跨站伪冒请求；CORS 对应 浏览器读取跨源响应。后面几项同样落在这套划分里：HttpOnly Cookie 对应 JS 读取令牌。最后一列「不防什么」依次是 CSRF；XSS（XSS 可绕过 Token）；服务端越权；浏览器自动携带造成的 CSRF。

XSS 的第一道防线是按输出上下文转义：HTML 文本、属性、URL、JS 字符串、CSS 的转义规则都不同，用一个通用 escape 函数往往不够。CSP 限制可执行脚本来源，是纵深防御最后一层，不能替代转义。

**一组响应头与转义示例**

```js
function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]))
}
// 不截断：XSS 转义必须看到完整结果，半截字符串看不出闭合标签有没有被处理
console.log('上下文转义:', escapeHtml('<script>alert(1)</script>'))

const headers = {
  'content-security-policy': "default-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none'",
  'x-content-type-options': 'nosniff',
  'referrer-policy': 'strict-origin-when-cross-origin',
  'strict-transport-security': 'max-age=31536000; includeSubDomains',
  'set-cookie': 'sid=...; HttpOnly; Secure; SameSite=Lax',
}
console.log('安全响应头:')
for (const [k, v] of Object.entries(headers)) console.log(' ', k + ':', v)

const allowedOrigins = new Set(['https://app.example.com'])
function cors(origin, withCredentials) {
  if (!allowedOrigins.has(origin)) return null
  if (withCredentials && origin === '*') return null
  return { 'access-control-allow-origin': origin, vary: 'Origin' }
}
console.log('CORS 白名单命中:', JSON.stringify(cors('https://app.example.com', true)))
console.log('CORS 未命中:', cors('https://evil.example.com', true))
```

<OutputBox title='一组响应头与转义示例 · 运行结果' output='上下文转义: &lt;script&gt;alert(1)&lt;/script&gt;\n安全响应头:\n  content-security-policy: default-src &#39;self&#39;; script-src &#39;self&#39;; object-src &#39;none&#39;; frame-ancestors &#39;none&#39;\n  x-content-type-options: nosniff\n  referrer-policy: strict-origin-when-cross-origin\n  strict-transport-security: max-age=31536000; includeSubDomains\n  set-cookie: sid=...; HttpOnly; Secure; SameSite=Lax\nCORS 白名单命中: {&quot;access-control-allow-origin&quot;:&quot;https://app.example.com&quot;,&quot;vary&quot;:&quot;Origin&quot;}\nCORS 未命中: null' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**四者职责**

| 机制 | 防什么 | 不防什么 |
| --- | --- | --- |
| 输出转义 / CSP | XSS 脚本执行 | CSRF |
| SameSite / CSRF Token | 跨站伪冒请求 | XSS（XSS 可绕过 Token） |
| CORS | 浏览器读取跨源响应 | 服务端越权 |
| HttpOnly Cookie | JS 读取令牌 | 浏览器自动携带造成的 CSRF |


### 按输出上下文转义是第一位

**XSS 与 CSP**

XSS 让攻击者脚本在页面上下文执行，根因是把不可信内容当 HTML/JS/URL/属性输出。按输出上下文转义、用 textContent、避免 innerHTML；CSP 限制可执行脚本来源，是纵深防御的最后一层，不能替代转义。


### SameSite 与 Token 才是 CSRF 防线

**CSRF / CORS / Cookie**

CSRF 利用浏览器自动携带 Cookie 的特点发起跨站请求，靠 SameSite、CSRF Token 与二次校验防护；CORS 控制的是「浏览器是否允许前端读取跨源响应」，不是服务端访问控制。带凭证时不能用通配符 origin，要显式白名单并配 Vary: Origin。

带凭证时不能用通配符 origin，要显式白名单并配 Vary: Origin。HttpOnly 挡不住 CSRF，CSP 替代不了转义。响应头与安全 Cookie 属性要一起配置并覆盖静态资源与错误响应。


## CORS 不是服务端访问控制

按输出上下文转义是 XSS 的第一道防线，CSP 是纵深防御的最后一层；CSRF 利用浏览器自动携带 Cookie，靠 SameSite 与 Token 防护；CORS 控制浏览器读取权限，不是服务端访问控制。

填空处要补的是 `SameSite`。限制跨站请求携带 Cookie。Lax 覆盖大多数场景，严格要求可用 Strict，跨站需要显式 None + Secure。

CORS 只控制浏览器读取，不是服务端访问控制；带 credentials 时不能用 Access-Control-Allow-Origin: *，要显式回显白名单 origin 并配 Vary: Origin，否则缓存会把一个站点的策略发给另一个站点。

「CORS 控制的是？」的正确答案是「浏览器是否允许前端读取响应」：请求仍会到达服务端，CORS 不是访问控制。

「用 CORS 白名单当接口鉴权」的根因：非浏览器客户端可直接调用。服务端仍需认证授权。

动手验证时，「基础：配置安全响应头」对应的是：给一个 Express/原生服务加上示例里的五个响应头，并用 curl -I 验证。


## 带凭证时必须回显具体 origin

「带凭证时用 Allow-Origin: *」的根因：浏览器拒绝，且语义上过度放行。显式回显白名单 origin + Vary。

关于「带 credentials 的请求使用 Access-Control-Allow-Origin: * 会？」，先自己给出判断再往下看：必须显式回显具体 origin 并允许 credentials。

「只靠 CSP 不转义」的根因：内联脚本与 DOM 型 XSS 仍有缺口。按上下文转义为主，CSP 兜底。

「CSRF 利用的是？」的正确答案是「浏览器自动携带 Cookie 发起跨站请求」：所以 SameSite 与 Token 才是对应防线。

把 CORS 白名单与 Vary: Origin 连起来：带凭证时不能通配，否则缓存会串味。

动手验证时，「进阶：实现双提交 CSRF Token」对应的是：下发不可被 JS 读取方式之外的令牌，服务端比对后放行写操作，并说明 XSS 为何能绕过它。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 用 CORS 白名单当接口鉴权 | 非浏览器客户端可直接调用 | 服务端仍需认证授权 |
| 带凭证时用 Allow-Origin: * | 浏览器拒绝，且语义上过度放行 | 显式回显白名单 origin + Vary |
| 只靠 CSP 不转义 | 内联脚本与 DOM 型 XSS 仍有缺口 | 按上下文转义为主，CSP 兜底 |


## CSP 先用 Report-Only 观察

响应头建议成一整套：nosniff、Referrer-Policy、HSTS、frame-ancestors、CSP。先用 Content-Security-Policy-Report-Only 观察再强制，避免一次上线打断线上页面；记得静态资源与错误响应也要带头。

「基础：配置安全响应头」要验证的是：给一个 Express/原生服务加上示例里的五个响应头，并用 curl -I 验证。动手时把 「HSTS 只在 HTTPS 下发」、「CSP 先用 Report-Only 观察」 作为观察点。先观察再强制，能避免 CSP 一次性打断线上页面。

验证 CSP：先用 Report-Only 观察违规报告，再逐步收紧 script-src 与 frame-ancestors，避免一次上线打断页面。

「进阶：实现双提交 CSRF Token」要验证的是：下发不可被 JS 读取方式之外的令牌，服务端比对后放行写操作，并说明 XSS 为何能绕过它。动手时把 「Token 绑定会话」、「写操作统一校验」 作为观察点。CSRF 防线的前提是页面本身没被 XSS 攻破，这正是纵深防御的含义。

把上下文转义分类记：HTML 文本、属性、URL、JS 字符串、CSS 的转义规则不同，一个通用函数往往不够。

关于「XSS 与 CSP」：XSS 让攻击者脚本在页面上下文执行，根因是把不可信内容当 HTML/JS/URL/属性输出。

<CheckList id='L094' title='第 094 讲 · 落地自检' :items='["验证「用 CORS 白名单当接口鉴权」不会复现：服务端仍需认证授权","验证「带凭证时用 Allow-Origin: *」不会复现：显式回显白名单 origin + Vary","完成练习「基础：配置安全响应头」"]' />

<StepBox title='XSS / CSRF / CORS /… · 排查顺序' :steps='[{"title":"排查：用 CORS 白名单当接口鉴权","body":"根因：非浏览器客户端可直接调用。修正：服务端仍需认证授权。"},{"title":"排查：带凭证时用 Allow-Origin: *","body":"根因：浏览器拒绝，且语义上过度放行。修正：显式回显白名单 origin + Vary。"},{"title":"排查：只靠 CSP 不转义","body":"根因：内联脚本与 DOM 型 XSS 仍有缺口。修正：按上下文转义为主，CSP 兜底。"}]' startLabel='从第一步开始' />

<Exercise title='基础：配置安全响应头' task='给一个 Express/原生服务加上示例里的五个响应头，并用 curl -I 验证。' :hints='["HSTS 只在 HTTPS 下发","CSP 先用 Report-Only 观察"]' solution='res.setHeader(&#39;x-content-type-options&#39;, &#39;nosniff&#39;)' explain='先观察再强制，能避免 CSP 一次性打断线上页面。' />

<Exercise title='进阶：实现双提交 CSRF Token' task='下发不可被 JS 读取方式之外的令牌，服务端比对后放行写操作，并说明 XSS 为何能绕过它。' :hints='["Token 绑定会话","写操作统一校验"]' solution='if (req.headers[&#39;x-csrf-token&#39;] !== session.csrf) return 403' explain='CSRF 防线的前提是页面本身没被 XSS 攻破，这正是纵深防御的含义。' />

<Predict no='094-1' q='带 credentials 的请求使用 Access-Control-Allow-Origin: * 会？' :options='["被浏览器拒绝","正常工作","自动降级","只警告"]' answer='0' output='被浏览器拒绝' explain='必须显式回显具体 origin 并允许 credentials。' />

<FillBlank no='094-2' tpl='Set-Cookie: sid=...; HttpOnly; Secure; ___=Lax' :answers='["SameSite"]' hint='限制跨站请求携带 Cookie。' explain='Lax 覆盖大多数场景，严格要求可用 Strict，跨站需要显式 None + Secure。' />

<Quiz no='094-3' q='CSRF 利用的是？' :options='["脚本注入","浏览器自动携带 Cookie 发起跨站请求","证书缺陷","DNS 劫持"]' answer='1' explain='所以 SameSite 与 Token 才是对应防线。' />

<Quiz no='094-4' q='CORS 控制的是？' :options='["服务端是否处理请求","用户是否登录","浏览器是否允许前端读取响应","数据库权限"]' answer='2' explain='请求仍会到达服务端，CORS 不是访问控制。' />


## HttpOnly 挡不住 CSRF，CSP 替代不了转义

这些机制处在不同层次：转义与 CSP 管内容，SameSite/Token 管请求来源，CORS 管浏览器读取权限，Cookie 属性管令牌可见性。把它们当成同一类「安全配置」容易互相误替代，例如以为 HttpOnly 能挡 CSRF，或以为 CORS 白名单等价于接口鉴权。

CSRF 利用浏览器自动携带 Cookie，HttpOnly 完全挡不住；靠 SameSite=Lax/Strict 与 CSRF Token 防护。Token 要绑定会话、写操作统一校验，并说明 XSS 为何能绕过它——这正是纵深防御的含义。

本讲的核心结论：XSS 靠按上下文转义，CSP 是最后一层；CSRF 靠 SameSite + Token，HttpOnly 不能替代；CORS 只管浏览器读取响应，不是鉴权；带凭证必须显式 origin 白名单 + Vary: Origin。

收束时把四种机制与第 80 讲 Cookie、第 99 讲安全头串起来：浏览器侧防线是一整套，不是单个响应头。

关于「CSRF / CORS / Cookie」：CSRF 利用浏览器自动携带 Cookie 的特点发起跨站请求，靠 SameSite、CSRF Token 与二次校验防护；CORS 控制的是「浏览器是否允许前端读取跨源响应」，不是服务端访问控制。

<KnowledgeCard title='第 094 讲 · 一页纸速记' :points='["XSS 靠按上下文转义，CSP 是最后一层","CSRF 靠 SameSite + Token，HttpOnly 不能替代","CORS 只管浏览器读取响应，不是鉴权","带凭证必须显式 origin 白名单 + Vary: Origin"]' :pitfalls='["用 CORS 白名单当接口鉴权","带凭证时用 Allow-Origin: *","只靠 CSP 不转义"]' summary='跨站防线齐了，下一讲把认证与授权分开处理越权问题。' />


<CheckList id='LESSON-094' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「XSS 靠按上下文转义，CSP 是最后一层」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/094-xss-csrf.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：配置安全响应头」：给一个 Express/原生服务加上示例里的五个响应头，并用 curl -I 验证。","遇到「用 CORS 白名单当接口鉴权」时，能说出原因并给出修正：服务端仍需认证授权"]' />

---

配套示例：`examples/lessons/094-xss-csrf.mjs`，运行 `node examples/lessons/094-xss-csrf.mjs` 即可复现本讲主示例。

[上一讲](/security/injection) · [返回课程总目录](/guide/curriculum) · [下一讲](/security/authz)
