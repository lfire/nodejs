/**
 * 第 002 讲 · 环境与版本：Node LTS、版本管理与第一行代码
 * 课程页：/guide/setup
 * 运行：node examples/lessons/002-setup.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：打印环境指纹并验证调试协议可用 =====
import os from 'node:os'
import { versions, platform, arch, execPath } from 'node:process'

const info = {
  node: versions.node,
  v8: versions.v8,
  uv: versions.uv,
  platform: `${platform}/${arch}`,
  cpus: os.availableParallelism(),
  totalMemGB: +(os.totalmem() / 1024 ** 3).toFixed(1),
  execPath,
}
console.log(JSON.stringify(info, null, 2))
console.log('inspect 参数：node --inspect examples/lessons/002-setup.mjs')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// {
//   "node": "20.x.x",
//   "v8": "11.x.x",
//   "uv": "1.x.x",
//   "platform": "darwin/arm64",
//   "cpus": 8,
//   "totalMemGB": 16.0,
//   "execPath": "<Node 可执行文件路径>"
// }
// inspect 参数：node --inspect examples/lessons/002-setup.mjs
