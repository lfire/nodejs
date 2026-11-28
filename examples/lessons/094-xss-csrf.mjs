/**
 * 第 094 讲 · XSS / CSRF / CORS / CSP 的防线
 * 课程页：/security/xss-csrf
 * 运行：node examples/lessons/094-xss-csrf.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：一组响应头与转义示例 =====
function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]))
}
// 不截断：XSS 转义必须看到完整结果，半截字符串看不出闭合标签有没有被处理
console.log('上下文转义:', escapeHtml('<script>alert(1)</script>'))

const headers = {
  'content-security-policy': "default-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none'",
  'x-content-type-options': 'nosniff',
  'referrer-policy': 'strict-origin-when-cross-origin',
  'strict-transport-security': 'max-age=31536000; includeSubDomains',
  'set-cookie': 'sid=...; HttpOnly; Secure; SameSite=Lax',
}
console.log('安全响应头:')
for (const [k, v] of Object.entries(headers)) console.log(' ', k + ':', v)

const allowedOrigins = new Set(['https://app.example.com'])
function cors(origin, withCredentials) {
  if (!allowedOrigins.has(origin)) return null
  if (withCredentials && origin === '*') return null
  return { 'access-control-allow-origin': origin, vary: 'Origin' }
}
console.log('CORS 白名单命中:', JSON.stringify(cors('https://app.example.com', true)))
console.log('CORS 未命中:', cors('https://evil.example.com', true))

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 上下文转义: &lt;script&gt;alert(1)&lt;/script&gt;
// 安全响应头:
//   content-security-policy: default-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none'
//   x-content-type-options: nosniff
//   referrer-policy: strict-origin-when-cross-origin
//   strict-transport-security: max-age=31536000; includeSubDomains
//   set-cookie: sid=...; HttpOnly; Secure; SameSite=Lax
// CORS 白名单命中: {"access-control-allow-origin":"https://app.example.com","vary":"Origin"}
// CORS 未命中: null
