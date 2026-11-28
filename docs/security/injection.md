---
title: 第 093 讲 注入、SSRF、路径遍历与原型污染
description: 能识别并堵住四类高频注入路径；安全与稳定性 · 进阶 · 约 55 分钟
---

# 第 093 讲 · 注入、SSRF、路径遍历与原型污染

注入类漏洞的共同结构是「把数据当成代码或路径解释」。这一讲把 SQL/命令注入、SSRF、路径遍历与原型污染放在同一个模型下，给出各自不可绕过的防线。

<StageHeader stage='安全与稳定性' level='进阶' time='55 分钟' goal='能识别并堵住四类高频注入路径' prereq='第 090 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/093-injection.mjs`，在仓库根目录执行 `node examples/lessons/093-injection.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 注入都是数据被当成指令解释

注入类漏洞的共同结构是「把数据当成代码或路径解释」。四类高频注入看似不同，防线其实同构。

为什么参数化查询能挡注入而字符串拼接不能？为什么禁掉 127.0.0.1 还挡不住 SSRF？为什么 `Object.assign` 合并用户输入会污染原型？

四类注入的共同结构是「数据被当成指令或路径解释」：SQL 用参数化查询让值不参与语法解析；命令用 execFile + 数组参数而不是拼 shell；路径用 resolve 后校验前缀；递归合并对象要拒绝 __proto__/constructor/prototype 键。

**四类注入的最小防线**

```js
import path from 'node:path'

// ① 路径遍历：resolve 后校验前缀
const ROOT = '/srv/uploads'
function safeJoin(userPath) {
  const full = path.resolve(ROOT, userPath)
  if (!full.startsWith(ROOT + path.sep)) throw new Error('路径越界')
  return full
}
console.log('合法:', safeJoin('a/b.txt').startsWith(ROOT))
console.log('越界:', (() => { try { safeJoin('../../etc/passwd'); return '通过' } catch (e) { return e.message } })())

// ② 原型污染：拒绝危险键 + 无原型对象
function safeMerge(target, input) {
  const out = Object.assign(Object.create(null), target)
  for (const [k, v] of Object.entries(input)) {
    if (['__proto__', 'constructor', 'prototype'].includes(k)) continue
    out[k] = v
  }
  return out
}
const merged = safeMerge({ role: 'user' }, JSON.parse('{"__proto__":{"admin":true},"name":"A"}'))
console.log('合并结果:', JSON.stringify(merged), '全局未被污染:', ({}).admin === undefined)

// ③ SSRF：协议 + 解析后 IP 白名单（示意）
const allowed = u => ['http:', 'https:'].includes(u.protocol) && !/^(127\.|169\.254\.|10\.|192\.168\.)/.test(u.hostname)
console.log('公网 URL 可放行:', allowed(new URL('https://example.com')))
console.log('内网 URL 被拒:', !allowed(new URL('http://169.254.169.254/latest')))
console.log('④ SQL 注入防线：参数化查询，值永远不参与语法解析')
```

<OutputBox title='四类注入的最小防线 · 运行结果' output='合法: true\n越界: 路径越界\n合并结果: {&quot;role&quot;:&quot;user&quot;,&quot;name&quot;:&quot;A&quot;} 全局未被污染: true\n公网 URL 可放行: true\n内网 URL 被拒: true\n④ SQL 注入防线：参数化查询，值永远不参与语法解析' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## SQL、命令、路径三条硬防线

「注入与防线」按「类型」划分：SQL 对应 字符串拼 WHERE；命令 对应 `exec('cmd ' + input)`；路径遍历 对应 root + userPath。后面几项同样落在这套划分里：原型污染 对应 递归 merge 输入；SSRF 对应 直接 `fetch(input)`。最后一列「正确防线」依次是 参数化查询 / 预编译；execFile + 数组参数；resolve 后校验前缀；拒绝危险键 + null 原型。

**SQL / 命令 / 路径**

SQL 用参数化查询让值永远不被当作语法；命令执行用 execFile + 数组参数而不是拼 shell；文件路径用 `path.resolve` 后校验是否仍在允许的根目录内，并拒绝 .. 与绝对路。白名单比黑名单可靠。

填空处要补的是 `resolve`。把相对路径解析成绝对路径再做前缀校验。先 resolve 再判断，才能挡住 .. 与绝对路径两类绕过。

「用黑名单过滤 ../」的根因：编码与绝对路径可绕过。resolve 后校验前缀白名单。

动手验证时，「基础：补 IPv6 与重定向防护」对应的是：扩展 SSRF 校验，覆盖 ::1、fd00::/8 与 fetch 的 redirect 逐跳检查。

**注入与防线**

