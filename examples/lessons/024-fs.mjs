/**
 * 第 024 讲 · fs 模块：文件句柄、原子写与监听
 * 课程页：/runtime/fs
 * 运行：node examples/lessons/024-fs.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：一次原子写入与句柄清理 =====
import { open, rename, unlink, readFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join, dirname } from 'node:path'

const target = join(tmpdir(), 'nodejs-tutorial-config.json')
const tmp = target + '.tmp'
let handle
try {
  handle = await open(tmp, 'w')
  await handle.writeFile(JSON.stringify({ version: 2, enabled: true }, null, 2))
  await handle.sync()
} finally {
  await handle?.close()
}
await rename(tmp, target)
console.log('读取结果:', await readFile(target, 'utf8'))
await unlink(target)

// 监听要在退出前关闭，否则句柄会阻止进程自然退出
console.log('目录:', dirname(target))

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 读取结果: {
//   "version": 2,
//   "enabled": true
// }
// 目录: /var/folders/.../T（或系统临时目录）
