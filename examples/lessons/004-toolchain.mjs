/**
 * 第 004 讲 · 工具链全景：包管理、调试、格式化与质量门禁
 * 课程页：/guide/toolchain
 * 运行：node examples/lessons/004-toolchain.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：一条命令跑完所有检查 =====
import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'

const pkg = JSON.parse(readFileSync(new URL('../../package.json', import.meta.url)))
const steps = ['lint', 'typecheck', 'test']

for (const step of steps) {
  if (!pkg.scripts?.[step]) {
    console.log(`skip  ${step}（未配置脚本）`)
    continue
  }
  console.log(`run   ${step} -> npm run ${step}`)
  // 真实项目里换成：execFileSync('npm', ['run', step], { stdio: 'inherit' })
}
console.log('check complete')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// skip  lint（未配置脚本）
// skip  typecheck（未配置脚本）
// skip  test（未配置脚本）
// check complete
