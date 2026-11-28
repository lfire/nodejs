---
title: 第 077 讲 Nest：模块、依赖注入与装饰器
description: 能搭出模块化、可注入、可测试的控制器层；Web 服务与主流框架 · 进阶 · 约 55 分钟
---

# 第 077 讲 · Nest：模块、依赖注入与装饰器

Nest 把模块化、依赖注入与装饰器带进 Node 服务端：控制器只声明路由，业务逻辑放在可注入的 Provider 里。理解 DI 容器的解析方式，比记住一堆装饰器更重要。

<StageHeader stage='Web 服务与主流框架' level='进阶' time='55 分钟' goal='能搭出模块化、可注入、可测试的控制器层' prereq='第 063 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/077-nest.mjs`，在仓库根目录执行 `node examples/lessons/077-nest.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **框架怎么学**：这一阶段的示例都用 Node 内置模块**还原框架的核心机制**，不需要安装 Express / Koa / Fastify / Nest / Egg / Hono；目的是先看清框架替你承担了哪一段。真要在项目里用，按练习里的等价写法迁移即可。
- **时间怎么分配**：这一讲标注约 55 分钟，建议 16 分钟读讲义、28 分钟跑与改示例、11 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## Nest 里很少看到 new Service()

为什么 Nest 里很少看到 new `Service()`？为什么一个模块要显式 imports/exports？为什么装饰器能在运行时决定路由元数据？

填空处要补的是 `service`。声明该类需要的依赖。容器读到构造参数类型后，会解析对应 Provider 并注入实例。

**用原生代码模拟 DI 容器**

```js
// 演示容器按构造函数声明解析依赖，不引入框架
class Container {
  constructor() { this.registry = new Map() }
  register(token, factory, deps = []) { this.registry.set(token, { factory, deps }) }
  resolve(token) {
    const rec = this.registry.get(token)
    if (!rec) throw new Error('未注册: ' + token)
    return rec.factory(...rec.deps.map(d => this.resolve(d)))
  }
}
class Repo { find(id) { return { id, name: 'Ada' } } }
class Service {
  constructor(repo) { this.repo = repo }
  get(id) { return this.repo.find(id) }
}
class Controller {
  constructor(service) { this.service = service }
  handle(id) { return this.service.get(id) }
}
const c = new Container()
c.register('Repo', () => new Repo())
c.register('Service', repo => new Service(repo), ['Repo'])
c.register('Controller', svc => new Controller(svc), ['Service'])
console.log('解析结果:', JSON.stringify(c.resolve('Controller').handle(7)))

// 测试里替换实现，调用方无需改动
c.register('Repo', () => ({ find: id => ({ id, name: 'fake' }) }))
console.log('替换后:', JSON.stringify(c.resolve('Controller').handle(7)))
```

<OutputBox title='用原生代码模拟 DI 容器 · 运行结果' output='解析结果: {&quot;id&quot;:7,&quot;name&quot;:&quot;Ada&quot;}\n替换后: {&quot;id&quot;:7,&quot;name&quot;:&quot;fake&quot;}' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## Module、Controller、Provider 的边界

「Nest 概念」按「概念」划分：Module 对应 组织与可见性边界；Controller 对应 HTTP 入出口；Provider 对应 可注入的业务实现。后面几项同样落在这套划分里：Guard / Pipe / Interceptor 对应 鉴权、校验、横切。最后一列「类比」依次是 包；路由层；服务/仓库；中间件链。

Nest 的 Module 用 imports/providers/exports 定义组织边界：只有 export 出去的 Provider 才能被别的模块注入。Controller 声明路由，Provider 承载逻辑，容器按构造函数参数类型解析依赖。

装饰器在类定义时把路由、参数、守卫等元数据写到目标上，容器启动时读取它们构建路由表。理解元数据这一步，就能解释「为什么改了装饰器却没生效」往往是模块没被 imports 或元数据被覆盖。

「模块不写 exports 却到处 import」的根因：运行时解析失败。显式声明对外暴露的 Provider。

把作用域连起来：singleton/request/transient 决定状态生命周期，选错会让请求级数据串到别的请求。

动手验证时，「基础：加一个 Guard」对应的是：用原生函数模拟鉴权守卫：在 handler 前检查 token，失败直接返回 401。

