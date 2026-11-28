/**
 * 第 008 讲 · this 绑定规则、原型链与 class 语法糖
 * 课程页：/basics/this-prototype
 * 运行：node examples/lessons/008-this-prototype.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：把绑定规则一次跑完 =====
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

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 隐式: obj
// 默认: undefined
// 显式: bound
// new: ada
// 原型: true
// 箭头词法: undefined
