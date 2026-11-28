---
title: 第 014 讲 异常类型、错误因果与异步栈
description: 能设计跨异步边界且不丢原因的错误对象；JavaScript 语言地基 · 基础 · 约 40 分钟
---

# 第 014 讲 · 异常类型、错误因果与异步栈

生产环境里最贵的往往不是报错，而是报错信息丢掉了原因：上层只看到「请求失败」，下层真正的超时、连接拒绝、字段校验失败全被吞掉。这一讲把 Error 的 cause、name 分类、异步栈与进程级兜底一次设计到位。

<StageHeader stage='JavaScript 语言地基' level='基础' time='40 分钟' goal='能设计跨异步边界且不丢原因的错误对象' prereq='第 013 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/014-errors.mjs`，在仓库根目录执行 `node examples/lessons/014-errors.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **陌生名词**：这一讲会先遇到 限流、幂等；它们会在 L9、L10 展开，这里按字面理解即可，不必停下来查资料。
- **怎么练**：先跑通示例，按代码里 `console.log` 的先后顺序对照输出框；再按讲义里的小练习只改一处（数值、路径或开关），看是哪一行输出跟着变。
- **时间怎么分配**：这一讲标注约 40 分钟，建议 12 分钟读讲义、20 分钟跑与改示例、8 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 最贵的不是报错，是丢掉了原因

线上最贵的往往不是报错，而是报错信息丢掉了原因：上层只看到「请求失败」，下层真正的超时、连接拒绝或字段校验失败全被吞掉。Error 自带 name、message、stack，ES2022 起还能用 { cause } 把原始异常挂在包装错误上。先把错误对象设计好，日志与 APM 才有可追的链。

一个 fetch 超时被包装成 ServiceError 之后，还能不能查到原始错误？跨 await 之后错误栈会不会断？未处理的 rejection 是直接崩还是只打警告？这些都要有明确策略。

「错误分类与处理策略」按「类别」列出 4 项；「例子」一列依次是 ETIMEDOUT、503、网络抖动、参数校验失败、401、TypeError、断言失败，对应的「类别」是 可重试、不可重试、编程错误。

Error 的 name、message、stack 各自承担不同用途：name/code 用于分类聚合，message 给人读，stack 定位调用点。ES2022 的 { cause } 解决了最深的一层问题——包装异常时保留根因，日志与 APM 才能沿链展开，而不是只剩「上游调用失败」。

填空处要补的是 `cause`。把底层异常挂到包装错误上。cause 是标准字段，日志系统与 APM 会沿它展开完整错误链。

**带 cause 的错误链与兜底**

```js
class ServiceError extends Error {
  constructor(message, options) {
    super(message, options)
    this.name = 'ServiceError'
    this.code = 'UPSTREAM_FAILED'
  }
}

async function callUpstream() {
  try {
    throw new Error('ECONNRESET')
  } catch (cause) {
    throw new ServiceError('拉取用户信息失败', { cause })
  }
}

try {
  await callUpstream()
} catch (err) {
  console.log(err.name, err.code, err.message)
  console.log('cause:', err.cause?.message)
  console.log('instanceof:', err instanceof ServiceError)
}

process.on('unhandledRejection', (reason) => {
  console.log('兜底记录:', String(reason))
})
Promise.reject(new Error('忘了 catch'))
```

