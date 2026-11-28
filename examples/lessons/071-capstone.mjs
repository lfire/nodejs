/**
 * 第 071 讲 · 阶段综合：把脚本重构成可发布的包
 * 课程页：/engineering/capstone
 * 运行：node examples/lessons/071-capstone.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：从脚本到分层包的结构对照 =====
// 领域层：纯函数，不碰 IO
function summarize(lines) {
  const out = { total: lines.length, errors: 0, warnings: 0 }
  for (const l of lines) {
    if (l.startsWith('ERROR')) out.errors++
    else if (l.startsWith('WARN')) out.warnings++
  }
  return out
}
// 应用层：编排，依赖通过参数注入
async function report(readLines) {
  const lines = await readLines()
  return { ...summarize(lines), generatedAt: '由注入的时钟决定' }
}
// 入口层：装配真实依赖
const demo = await report(async () => ['INFO ok', 'ERROR bad', 'WARN low'])
console.log('汇总:', JSON.stringify(demo))

console.log('交付清单:')
for (const item of ['src/domain', 'src/app', 'bin/cli.mjs', 'test/', 'exports + bin + files', 'npm run check']) {
  console.log(' -', item)
}

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 汇总: {"total":3,"errors":1,"warnings":1,"generatedAt":"由注入的时钟决定"}
// 交付清单:
//  - src/domain
//  - src/app
//  - bin/cli.mjs
//  - test/
//  - exports + bin + files
//  - npm run check