| 类型 | 错误写法 | 正确防线 |
| --- | --- | --- |
| SQL | 字符串拼 WHERE | 参数化查询 / 预编译 |
| 命令 | `exec('cmd ' + input)` | execFile + 数组参数 |
| 路径遍历 | root + userPath | resolve 后校验前缀 |
| 原型污染 | 递归 merge 输入 | 拒绝危险键 + null 原型 |
| SSRF | 直接 `fetch(input)` | 协议/IP 白名单 + 逐跳校验 |


## 参数化查询让值不参与语法

SQL 用参数化查询让值不参与语法解析；命令执行用 execFile 加数组参数而不是拼 shell；路径用 resolve 后校验前缀白名单；递归合并不可信对象要拒绝 __proto__/constructor/prototype 键。SSRF 要按解析后的 IP 逐跳校验。

四类问题的共同点是「解释器无法区分数据与指令」。参数化、数组参数、路径前缀校验、危险键过滤，本质都是让不可信数据停留在「值」的位置，永远不进入语法层。黑名单之所以脆弱，是因为绕过形式（编码、重定向、IPv6、等价路径）总比枚举更快。

「参数化查询防注入的根本原因是？」的正确答案是「值与语法分离，值不参与 SQL 解析」：数据库驱动把值单独传输，不作为语句文本。

关于「`safeJoin('../../etc/passwd')` 会？」，先自己给出判断再往下看：resolve 之后的结果不在 ROOT 前缀内，被白名单拒绝。

动手验证时，「进阶：写注入回归用例」对应的是：为四类注入各写两个用例（正常输入与绕过尝试），接入 CI。


## SSRF 与原型污染


SSRF 要校验协议、解析后的 IP（含重定向后的每一跳）、禁止内网/链路本地/云元数据地址，并限制出站域名。原型污染来自递归合并不可信对象，要拒绝 __proto__/constructor/prototype 键，或用 `Object.create`(null) 与结构化校验。

「递归合并任意 JSON」的根因：__proto__ 污染全局行为。拒绝危险键并用无原型对象。

验证旁路：用十进制 IP、IPv6、302 重定向分别打 SSRF 防护，确认每一跳都重新解析校验。

本讲的核心结论：注入的本质是数据被当成指令/路径解释；参数化查询、数组参数、resolve 前缀校验是三类硬防线；原型污染靠拒绝危险键 + 无原型对象；SSRF 要按解析后 IP 逐跳校验，黑名单不可靠。

注入类漏洞的共同结构是「把数据当成代码或路径解释」。四类高频注入看似不同，防线其实同构。

黑名单绕过形式总比枚举快，协议、IP、重定向每一跳都要校验，并禁止内网与云元数据地址。为四类注入各写回归用例，接入 CI 才不会重构时被改回去。


## SSRF 要按解析后的 IP 逐跳校验

SSRF 校验要按解析后的 IP 而不是字符串黑名单：十进制/十六进制 IP、IPv6、DNS rebinding、302 重定向都能绕过文本过滤。禁用内网段、链路本地 169.254.169.254（云元数据）与回环地址，并对每一跳重新校验。

「SSRF 只检查字符串是否含 127.0.0.1 为什么不够？」的正确答案是「重定向、十进制/十六进制 IP、IPv6 与云元数据地址都能绕过」：必须解析成真实 IP 并对每一跳校验。

「基础：补 IPv6 与重定向防护」要验证的是：扩展 SSRF 校验，覆盖 ::1、fd00::/8 与 fetch 的 redirect 逐跳检查。动手时把 「用 redirect: 'manual'」、「每跳重新校验」 作为观察点。自动跟随重定向会把校验结果作废。

关于「SQL / 命令 / 路径」：SQL 用参数化查询让值永远不被当作语法；命令执行用 execFile + 数组参数而不是拼 shell；文件路径用 `path.resolve` 后校验是否仍在允许的根目录内，并拒绝 .. 与绝对路。


## 原型污染来自递归合并不可信对象

原型污染来自递归合并不可信对象：恶意 JSON 里带 __proto__ 会让 `Object.prototype` 被改写，影响全局行为。用 `Object.create`(null) 做目标、过滤危险键、或用结构化校验代替任意 merge。

「只校验首次请求的 URL」的根因：重定向可跳到内网。逐跳解析并校验 IP。

把原型污染连起来：递归合并不可信对象要拒绝 __proto__/constructor/prototype 键，用 `Object.create`(null) 做目标。

收束时把四类注入各写两个回归用例接进 CI，安全修复才不会在下一次重构里被改回去。

关于「SSRF 与原型污染」：SSRF 要校验协议、解析后的 IP（含重定向后的每一跳）、禁止内网/链路本地/云元数据地址，并限制出站域名。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 用黑名单过滤 ../ | 编码与绝对路径可绕过 | resolve 后校验前缀白名单 |
| 只校验首次请求的 URL | 重定向可跳到内网 | 逐跳解析并校验 IP |
| 递归合并任意 JSON | __proto__ 污染全局行为 | 拒绝危险键并用无原型对象 |


## 给四类注入写回归用例

