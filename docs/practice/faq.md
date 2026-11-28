---
title: 零基础常见问题
description: 从每讲的问题场景整理出的高频疑问与回答。
---

# 零基础常见问题

按阶段排列，回答都指向对应讲次的完整推导。

## L0 · 导学 · 建立地图

### 假设页面要拉取一条用户信息？

Node 的默认模型先用一句话记住：等 IO 的时候不占着线程，JS 代码排成一队依次执行。

完整说明见[第 001 讲 · 开篇：Node.js 是什么，为什么值得学](/guide/what-is-nodejs)。

### 你需要同时解决三件事：能在一台机器上切换多个 Node 版本、能让项目自己声明所需版本、能在代码跑偏时看到调用栈而不是靠…？

node 启动时先创建 V8 Isolate 与 Context，再把 process、Buffer、定时器等宿主对象注入全局，最后加载入口模块。

完整说明见[第 002 讲 · 环境与版本：Node LTS、版本管理与第一行代码](/guide/setup)。

### 同一个文件，有时瞬间结束，有时一直挂着；有时顶层 await 能直接写，有时报语法错误？

进程退出不是「代码写完就结束」，而是 libuv 循环发现没有引用中的句柄与请求。

完整说明见[第 003 讲 · 从源码到执行：一次 node 命令的完整链路](/guide/execution-model)。

## L1 · JavaScript 语言地基

### 同样一行 const x = 1，在规范里是词法声明，在 V8 里可能被优化成常量，在 Node 里还牵涉模块作用域？

规范只约束「可观察行为」，不约束实现。

完整说明见[第 006 讲 · ECMAScript、宿主环境与 V8 的分工](/basics/ecmascript-v8)。

### 一个请求处理器里随手把整个 req 对象塞进回调，几分钟后内存涨了一截；或者 for (var i...) 里注册十个回…？

词法环境在编译期就确定了结构，运行期填值；内部函数的 [[Environment]] 指向创建它的环境。

完整说明见[第 007 讲 · 作用域、词法环境与闭包的真实代价](/basics/scope-closure)。

### 把对象方法传给回调函数就丢了 this；在 class 方法里写箭头函数又「意外地」正常？

每个函数内部有 [[ThisMode]]：箭头函数是 lexical，普通函数是 global/strict。

完整说明见[第 008 讲 · this 绑定规则、原型链与 class 语法糖](/basics/this-prototype)。

## L2 · 运行时、模块与包

### 为什么一个正则能把服务卡住，而一次 readFile 不会？为什么 crypto.pbkdf2 调多了响应变慢？如果只说…？

事件循环的每个阶段都只做「取出就绪回调并交给 JS 主线程执行」。

完整说明见[第 016 讲 · Node.js 架构总览：V8 / libuv / 标准库](/runtime/architecture)。

### 两个模块互相 require 时，为什么有时拿到空对象？为什么同一个模块被 require 十次只执行一次？为什么…？

CommonJS 的语义是「同步执行 + 值拷贝式导出」：exports 是 `module.exports` 的一个引用，导出值在赋值那一刻确定。

完整说明见[第 017 讲 · CommonJS 加载原理、模块包装与 require 缓存](/runtime/commonjs)。

### 为什么 import 必须写在顶层？为什么 ESM 里循环引用有时报 TDZ 而不是拿到 undefined？为什么…？

活绑定意味着「导入的不是拷贝而是一条指向导出变量的连接」。

完整说明见[第 018 讲 · Node 中的 ESM：解析、实例化与求值](/runtime/esm)。

## L3 · 事件循环与异步编程

### setTimeout(fn, 0) 和 setImmediate(fn) 谁先？在顶层调用与在 IO 回调里调用，答案可…？

poll 阶段是唯一可能「停下来等」的地方：队列为空时，若有 setImmediate 就进入 check，若有定时器快到期就回到 timers，否则阻塞等待新事件。

完整说明见[第 026 讲 · 事件循环六阶段与一次 tick 的完整路径](/async/event-loop)。

### 为什么 process.nextTick 比 Promise.then 还早？为什么一个递归…？

nextTickQueue 在同一个宏任务回调内先于 microTaskQueue 排空，因此常说「nextTick 比 Promise 微任务更早」。

完整说明见[第 027 讲 · 微任务队列、nextTick 与饥饿问题](/async/microtasks)。