**Nest 概念**

| 概念 | 职责 | 类比 |
| --- | --- | --- |
| Module | 组织与可见性边界 | 包 |
| Controller | HTTP 入出口 | 路由层 |
| Provider | 可注入的业务实现 | 服务/仓库 |
| Guard / Pipe / Interceptor | 鉴权、校验、横切 | 中间件链 |


## imports / providers / exports

Module 用 imports/providers/exports 定义组织边界；装饰器在类定义时把路由与注入元数据写到目标上，容器启动时读取它们构建路由表。构造依赖从调用方移到容器，替换实现不需要改调用方。

**模块、控制器与 Provider**

Module 是组织边界，用 imports 引入别的模块、providers 注册可注入对象、exports 决定对外暴露什么。Controller 负责 HTTP 层，Provider（Service/Repository）承载逻辑，依赖通过构造函数声明，由容器创建并注入。

「装饰器在 Nest 中主要用于？」的正确答案是「在类定义时写入路由与注入元数据」：容器启动时读取这些元数据构建路由与依赖图。

把模块可见性连起来：只有 exports 出去的 Provider 才能被别的模块注入，边界比「能不能 import」更严格。

动手验证时，「进阶：写可替换 Repository 的测试」对应的是：给 Service 注入内存 Repository，测试查询逻辑而不启动服务器或数据库。


### 装饰器写入路由与注入元数据

**装饰器与元数据**

装饰器在类定义时把路由、参数、守卫等元数据写到目标上，容器启动时读取它们构建路由表。DI 的价值在于替换实现：测试里把真实 Repository 换成内存版，不需要改调用方。

Nest 把模块化、依赖注入与装饰器带进 Node 服务端：Controller 只声明路由，业务逻辑放在可注入的 Provider 里。理解 DI 容器的解析方式比记装饰器重要。

业务逻辑下沉到 Provider，测试里注入内存 Repository 而不启动服务器或数据库。DI 多一层间接，调试时要能读懂容器的解析路径。


## 容器把构造依赖从调用方移走

DI 的本质是把「构造依赖」从调用方移到容器：调用方只声明需要什么，容器决定给哪个实现。由此带来两个收益——测试可替换实现、模块可显式声明边界；代价是多了一层间接，调试时要能读懂容器的解析路径。

「依赖注入最主要的收益是？」的正确答案是「调用方不构造依赖，实现可替换、易测试」：解耦构造与消费，是大型项目可维护性的基础。

「在 Controller 里直接 new Repository」的根因：失去可替换性，测试要连真库。构造函数声明依赖。

关于「模块、控制器与 Provider」：Module 是组织边界，用 imports 引入别的模块、providers 注册可注入对象、exports 决定对外暴露什么。


## 替换实现不需要改调用方

DI 的核心收益是替换实现：测试里把真实 Repository 换成内存版，不需要改调用方，也不需要启动服务器。代价是多一层间接，调试时要能读懂容器的解析路径与作用域（singleton/request/transient）。

验证 DI：把真实 Repository 换成内存版，确认 Controller 零改动且测试不需要启动服务器。

收束时把这一讲与第 62 讲分层、第 131 讲迁移连起来：DI 的价值在替换实现时最直观。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 在 Controller 里直接 new Repository | 失去可替换性，测试要连真库 | 构造函数声明依赖 |
| 模块不写 exports 却到处 import | 运行时解析失败 | 显式声明对外暴露的 Provider |
| 把业务逻辑堆在 Controller | 难以复用与单测 | 下沉到 Provider |


## 注入内存 Repository 做单测

关于「示例中把 Repo 替换成 fake 后 Controller 会？」，先自己给出判断再往下看：Controller 只依赖 Repository 的接口，不关心具体实现。

「进阶：写可替换 Repository 的测试」要验证的是：给 Service 注入内存 Repository，测试查询逻辑而不启动服务器或数据库。动手时把 「依赖通过构造函数传入」、「断言行为而非实现」 作为观察点。这正是 DI 在测试里兑现价值的地方。

