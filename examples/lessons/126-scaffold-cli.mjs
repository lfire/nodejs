/**
 * 第 126 讲 · 实战一：打造自己的脚手架工具
 * 课程页：/projects/scaffold-cli
 * 运行：node examples/lessons/126-scaffold-cli.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：脚手架的参数与模板落地流程 =====
import { mkdtemp, rename, rm, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

function parseArgs(argv) {
  const out = { name: '', template: 'basic', force: false }
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--template') out.template = argv[++i]
    else if (argv[i] === '--force') out.force = true
    else if (!argv[i].startsWith('-') && !out.name) out.name = argv[i]
  }
  if (!out.name) throw new Error('缺少项目名；用法: create-app <name> [--template t]')
  return out
}
async function scaffold(argv, targetRoot = tmpdir()) {
  const opt = parseArgs(argv)
  const temp = await mkdtemp(join(targetRoot, 'scaffold-'))
  try {
    await writeFile(join(temp, 'package.json'), JSON.stringify({ name: opt.name, template: opt.template }, null, 2))
    await writeFile(join(temp, 'README.md'), '# ' + opt.name + '\n')
    const target = join(targetRoot, opt.name)
    await rename(temp, target)
    console.log('已创建:', target, '模板:', opt.template)
    return target
  } catch (e) {
    await rm(temp, { recursive: true, force: true })
    console.log('失败已清理临时目录:', e.message)
    throw e
  }
}
console.log(parseArgs(['demo', '--template', 'ts']))
console.log('流程: 参数 -> 问答补缺 -> 临时目录下载 -> 校验 -> rename -> 清理')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// { name: 'demo', template: 'ts', force: false }
// 流程: 参数 -> 问答补缺 -> 临时目录下载 -> 校验 -> rename -> 清理
