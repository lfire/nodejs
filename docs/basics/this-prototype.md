---
title: 第 008 讲 this 绑定规则、原型链与 class 语法糖
description: 能准确判断任意调用点的 this 与属性查找路径；JavaScript 语言地基 · 基础 · 约 45 分钟
---

# 第 008 讲 · this 绑定规则、原型链与 class 语法糖

this 的规则其实只有四条，难的是它不看函数「定义在哪」，只看「怎么被调用」。原型链同样如此：属性查找是一条运行时的链，class 只是给这条链套了一层语法糖。把这两件事拆开，框架里那些 bind、箭头函数和 ctx 封装就不再神秘。

<StageHeader stage='JavaScript 语言地基' level='基础' time='45 分钟' goal='能准确判断任意调用点的 this 与属性查找路径' prereq='第 006 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/008-this-prototype.mjs`，在仓库根目录执行 `node examples/lessons/008-this-prototype.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑通示例，按代码里 `console.log` 的先后顺序对照输出框；再按讲义里的小练习只改一处（数值、路径或开关），看是哪一行输出跟着变。
- **时间怎么分配**：这一讲标注约 45 分钟，建议 14 分钟读讲义、22 分钟跑与改示例、9 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## this 由调用点决定，不由定义位置决定

this 的规则其实只有四条，难点在于它不看函数定义在哪，只看怎么被调用。默认绑定、隐式绑定、显式绑定和 new 绑定按优先级生效；箭头函数没有自己的 this，沿词法作用域向外找。严格模式下默认绑定是 undefined 而不是全局对象，而 ESM 默认就处在严格模式，这解释了很多「浏览器里正常、Node 里报错」的差异。

填空处要补的是 `bind`。需要永久固定 this，而不是调用一次。bind 返回的新函数内部记录绑定值，后续再 call 也无法改写；apply/call 只作用于当次调用。

每个函数内部有 [[ThisMode]]：箭头函数是 lexical，普通函数是 global/strict。原型链查找发生在 [[Get]] 内部方法里，会一路走到 null；这也是为什么在原型上放可变对象会被所有实例共享——写入看似在实例，实际读到的是原型上同一个引用。

**把绑定规则一次跑完**

```js
const obj = {
  name: 'obj',
  show() { return this?.name },
  arrow: () => this?.name,
}
const detached = obj.show

console.log('隐式:', obj.show())
console.log('默认:', detached())
console.log('显式:', obj.show.call({ name: 'bound' }))

function Person(name) { this.name = name }
Person.prototype.say = function () { return this.name }
console.log('new:', new Person('ada').say())
console.log('原型:', Object.getPrototypeOf(new Person('x')) === Person.prototype)
console.log('箭头词法:', obj.arrow())
```

<LineByLine title='逐行拆解 · 把绑定规则一次跑完' code='const obj = {\n  name: &#39;obj&#39;,\n  show() { return this?.name },\n  arrow: () =&gt; this?.name,\n}\nconst detached = obj.show\n\nconsole.log(&#39;隐式:&#39;, obj.show())\nconsole.log(&#39;默认:&#39;, detached())\nconsole.log(&#39;显式:&#39;, obj.show.call({ name: &#39;bound&#39; }))\n\nfunction Person(name) { this.name = name }\nPerson.prototype.say = function () { return this.name }\nconsole.log(&#39;new:&#39;, new Person(&#39;ada&#39;).say())\nconsole.log(&#39;原型:&#39;, Object.getPrototypeOf(new Person(&#39;x&#39;)) === Person.prototype)\nconsole.log(&#39;箭头词法:&#39;, obj.arrow())' :notes='["声明 obj，保存后面步骤要用的值。","给对象填上 name 这个字段，值来自 &#39;obj&#39;。","调用 show，完成这一行要做的动作。","给对象填上 arrow 这个字段，值来自 () => this?.name。","闭合上一段结构。","声明 detached，保存后面步骤要用的值。","空行，把前后两段逻辑分开。","把 &#39;隐式:&#39;, obj.show()) 打印到终端，用来核对这一步是否符合预期。","把 &#39;默认:&#39;, detached()) 打印到终端，用来核对这一步是否符合预期。","把 &#39;显式:&#39;, obj.show.call({ name: 打印到终端，用来核对这一步是否符合预期。","空行，把前后两段逻辑分开。","定义 Person，后面调用它完成这一讲要演示的动作。","定义一个内联函数，供这里立即使用。","把 &#39;new:&#39;, new Person(&#39;ada&#39;).sa 打印到终端，用来核对这一步是否符合预期。","把 &#39;原型:&#39;, Object.getPrototypeOf 打印到终端，用来核对这一步是否符合预期。","把 &#39;箭头词法:&#39;, obj.arrow()) 打印到终端，用来核对这一步是否符合预期。"]' />

