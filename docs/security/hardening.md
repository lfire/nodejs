---
title: 第 099 讲 进程加固、权限最小化与 HTTP 头
description: 能收紧运行权限与默认响应头；安全与稳定性 · 进阶 · 约 45 分钟
---

# 第 099 讲 · 进程加固、权限最小化与 HTTP 头

纵深防御的最后一层是「就算前面都失守，损失也有限」：进程不以 root 运行、只监听必要端口、目录权限最小化、默认响应头收紧。这一讲把这些运行时加固项整理成上线清单。

<StageHeader stage='安全与稳定性' level='进阶' time='45 分钟' goal='能收紧运行权限与默认响应头' prereq='第 092 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/099-hardening.mjs`，在仓库根目录执行 `node examples/lessons/099-hardening.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 45 分钟，建议 14 分钟读讲义、22 分钟跑与改示例、9 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 加固目标是限制失守后的影响面

加固不是让攻击无法发生，而是「发生后影响面有限」：非 root、只读根文件系统、最小端口与收紧的默认响应头共同把损失降级。

加固的目标是限制影响面：非 root 运行、只读根文件系统、最小端口暴露、资源配额、收紧响应头与错误信息。做完这些，一次漏洞从「接管主机」降级为「单个进程内的有限问题」。

「加固项」按「项」划分：非 root 用户 对应 限制被攻破后的权限；只读根文件系统 对应 阻止落马与篡改；默认安全头 对应 减少浏览器侧攻击面。后面几项同样落在这套划分里：错误信息脱敏 对应 不泄露堆栈与配置。最后一列「验证」依次是 Dockerfile USER / ps；只挂必要可写卷；curl -I 检查；构造异常请求验证。

加固的目标不是「让攻击无法发生」，而是「发生后影响面有限」。非 root、只读文件系统、最小端口与收紧的错误体，共同把一次漏洞从「接管主机」降级为「单个进程内的有限问题」。

**上线加固自检**

```js
const checklist = {
  nonRoot: true,
  readOnlyRootFs: true,
  writablePaths: ['/tmp', '/app/uploads'],
  exposedPorts: [3000],
  ulimitNoFile: 65536,
  headers: ['nosniff', 'CSP', 'HSTS', 'Referrer-Policy', 'frame-ancestors'],
  removeFingerprint: ['x-powered-by'],
  errorBodyLeaks: false,
}
for (const [k, v] of Object.entries(checklist)) console.log(k.padEnd(20), JSON.stringify(v))

const err = new Error('db password wrong')
function publicError(e, isProd) {
  return isProd
    ? { code: 'INTERNAL', message: '服务暂时不可用', traceId: 't-1' }
    : { code: 'INTERNAL', message: e.message, stack: e.stack }
}
console.log('生产错误体:', JSON.stringify(publicError(err, true)))
console.log('开发错误体含堆栈:', 'stack' in publicError(err, false))
console.log('原则：权限最小化 + 默认安全头 + 不泄露内部信息')
```

<OutputBox title='上线加固自检 · 运行结果' output='nonRoot              true\nreadOnlyRootFs       true\nwritablePaths        [&quot;/tmp&quot;,&quot;/app/uploads&quot;]\nexposedPorts         [3000]\nulimitNoFile         65536\nheaders              [&quot;nosniff&quot;,&quot;CSP&quot;,&quot;HSTS&quot;,&quot;Referrer-Policy&quot;,&quot;frame-ancestors&quot;]\nremoveFingerprint    [&quot;x-powered-by&quot;]\nerrorBodyLeaks       false\n生产错误体: {&quot;code&quot;:&quot;INTERNAL&quot;,&quot;message&quot;:&quot;服务暂时不可用&quot;,&quot;traceId&quot;:&quot;t-1&quot;}\n开发错误体含堆栈: true\n原则：权限最小化 + 默认安全头 + 不泄露内部信息' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**加固项**

| 项 | 作用 | 验证 |
| --- | --- | --- |
| 非 root 用户 | 限制被攻破后的权限 | Dockerfile USER / ps |
| 只读根文件系统 | 阻止落马与篡改 | 只挂必要可写卷 |
| 默认安全头 | 减少浏览器侧攻击面 | curl -I 检查 |
| 错误信息脱敏 | 不泄露堆栈与配置 | 构造异常请求验证 |


### 容器里 USER 与可写卷白名单

**进程与权限**

