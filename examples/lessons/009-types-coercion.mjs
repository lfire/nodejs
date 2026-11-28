/**
 * 第 009 讲 · 类型系统、装箱与隐式转换的边界
 * 课程页：/basics/types-coercion
 * 运行：node examples/lessons/009-types-coercion.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：把高频转换一次打印清楚 =====
const cases = [
  ["'5' + 1", '5' + 1], ["'5' - 1", '5' - 1], ["'5' == 5", '5' == 5],
  ['null == undefined', null == undefined], ['[] == false', [] == false],
  ["Boolean('0')", Boolean('0')], ["Number('')", Number('')],
  ["typeof null", typeof null], ["typeof BigInt(1)", typeof BigInt(1)],
]
for (const [expr, value] of cases) console.log(expr, '=>', value)

const req = { query: { count: '0' } }
console.log('if (count):', req.query.count ? '进入分支' : '跳过')
console.log('显式转换:', Number(req.query.count) === 0 ? '进入分支' : '跳过')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// '5' + 1 => 51
// '5' - 1 => 4
// '5' == 5 => true
// null == undefined => true
// [] == false => true
// Boolean('0') => true
// Number('') => 0
// typeof null => object
// typeof BigInt(1) => bigint
// if (count): 进入分支
// 显式转换: 进入分支