<LineByLine title='逐行拆解 · 带 cause 的错误链与兜底' code='class ServiceError extends Error {\n  constructor(message, options) {\n    super(message, options)\n    this.name = &#39;ServiceError&#39;\n    this.code = &#39;UPSTREAM_FAILED&#39;\n  }\n}\n\nasync function callUpstream() {\n  try {\n    throw new Error(&#39;ECONNRESET&#39;)\n  } catch (cause) {\n    throw new ServiceError(&#39;拉取用户信息失败&#39;, { cause })\n  }\n}\n\ntry {\n  await callUpstream()\n} catch (err) {\n  console.log(err.name, err.code, err.message)\n  console.log(&#39;cause:&#39;, err.cause?.message)\n  console.log(&#39;instanceof:&#39;, err instanceof ServiceError)\n}\n\nprocess.on(&#39;unhandledRejection&#39;, (reason) =&gt; {\n  console.log(&#39;兜底记录:&#39;, String(reason))\n})\nPromise.reject(new Error(&#39;忘了 catch&#39;))' :notes='["定义 ServiceError 类，下面的方法都挂在它上面。","调用 constructor，完成这一行要做的动作。","调用 super，完成这一行要做的动作。","给前面声明过的变量写入新值。","给前面声明过的变量写入新值。","闭合上一段结构。","闭合上一段结构。","空行，把前后两段逻辑分开。","定义 callUpstream，后面调用它完成这一讲要演示的动作。","推进当前这一步的处理。","调用 Error，完成这一行要做的动作。","捕获上一段抛出的异常。","调用 ServiceError，完成这一行要做的动作。","闭合上一段结构。","闭合上一段结构。","空行，把前后两段逻辑分开。","推进当前这一步的处理。","等待 callUpstream 完成；等待期间主线程可以去处理别的回调。","捕获上一段抛出的异常。","把 err.name, err.code, err.mess 打印到终端，用来核对这一步是否符合预期。","把 &#39;cause:&#39;, err.cause?.message 打印到终端，用来核对这一步是否符合预期。","把 &#39;instanceof:&#39;, err instanceo 打印到终端，用来核对这一步是否符合预期。","闭合上一段结构。","空行，把前后两段逻辑分开。","调用 process.on，完成这一行要做的动作。","把 &#39;兜底记录:&#39;, String(reason)) 打印到终端，用来核对这一步是否符合预期。","闭合上一段结构。","调用 Promise.reject，完成这一行要做的动作。"]' />

<OutputBox title='带 cause 的错误链与兜底 · 运行结果' output='ServiceError UPSTREAM_FAILED 拉取用户信息失败\ncause: ECONNRESET\ninstanceof: true\n兜底记录: Error: 忘了 catch' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**错误分类与处理策略**

| 类别 | 例子 | 策略 |
| --- | --- | --- |
| 可重试 | ETIMEDOUT、503、网络抖动 | 指数退避 + 上限 + 幂等键 |
| 不可重试 | 参数校验失败、401 | 立即返回，记录结构化日志 |
| 编程错误 | TypeError、断言失败 | 修代码，兜底后重启进程 |
| 资源耗尽 | EMFILE、堆溢出 | 告警 + 限流 + 扩容 |


### 异步边界与兜底


await 会把 rejection 带回当前栈，但 setTimeout 回调里的抛错不会。process 上的 uncaughtException 与 unhandledRejection 是最后一道防线：记录、优雅退出，而不是继续带着不确定状态服务请求。


## 异步栈为什么能跨 await 拼接

Error 的 stack 是捕获时生成的字符串，跨异步边界不会自动续接；async 函数之所以能保留较完整的栈，是因为引擎把各个 await 帧的调用信息做了拼接（zero-cost async stack traces）。cause 则解决了「包装时丢失根因」这个更常见的问题。

stack 是捕获时生成的字符串，不会自动跨异步边界续接；async 函数的栈较完整，是因为引擎把各 await 帧的调用信息做了拼接（zero-cost async stack traces）。回调式 API 的抛错在另一个栈，只能通过 error-first 回调或 error 事件传出。

stack 是捕获时生成的字符串，跨异步边界不会自动续接；async 函数之所以保留较完整的栈，是因为引擎拼接了各 await 帧的信息。await 能把 rejection 带回当前栈交给 catch，而 setTimeout 回调里的抛错发生在另一个调用栈，只能通过 error 事件或 error-first 回调传递。

**错误对象与 cause 链**

Error 自带 name/message/stack；ES2022 起支持 { cause } 保留原始异常。自定义错误类继承 Error 时要设置 name 并修复原型链，否则 instanceof 与日志分类都会失准。

示例定义带 code 的 ServiceError，用 cause 保留原始 ECONNRESET，再分别验证 instanceof 与 cause 链；随后演示 emitter 的 error 事件、回调包装里的 return，以及 unhandledRejection 兜底。

「包装异常时丢掉原始错误」的根因：只 new `Error('失败')` 不传 cause。用 { cause } 保留，日志里打完整链。

「自定义错误 instanceof 失效」的根因：没设置 name/原型，或编译目标过低。显式 super、设置 name，必要时 `Object.setPrototypeOf`。

关于「setTimeout(() =&gt; { throw new `Error('x')` }, 0) 能被外层 try/catch 接住吗？」，先自己给出判断再往下看：抛错发生在另一个调用栈；只有 await 能把 rejection 带回当前 async 函数的 try/catch。

