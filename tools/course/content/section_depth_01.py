# -*- coding: utf-8 -*-
"""第 001–022 讲逐章内容纵深：按章节序号提供该主题应有的实质知识。"""

D = {}

D[1] = [
 "Node.js 诞生于 2009 年，要解决的问题很具体：传统服务器给每个连接分配一个线程，连接一多，内存和切换开销就撑不住。Node 换了个思路——让一个进程同时持有大量「还在等」的连接，谁准备好了就处理谁，于是少量资源也能扛住很多并发。理解这个出身，就不会把 Node 当成「把浏览器搬进服务器」。",
 "一次请求在 Node 内部要经过三件事：把收到的字节解析成请求行、头部和内容；把它交给你的代码去算；再把结果组织成响应写回去。看起来是连续的三步，其实分属不同层：接收与排队归操作系统，解析归标准库，调度归运行时，业务语义才是你写的 JS。这些层各有专名，L3、L8 会逐个点名，现在只要不把它们混成「Node 一个人干的」就行。",
 "「单线程」的准确含义是：你写的 JS 回调排成一队依次执行，不等于整个进程只有一条线程——后台还有别的线程在帮忙处理文件、域名解析和编译。真正会卡住服务的是主线程上的同步长任务：一个很大的循环、一次回溯严重的正则、一次超大 JSON 的解析。它们不会占后台线程，却会让后面所有请求一起排队。",
 "和常见后端模型相比：Java/Go 靠多线程或协程并行处理请求，CPU 密集更从容但要处理共享状态；PHP-FPM 靠多进程隔离、请求间不共享内存；Node 靠排队执行加非阻塞等待，IO 密集吞吐高、切换少，代价是任何 CPU 热点都会放大成全局延迟。选型先看瓶颈类型，而不是语言偏好。",
 "判断一个服务适不适合用 Node，方法很朴素：看它大部分时间在「等」还是在「算」。接口聚合、实时推送、文件与流的编排都在等；图像编解码、大规模矩阵运算一直在算。拿不准就跑一次压测，把那段逻辑挪到独立线程再比一次，延迟回落了就说明瓶颈在计算，没回落就说明瓶颈在别处——具体工具会在 L11 给出。",
]
D[2] = [
 "Node 的版本节奏是每年四月发一个偶数主版本，十月进入 LTS，之后约三十个月持续收到安全与缺陷修复。Current 版本能尝鲜但生态未必跟得上：原生插件要按 ABI 重编，APM 探针与部分 npm 包往往滞后。生产环境选 LTS 的本质是让依赖链与运维体系有稳定的验证窗口。",
 "nvm、fnm、volta 这类版本管理器的差别在切换粒度与速度：nvm 改 shell 环境变量，fnm 用 Rust 实现更快，volta 会把 Node 与包管理器版本一起钉在项目上。项目里同时放 .nvmrc（或 .node-version）与 package.json 的 engines，前者给本机工具读，后者给协作者与 CI 判定，职责不要混。",
 "process.versions 里不只有 node，还有 v8、uv、openssl、zlib、ares 等依赖版本。排查兼容性时只看 process.version 往往不够：TLS 行为可能来自 openssl，DNS 行为来自 c-ares，事件循环行为来自 libuv。把这份指纹打进启动日志，线上对照能省掉大量猜测。",
 "常用启动参数各有边界：--watch 是进程级重启，模块内存状态不会保留，与前端 HMR 不是一回事；--inspect-brk 在首行暂停，适合观察启动期；--env-file 从文件注入配置，但密钥仍不应进仓库；--experimental-strip-types 之类实验标志不要用在生产。",
 "调试器真正的能力不止打断点：Inspector 协议还能采 CPU profile、抓堆快照、看异步调用栈。建议在启动期设一个断点，观察 process、Buffer、全局定时器是在哪一层注入的；再对比直接运行时与 --inspect 下的行为差异，能建立对「宿主先于用户代码」的直观认识。",
]
D[3] = [
 "把启动拆成六段后，很多现象立刻有了归属：参数与环境解析、Isolate/Context 创建、全局对象注入、模块图处理、顶层求值、进入 uv_run。顶层 await 合法是因为 ESM 求值阶段允许等待；executor 同步执行是因为 Promise 规范如此；进程不退出是因为循环里还有引用中的句柄。",
 "ESM 的三阶段分离带来一个容易被忽略的性质：实例化阶段只建立绑定，值还没填。于是循环引用里读 const 会进暂时性死区，而读函数声明往往可用。CommonJS 没有这个问题也没有顶层 await，因为它边 require 边执行并缓存 module.exports，是纯同步模型。",
 "lib/bootstrap 负责把 process、Buffer、定时器等挂到全局，还处理内置模块的注册与 internalBinding 桥接。所以你在文件第一行读到 process 不是语言特性，而是宿主注入。理解这一点，就能解释为什么同一份代码在浏览器、Deno、边缘运行时里表现不同。",
 "进程退出看的是 uv_run 是否还有活跃且被 ref 的句柄与请求。监听套接字、未清理的定时器、未关闭的文件句柄都会让它继续活着；unref() 把句柄从活跃计数里摘掉，但资源仍存在。exit 事件只允许同步操作，异步日志与连接排空必须提前完成。",
 "把启动链路做成实验很有价值：在入口最前面打点、在第一个 await 前后打点、在 server.close 回调里打点，配合 process.on('beforeExit') 与 'exit' 观察先后顺序。再故意留一个未清理的定时器，看进程如何被拖住，比背六步顺序更牢。",
]
D[4] = [
 "四道门禁的分工可以按「错误类型」记：格式化防风格漂移与无意义 diff，linter 防未使用变量、悬空 Promise、危险 API 这类语义问题，类型检查防跨模块契约不匹配，测试防行为回归。它们检查的对象不同，把格式规则塞进 linter 或指望类型检查挡住运行时数据，都会失效。",
 "ESLint 9 起默认扁平配置 eslint.config.js，按 files 匹配规则，可以为 src、test、脚本分别写不同规则集；旧 .eslintrc 与之不能混用。Prettier 只处理排版，正确做法是关掉 linter 里所有格式类规则，避免两个工具对同一处反复改写。",
 "npm scripts 的执行环境值得展开：node_modules/.bin 被临时加入 PATH，npm_package_name/version 等变量被注入，pre<name>、post<name> 自动成对触发，prepare 在 install 与 publish 前运行。把耗时构建放进 prepare 会拖慢每次本地安装，重构建更适合 prepublishOnly。",
 "提交前钩子与 CI 应该是同一条命令的不同触发点：钩子只跑 lint/typecheck 这类秒级检查，E2E、压测、覆盖率门禁留给 CI。钩子太慢一定会被 --no-verify 绕过，那时门禁就名存实亡。命令写在 scripts 里，避免 CI 复制粘贴出一份逐渐漂移的版本。",
 "可复现性还要延伸到编辑器：.editorconfig 统一缩进与换行符，settings.json 里的格式化插件指向同一个 Prettier 版本，CI 用 npm ci 而不是 npm install。把这些约定写进仓库，新人克隆下来就能得到一致的检查结果，不需要口头交接。",
]
D[5] = [
 "十五个阶段不是把知识点平铺，而是按「先能对、再能快；先单进程、再并发；先本地能跑、再线上可观测」的认知负担递进。每引入一个新机制，都要能挂到前一阶段已建立的心智模型上；否则就只是多记一个名词，遇到问题时仍然不知道回哪里补。",
 "分水岭在 L3–L6：事件循环、流、V8 与并发。中间件顺序、错误边界、性能排查、内存泄漏，最终都会追到这几层。跳过它们的典型症状是「能照着写出服务，但一遇到异步失败或延迟抖动就只能重启试试」。工程实践若无机制支撑，会退化成抄配置。",
 "三条选路的判断依据不同：零基础读者需要语言与运行时的连续铺垫；有前端经验的人缺的是宿主能力与模块系统，可以直接从 L2 切入再回补 L1；已在写 Node 服务的人应先用能力自评定位缺口，直接进 L5、L10、L11、L12。跳读时务必看每讲顶部的前置与出口能力。",
 "阶段之间还存在具体依赖边：L4 的背压决定 L8 的 multipart 上传不会打爆内存；L3 的事件循环决定 L6 的优雅退出是否真的排空连接；L9 的幂等决定 L12 的灰度回滚能否安全执行。能说出两条以上这样的依赖边，说明建立的是地图而不是背了目录。",
 "把路线落到执行层面：先写一张表，列出自己的起点、入口讲次、需要回补的三个前置、以及每阶段的验收方式（能独立跑通综合讲、能解释三个易错点）。后续每完成一阶段就更新一次，教程就不是线性读物，而是一份可核对的学习计划。",
]
D[6] = [
 "ECMAScript 由 TC39 制定，只规定语法、内置对象与可观察行为；宿主负责提供超出语言本身的能力。浏览器给 DOM、window 与 fetch，Node 给 process、Buffer、node: 模块。规范允许不同实现采用不同优化路径，只要观察结果一致——这是 V8 能做隐藏类、内联缓存与推测优化的前提。",
 "V8 的流水线可以再细：Parser 生成 AST，Ignition 生成字节码并收集类型反馈，Sparkplug 做一层快速非优化机器码，TurboFan 再对真正热点做推测优化。反馈向量记录调用点见过的类型与对象形状；假设被打破就 deopt 回字节码。所谓「JS 变快」是这条链持续工作的结果，不是解释执行变快。",
 "隐藏类与内联缓存把「对象像哈希表」的直觉修正过来：属性访问先查隐藏类得到偏移，内联缓存记住最近见过的形状。构造顺序不同、中途 delete、混用类型都会生成新形状或让缓存变多态，超多态会退化成哈希查找。这也是构造时一次写全字段比事后补字段更快的原因。",
 "宿主能力的边界在跨平台代码里最明显：node:fs、node:net、process 在浏览器里没有，Web 标准的 Request/Response/ReadableStream 在多数运行时都有。写通用库时把宿主相关能力隔离到适配层，用能力探测（typeof、动态 import 加 try/catch）而不是假设，才能一份代码多端运行。",
 "验证三层边界有个很直接的办法：把 builtinModules 打出来，看看哪些是 Node 内置；再检查 globalThis 上哪些属性来自宿主；最后用 --trace-opt 观察一个函数何时被优化、何时 deopt。这三项把「规范/宿主/引擎」从名词变成可观察的事实。",
]
D[7] = [
 "词法环境在编译期就确定了结构，运行期往里填绑定。内部函数的 [[Environment]] 指向创建它的环境，因此闭包记住的是一组绑定而不是值快照：后续赋值会被看到，环境整体保持可达。V8 会尽量只捕获实际用到的变量，但捕获一个大对象依然会连带留下整块数据。",
 "for (var i ...) 与 for (let i ...) 的差别不在语法糖，而在环境数量：var 是函数作用域，整轮循环共用一个绑定，三个回调都指向它；let 为每次迭代新建词法环境，回调各自捕获不同绑定。想把 var 版本修好，除了 let，还可以用 IIFE 或把值作为参数传进去，本质是手动复制一份绑定。",
 "泄漏排查要顺着可达性走：GC 从全局对象、当前栈、活跃句柄、JS 句柄这些根出发标记，一条从根到对象的引用链存在，对象就不会被回收。监听器数组、模块顶层 Map、未清理的定时器、未 close 的 watcher 都是常见的「根」。堆快照里看的 retaining path 就是这条路。",
 "服务端有四条实用纪律：捕获范围最小化（只留 traceId/userId，不留整个 req）；缓存有容量或 TTL；监听器配对解绑，最好用 AbortSignal 让生命周期自动清理；长任务分批让出循环。MaxListenersExceededWarning 默认阈值 10，出现时先查注册与解绑是否成对，而不是调大阈值。",
 "把闭包和 ALS、中间件上下文连起来看：AsyncLocalStorage 之所以能跨 await 透传，正是因为异步资源创建时会继承当前环境。理解了闭包的引用语义，就明白为什么上下文不会串到别的请求，也明白为什么在闭包里塞大对象会同时拖慢 GC 与放大堆快照。",
]
D[8] = [
 "this 的四条绑定可以形式化为优先级：new > 显式（call/apply/bind）> 隐式（obj.f()）> 默认。bind 返回的函数内部记录绑定值，后续再 call 也改不了；箭头函数没有 [[ThisMode]]，沿词法作用域向外找。ESM 默认严格模式，所以默认绑定是 undefined 而不是全局对象。",
 "属性查找走 [[Get]]：先查自有属性的描述符，未命中沿 [[Prototype]] 向上，遇到访问器就调用 getter 并把最初的 receiver 传进去。写入通常落在自身，除非原型链上有 setter。这解释了一个经典坑：把可变数组放在原型上，看似每个实例有自己的字段，实际所有实例读写同一个引用。",
 "class 是原型链的语法糖，但细节不少：方法定义在原型上且不可枚举，字段初始化落在实例，static 挂在构造函数上，super 依赖 [[HomeObject]] 而不是简单的语法替换。私有字段 #x 由引擎保证不可外部访问，与约定式 _x 完全不同。",
 "构造顺序影响隐藏类：{a:1,b:2} 与 {b:2,a:1} 会生成两条转换链，属性访问无法共用内联缓存。热路径上应统一构造路径、一次写全字段、用 null/undefined 表示空值而不是 delete。这既是 V8 优化要求，也让对象形状在调试时更可预测。",
 "工程中最常见的 this 丢失是把对象方法当回调传给第三方库。两种修法各有场景：bind 适合把函数交给别人调用（生成固定绑定的新函数），箭头函数包裹适合在同一作用域内定义。判断标准是「谁决定调用点」——由外部决定就 bind，由自己决定就用词法 this。",
]
D[9] = [
 "七种原始类型是 Undefined、Null、Boolean、Number、String、Symbol、BigInt，其余皆对象。访问原始值属性时引擎临时装箱成包装对象，调用结束丢弃，因此给字符串挂属性不会保留。typeof null === 'object' 是历史遗留，判断数组用 Array.isArray，判断 null 直接 === null。",
 "ToPrimitive 的触发点分布在三类上下文：运算符（+ 有字符串参与就拼接，- * / 走 ToNumber）、比较（== 会做转换，=== 不会）、真值判断（if、&&、||、! 走 ToBoolean）。对象转换的优先级是 Symbol.toPrimitive → valueOf → toString，日期类型还把字符串提示优先于数字提示。",
 "真值表要按类别记：0/-0/0n/NaN、''、null/undefined 为假；'0'、'false'、' '、[]、{}、函数都为真。[] == false 为真是因为两边都转成数字 0，而不是数组「空」。这类结果反直觉，所以工程上统一用 ===，把是否允许转换的决策显式写在代码里。",
 "边界校验的顺序有讲究：先检查原始字符串是否为空或非法格式，再 Number 转换，再用 Number.isFinite / Number.isInteger 取值。若直接 Number('') 会得到 0，业务不允许空值时就会被误放行。BigInt 与 Number 混算抛 TypeError，序列化时还要单独处理（JSON.stringify 不接受 BigInt）。",
 "把转换规则做成回归用例很划算：覆盖 '5'+1 与 '5'-1、== 的几组反直觉结果、Boolean('0')、Number('')、typeof null、BigInt 混算。每次升级 Node 版本或改校验层时跑一遍，能防止「顺手简化一下判断」悄悄把 '0' 变成 false。",
]
D[10] = [
 "属性描述符分两类且互斥：数据描述符有 value/writable，访问器描述符有 get/set，共有的 configurable 决定能否删除或改描述符，enumerable 决定会不会出现在 for...in、Object.keys、JSON.stringify 里。Object.defineProperty 默认三个布尔位全是 false，这与对象字面量的默认行为相反。",
 "冻结有三个层次要分清：Object.preventExtensions 只禁止加新属性，seal 再禁止删除并把 configurable 置 false，freeze 进一步把 writable 置 false。三者都是浅层且只作用于自有属性，嵌套对象仍可改。深冻结要递归且处理循环引用，用 WeakSet 记录已访问对象。",
 "Proxy 能拦截 get、set、has、ownKeys、deleteProperty、apply、construct 等十三种内部方法，Reflect 提供对应的默认行为。最隐蔽的坑是 get 陷阱漏传 receiver：访问器里的 this 会指向错误对象。正确写法是 Reflect.get(target, key, receiver)，让最初的接收者一路传下去。",
 "元编程的成本在热路径上很实在：每次属性访问都多一层函数调用，且会阻碍内联缓存的形状推断。描述符适合配置元数据与不可枚举标记，Proxy 适合边界拦截与调试代理；把高频业务对象用 Proxy 包一层，往往比一次性的数据结构重构更慢。",
 "验证手段可以很具体：Object.getOwnPropertyDescriptor 看描述符，Object.keys 对比枚举结果，Reflect.ownKeys 连不可枚举与 Symbol 键一起列出。再写一个 get 陷阱故意漏传 receiver，观察访问器里 this 的变化，比读规范条文更容易记住这条约束。",
]
D[11] = [
 "迭代协议只要求两件事：对象有 Symbol.iterator 并返回一个迭代器，迭代器有 next() 返回 { value, done }。生成器同时实现两者，还额外支持 return() 与 throw()。for...of 在 break、throw 或 return 提前退出时会调用 return()，这给了 finally 释放资源的机会。",
 "惰性求值的收益可以用内存模型算清楚：数组管道要在每一步产生中间数组，峰值内存与输入规模成正比；生成器管道一次只持有一个值，且下游提前停止后上游自然暂停。readline、Readable 的异步迭代器、数据库游标都是同一模型在 IO 场景的延伸。",
 "跨 chunk 的边界问题在迭代器里同样存在：生成器 yield 的是「已经对齐好的记录」，而不是原始字节块。把成帧逻辑放在生成器里、业务转换放在下游生成器里，两段都不碰全量数据，是流式处理的基本分层。yield* 负责把两段接起来并保持惰性。",
 "常见陷阱值得单列：迭代器是单次消费的，展开过一次再遍历就得到空；在管道里误用 [...iterable] 或 Array.from 会瞬间把所有数据拉进内存；generator 的 return() 若没在 finally 里清理，提前 break 会留下句柄。异步迭代还要处理 for await 里的错误传播。",
 "把协议推广到工程：自定义分页拉取器可以实现 Symbol.asyncIterator，让调用方用统一的 for await 消费；测试里可以用一个生成固定序列的可迭代对象替代真实文件流。协议的价值在于消费端只认识 next()，生产端可以是内存、文件、网络或无限序列。",
]
D[12] = [
 "Promise A+ 只规定 then 的行为，Node 的实现还包含状态锁定、异步调度与 unhandledRejection 检测。executor 同步执行、回调异步调度这两条一起保证了「订阅时机不影响结果」：无论 then 在 resolve 之前还是之后注册，回调都在微任务队列里执行。",
 "Promise Resolution Procedure 是最容易被跳过的一条：resolve 收到 thenable 时必须异步展开并防重入，还要处理 thenable 自我保护与循环引用。手写实现若直接把 thenable 当值塞进去，链式组合就会失效。真实引擎还会对原生 Promise 走快速路径。",
 "四种组合器的失败语义差异很大：all 任一 rejected 即快速失败但其余任务继续跑；allSettled 永远等全部结束并返回 status/value/reason；race 取第一个 settled，超时后原请求仍在运行；any 忽略失败直到全部失败才抛 AggregateError。取消必须另配 AbortSignal。",
 "unhandledRejection 的判定时机是「某轮循环结束时仍无 handler」，所以晚一拍补 catch 有时能消除告警，但这不该成为写法依赖。生产里创建 Promise 时就挂 catch，或立即把 Promise 交回 await 链；进程级兜底只做记录与优雅退出。",
 "把输出顺序题当作检验工具：同步栈、nextTick、微任务、then 链、timers、check 混在一起时，能逐行写出打印顺序，说明状态机与队列模型都建立了。反过来，背答案而在 await 位置变化后答错，说明记的是题而不是规则。",
]
D[13] = [
 "async 函数返回 Promise，await 把函数剩余部分包装成微任务续体注册到被等待值的 then 上。它让出的是当前函数帧，不是线程；引擎在 await 处暂停，事件循环仍可处理其它回调。理解这一点，就能同时解释「await 不会阻塞定时器」和「循环里 await 会串行」。",
 "并发组合的关键是把「发起」与「等待」拆成两步：const pa = taskA(), pb = taskB(); await Promise.all([pa, pb])。两次 await 的串行写法会把总耗时变成各任务之和。数量大时用分批或并发池，避免瞬时在途数打满连接池与文件描述符。",
 "错误边界有三类容易漏：未 await 的旁路 Promise、回调式 API 里的抛错、以及 Promise 构造函数内同步 throw。async 函数的 try/catch 只能接住 await 链上的 rejection；把异步操作都显式 return 或 await，兜底才有意义。",
 "顶层 await 只在 ESM 合法，因为 ESM 求值阶段允许等待；CommonJS 的同步加载模型没有这个阶段。顶层 await 还会让依赖它的模块都等待，模块图里一处慢就会拖慢整棵子树，启动路径上要谨慎使用。",
 "并发池的实现要点是「固定数量 worker + 原子游标」：每个 worker 循环取下一个索引，结果按下标写回预分配数组。这样既限制在途数，又保证输出顺序稳定。加上 AbortSignal 与重试预算后，就是生产任务队列的最小可用形态。",
]
D[14] = [
 "Error 的 name、message、stack 各自承担不同用途：name/code 用于分类聚合，message 给人读，stack 定位调用点。ES2022 的 { cause } 解决了最深的一层问题——包装异常时保留根因，日志与 APM 才能沿链展开，而不是只剩「上游调用失败」。",
 "stack 是捕获时生成的字符串，不会自动跨异步边界续接；async 函数的栈较完整，是因为引擎把各 await 帧的调用信息做了拼接（zero-cost async stack traces）。回调式 API 的抛错在另一个栈，只能通过 error-first 回调或 error 事件传出。",
 "自定义错误类要显式 super(message, options)、设置 name 与 code，并在低编译目标下修复原型链，否则 instanceof 会失效。分类建议按可重试性：4xx/校验失败不可重试，5xx/ETIMEDOUT/ECONNRESET 可重试，TypeError 是编程错误要修代码，EMFILE/OOM 要告警扩容。",
 "包装回调成 Promise 时有两个细节：错误分支必须 return，否则后续代码继续执行会产生二次副作用；executor 内部要 try/catch 包住回调调用，同步抛错才能转成 reject。EventEmitter 没有 error 监听器会直接抛未捕获异常，这是刻意的安全默认。",
 "进程级兜底的动作顺序是记录结构化日志、把就绪探针置失败停止接流、排空在途连接、以非零码退出，由守护进程重启。不要在 uncaughtException 里尝试恢复业务状态——进程状态已不可信，继续服务只会把不确定放大。",
]
D[15] = [
 "手写 Promise 的验收清单应当覆盖六个边界：多次 resolve 只生效一次、resolve 另一个 Promise 会跟随、then 回调抛错传给下一环、同步 resolve 后 then 仍异步、all 保持输入顺序、all 空数组立即 fulfilled。跑通 happy path 说明不了实现是否合格。",
 "状态机实现里最容易错的是回调队列：pending 时把 onFulfilled/onRejected 存起来，settled 后直接调度；若先 resolve 再 then，回调仍需异步。用 queueMicrotask 统一调度，能保证「同步代码先于任何回调」这条规范语义。",
 "then 必须返回新 Promise，并用 resolvePromise 处理回调返回值：普通值直接 resolve，thenable 递归展开，自引用要抛 TypeError。忘记 return 内层 Promise 是链断裂的根因，也是「catch 接不住错误」的常见来源。",
 "静态组合器都基于 then：all 用计数器与预分配数组保持顺序，race 用首次 settle 抢占，allSettled 把每个结果包装成状态对象，any 收集失败原因。catch/finally 也只是 then 的语法糖——finally 的回调返回值被忽略，但抛错会覆盖原结果。",
 "把这层实现能力和工程连起来：读过 Resolution Procedure，才明白为什么 await 一个第三方 thenable 可能永远挂住；写过调度逻辑，才明白 unhandledRejection 为什么在轮次末尾判定。实现不是为了让生产用它，而是为了让上层语义不再靠猜。",
]
D[16] = [
 "Node 的分层可以按职责画成四层：V8 负责解析编译与堆，标准库用 JS 封装并internalBinding 连到 C++，libuv 提供事件循环、线程池与跨平台 IO，内核完成真实 socket 与文件操作。业务代码在最上层，任何耗时都会沿这条链向下传导。",
 "典型 API 的归属值得逐项记：net/http 的 socket 等待走 epoll/kqueue/IOCP 就绪通知；fs 的多数异步操作、dns.lookup、crypto.pbkdf2、zlib 异步方法提交线程池；同步版本直接在主线程执行；JSON.parse 与正则回溯属于 V8 主线程工作。归属不同，优化手段完全不同。",
 "事件循环延迟直方图比 CPU 使用率更贴近服务体验：CPU 30% 但 P99 高，往往是主线程被长任务占住，回调取不出来；CPU 打满但延迟平稳，可能是后台线程在做加密或压缩。monitorEventLoopDelay 的 percentile(99) 能直接反映调度被推迟多久。",
 "线程池默认 4 条，UV_THREADPOOL_SIZE 必须在进程启动前设置。池打满时文件与 DNS 排队，表现像「网络变慢」；把 CPU 密集任务塞进线程池只是换个地方占核。健康检查这类关键路径不要依赖线程池 API，避免共享排队拖垮探活。",
 "把分层变成实验：用 UV_THREADPOOL_SIZE=1 与 8 跑同一组 pbkdf2 并发任务，对比总耗时与事件循环延迟；再插入一段同步忙等，观察 P99 是否独立抬升。两组结果能让你在真实故障里快速判断该扩线程、拆任务还是查下游。",
]
D[17] = [
 "require 的六步是解析、补全、读取、包装、执行、缓存。解析要区分相对路径、绝对路径与裸包名；裸包沿当前目录的 node_modules 逐级向上查找。补全依次尝试精确文件、.js/.json/.node、目录的 package.json main 与 index.js。",
 "包装函数注入 exports、require、module、__filename、__dirname 五个参数，这正是模块作用域的来源。exports 只是 module.exports 的初始引用，写 exports = {...} 会切断引用，导致导出丢失；正确写法是 module.exports = {...} 或 exports.x = ...。",
 "缓存按解析后的绝对路径保存 module.exports，同一模块被 require 十次只执行一次顶层代码。缓存带来单例语义，也让「改了文件没生效」成为必然：要 delete require.cache[id] 并重新 require，但已拿到旧引用的地方仍指向旧对象。",
 "循环引用时后加载的一方拿到的是对方尚未填充完的 exports：函数声明因提升可用，赋值表达式可能还没跑。修法是把共享状态抽到第三个模块、把读取推迟到函数内调用、或用依赖倒置让双方都不直接依赖对方。",
 "ESM 与 CJS 的边界在这讲就该立住：CommonJS 同步加载、值导出、运行时解析；ESM 三阶段、活绑定、静态分析。require 不能加载 ESM（会抛 ERR_REQUIRE_ESM），ESM 里要用 createRequire 才能取 CJS。混用前先确认包的 type 与 exports。",
]
D[18] = [
 "ESM 的三阶段不是实现细节，而是语义来源：解析阶段建静态模块图，实例化阶段为导出创建绑定但不填值，求值阶段按深度优先执行顶层代码。顶层 await 因为求值阶段可等待而合法，循环引用里的 TDZ 因为绑定已建、值未填而出现。",
 "活绑定与值导出的差别可以用一个实验看清：导出 let n 并在函数里修改，CJS 导入方拿到的是拷贝，ESM 导入方会读到新值。这也是为什么 ESM 能被静态分析、tree-shaking 与并行加载，而 CJS 只能在运行时确定依赖。",
 "import 说明符必须是静态可分析的字面量，运行时决定加载目标要用 await import(expr)。import.meta.url 是模块自身的 file: URL，配合 fileURLToPath 与 new URL 可以替代 __dirname/__filename；直接拼字符串处理路径会在空格与百分号编码上出错。",
 "ESM 里没有 CommonJS 的五个注入参数，也没有 require。需要加载 CJS 时用 createRequire(import.meta.url)，需要读包内 JSON 时用 fs 显式读取并 JSON.parse，或用 import assertions/with 语法（取决于 Node 版本）。",
 "把迁移成本列清楚：包.json 里的 type、文件扩展名、exports 条件、顶层 await、__dirname 换算、测试框架兼容性、监控 SDK 的加载方式。逐项验证后再切，比先改文件再逐个修报错省事得多。",
]
D[19] = [
 "exports 一旦声明就是唯一入口映射，main 被取代，未列出的子路径对外返回 ERR_PACKAGE_PATH_NOT_EXPORTED。这是把「内部实现」与「公开 API」显式分开的设计，不是兼容性倒退；发布前应主动列出允许的子路径，包括常用的 ./package.json。",
 "条件导出按对象键的书写顺序匹配：node/import/require/browser/default 中最具体的放前面，default 放最后。Node 在解析阶段就挑好目标文件，不会执行代码再判断。把 default 放最前会让其它条件永不命中，而且没有任何报错。",
 "双包状态分裂是最隐蔽的坑：若 CJS 与 ESM 入口各自初始化一份缓存或计数器，同一进程里会出现两个实例。正确做法是把共享实现放在唯一核心模块，两个入口只做薄包装；CJS 入口避免顶层 await，ESM 入口不要直接指向 .cjs。",
 "类型声明也要按条件对齐：import 条件指向 .d.mts，require 条件指向 .d.cts，否则 TypeScript 在 NodeNext 解析下会给出错误提示。发布前用 tsc --noEmit 分别以两种模块制式消费一次包，能提前暴露类型与运行时入口不一致。",
 "验证矩阵建议至少四项：ESM 直接 import、CJS require、打包器以 browser 条件解析、子路径白名单与拒绝行为。每项都在临时目录里用真实安装（npm pack + npm install）跑，而不是在源仓库里靠相对路径自测。",
]
D[20] = [
 "package.json 可以按三组读：解析组（type、main、module、exports、imports）、发布组（files、bin、private、publishConfig）、运行组（scripts、engines、packageManager、dependencies 谱系）。分组之后，字段之间的优先级才容易记。",
 "files 是发布白名单，但 package.json、README、LICENSE 与 main 指向的文件会始终包含。npm 打包时还会叠加 .npmignore 与 .gitignore 的规则。常见事故是构建产物在 dist/ 却没进白名单，本地能跑、发布后缺文件。",
 "bin 字段把文件注册成命令，安装时 npm 在 .bin 目录创建链接；入口首行必须有 shebang（#!/usr/bin/env node），否则系统不知道用哪个解释器。全局安装时链接到全局可执行目录，本地安装时放在 node_modules/.bin 供 scripts 调用。",
 "依赖分组直接决定生产镜像内容：dependencies 是运行时所需，devDependencies 在 npm ci --omit=dev 后被跳过，peerDependencies 由宿主提供，optionalDependencies 失败不阻断安装。把运行时依赖误放进 devDependencies，本地无感、线上 MODULE_NOT_FOUND。",
 "发布前两道检查最省事：npm publish --dry-run 看真实文件清单与包体积；在临时目录 npm install 生成的 .tgz 并用 --omit=dev 运行入口。再配 engines 与 packageManager 锁定运行时与包管理器版本，整条发布链才可复现。",
]
D[21] = [
 "semver 的范围写法决定了依赖树能不能漂移：^1.2.3 允许升到 <2.0.0，~1.2.3 只允许 <1.3.0，精确版本与锁文件才是确定结果。package.json 描述「可以接受什么」，package-lock.json 或 pnpm-lock.yaml 描述「这次实际装了什么」，两者不能互相替代。",
 "npm 的扁平化把兼容版本尽量提升到顶层 node_modules，减少重复安装；不兼容的留在嵌套目录。副作用是幽灵依赖：代码里用了未声明的包，因为被别人提升恰好能解析到。pnpm 用内容寻址仓库加符号链接，默认隔离，换工具后这类代码立刻暴露。",
 "锁文件里的 integrity 是内容哈希，配合 resolved 字段保证下载内容未被替换。lockfileVersion 3 只保留 packages 映射，比 v1 的树状结构更紧凑。评审 PR 时看锁文件变化，能发现「只改了一行代码却偷偷升了十几个间接依赖」。",
 "npm ci 与 npm install 的差别是流程性的：ci 先清空 node_modules、严格按锁文件安装、锁文件与 package.json 不一致直接失败且不改写锁文件；install 会按 semver 求解并可能更新锁文件。CI 与生产构建只用 ci，本地新增依赖时才用 install。",
 "供应链控制不止锁文件：审查新依赖的维护者、发布历史与 install 脚本（postinstall 会执行任意代码）、警惕名称近似包、定期生成 SBOM 并跑审计。遇到 peer 冲突用 overrides 显式声明版本，不要用 --force 把不兼容硬压进依赖树。",
]
D[22] = [
 "npm scripts 的执行环境有三条规则：node_modules/.bin 被临时加入 PATH，npm_package_* 变量被注入，pre<name>/post<name> 按名字自动成对触发。局部安装的 CLI 因此可以直接写名字调用，不需要 npx 前缀或全局安装。",
 "生命周期钩子的触发点不同：prepublishOnly 只在 publish 前，prepare 在 install 与 publish 前，prepack/postpack 围绕打包。把重构建放进 prepare 会让每次 npm install 都变慢；把 E2E 放进 pre-commit 会让钩子被绕过。按耗时分配到不同执行点。",
 "参数透传用 -- 分隔：npm run test -- --grep async 中，-- 之后的 --grep async 交给脚本而不是 npm 自己消费。跨平台脚本避免 shell 特有语法（如 > 重定向、$VAR 展开），改用 Node 脚本或 cross-env 之类工具，否则 Windows 上会失败。",
 "bin 注册成命令需要三件事同时成立：package.json 的 bin 字段指向入口、入口首行 shebang、文件在 files 白名单里被发布。npm link 会在全局创建指向当前目录的链接，适合开发期验证；改代码后无需重新 link，但入口路径变了要重新声明。",
 "把门禁串成一条 check 命令（npm run lint && npm run typecheck && npm run test），让编辑器、提交前钩子与 CI 共用。&& 保证失败即停；命令写在 scripts 里，避免 CI 复制粘贴出一版逐渐漂移的脚本列表。",
]
