/**
 * 第 090 讲 · zod 校验、DTO 与边界防护
 * 课程页：/data/validation
 * 运行：node examples/lessons/090-validation.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：一次边界校验的完整流程 =====
// 不引入依赖，用最小校验器演示 schema 思路
const rules = {
  name: v => typeof v === 'string' && v.length >= 1 && v.length <= 32,
  age: v => Number.isInteger(v) && v >= 0 && v <= 150,
  email: v => typeof v === 'string' && /^[^@]+@[^@]+\.[^@]+$/.test(v),
}
function validate(input) {
  const errors = []
  const out = {}
  for (const [key, rule] of Object.entries(rules)) {
    if (!rule(input[key])) errors.push({ path: key, message: 'invalid ' + key })
    else out[key] = input[key]
  }
  for (const key of Object.keys(input)) if (!(key in rules)) errors.push({ path: key, message: 'unexpected field' })
  return errors.length ? { ok: false, errors } : { ok: true, data: out }
}
console.log('合法:', JSON.stringify(validate({ name: 'Ada', age: 36, email: 'a@x.com' })))
console.log('非法:', JSON.stringify(validate({ name: '', age: -1, extra: 1 })))
console.log('真实项目用 zod：schema 一处定义，z.infer 推导类型，safeParse 返回字段级错误')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 合法: {"ok":true,"data":{"name":"Ada","age":36,"email":"a@x.com"}}
// 非法: {"ok":false,"errors":[{"path":"name","message":"invalid name"},{"path":"age","message":"invalid age"},{"path":"email","message":"invalid email"},{"path":"extra","message":"unexpected field"}]}
// 真实项目用 zod：schema 一处定义，z.infer 推导类型，safeParse 返回字段级错误