动手验证时，「基础：写可分类的错误类」对应的是：实现 ValidationError 与 UpstreamError，都继承 Error 且 instanceof 正常，并各带一个 code。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 包装异常时丢掉原始错误 | 只 new `Error('失败')` 不传 cause | 用 { cause } 保留，日志里打完整链 |
| 自定义错误 instanceof 失效 | 没设置 name/原型，或编译目标过低 | 显式 super、设置 name，必要时 `Object.setPrototypeOf` |
| 靠 unhandledRejection 继续提供服务 | 进程状态已不确定 | 记录后优雅退出，由守护进程重启 |

<StepBox title='异常类型、错误因果与异步栈 · 排查顺序' :steps='[{"title":"排查：包装异常时丢掉原始错误","body":"根因：只 new Error(&#39;失败&#39;) 不传 cause。修正：用 { cause } 保留，日志里打完整链。"},{"title":"排查：自定义错误 instanceof 失效","body":"根因：没设置 name/原型，或编译目标过低。修正：显式 super、设置 name，必要时 Object.setPrototypeOf。"},{"title":"排查：靠 unhandledRejection 继续提供服务","body":"根因：进程状态已不确定。修正：记录后优雅退出，由守护进程重启。"}]' startLabel='从第一步开始' />


## 按可重试性给错误分类

自定义错误类要显式 `super(message, options)`、设置 name 与 code，并在低编译目标下修复原型链，否则 instanceof 会失效。分类建议按可重试性：4xx/校验失败不可重试，5xx/ETIMEDOUT/ECONNRESET 可重试，TypeError 是编程错误要修代码，EMFILE/OOM 要告警扩容。

「捕获到 uncaughtException 后更合理的做法是？」的正确答案是「记录、清理、优雅退出并让守护进程重启」：未捕获异常意味着进程状态可能已被破坏，继续服务风险更高。

包装回调成 Promise 时有两个细节：错误分支必须 return，否则后续代码继续执行会产生二次副作用；executor 内部要 try/catch 包住回调调用，同步抛错才能转成 reject。EventEmitter 没有 error 监听器会直接抛未捕获异常，这是刻意的安全默认。

进程级兜底的动作顺序是记录结构化日志、把就绪探针置失败停止接流、排空在途连接、以非零码退出，由守护进程重启。不要在 uncaughtException 里尝试恢复业务状态——进程状态已不可信，继续服务只会把不确定放大。

「进阶：给重试加错误分类」要验证的是：写一个只重试可重试错误的 `retry(fn, times)`，并保留最后一次的 cause。动手时把 「按 `err.code` 判断」、「退避加抖动」 作为观察点。错误分类是重试策略的前提；对不可重试错误重试只会放大故障。

「基础：写可分类的错误类」要验证的是：实现 ValidationError 与 UpstreamError，都继承 Error 且 instanceof 正常，并各带一个 code。动手时把 「设置 name」、「`super(message, { cause })`」 作为观察点。name/code 让日志聚合与告警规则能按类型区分，而不是按 message 文本匹配。

验证 cause 链：抛一个带 cause 的错误并打印 name/code/cause.message，再检查 instanceof 是否正确。自定义错误类若没设 name 或修复原型链，日志聚合会立刻失准。

把错误分类和重试策略连起来：4xx/校验失败立即返回，5xx/超时退避重试，429 按 Retry-After 等待，编程错误不重试要修代码。分类决定动作，混着处理会放大故障。

<Exercise title='基础：写可分类的错误类' task='实现 ValidationError 与 UpstreamError，都继承 Error 且 instanceof 正常，并各带一个 code。' :hints='["设置 name","super(message, { cause })"]' solution='class ValidationError extends Error {\n  constructor(m, o) { super(m, o); this.name = &#39;ValidationError&#39;; this.code = &#39;BAD_INPUT&#39; }\n}' explain='name/code 让日志聚合与告警规则能按类型区分，而不是按 message 文本匹配。' />

<Exercise title='进阶：给重试加错误分类' task='写一个只重试可重试错误的 retry(fn, times)，并保留最后一次的 cause。' :hints='["按 err.code 判断","退避加抖动"]' solution='async function retry(fn, n = 3) {\n  for (let i = 0; i &lt; n; i++) {\n    try { return await fn() } catch (e) { if (!isRetryable(e) || i === n-1) throw e }\n  }\n}' explain='错误分类是重试策略的前提；对不可重试错误重试只会放大故障。' />

