---
title: 第 010 讲 属性描述符、Proxy 与 Reflect
description: 能用描述符控制对象行为并说明 Proxy 的开销；JavaScript 语言地基 · 基础 · 约 45 分钟
---

# 第 010 讲 · 属性描述符、Proxy 与 Reflect

对象在 JS 里不是一张随意的哈希表：每个属性都带描述符，读取与写入会经过 [[Get]] / [[Set]] 内部方法，Proxy 则可以在这层插一脚。理解描述符后，冻结、不可枚举、只读配置、以及 ORM/校验库的元编程写法都会变得直白。

<StageHeader stage='JavaScript 语言地基' level='基础' time='45 分钟' goal='能用描述符控制对象行为并说明 Proxy 的开销' prereq='第 009 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/010-object-descriptors.mjs`，在仓库根目录执行 `node examples/lessons/010-object-descriptors.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **陌生名词**：这一讲会先遇到 ORM；它们会在 L9 展开，这里按字面理解即可，不必停下来查资料。
- **怎么练**：先跑通示例，按代码里 `console.log` 的先后顺序对照输出框；再按讲义里的小练习只改一处（数值、路径或开关），看是哪一行输出跟着变。
- **时间怎么分配**：这一讲标注约 45 分钟，建议 14 分钟读讲义、22 分钟跑与改示例、9 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 对象不是一张随意的哈希表

JS 对象看起来是一张随意的哈希表，实际上每个属性都带描述符：configurable 决定能否删除或改描述符，enumerable 决定会不会出现在枚举里，数据描述符有 value/writable，访问器描述符有 get/set。`Object.defineProperty` 默认把三个布尔位都设为 false，这与对象字面量的默认行为不同，也是很多「新加的属性枚举不到」的原因。

为什么 `Object.keys` 看不到 class 的方法？为什么 `Object.freeze` 之后某些属性还是能改？为什么用 Proxy 包装后性能会掉？答案都在属性描述符与内部方法的调用路径上。

属性查找不是简单的 map 查询：[[Get]] 会先找自有属性，未命中沿原型链，找到访问器就调用 getter，并传入最初的 receiver。Proxy 的 get 陷阱若不把 receiver 传给 Reflect，访问器里的 this 会指向错误对象，这是很多「响应式对象」实现的隐蔽 bug。

冻结有三个层次要分清：`Object.preventExtensions` 只禁止加新属性，seal 再禁止删除并把 configurable 置 false，freeze 进一步把 writable 置 false。三者都是浅层且只作用于自有属性，嵌套对象仍可改。深冻结要递归且处理循环引用，用 WeakSet 记录已访问对象。

先把「[[Get]]」的范围划清楚：读取属性时被调用的内部方法：查自有属性、沿原型链、处理访问器，并把最初的 receiver 传下去。后面凡是用到这个词的判断，都以此处定义为准。

**用描述符解释三个常见现象**

```js
const target = { name: 'node' }
Object.defineProperty(target, 'hidden', { value: 42, enumerable: false })

console.log('keys:', Object.keys(target))
console.log('hidden:', target.hidden)
console.log('descriptor:', Object.getOwnPropertyDescriptor(target, 'hidden'))

const frozen = Object.freeze({ nested: { n: 1 } })
frozen.nested.n = 2
console.log('浅冻结仍可改:', frozen.nested.n)

const traced = new Proxy(target, {
  get(t, key, receiver) {
    if (key === 'name') return Reflect.get(t, key, receiver).toUpperCase()
    return Reflect.get(t, key, receiver)
  },
})
console.log('proxy:', traced.name)
```