容器里创建非 root 用户并用 USER 切换；只暴露必要端口，数据库与缓存放在内网；文件系统尽量只读，仅把上传/临时目录挂成可写；限制 ulimit 与内存，配合平台资源配额。


### 默认响应头与信息泄露


统一加 nosniff、Referrer-Policy、CSP、HSTS 与 frame-ancestors，去掉 X-Powered-By 之类指纹；错误响应不回传堆栈、SQL 或环境变量；生产日志只记录必要字段并对敏感信息脱敏。

生产错误响应只回 code/message/traceId，不回堆栈与内部配置；日志对敏感字段脱敏。把加固写进镜像与配置，而不是部署时的口头约定，并用 curl -I 覆盖 404/500/400 做审计。


## 默认响应头与指纹去除

容器里用 root 跑 Node 会放大什么风险？为什么默认响应头也要管？为什么只读文件系统能挡住一批攻击？

默认安全头包括 nosniff、Referrer-Policy、HSTS、CSP、frame-ancestors，并去掉 X-Powered-By 之类指纹。响应头要覆盖静态资源与 404/500 错误响应，这两类最常被漏掉。

填空处要补的是 `x-powered-by`。减少对外暴露的技术栈信息。指纹不是漏洞，但能帮攻击者快速匹配已知漏洞，属于低成本加固。

容器里创建非 root 用户并用 USER 切换，只把上传与临时目录挂成可写；ulimit 与 cgroup 配额限制资源；统一加 nosniff、Referrer-Policy、CSP、HSTS 与 frame-ancestors，并去掉 X-Powered-By 之类指纹。

容器里用 Dockerfile 建非 root 用户并 USER 切换，COPY 时带 --chown；只把上传/临时目录挂成可写卷。ulimit -n 与 cgroup 内存/CPU 配额决定 fd 与内存上限，OOM Killer 杀进程时应用来不及写日志。

「容器默认 root 运行」的根因：漏洞直接获得容器内高权限。Dockerfile 建用户并 USER 切换。

「生产直接回传 `err.stack`」的根因：泄露路径、依赖与配置线索。统一错误映射，只回 traceId。

动手验证时，「基础：写加固版 Dockerfile」对应的是：为一个 Node 服务写多阶段构建，包含非 root 用户、只读根文件系统与必要可写卷。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 容器默认 root 运行 | 漏洞直接获得容器内高权限 | Dockerfile 建用户并 USER 切换 |
| 生产直接回传 `err.stack` | 泄露路径、依赖与配置线索 | 统一错误映射，只回 traceId |
| 所有目录可写 | 上传漏洞可直接落马执行 | 只读根 + 白名单可写目录 |


## 写加固版 Dockerfile 并做审计

把加固写进镜像与配置并做审计：用 curl -I 检查各类响应头，构造异常请求看错误体，检查进程 uid 与可写目录清单。加固不是部署时的口头约定，而应能被自动验证。

关于「示例中生产环境错误体包含 stack 吗？」，先自己给出判断再往下看：堆栈只在开发环境返回，生产用 traceId 关联日志。

「生产错误响应里不应该出现？」的正确答案是「堆栈与内部配置」：堆栈与配置是攻击者最有价值的线索。

「容器里以 root 运行 Node 的主要风险是？」的正确答案是「被攻破后权限过大，易横向移动」：最小权限原则要求运行时用户只拥有必要能力。

生产错误体只回 { code, message, traceId }，不回堆栈、SQL 或环境变量；日志里才记完整 cause 链并脱敏。开发与生产用不同的错误映射，是很容易写清楚的一处边界。

「基础：写加固版 Dockerfile」要验证的是：为一个 Node 服务写多阶段构建，包含非 root 用户、只读根文件系统与必要可写卷。动手时把 「USER node」、「COPY --chown」 作为观察点。把加固写进镜像，而不是靠部署时口头约定。

「进阶：做一次加固审计」要验证的是：用 curl -I 检查所有响应头，构造异常请求检查错误体，列出不合规项。动手时把 「覆盖 404/500/400」、「检查静态资源也带头」 作为观察点。静态资源与错误响应最容易被漏掉。

动手验证时，「进阶：做一次加固审计」对应的是：用 curl -I 检查所有响应头，构造异常请求检查错误体，列出不合规项。

**在本机复现这一讲**



