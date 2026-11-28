/**
 * 第 010 讲 · 属性描述符、Proxy 与 Reflect
 * 课程页：/basics/object-descriptors
 * 运行：node examples/lessons/010-object-descriptors.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用描述符解释三个常见现象 =====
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

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// keys: [ 'name' ]
// hidden: 42
// descriptor: { value: 42, writable: false, enumerable: false, configurable: false }
// 浅冻结仍可改: 2
// proxy: NODE