<LineByLine title='逐行拆解 · 用描述符解释三个常见现象' code='const target = { name: &#39;node&#39; }\nObject.defineProperty(target, &#39;hidden&#39;, { value: 42, enumerable: false })\n\nconsole.log(&#39;keys:&#39;, Object.keys(target))\nconsole.log(&#39;hidden:&#39;, target.hidden)\nconsole.log(&#39;descriptor:&#39;, Object.getOwnPropertyDescriptor(target, &#39;hidden&#39;))\n\nconst frozen = Object.freeze({ nested: { n: 1 } })\nfrozen.nested.n = 2\nconsole.log(&#39;浅冻结仍可改:&#39;, frozen.nested.n)\n\nconst traced = new Proxy(target, {\n  get(t, key, receiver) {\n    if (key === &#39;name&#39;) return Reflect.get(t, key, receiver).toUpperCase()\n    return Reflect.get(t, key, receiver)\n  },\n})\nconsole.log(&#39;proxy:&#39;, traced.name)' :notes='["声明 target，保存后面步骤要用的值。","调用 Object.defineProperty，完成这一行要做的动作。","空行，把前后两段逻辑分开。","把 &#39;keys:&#39;, Object.keys(target) 打印到终端，用来核对这一步是否符合预期。","把 &#39;hidden:&#39;, target.hidden) 打印到终端，用来核对这一步是否符合预期。","把 &#39;descriptor:&#39;, Object.getOwn 打印到终端，用来核对这一步是否符合预期。","空行，把前后两段逻辑分开。","声明 frozen，保存后面步骤要用的值。","给前面声明过的变量写入新值。","把 &#39;浅冻结仍可改:&#39;, frozen.nested.n) 打印到终端，用来核对这一步是否符合预期。","空行，把前后两段逻辑分开。","声明 traced，保存后面步骤要用的值。","调用 get，完成这一行要做的动作。","判断条件，决定是否进入这个分支。","把 Reflect.get(t, key, receiver 交回调用方。","给数组或对象填上这一项数据。","闭合上一段结构。","把 &#39;proxy:&#39;, traced.name) 打印到终端，用来核对这一步是否符合预期。"]' />

<OutputBox title='用描述符解释三个常见现象 · 运行结果' output='keys: [ &#39;name&#39; ]\nhidden: 42\ndescriptor: { value: 42, writable: false, enumerable: false, configurable: false }\n浅冻结仍可改: 2\nproxy: NODE' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 数据描述符与访问器描述符

属性描述符分两类且互斥：数据描述符有 value/writable，访问器描述符有 get/set，共有的 configurable 决定能否删除或改描述符，enumerable 决定会不会出现在 for...in、`Object.keys`、`JSON.stringify` 里。`Object.defineProperty` 默认三个布尔位全是 false，这与对象字面量的默认行为相反。

「元编程的两种粒度」不是两种可以互换的写法：defineProperty这一侧，改单个属性的描述符，开销一次性；Proxy这一侧，拦截所有属性访问，灵活但有持续调用成本。

「描述符字段」按「字段」列出 4 项；「作用」一列依次是 能否删除/改描述符、是否出现在 for...in / `Object.keys`、能否通过赋值修改，对应的「字段」是 configurable、enumerable、writable。

Proxy 能拦截 get、set、has、ownKeys、deleteProperty、apply、construct 等十三种内部方法，Reflect 提供对应的默认行为。最隐蔽的坑是 get 陷阱漏传 receiver：访问器里的 this 会指向错误对象。正确写法是 `Reflect.get`(target, key, receiver)，让最初的接收者一路传下去。

元编程的成本在热路径上很实在：每次属性访问都多一层函数调用，且会阻碍内联缓存的形状推断。描述符适合配置元数据与不可枚举标记，Proxy 适合边界拦截与调试代理；把高频业务对象用 Proxy 包一层，往往比一次性的数据结构重构更慢。


### defineProperty 的三个默认 false


每个属性有 configurable、enumerable，以及 value/writable 或 get/set 二选一。defineProperty 默认把所有布尔位设为 false，这解释了「为什么新加的属性没出现在枚举里」。freeze 实际是把 writable 与 configurable 关掉，且只对自有属性生效。

**描述符字段**

| 字段 | 作用 | 默认值 |
| --- | --- | --- |
| configurable | 能否删除/改描述符 | defineProperty 时 false |
| enumerable | 是否出现在 for...in / `Object.keys` | defineProperty 时 false |
| writable | 能否通过赋值修改 | defineProperty 时 false |
| get / set | 读写时调用访问器 | 与 value/writable 互斥 |


### Proxy 与 Reflect 的分工


Proxy 拦截 13 种内部方法（get/set/has/ownKeys 等），Reflect 提供对应的默认行为。陷阱函数里用 Reflect 转发可以保持 receiver 正确；但每次属性访问都多一层调用，热路径上要谨慎使用。

<CodeTabs title='元编程的两种粒度' :tabs='[{"label":"defineProperty","code":"Object.defineProperty(o, &#39;id&#39;, {\n  value: 1, enumerable: false, writable: false\n})","note":"改单个属性的描述符，开销一次性。"},{"label":"Proxy","code":"new Proxy(o, { get(t, k) { return Reflect.get(t, k) } })","note":"拦截所有属性访问，灵活但有持续调用成本。"}]' />


## [[Get]] 与 receiver 的传递

填空处要补的是 `Reflect`。转发默认行为时保持 receiver。Reflect 的静态方法与 Proxy 陷阱一一对应，用来执行对象原本的内部方法语义。