<Predict no='014-1' q='setTimeout(() =&gt; { throw new Error(&#39;x&#39;) }, 0) 能被外层 try/catch 接住吗？' :options='["不能，会触发 uncaughtException","能","能，但栈会丢","取决于严格模式"]' answer='0' output='不能，会触发 uncaughtException' explain='抛错发生在另一个调用栈；只有 await 能把 rejection 带回当前 async 函数的 try/catch。' />

<FillBlank no='014-2' tpl='throw new ServiceError(&#39;失败&#39;, { ___: originalError })' :answers='["cause"]' hint='把底层异常挂到包装错误上。' explain='cause 是标准字段，日志系统与 APM 会沿它展开完整错误链。' />

<Quiz no='014-3' q='new Error(&#39;外层&#39;, { cause }) 里的 cause 用来解决什么？' :options='["加快抛错","保留被包装的原始异常，便于定位根因","自动重试","改变错误类型"]' answer='1' explain='错误链是排障时最关键的信息，包装时丢弃会造成「只有现象没有原因」。' />

<Quiz no='014-4' q='捕获到 uncaughtException 后更合理的做法是？' :options='["忽略并继续服务","自动重试出错请求","记录、清理、优雅退出并让守护进程重启","关闭日志"]' answer='2' explain='未捕获异常意味着进程状态可能已被破坏，继续服务风险更高。' />


## 错误链是排障时唯一可靠的线索

先把「错误链」的范围划清楚：通过 cause 把多层包装的异常串起来，排障时能从表层现象一路追到根因。后面凡是用到这个词的判断，都以此处定义为准。

「new `Error('外层', { cause })` 里的 cause 用来解决什么？」的正确答案是「保留被包装的原始异常，便于定位根因」：错误链是排障时最关键的信息，包装时丢弃会造成「只有现象没有原因」。

「靠 unhandledRejection 继续提供服务」的根因：进程状态已不确定。记录后优雅退出，由守护进程重启。

自定义错误类要显式设置 name 与 code，日志聚合和告警规则才能按类型区分，而不是按 message 文本匹配。包装回调成 Promise 时，reject 之后必须 return，且要用 try/catch 包住 executor 里的同步抛错。进程级兜底只做记录与优雅退出，不要在那里尝试恢复业务状态。

错误设计就绪，语言地基可以用一个真正的实现收束：手写 Promise。

本讲的核心结论：用 { cause } 保留原始异常，包装时不丢根因；自定义错误类要设 name / code 并修复原型链；async 栈由引擎拼接，定时器回调里的抛错属于另一个栈；unhandledRejection / uncaughtException 只做记录与优雅退出。

把错误与可观测连起来：结构化日志带 `err.code` 与 traceId，Sentry 按 fingerprint 聚合，指标按错误类型分标签。三者共享同一套分类，故障复盘时才能对上。

收束时把异步边界与进程兜底连起来：await 链用 catch，回调链用 error 事件，未处理分支交给 unhandledRejection；兜底只记录与退出，不恢复状态。四类通道各有位置。

动手验证时，「进阶：给重试加错误分类」对应的是：写一个只重试可重试错误的 `retry(fn, times)`，并保留最后一次的 cause。

<KnowledgeCard title='第 014 讲 · 一页纸速记' :points='["用 { cause } 保留原始异常，包装时不丢根因","自定义错误类要设 name / code 并修复原型链","async 栈由引擎拼接，定时器回调里的抛错属于另一个栈","unhandledRejection / uncaughtException 只做记录与优雅退出"]' :pitfalls='["包装异常时丢掉原始错误","自定义错误 instanceof 失效","靠 unhandledRejection 继续提供服务"]' summary='错误设计就绪，语言地基可以用一个真正的实现收束：手写 Promise。' />


<CheckList id='LESSON-014' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「用 { cause } 保留原始异常，包装时不丢根因」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/014-errors.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：写可分类的错误类」：实现 ValidationError 与 UpstreamError，都继承 Error 且 instanceof 正常，并各带一个 code。","遇到「包装异常时丢掉原始错误」时，能说出原因并给出修正：用 { cause } 保留，日志里打完整链"]' />

---

配套示例：`examples/lessons/014-errors.mjs`，运行 `node examples/lessons/014-errors.mjs` 即可复现本讲主示例。

[上一讲](/basics/async-await) · [返回课程总目录](/guide/curriculum) · [下一讲](/basics/capstone)
