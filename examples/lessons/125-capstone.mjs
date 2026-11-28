/**
 * 第 125 讲 · 阶段综合：架构设计与技术选型
 * 课程页：/advanced/capstone
 * 运行：node examples/lessons/125-capstone.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：把决策写成可评估的结构 =====
const decisions = [
  { id: 'D1', choice: '旁路 Redis 缓存', because: '读多写少，P99 目标 150ms', cost: '缓存一致性需延迟双删', revisit: '命中率 < 80% 或写比例 > 30%' },
  { id: 'D2', choice: '点击计数异步入队', because: '重定向路径不应被数据库拖慢', cost: '统计有秒级延迟', revisit: '业务要求实时对账' },
  { id: 'D3', choice: '302 而非 301', because: '保留统计与改目标能力', cost: '每次请求都到服务端', revisit: '不再需要点击统计' },
]
console.log('决策 / 选择 / 动机 / 代价 / 重评条件')
for (const d of decisions) console.log(` ${d.id} ${d.choice.padEnd(16)} 代价=${d.cost}`)
console.log('\n被否决方案也要记录：')
console.log(' - 全量实时算榜单：读路径成本随数据量增长，P99 不可控')
console.log(' - 301 永久缓存：无法满足统计与后续改目标需求')

const acceptance = { p99: '<=150ms', errorRate: '<0.1%', availability: '99.95%' }
console.log('\n验收指标:', JSON.stringify(acceptance))
console.log('演进路径: 单库单实例 -> 读写分离 -> 多副本+缓存 -> 多区域')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 决策 / 选择 / 动机 / 代价 / 重评条件
//  D1 旁路 Redis 缓存     代价=缓存一致性需延迟双删
//  D2 点击计数异步入队    代价=统计有秒级延迟
//  D3 302 而非 301        代价=每次请求都到服务端
// 
// 被否决方案也要记录：
//  - 全量实时算榜单：读路径成本随数据量增长，P99 不可控
//  - 301 永久缓存：无法满足统计与后续改目标需求
// 
// 验收指标: {"p99":"<=150ms","errorRate":"<0.1%","availability":"99.95%"}
// 演进路径: 单库单实例 -> 读写分离 -> 多副本+缓存 -> 多区域