「Proxy 里 this 绑错」的根因：get 陷阱漏传 receiver。用 `Reflect.get`(t, key, receiver) 转发。

「Proxy 的 get 陷阱里为什么推荐用 `Reflect.get`(t, k, receiver)？」的正确答案是「保持 receiver 正确，访问器里的 this 才不会错」：漏传 receiver 会让 getter 的 this 指向 proxy 之外的对象。

验证手段可以很具体：`Object.getOwnPropertyDescriptor` 看描述符，`Object.keys` 对比枚举结果，`Reflect.ownKeys` 连不可枚举与 Symbol 键一起列出。再写一个 get 陷阱故意漏传 receiver，观察访问器里 this 的变化，比读规范条文更容易记住这条约束。

「`Object.defineProperty` 省略 enumerable 时，属性会出现在 `Object.keys` 里吗？」的正确答案是「不会，默认 false」：defineProperty 的三个布尔位默认都是 false，与对象字面量的默认行为不同。


## Proxy 拦在哪里，Reflect 做什么

示例先用 defineProperty 加一个不可枚举属性，验证 `Object.keys` 看不到它但直接读取有值，并打印完整描述符；再演示 `Object.freeze` 对嵌套对象无效；最后用 Proxy 把 name 转成大写，同时用 Reflect 转发其它属性。三步分别对应描述符、冻结与拦截。

读取属性走 [[Get]]，先找自有属性再沿原型链；Proxy 可以拦截 get、set、has、ownKeys 等十几种内部方法，Reflect 则提供对应的默认行为。陷阱函数里必须用 `Reflect.get`(t, key, receiver) 把 receiver 透传，否则 getter 里的 this 会指向错误对象，这是响应式实现里很隐蔽的一类 bug。

「freeze 之后嵌套对象仍被修改」的根因：freeze 是浅层，只处理自有属性。递归冻结或用不可变数据结构。

「defineProperty 加的属性枚举不到」的根因：布尔描述符默认是 false。显式写 enumerable: true / configurable: true。

收束时把描述符、Proxy、Reflect 三者关系写清：描述符定义属性的行为，Proxy 拦截对属性的访问，Reflect 提供默认实现。理解这条链，ORM、响应式库与校验框架的很多写法就不再神秘。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| freeze 之后嵌套对象仍被修改 | freeze 是浅层，只处理自有属性 | 递归冻结或用不可变数据结构 |
| defineProperty 加的属性枚举不到 | 布尔描述符默认是 false | 显式写 enumerable: true / configurable: true |
| Proxy 里 this 绑错 | get 陷阱漏传 receiver | 用 `Reflect.get`(t, key, receiver) 转发 |


## 写一个深冻结并验证形状

关于「`Object.freeze`({ nested: { n: 1 } }) 后修改 `nested.n` 会？」，先自己给出判断再往下看：freeze 只冻结自有属性，nested 引用的对象本身没有被冻结；要深冻结需递归处理。

「进阶：写一个深冻结」要验证的是：实现 deepFreeze，处理对象、数组与循环引用，并说明为什么生产里更倾向不可变数据。动手时把 「用 WeakSet 防循环」、「递归前先冻结自身」 作为观察点。深冻结成本高且只防意外写入，不解决「新版本数据」的问题；不可变结构在更新语义上更清晰。

验证 Proxy 的边界：get/set/has/ownKeys 各写一个陷阱，观察哪些操作被拦截、哪些走默认行为；再故意漏传 receiver，看访问器里的 this 如何变化。两个实验分别覆盖能力与陷阱。

「基础：控制枚举与只读」要验证的是：定义一个不可枚举、不可写、可配置的 id 属性，验证 `Object.keys` 与赋值行为。动手时把 「显式写全三个布尔位」、「用 getOwnPropertyDescriptor 复核」 作为观察点。配置类元数据常见做法：不参与枚举，也不允许业务代码覆盖。

把元编程和性能连起来：代理层越多，内联缓存越难命中；热路径上应让对象形状稳定、属性访问直接。配置与调试场景用 Proxy 很合适，高频业务对象则要先量一量。

动手验证时，「基础：控制枚举与只读」对应的是：定义一个不可枚举、不可写、可配置的 id 属性，验证 `Object.keys` 与赋值行为。

<Exercise title='基础：控制枚举与只读' task='定义一个不可枚举、不可写、可配置的 id 属性，验证 Object.keys 与赋值行为。' :hints='["显式写全三个布尔位","用 getOwnPropertyDescriptor 复核"]' solution='Object.defineProperty(o, &#39;id&#39;, { value: 1, enumerable: false, writable: false, configurable: true })' explain='配置类元数据常见做法：不参与枚举，也不允许业务代码覆盖。' />

