/**
 * 第 064 讲 · 类型设计：泛型、narrowing 与声明文件
 * 课程页：/engineering/type-design
 * 运行：node examples/lessons/064-type-design.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：泛型、判别联合与 schema 推导 =====
// 等价的 TypeScript 声明：
// type Result<T> = { ok: true; data: T } | { ok: false; error: string }
// 下面用 JSDoc 在纯 .mjs 里表达同一组泛型约束，保证示例可直接运行。

/** @template T
 *  @param {T} data
 *  @returns {{ ok: true, data: T } | { ok: false, error: string }}
 */
function wrap(data) {
  return { ok: true, data }
}

/** @template T
 *  @param {{ ok: true, data: T } | { ok: false, error: string }} r
 *  @returns {T}
 */
function unwrap(r) {
  if (!r.ok) throw new Error(r.error)   // 判别字段收窄到失败分支
  return r.data                        // 此处 T 精确
}

// 运行时边界：schema 一次定义，类型由它推导
// const User = z.object({ id: z.number().int(), name: z.string().min(1) })
// type User = z.infer<typeof User>

console.log('泛型保留输入输出关系:', JSON.stringify(wrap({ id: 1 })))
console.log('收窄后取值:', JSON.stringify(unwrap(wrap([1, 2]))))
console.log('边界校验要用运行时 schema，静态类型不能替代')
console.log('公共 API 显式写返回类型，避免推断出实现细节')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 泛型保留输入输出关系: {"ok":true,"data":{"id":1}}
// 收窄后取值: [1,2]
// 边界校验要用运行时 schema，静态类型不能替代
// 公共 API 显式写返回类型，避免推断出实现细节