### setInterval(fn, 100) 能保证每 100ms 执行一次吗？如果 fn 自己耗时 150ms 呢？进程退…？

定时器在 libuv 里按到期时间组织成最小堆，timers 阶段只取出已到期的那批。

完整说明见[第 028 讲 · setTimeout / setInterval / setImmediate 的真实语义](/async/timers)。

## L4 · Stream、Buffer 与网络 IO

### 为什么加了 data 监听后数据就开始自己流出来？为什么 pipe 之后还要监听 error？为什么同一个流不能既用…？

流内部维护一个缓冲区与状态机：生产速度超过消费速度时，缓冲超过 highWaterMark，`write()` 返回 false；下游 drain 事件后再继续。

完整说明见[第 036 讲 · 四种流、状态机与事件契约](/stream/stream-model)。

### 为什么 fastProducer.pipe(slowConsumer) 不会把内存撑爆？手写循环里什么时候该停下等…？

背压把「速度匹配」从应用层下沉到流协议：每一段都能向上游表达自己的处理能力，无需中心调度。

完整说明见[第 037 讲 · highWaterMark、pipe 与背压传播](/stream/backpressure)。

### 日志行是不定长的，为什么不能简单按 chunk 切？对象模式下 highWaterMark 的单位是什么？为什么…？

流的 chunk 边界由生产者决定，与业务记录边界（行、帧、JSON 对象）没有对应关系。

完整说明见[第 038 讲 · 自定义 Transform 与对象模式](/stream/transform)。

## L5 · V8、内存与 libuv 底层

### 为什么同一段函数，先传一万次数字再传一次字符串会突然变慢？为什么 --trace-opt 里能看到 optimize 又…？

推测优化的前提是「未来输入和过去相似」。

完整说明见[第 045 讲 · V8 编译流水线：解析、Ignition 与 TurboFan](/core/v8-pipeline)。

### 为什么 {a:1,b:2} 与 {b:2,a:1} 在引擎眼里不是同一种形状？为什么 delete 一个属性之后，后续访…？

隐藏类是把动态对象「静态化」的折中：只要形状稳定，V8 就能像访问结构体字段一样读属性。

完整说明见[第 046 讲 · 隐藏类、内联缓存与可优化写法](/core/hidden-class)。

### 为什么一次大请求之后 rss 不下降？为什么频繁创建短命对象反而很便宜？为什么 GC 日志里既有 Scavenge 又有…？

分代假说认为绝大多数对象很快死亡，所以新生代只需要复制少量存活者；老生代则针对「活得久、数量稳定」的对象做标记整理。

完整说明见[第 047 讲 · 堆布局、新生代 / 老生代与 GC 触发](/core/heap-gc)。

## L6 · 多进程、线程与并发

### 为什么 exec('ls ' + userInput) 是危险的？为什么输出很多时 exec 会报错而 spawn 不会…？

exec 的便利性来自 shell，但 shell 也正是注入风险的来源：分号、管道、反引号都会被解释。

完整说明见[第 054 讲 · spawn / exec / fork 与 stdio 管道](/concurrency/child-process)。

### 为什么多个 worker 能 listen 同一个端口而不报 EADDRINUSE？为什么 WebSocket/会话有时…？

cluster 的本质是「多进程 + 共享监听句柄」，不是端口复用魔法。

完整说明见[第 055 讲 · cluster 主从模型、端口共享与 sticky session](/concurrency/cluster)。

### 为什么 worker 里不能直接改主线程的对象？为什么传大对象会很慢？为什么线程池比「每来一个任务开一个 worker」…？

worker 解决的是「主线程不能被 CPU 占住」，而不是「多核自动加速」：任务本身仍需被拆成可并行单元，且通信与序列化会吃掉一部分收益。

完整说明见[第 056 讲 · worker_threads、消息传递与线程池](/concurrency/worker-threads)。

## L7 · 工程化、TypeScript 与测试

### 为什么业务逻辑里直接读 process.env 会让测试变难？为什么工具函数目录最后会变成杂物间？为什么一个「顺手」的反…？

依赖方向决定可测试性：领域层是纯函数时，测试不需要起数据库或 mock 全局；外部能力被封装在基础设施层后，替换实现（比如内存仓库替代 Postgres）不会影响业务代码。

完整说明见[第 062 讲 · 项目结构、src 布局与分层边界](/engineering/project-layout)。