<OutputBox title='把绑定规则一次跑完 · 运行结果' output='隐式: obj\n默认: undefined\n显式: bound\nnew: ada\n原型: true\n箭头词法: undefined' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 四种绑定与它们的优先级

**四种绑定与箭头函数**

默认绑定、隐式绑定、显式绑定（call/apply/bind）、new 绑定按优先级生效；箭头函数没有自己的 this，沿词法作用域向外找。严格模式下默认绑定是 undefined 而不是全局对象，ESM 默认就是严格模式。

this 的四条绑定可以形式化为优先级：new &gt; 显式（call/apply/bind）&gt; 隐式（`obj.f()`）&gt; 默认。bind 返回的函数内部记录绑定值，后续再 call 也改不了；箭头函数没有 [[ThisMode]]，沿词法作用域向外找。ESM 默认严格模式，所以默认绑定是 undefined 而不是全局对象。

属性读取会触发 [[Get]]：先查自有属性，未命中沿 [[Prototype]] 逐层向上，遇到访问器就调用 getter 并传入最初的 receiver。class 的方法定义在原型上且不可枚举，字段初始化才落在实例上。把可变对象放在原型上，看似「共享一份默认值」，实际会让所有实例读写同一个引用。

「把方法当回调传出去后报错」的根因：隐式绑定丢失，严格模式下 this 为 undefined。用箭头函数包裹或提前 bind。

动手验证时，「基础：修复丢失的 this」对应的是：把示例里的 detached 改成能打印 obj，给出 bind 与箭头函数两种写法。


## 默认、隐式、显式、new

「绑定规则优先级」按「调用形式」划分：new `F()` 对应 新建实例；call/apply/bind 对应 显式指定的对象；`obj.f()` 对应 obj。后面几项同样落在这套划分里：`f()` 对应 严格模式 undefined / 否则全局；箭头函数 对应 词法外层的 this。最后一列「备注」依次是 优先级最高；bind 返回的函数不能再被 call 改写；隐式绑定，赋值后立即丢失；ESM 默认严格模式。

示例依次演示隐式调用、解绑后的默认绑定、call 显式指定、new 绑定与原型链判断，最后用箭头函数说明词法 this。注意 `obj.arrow()` 打印 undefined 而不是报错：箭头函数取到模块顶层的 this，可选链让结果安全地停在 undefined。

工程中最常见的 this 丢失是把对象方法当回调传给第三方库。两种修法各有场景：bind 适合把函数交给别人调用（生成固定绑定的新函数），箭头函数包裹适合在同一作用域内定义。判断标准是「谁决定调用点」——由外部决定就 bind，由自己决定就用词法 this。

本讲的核心结论：this 由调用形式决定，不由定义位置决定；箭头函数走词法 this；绑定优先级：new &gt; 显式 &gt; 隐式 &gt; 默认；ESM 默认严格模式，默认绑定为 undefined；class 是原型链的语法糖，方法在原型上，可变状态不要放原型。

动手验证时，「进阶：验证原型共享陷阱」对应的是：写一个把数组放在原型上的构造函数，创建两个实例并互相影响，再修正为每实例独立。

**绑定规则优先级**

| 调用形式 | this 指向 | 备注 |
| --- | --- | --- |
| new `F()` | 新建实例 | 优先级最高 |
| call/apply/bind | 显式指定的对象 | bind 返回的函数不能再被 call 改写 |
| `obj.f()` | obj | 隐式绑定，赋值后立即丢失 |
| `f()` | 严格模式 undefined / 否则全局 | ESM 默认严格模式 |
| 箭头函数 | 词法外层的 this | 不受以上四条影响 |


## 原型链与 class


属性读取先查自身，再沿 [[Prototype]] 逐层向上；写入通常落在自身，除非遇到 setter。class 的方法定义在原型上且不可枚举，字段初始化才落在实例上。 super 依赖 [[HomeObject]]，不是简单的语法替换。

「同一段逻辑，两种 this 写法」不是两种可以互换的写法：普通方法这一侧，回调是默认绑定，丢失了外层 this；箭头函数这一侧，箭头函数沿词法作用域取到 run 的 this。

