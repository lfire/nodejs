/**
 * 第 025 讲 · 阶段综合：发布一个可用的 CLI 包
 * 课程页：/runtime/capstone
 * 运行：node examples/lessons/025-capstone.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：一个可运行的最小 CLI 核心 =====
import { createReadStream } from 'node:fs'
import { readFile, writeFile, rename } from 'node:fs/promises'
import { createInterface } from 'node:readline'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

export async function countLines(file, filter = '') {
  const rl = createInterface({
    input: createReadStream(file),
    crlfDelay: Infinity,
  })
  let total = 0, matched = 0
  for await (const line of rl) {
    total++
    if (filter && line.includes(filter)) matched++
  }
  return { total, matched, filter }
}

export async function saveReport(obj) {
  const target = join(tmpdir(), 'line-report.json')
  const tmp = target + '.tmp'
  await writeFile(tmp, JSON.stringify(obj, null, 2))
  await rename(tmp, target)   // 同目录原子替换
  return target
}

const file = join(tmpdir(), 'cli-demo.log')
await writeFile(file, 'INFO start\nERROR node failed\nINFO done\n')
const report = await countLines(file, 'node')
console.log('统计:', report)
console.log('报告:', await saveReport(report))
console.log('提示：把 main() 包进 try/catch，参数错误用 process.exitCode = 2')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 统计: { total: 3, matched: 1, filter: 'node' }
// 报告: /var/folders/.../T/line-report.json
// 提示：把 main() 包进 try/catch，参数错误用 process.exitCode = 2