### 为什么 tsconfig 里 module 写 ESNext 但运行时报 require 未定义？为什么 node: 前…？

TypeScript 只做静态检查与转译，不改变 Node 的模块解析规则。

完整说明见[第 063 讲 · TypeScript 接入：配置、编译与运行](/engineering/typescript-setup)。

### 为什么 any 一出现，整条调用链的类型检查都失效？为什么运行时校验和静态类型不能互相替代？为什么公共 API 要显式写…？

静态类型约束的是「代码之间怎么调用」，运行时校验约束的是「外部数据长什么样」，两者覆盖的是不同边界。

完整说明见[第 064 讲 · 类型设计：泛型、narrowing 与声明文件](/engineering/type-design)。

## L8 · Web 服务与主流框架

### 同一个 URL 用 GET 和 POST 访问要怎么分开处理？404 与 405 有什么区别？为什么响应头要在…？

HTTP 服务器的核心就是「把报文映射成一次函数调用，再把返回值写回报文」。

完整说明见[第 072 讲 · 原生 http 服务器：请求、路由与响应](/web/http-server)。

### 为什么 Content-Type 不能直接相信？为什么 multipart 不能整体读进字符串？为什么必须同时检查…？

请求体解析的安全边界由三件事组成：体积（防止资源耗尽）、类型（防止误解析）、结构（防止非法字段进入业务）。

完整说明见[第 073 讲 · 请求体解析、上传与内容协商](/web/body-parse)。

### 为什么日志中间件要放最前？为什么 next(err) 会跳过所有普通中间件？为什么把 body 解析放在路由之后就读不到…？

Express 的中间件模型本质是「一个按序执行的函数数组 + 显式移交控制权」。

完整说明见[第 074 讲 · Express：中间件链与路由分层](/web/express)。

## L9 · 数据持久化与中间件

### 加了索引就一定会快吗？事务应该包住网络请求吗？为什么每个请求开一个连接会把数据库拖垮？？

连接池把昂贵的连接建立成本摊薄，但它也把「连接」变成了需要显式归还的资源。

完整说明见[第 083 讲 · SQL 建模、连接池与事务边界](/data/sql)。

### 为什么一个列表接口会发出上百条 SQL？为什么生成的迁移在灰度发布时会出事？为什么类型很漂亮的 ORM 有时反而更难调优…？

ORM 是「把关系模型翻译成对象模型」的折中：常见 CRUD 很省事，但复杂报表、窗口函数、批量更新往往超出它的表达力。

完整说明见[第 084 讲 · Prisma / TypeORM / Sequelize 选型与迁移](/data/orm)。

### 为什么把评论全嵌进文章文档会出问题？为什么 Mongoose 的中间件方便却容易藏查询？为什么唯一索引要在上线前建好？？

文档模型的优化目标是「让一次业务读取尽量少跨集合」，但代价是写入放大与一致性边界变模糊。

完整说明见[第 085 讲 · MongoDB、Mongoose 与文档建模](/data/mongodb)。

## L10 · 安全与稳定性

### 一个只提供 JSON API 的服务为什么仍会有 XSS 风险？为什么内网接口也不能默认可信？为什么「前端已经校验过了」…？

绝大多数漏洞都是「数据从低信任区域流向高权限汇点，且中途没有约束」。

完整说明见[第 092 讲 · OWASP Top 10 与 Node 应用的攻击面](/security/owasp)。

### 为什么参数化查询能挡注入而字符串拼接不能？为什么禁掉 127.0.0.1 还挡不住 SSRF？为什么…？

四类问题的共同点是「解释器无法区分数据与指令」。

完整说明见[第 093 讲 · 注入、SSRF、路径遍历与原型污染](/security/injection)。

### 为什么 HttpOnly Cookie 挡不住 CSRF？为什么 CORS 配…？

这些机制处在不同层次：转义与 CSP 管内容，SameSite/Token 管请求来源，CORS 管浏览器读取权限，Cookie 属性管令牌可见性。

完整说明见[第 094 讲 · XSS / CSRF / CORS / CSP 的防线](/security/xss-csrf)。

## L11 · 可观测与线上排查

### 为什么一行文本日志很难做聚合？为什么每条日志都要带 traceId？为什么日志打太多反而会拖垮服务？？

结构化日志把「给人读的文本」变成「给机器检索的数据」：固定字段让聚合、过滤与告警规则稳定，traceId 把分散在多个服务里的记录串成一条链路。