「class 的方法实际放在哪里？」的正确答案是「原型上且不可枚举」：方法定义在原型上，字段初始化才落在实例。

验证原型链可以做三个实验：`Object.getPrototypeOf` 看链、在原型上放数组看共享、用 class 与对象字面量分别创建同名方法看枚举差异。三者分别对应查找、共享与语法糖。

<CodeTabs title='同一段逻辑，两种 this 写法' :tabs='[{"label":"普通方法","code":"const handler = {\n  id: 1,\n  run() { setTimeout(function () {\n    console.log(this?.id) // undefined\n  }, 0) }\n}","note":"回调是默认绑定，丢失了外层 this。"},{"label":"箭头函数","code":"const handler = {\n  id: 1,\n  run() { setTimeout(() => {\n    console.log(this.id) // 1\n  }, 0) }\n}","note":"箭头函数沿词法作用域取到 run 的 this。"}]' />


## 属性查找沿 [[Prototype]] 向上

<ConceptDiagram type='flow4' title='属性查找沿原型链的方向' labels='自有属性::先查对象本身|原型对象::沿原型链向上|上层原型::直到顶层原型|未找到::返回 undefined' caption='属性读取不是「对象里有没有」，而是沿原型链逐层向上；任何一层遇到访问器就调用 getter，写入则通常落在对象自身。' />

先把「[[Prototype]]」的范围划清楚：对象内部指向另一个对象的链接，属性查找在自身未命中时沿这条链向上，直到 null。后面凡是用到这个词的判断，都以此处定义为准。

属性查找走 [[Get]]：先查自有属性的描述符，未命中沿 [[Prototype]] 向上，遇到访问器就调用 getter 并把最初的 receiver 传进去。写入通常落在自身，除非原型链上有 setter。这解释了一个经典坑：把可变数组放在原型上，看似每个实例有自己的字段，实际所有实例读写同一个引用。

构造顺序影响隐藏类：{a:1,b:2} 与 {b:2,a:1} 会生成两条转换链，属性访问无法共用内联缓存。热路径上应统一构造路径、一次写全字段、用 null/undefined 表示空值而不是 delete。这既是 V8 优化要求，也让对象形状在调试时更可预测。

收束时把 this、原型与描述符串起来：this 决定函数执行上下文，原型决定属性查找路径，描述符决定属性能不能被读写枚举。三者共同构成 JS 对象模型，缺一块都解释不了某些现象。


## class 只是原型链的一层语法

class 是原型链的语法糖，但细节不少：方法定义在原型上且不可枚举，字段初始化落在实例，static 挂在构造函数上，super 依赖 [[HomeObject]] 而不是简单的语法替换。私有字段 #x 由引擎保证不可外部访问，与约定式 _x 完全不同。

「以为 class 有独立的一套继承」的根因：class 仍基于原型链，只是语法与不可枚举方法。用 getPrototypeOf / 属性描述符验证。

「实例之间共享了数组状态」的根因：可变对象放在原型上，被所有实例共享。在构造函数/字段初始化里为每实例创建。

「进阶：验证原型共享陷阱」要验证的是：写一个把数组放在原型上的构造函数，创建两个实例并互相影响，再修正为每实例独立。动手时把 「用 push 观察共享」、「把初始化移入构造函数」 作为观察点。items 的引用在原型上，两个实例读到同一个数组对象。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 把方法当回调传出去后报错 | 隐式绑定丢失，严格模式下 this 为 undefined | 用箭头函数包裹或提前 bind |
| 实例之间共享了数组状态 | 可变对象放在原型上，被所有实例共享 | 在构造函数/字段初始化里为每实例创建 |
| 以为 class 有独立的一套继承 | class 仍基于原型链，只是语法与不可枚举方法 | 用 getPrototypeOf / 属性描述符验证 |


## 修复丢失的 this 与共享状态

「ESM 里直接调用一个普通函数，this 是？」的正确答案是「undefined」：ESM 默认严格模式，默认绑定为 undefined。

关于「`obj.arrow()` 的输出是？」，先自己给出判断再往下看：箭头函数在对象字面量里定义，词法外层是模块顶层；ESM 顶层的 this 是 undefined，可选链让它返回 undefined 而不是抛错。

「基础：修复丢失的 this」要验证的是：把示例里的 detached 改成能打印 obj，给出 bind 与箭头函数两种写法。动手时把 「注意 bind 返回新函数」、「箭头函数取词法 this」 作为观察点。两种方案适用场景不同：bind 适合传给第三方回调，箭头适合在同一作用域内定义。