```bash

node examples/lessons/099-hardening.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/099-hardening.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<CheckList id='L099' title='第 099 讲 · 落地自检' :items='["验证「容器默认 root 运行」不会复现：Dockerfile 建用户并 USER 切换","验证「生产直接回传 err.stack」不会复现：统一错误映射，只回 traceId","完成练习「基础：写加固版 Dockerfile」"]' />

<Exercise title='基础：写加固版 Dockerfile' task='为一个 Node 服务写多阶段构建，包含非 root 用户、只读根文件系统与必要可写卷。' :hints='["USER node","COPY --chown"]' solution='USER node\nVOLUME [&quot;/tmp&quot;]' explain='把加固写进镜像，而不是靠部署时口头约定。' />

<Exercise title='进阶：做一次加固审计' task='用 curl -I 检查所有响应头，构造异常请求检查错误体，列出不合规项。' :hints='["覆盖 404/500/400","检查静态资源也带头"]' solution='curl -sI https://example.com/api/health' explain='静态资源与错误响应最容易被漏掉。' />

<Predict no='099-1' q='示例中生产环境错误体包含 stack 吗？' :options='["包含","只有 500 包含","取决于框架","不包含，只回 code/message/traceId"]' answer='3' output='不包含，只回 code/message/traceId' explain='堆栈只在开发环境返回，生产用 traceId 关联日志。' />

<FillBlank no='099-2' tpl='app.disable(&#39;___&#39;)  // 去掉 Express 的指纹响应头' :answers='["x-powered-by"]' hint='减少对外暴露的技术栈信息。' explain='指纹不是漏洞，但能帮攻击者快速匹配已知漏洞，属于低成本加固。' />

<Quiz no='099-3' q='容器里以 root 运行 Node 的主要风险是？' :options='["被攻破后权限过大，易横向移动","性能下降","无法监听端口","启动变慢"]' answer='0' explain='最小权限原则要求运行时用户只拥有必要能力。' />

<Quiz no='099-4' q='生产错误响应里不应该出现？' :options='["traceId","堆栈与内部配置","错误码","友好提示"]' answer='1' explain='堆栈与配置是攻击者最有价值的线索。' />


## 把加固写进镜像，而不是口头约定

「所有目录可写」的根因：上传漏洞可直接落马执行。只读根 + 白名单可写目录。

验证响应头：curl -I 覆盖 200/404/500 与静态资源，确认 nosniff、CSP、HSTS 都在。

本讲的核心结论：加固目标是限制影响面：非 root、只读根、最小端口；统一默认安全响应头，去掉技术栈指纹；生产错误体不回传堆栈/配置，只给 traceId；把加固写进镜像与配置，而非部署时的口头约定。

把加固与影响面连起来：非 root、只读根、最小端口、资源配额共同把一次漏洞降级成单进程内的有限问题。

收束时把这一讲与第 92 讲攻击面、第 115 讲镜像加固连起来：应用与容器两层都要写进配置并自动审计。

把错误体与日志连起来：生产只回 code/message/traceId，完整 cause 链写日志并脱敏。

关于「进程与权限」：容器里创建非 root 用户并用 USER 切换；只暴露必要端口，数据库与缓存放在内网；文件系统尽量只读，仅把上传/临时目录挂成可写；限制 ulimit 与内存，配合平台资源配额。

<KnowledgeCard title='第 099 讲 · 一页纸速记' :points='["加固目标是限制影响面：非 root、只读根、最小端口","统一默认安全响应头，去掉技术栈指纹","生产错误体不回传堆栈/配置，只给 traceId","把加固写进镜像与配置，而非部署时的口头约定"]' :pitfalls='["容器默认 root 运行","生产直接回传 err.stack","所有目录可写"]' summary='加固完成，L10 用一道安全网关把整个阶段串起来。' />


<CheckList id='LESSON-099' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「加固目标是限制影响面：非 root、只读根、最小端口」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/099-hardening.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：写加固版 Dockerfile」：为一个 Node 服务写多阶段构建，包含非 root 用户、只读根文件系统与必要可写卷。","遇到「容器默认 root 运行」时，能说出原因并给出修正：Dockerfile 建用户并 USER 切换"]' />

---

配套示例：`examples/lessons/099-hardening.mjs`，运行 `node examples/lessons/099-hardening.mjs` 即可复现本讲主示例。

[上一讲](/security/error-strategy) · [返回课程总目录](/guide/curriculum) · [下一讲](/security/capstone)