把四类注入各写两个回归用例（正常输入与一种绕过形式），接入 CI。安全修复很容易在下一次「顺手简化」时被改回去，回归用例是唯一能长期守住的东西。

「进阶：写注入回归用例」要验证的是：为四类注入各写两个用例（正常输入与绕过尝试），接入 CI。动手时把 「覆盖编码形式」、「断言抛错或拒绝」 作为观察点。安全修复必须有回归用例，否则很容易在下一次重构中被改回去。

**在本机复现这一讲**



```bash

node examples/lessons/093-injection.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/093-injection.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<StepBox title='注入、SSRF、路径遍历与原型污染 · 排查顺序' :steps='[{"title":"排查：用黑名单过滤 ../","body":"根因：编码与绝对路径可绕过。修正：resolve 后校验前缀白名单。"},{"title":"排查：只校验首次请求的 URL","body":"根因：重定向可跳到内网。修正：逐跳解析并校验 IP。"},{"title":"排查：递归合并任意 JSON","body":"根因：__proto__ 污染全局行为。修正：拒绝危险键并用无原型对象。"}]' startLabel='从第一步开始' />

<Exercise title='基础：补 IPv6 与重定向防护' task='扩展 SSRF 校验，覆盖 ::1、fd00::/8 与 fetch 的 redirect 逐跳检查。' :hints='["用 redirect: &#39;manual&#39;","每跳重新校验"]' solution='const r = await fetch(u, { redirect: &#39;manual&#39; })\n// 检查 Location 后再决定是否继续' explain='自动跟随重定向会把校验结果作废。' />

<Exercise title='进阶：写注入回归用例' task='为四类注入各写两个用例（正常输入与绕过尝试），接入 CI。' :hints='["覆盖编码形式","断言抛错或拒绝"]' solution='assert.throws(() =&gt; safeJoin(&#39;%2e%2e/etc/passwd&#39;))' explain='安全修复必须有回归用例，否则很容易在下一次重构中被改回去。' />

<Predict no='093-1' q='safeJoin(&#39;../../etc/passwd&#39;) 会？' :options='["返回路径","抛「路径越界」","返回 ROOT","创建文件"]' answer='1' output='抛「路径越界」' explain='resolve 之后的结果不在 ROOT 前缀内，被白名单拒绝。' />

<FillBlank no='093-2' tpl='const full = path.___(ROOT, userPath)\nif (!full.startsWith(ROOT + path.sep)) throw ...' :answers='["resolve"]' hint='把相对路径解析成绝对路径再做前缀校验。' explain='先 resolve 再判断，才能挡住 .. 与绝对路径两类绕过。' />

<Quiz no='093-3' q='参数化查询防注入的根本原因是？' :options='["转义更全","自动加密","值与语法分离，值不参与 SQL 解析","限制长度"]' answer='2' explain='数据库驱动把值单独传输，不作为语句文本。' />

<Quiz no='093-4' q='SSRF 只检查字符串是否含 127.0.0.1 为什么不够？' :options='["速度慢","HTTPS 会加密","Node 不支持","重定向、十进制/十六进制 IP、IPv6 与云元数据地址都能绕过"]' answer='3' explain='必须解析成真实 IP 并对每一跳校验。' />


## 白名单比枚举绕过形式可靠

黑名单之所以脆弱，是因为绕过形式总比枚举更快。白名单（允许的协议、域名、字段、字符范围）配合参数化与上下文编码，才是可维护的防线。

把白名单与参数化连起来：协议、域名、字段、字符范围用白名单；SQL 与命令用参数化/数组参数，不靠黑名单枚举绕过形式。

注入防线立住了，下一讲处理浏览器侧与跨站的 XSS/CSRF/CORS/CSP。

<KnowledgeCard title='第 093 讲 · 一页纸速记' :points='["注入的本质是数据被当成指令/路径解释","参数化查询、数组参数、resolve 前缀校验是三类硬防线","原型污染靠拒绝危险键 + 无原型对象","SSRF 要按解析后 IP 逐跳校验，黑名单不可靠"]' :pitfalls='["用黑名单过滤 ../","只校验首次请求的 URL","递归合并任意 JSON"]' summary='注入防线立住了，下一讲处理浏览器侧与跨站的 XSS/CSRF/CORS/CSP。' />


<CheckList id='LESSON-093' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「注入的本质是数据被当成指令/路径解释」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/093-injection.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：补 IPv6 与重定向防护」：扩展 SSRF 校验，覆盖 ::1、fd00::/8 与 fetch 的 redirect 逐跳检查。","遇到「用黑名单过滤 ../」时，能说出原因并给出修正：resolve 后校验前缀白名单"]' />

---

配套示例：`examples/lessons/093-injection.mjs`，运行 `node examples/lessons/093-injection.mjs` 即可复现本讲主示例。

[上一讲](/security/owasp) · [返回课程总目录](/guide/curriculum) · [下一讲](/security/xss-csrf)