把对象方法传给第三方回调时，隐式绑定会丢失，提前 bind 或用箭头函数包裹是两种常见解法；前者适合把函数交给别人调用，后者适合同一作用域内定义。构造对象时一次写全字段并避免 delete，既保持形状稳定利于 V8 优化，也避免实例间意外共享状态。

<Exercise title='基础：修复丢失的 this' task='把示例里的 detached 改成能打印 obj，给出 bind 与箭头函数两种写法。' :hints='["注意 bind 返回新函数","箭头函数取词法 this"]' solution='const ok = obj.show.bind(obj)\nconsole.log(ok())' explain='两种方案适用场景不同：bind 适合传给第三方回调，箭头适合在同一作用域内定义。' />

<Exercise title='进阶：验证原型共享陷阱' task='写一个把数组放在原型上的构造函数，创建两个实例并互相影响，再修正为每实例独立。' :hints='["用 push 观察共享","把初始化移入构造函数"]' solution='function T() {}\nT.prototype.items = []\nconst a = new T(), b = new T()\na.items.push(1)\nconsole.log(b.items.length) // 1' explain='items 的引用在原型上，两个实例读到同一个数组对象。' />

<Predict no='008-1' q='obj.arrow() 的输出是？' :options='["obj","报错","undefined","global"]' answer='2' output='undefined' explain='箭头函数在对象字面量里定义，词法外层是模块顶层；ESM 顶层的 this 是 undefined，可选链让它返回 undefined 而不是抛错。' />

<FillBlank no='008-2' tpl='const bound = obj.show.___({ name: &#39;fixed&#39; })\nconsole.log(bound())' :answers='["bind"]' hint='需要永久固定 this，而不是调用一次。' explain='bind 返回的新函数内部记录绑定值，后续再 call 也无法改写；apply/call 只作用于当次调用。' />

<Quiz no='008-3' q='ESM 里直接调用一个普通函数，this 是？' :options='["全局对象","调用者对象","模块对象","undefined"]' answer='3' explain='ESM 默认严格模式，默认绑定为 undefined。' />

<Quiz no='008-4' q='class 的方法实际放在哪里？' :options='["原型上且不可枚举","每个实例各一份","全局对象上","模块闭包里"]' answer='0' explain='方法定义在原型上，字段初始化才落在实例。' />


## 绑定规则与查找路径要分开记

把对象方法传给回调函数就丢了 this；在 class 方法里写箭头函数又「意外地」正常。这不是引擎随机，而是绑定规则与词法 this 的区别。

this 和原型是框架设计里最常被打包装的两处语义：Koa 的 ctx、Nest 的依赖注入都要回到这里。下一讲处理类型与隐式转换。

把绑定规则和事件回调连起来：DOM/EventEmitter 的回调用普通函数时 this 由调用方决定，用箭头函数时取词法 this。选哪种取决于「谁决定调用点」，这是工程里最实用的一条判断。

把形状稳定和构造工厂连起来：统一工厂函数一次写全字段，既保持隐藏类一致，也让对象在日志与快照里更容易归类。构造路径散落各处，是性能与可维护性的共同隐患。

<KnowledgeCard title='第 008 讲 · 一页纸速记' :points='["this 由调用形式决定，不由定义位置决定；箭头函数走词法 this","绑定优先级：new > 显式 > 隐式 > 默认","ESM 默认严格模式，默认绑定为 undefined","class 是原型链的语法糖，方法在原型上，可变状态不要放原型"]' :pitfalls='["把方法当回调传出去后报错","实例之间共享了数组状态","以为 class 有独立的一套继承"]' summary='this 和原型是框架设计里最常被打包装的两处语义：Koa 的 ctx、Nest 的依赖注入都要回到这里。下一讲处理类型与隐式转换。' />


<CheckList id='LESSON-008' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「this 由调用形式决定，不由定义位置决定；箭头函数走词法 this」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/008-this-prototype.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：修复丢失的 this」：把示例里的 detached 改成能打印 obj，给出 bind 与箭头函数两种写法。","遇到「把方法当回调传出去后报错」时，能说出原因并给出修正：用箭头函数包裹或提前 bind"]' />

---

配套示例：`examples/lessons/008-this-prototype.mjs`，运行 `node examples/lessons/008-this-prototype.mjs` 即可复现本讲主示例。

[上一讲](/basics/scope-closure) · [返回课程总目录](/guide/curriculum) · [下一讲](/basics/types-coercion)
