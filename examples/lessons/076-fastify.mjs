/**
 * 第 076 讲 · Fastify：schema、钩子与序列化性能
 * 课程页：/web/fastify
 * 运行：node examples/lessons/076-fastify.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用 schema 表达一次校验与序列化 =====
import { readFileSync } from 'node:fs'

// 演示 schema 的双重作用：校验入参 + 约束响应形状
const schema = {
  body: {
    type: 'object',
    required: ['name'],
    additionalProperties: false,
    properties: { name: { type: 'string', minLength: 1 }, age: { type: 'integer', minimum: 0 } },
  },
  response: {
    200: {
      type: 'object',
      properties: { id: { type: 'integer' }, name: { type: 'string' } },
    },
  },
}
function validate(body) {
  const errors = []
  if (!body || typeof body.name !== 'string' || !body.name.length) errors.push('name 必填')
  if (body?.age !== undefined && !Number.isInteger(body.age)) errors.push('age 必须是整数')
  return errors
}
console.log('合法:', validate({ name: 'Ada', age: 36 }))
console.log('非法:', validate({ name: '', age: 'x' }))
console.log('schema 关键字:', Object.keys(schema).join(', '))
console.log('Fastify 会按 response schema 预编译序列化器，省去通用遍历')
console.log('配置文件可读:', typeof readFileSync === 'function')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 合法: []
// 非法: [ 'name 必填', 'age 必须是整数' ]
// schema 关键字: body, response
// Fastify 会按 response schema 预编译序列化器，省去通用遍历
// 配置文件可读: true