完整说明见[第 101 讲 · 结构化日志、级别与 trace 关联](/observability/logging)。

### CPU 30% 但用户说很慢，问题在哪？QPS 上升就是好事吗？为什么延迟一定要看 P99 而不是平均？？

平均值对长尾不敏感：1% 的请求慢 100 倍，平均只涨约一倍，但那 1% 的用户已经完全不可用。

完整说明见[第 102 讲 · 三类指标、StatsD 与 Grafana 看板](/observability/metrics)。

### 火焰图里宽的函数一定有问题吗？为什么自己写的函数在最上层、库函数在下面？为什么 CPU 不高但请求很慢？？

采样剖析的本质是统计「程序计数器落在哪个栈帧上」。

完整说明见[第 103 讲 · APM、0x 火焰图与 CPU 剖析](/observability/apm-flame)。

## L12 · 部署、高可用与云原生

### 为什么并发一上来就报 EMFILE？为什么容器里 process.cpuUsage 与宿主机看到的不一致？为什么时区不对…？

Node 进程的可用资源由三层共同决定：V8 堆上限、进程级 ulimit、容器/内核 cgroup 配额。

完整说明见[第 109 讲 · Linux 基础、进程资源与 ulimit](/deploy/linux-runtime)。

### 为什么应用里拿到的 client IP 全是 127.0.0.1？为什么上传大文件在 Nginx 层被 413？为什么…？

反向代理不只是转发字节，它重写了连接的边界：客户端与 Nginx 是一条连接，Nginx 与上游是另一条。

完整说明见[第 110 讲 · Nginx 反向代理、静态与缓存](/deploy/nginx)。

### 为什么 TLS 握手会增加延迟？为什么证书链配错在部分客户端上才报错？为什么证书快过期要提前告警而不是等用户投诉？？

TLS 的性能成本主要在握手与证书验证，连接复用与会话恢复能把它摊薄；安全成本则集中在「信任链是否完整」与「私钥是否安全」。

完整说明见[第 111 讲 · TLS / HTTPS / HSTS 与证书轮换](/deploy/https)。

## L13 · 源码、性能与资深进阶

### 执行 node app.mjs 之后，C++ 层先做了什么？node:fs 的 JS 与 C++ 边界在哪？为什么有些全…？

Node 的启动过程是「先建引擎与执行环境，再注入宿主能力，最后把控制权交给 libuv」。

完整说明见[第 119 讲 · Node 源码结构与启动流程](/advanced/node-source)。

### uv_run 一次迭代到底做了哪些事？为什么文件 IO 要提交到线程池而 socket 不用？为什么 close 回调要…？

把 Node API 映射到 libuv 结构后，前面的所有现象都能统一解释：进程不退出是因为还有引用中的 uv_handle_t；文件 IO 变慢是线程池排队；setImmediate 在 check 阶段；close…。

完整说明见[第 120 讲 · libuv 事件循环源码与线程池调度](/advanced/libuv-source)。

### 为什么 worker 之间不能直接共享普通对象？为什么 --max-old-space-size…？

V8 的隔离单位决定内存与并发模型：同一 Isolate 内的对象可以互相引用，跨 Isolate 则不行。

完整说明见[第 121 讲 · V8 Isolate、嵌入与内存上限](/advanced/v8-embed)。

## L14 · 工程实战贯穿线

### 命令怎么注册成全局指令？参数与交互式问答怎么分工？模板下载失败后目录里留下半个项目怎么办？？

脚手架是「用 Node 写 Node 工具」的完整闭环：每一个知识点都能在这个小项目里找到落点。

完整说明见[第 126 讲 · 实战一：打造自己的脚手架工具](/projects/scaffold-cli)。

### 没有框架时，路由分发、请求体解析、静态文件与错误响应都要自己负责？

原生实现的价值在于「每一层都看得见」：路由表、请求体流、错误映射、响应头都由你控制。

完整说明见[第 127 讲 · 实战二：原生 Node 构建 Web 服务器](/projects/native-http)。

### 哪些代码应该原样保留？哪些应该交给框架？中间件顺序怎么定？用户数据先放内存还是直接上数据库？？

重构的安全网是「外部行为不变、内部结构变好」。

完整说明见[第 128 讲 · 实战三：Express 重构与用户系统](/projects/express-refactor)。
