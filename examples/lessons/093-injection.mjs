/**
 * 第 093 讲 · 注入、SSRF、路径遍历与原型污染
 * 课程页：/security/injection
 * 运行：node examples/lessons/093-injection.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：四类注入的最小防线 =====
import path from 'node:path'

// ① 路径遍历：resolve 后校验前缀
const ROOT = '/srv/uploads'
function safeJoin(userPath) {
  const full = path.resolve(ROOT, userPath)
  if (!full.startsWith(ROOT + path.sep)) throw new Error('路径越界')
  return full
}
console.log('合法:', safeJoin('a/b.txt').startsWith(ROOT))
console.log('越界:', (() => { try { safeJoin('../../etc/passwd'); return '通过' } catch (e) { return e.message } })())

// ② 原型污染：拒绝危险键 + 无原型对象
function safeMerge(target, input) {
  const out = Object.assign(Object.create(null), target)
  for (const [k, v] of Object.entries(input)) {
    if (['__proto__', 'constructor', 'prototype'].includes(k)) continue
    out[k] = v
  }
  return out
}
const merged = safeMerge({ role: 'user' }, JSON.parse('{"__proto__":{"admin":true},"name":"A"}'))
console.log('合并结果:', JSON.stringify(merged), '全局未被污染:', ({}).admin === undefined)

// ③ SSRF：协议 + 解析后 IP 白名单（示意）
const allowed = u => ['http:', 'https:'].includes(u.protocol) && !/^(127\.|169\.254\.|10\.|192\.168\.)/.test(u.hostname)
console.log('公网 URL 可放行:', allowed(new URL('https://example.com')))
console.log('内网 URL 被拒:', !allowed(new URL('http://169.254.169.254/latest')))
console.log('④ SQL 注入防线：参数化查询，值永远不参与语法解析')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 合法: true
// 越界: 路径越界
// 合并结果: {"role":"user","name":"A"} 全局未被污染: true
// 公网 URL 可放行: true
// 内网 URL 被拒: true
// ④ SQL 注入防线：参数化查询，值永远不参与语法解析
