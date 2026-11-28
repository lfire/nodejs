/**
 * 第 111 讲 · TLS / HTTPS / HSTS 与证书轮换
 * 课程页：/deploy/https
 * 运行：node examples/lessons/111-https.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：检查证书信息与到期时间 =====
import { X509Certificate } from 'node:crypto'
import { readFileSync, existsSync } from 'node:fs'

// 用自带能力演示证书字段读取；无证书文件时给出自检清单
const demoCert = new URL('../../docs/public/cert-demo.pem', import.meta.url)
console.log('证书解析 API 可用:', typeof X509Certificate === 'function')
if (existsSync(demoCert)) {
  const x = new X509Certificate(readFileSync(demoCert))
  console.log('主题:', x.subject, '签发者:', x.issuer)
  console.log('有效期至:', x.validTo)
  const days = Math.round((new Date(x.validTo) - Date.now()) / 86400000)
  console.log('剩余天数:', days, days < 30 ? '⚠ 需要续期' : '正常')
} else {
  console.log('未提供示例证书，生产自检项:')
  for (const item of ['证书链完整（含中间证书）', 'SNI 多域名匹配', 'HSTS max-age 渐进放大',
                      'Cookie Secure + SameSite', '到期前 30/14/7 天告警', '续期失败告警'])
    console.log(' -', item)
}
console.log('TLS1.3 1-RTT / 会话恢复 0-RTT；用 SSL Labs 之类工具验证链完整性')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 证书解析 API 可用: true
// 未提供示例证书，生产自检项:
//  - 证书链完整（含中间证书）
//  - SNI 多域名匹配
//  - HSTS max-age 渐进放大
//  - Cookie Secure + SameSite
//  - 到期前 30/14/7 天告警
//  - 续期失败告警
// TLS1.3 1-RTT / 会话恢复 0-RTT；用 SSL Labs 之类工具验证链完整性
