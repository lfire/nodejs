/**
 * 第 117 讲 · CI/CD、GitOps 与可复现构建
 * 课程页：/deploy/cicd
 * 运行：node examples/lessons/117-cicd.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：生成一份可审计的发布元数据 =====
import { createHash } from 'node:crypto'

const meta = {
  service: 'node-api',
  sha: 'a1b2c3d4e5f6',
  version: '1.8.0',
  builtAt: new Date().toISOString(),
  checks: ['lint', 'typecheck', 'test', 'build'],
}
const digest = createHash('sha256').update(JSON.stringify(meta)).digest('hex').slice(0, 12)
console.log('镜像 tag:', `${meta.service}:${meta.sha.slice(0, 8)}-${digest}`)
console.log('构建检查项:', meta.checks.join(' -> '))
console.log('发布记录:', JSON.stringify({ ...meta, imageDigest: digest, env: 'production', approver: 'release-bot' }))
console.log('原则: 一次构建多环境复用、制品带 SHA、期望状态入仓、凭据短期化')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 镜像 tag: node-api:a1b2c3d4-<构建标识>
// 构建检查项: lint -> typecheck -> test -> build
// 发布记录: {"service":"node-api","sha":"a1b2c3d4e5f6","version":"1.8.0","builtAt":"...","checks":[...],"imageDigest":"...","env":"production","approver":"release-bot"}
// 原则: 一次构建多环境复用、制品带 SHA、期望状态入仓、凭据短期化
