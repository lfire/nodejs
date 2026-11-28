/**
 * 第 096 讲 · 依赖供应链、锁文件审计与密钥管理
 * 课程页：/security/supply-chain
 * 运行：node examples/lessons/096-supply-chain.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：审计锁文件与检测泄漏 =====
import { readFileSync } from 'node:fs'

const lock = JSON.parse(readFileSync(new URL('../../package-lock.json', import.meta.url)))
const pkgs = Object.entries(lock.packages || {}).filter(([k]) => k.startsWith('node_modules/'))
const withIntegrity = pkgs.filter(([, v]) => !!v.integrity).length
console.log('锁文件版本:', lock.lockfileVersion)
console.log('依赖包数:', pkgs.length, '带完整性哈希:', withIntegrity)
console.log('完整性覆盖率:', Math.round(withIntegrity / Math.max(1, pkgs.length) * 100) + '%')

const text = 'const token = "AKIA1234567890ABCDEF"'
const patterns = [/AKIA[0-9A-Z]{16}/, /-----BEGIN [A-Z ]*PRIVATE KEY-----/, /ghp_[A-Za-z0-9]{20,}/]
console.log('疑似密钥命中:', patterns.filter(r => r.test(text)).length)
console.log('日志脱敏:', text.replace(/AKIA[0-9A-Z]{16}/g, '***REDACTED***'))
console.log('制度: npm ci + 锁文件评审 + SBOM + 短期令牌 + 轮换')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 锁文件版本: 3
// 依赖包数: 126 带完整性哈希: 126
// 完整性覆盖率: 100%
// 疑似密钥命中: 1
// 日志脱敏: const token = "***REDACTED***"
// 制度: npm ci + 锁文件评审 + SBOM + 短期令牌 + 轮换