<Exercise title='进阶：写一个深冻结' task='实现 deepFreeze，处理对象、数组与循环引用，并说明为什么生产里更倾向不可变数据。' :hints='["用 WeakSet 防循环","递归前先冻结自身"]' solution='function deepFreeze(o, seen = new WeakSet()) {\n  if (!o || typeof o !== &#39;object&#39; || seen.has(o)) return o\n  seen.add(o); Object.freeze(o)\n  for (const v of Object.values(o)) deepFreeze(v, seen)\n  return o\n}' explain='深冻结成本高且只防意外写入，不解决「新版本数据」的问题；不可变结构在更新语义上更清晰。' />

<Predict no='010-1' q='Object.freeze({ nested: { n: 1 } }) 后修改 nested.n 会？' :options='["成功修改为 2","静默失败","抛 TypeError","只在严格模式成功"]' answer='0' output='成功修改为 2' explain='freeze 只冻结自有属性，nested 引用的对象本身没有被冻结；要深冻结需递归处理。' />

<FillBlank no='010-2' tpl='const p = new Proxy(t, { get(t, k, r) { return ___.get(t, k, r) } })' :answers='["Reflect"]' hint='转发默认行为时保持 receiver。' explain='Reflect 的静态方法与 Proxy 陷阱一一对应，用来执行对象原本的内部方法语义。' />

<Quiz no='010-3' q='Object.defineProperty 省略 enumerable 时，属性会出现在 Object.keys 里吗？' :options='["会","不会，默认 false","取决于严格模式","只有在原型上才会"]' answer='1' explain='defineProperty 的三个布尔位默认都是 false，与对象字面量的默认行为不同。' />

<Quiz no='010-4' q='Proxy 的 get 陷阱里为什么推荐用 Reflect.get(t, k, receiver)？' :options='["性能更好","Reflect 会自动深拷贝","保持 receiver 正确，访问器里的 this 才不会错","Proxy 要求必须这样写"]' answer='2' explain='漏传 receiver 会让 getter 的 this 指向 proxy 之外的对象。' />


## 元编程能力来自描述符这一层

不可枚举属性适合挂元数据，freeze 只冻结自有属性且是浅层的，嵌套对象仍可修改。Proxy 每次属性访问都多一层调用，热路径上要谨慎；需要长期持有子片段时用 `Buffer.from` 之类显式复制，而不是保留共享视图。描述符也是后面装饰器与 ORM 元编程的底层。

描述符与 Proxy 是后面装饰器、ORM 与校验库的底层。语言地基到这里过半，下一讲进入迭代协议与生成器。

本讲的核心结论：属性描述符决定可枚举、可写、可配置，defineProperty 默认全 false；freeze 是浅层且只处理自有属性；Proxy 拦截内部方法，Reflect 执行默认行为；get 陷阱务必透传 receiver，否则访问器 this 会错。

把描述符和配置对象连起来：不可枚举属性适合挂内部元数据，getter/setter 适合做惰性计算与校验，writable:false 适合冻结常量。三种用法对应三类需求，别都用普通赋值。

动手验证时，「进阶：写一个深冻结」对应的是：实现 deepFreeze，处理对象、数组与循环引用，并说明为什么生产里更倾向不可变数据。

<KnowledgeCard title='第 010 讲 · 一页纸速记' :points='["属性描述符决定可枚举、可写、可配置，defineProperty 默认全 false","freeze 是浅层且只处理自有属性","Proxy 拦截内部方法，Reflect 执行默认行为","get 陷阱务必透传 receiver，否则访问器 this 会错"]' :pitfalls='["freeze 之后嵌套对象仍被修改","defineProperty 加的属性枚举不到","Proxy 里 this 绑错"]' summary='描述符与 Proxy 是后面装饰器、ORM 与校验库的底层。语言地基到这里过半，下一讲进入迭代协议与生成器。' />


<CheckList id='LESSON-010' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「属性描述符决定可枚举、可写、可配置，defineProperty 默认全 false」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/010-object-descriptors.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：控制枚举与只读」：定义一个不可枚举、不可写、可配置的 id 属性，验证 Object.keys 与赋值行为。","遇到「freeze 之后嵌套对象仍被修改」时，能说出原因并给出修正：递归冻结或用不可变数据结构"]' />

---

配套示例：`examples/lessons/010-object-descriptors.mjs`，运行 `node examples/lessons/010-object-descriptors.mjs` 即可复现本讲主示例。

[上一讲](/basics/types-coercion) · [返回课程总目录](/guide/curriculum) · [下一讲](/basics/iteration)
