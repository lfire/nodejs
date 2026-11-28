/**
 * 第 062 讲 · 项目结构、src 布局与分层边界
 * 课程页：/engineering/project-layout
 * 运行：node examples/lessons/062-project-layout.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：检查依赖方向的小脚本 =====
import { readFileSync, readdirSync } from 'node:fs'
import { join } from 'node:path'

// 用当前课程目录做示例：统计各模块的 import 来源
const root = new URL('../../tools/course/', import.meta.url)
const files = readdirSync(root).filter(f => f.endsWith('.py'))
let imports = 0
for (const f of files) {
  const text = readFileSync(new URL(f, root), 'utf8')
  imports += (text.match(/^from course_data import/mg) || []).length
}
console.log('同级模块数:', files.length)
console.log('引用共享数据源的次数:', imports)
console.log('结构原则：入口 -> 应用 -> 领域 <- 基础设施，依赖只向内')
console.log('领域层不许出现 process.env / fs / fetch')

const layers = ['bin', 'app', 'domain', 'infra']
console.log('推荐目录:', layers.map(x => 'src/' + x).join(' / '))

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 同级模块数: 6
// 引用共享数据源的次数: 若干
// 结构原则：入口 -> 应用 -> 领域 <- 基础设施，依赖只向内
// 领域层不许出现 process.env / fs / fetch
// 推荐目录: src/bin / src/app / src/domain / src/infra