「基础：加一个 Guard」要验证的是：用原生函数模拟鉴权守卫：在 handler 前检查 token，失败直接返回 401。动手时把 「守卫是可组合的横切逻辑」、「与业务解耦」 作为观察点。把它抽成独立层，Controller 就只处理业务。

<Exercise title='基础：加一个 Guard' task='用原生函数模拟鉴权守卫：在 handler 前检查 token，失败直接返回 401。' :hints='["守卫是可组合的横切逻辑","与业务解耦"]' solution='const guard = (ctx) =&gt; ctx.headers.authorization ? true : 401' explain='把它抽成独立层，Controller 就只处理业务。' />

<Exercise title='进阶：写可替换 Repository 的测试' task='给 Service 注入内存 Repository，测试查询逻辑而不启动服务器或数据库。' :hints='["依赖通过构造函数传入","断言行为而非实现"]' solution='const svc = new Service({ find: async id =&gt; ({ id }) })' explain='这正是 DI 在测试里兑现价值的地方。' />

<Predict no='077-1' q='示例中把 Repo 替换成 fake 后 Controller 会？' :options='["报错","返回 fake 的数据，代码不变","仍返回 Ada","需要重新编译"]' answer='1' output='返回 fake 的数据，代码不变' explain='Controller 只依赖 Repository 的接口，不关心具体实现。' />

<FillBlank no='077-2' tpl='constructor(private readonly ___: UserService) {}' :answers='["service"]' hint='声明该类需要的依赖。' explain='容器读到构造参数类型后，会解析对应 Provider 并注入实例。' />

<Quiz no='077-3' q='依赖注入最主要的收益是？' :options='["代码更少","自动并行","调用方不构造依赖，实现可替换、易测试","免写类型"]' answer='2' explain='解耦构造与消费，是大型项目可维护性的基础。' />

<Quiz no='077-4' q='装饰器在 Nest 中主要用于？' :options='["压缩代码","生成锁文件","加密响应","在类定义时写入路由与注入元数据"]' answer='3' explain='容器启动时读取这些元数据构建路由与依赖图。' />


## 业务逻辑下沉，DI 才兑现价值

「把业务逻辑堆在 Controller」的根因：难以复用与单测。下沉到 Provider。

守卫、管道、拦截器分别对应鉴权、校验、横切处理；把业务逻辑写进 Controller 会让这三层失去意义，也无法单独测试。业务下沉到 Provider 是这一讲最重要的工程纪律。

本讲的核心结论：Nest = Module 组织边界 + Controller 处理 HTTP + Provider 承载逻辑；DI 把依赖构造移到容器，实现可替换；装饰器写入元数据，容器启动时构建路由与依赖图；业务逻辑下沉到 Provider，测试可注入内存实现。

和第 131 讲的框架迁移对照连起来：保持 service 与 repository 不变，只替换 HTTP 适配层，契约测试三次全绿才算迁移成功。DI 的价值在这种场景里最直观。

关于「装饰器与元数据」：装饰器在类定义时把路由、参数、守卫等元数据写到目标上，容器启动时读取它们构建路由表。

<KnowledgeCard title='第 077 讲 · 一页纸速记' :points='["Nest = Module 组织边界 + Controller 处理 HTTP + Provider 承载逻辑","DI 把依赖构造移到容器，实现可替换","装饰器写入元数据，容器启动时构建路由与依赖图","业务逻辑下沉到 Provider，测试可注入内存实现"]' :pitfalls='["在 Controller 里直接 new Repository","模块不写 exports 却到处 import","把业务逻辑堆在 Controller"]' summary='三种设计哲学都看过了，下一讲补上约定式框架与边缘运行时。' />


<CheckList id='LESSON-077' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「Nest = Module 组织边界 + Controller 处理 HTTP + Provider 承载逻辑」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/077-nest.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：加一个 Guard」：用原生函数模拟鉴权守卫：在 handler 前检查 token，失败直接返回 401。","遇到「在 Controller 里直接 new Repository」时，能说出原因并给出修正：构造函数声明依赖"]' />

---

配套示例：`examples/lessons/077-nest.mjs`，运行 `node examples/lessons/077-nest.mjs` 即可复现本讲主示例。

[上一讲](/web/fastify) · [返回课程总目录](/guide/curriculum) · [下一讲](/web/egg-hono)
