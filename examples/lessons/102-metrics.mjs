/**
 * 第 102 讲 · 三类指标、StatsD 与 Grafana 看板
 * 课程页：/observability/metrics
 * 运行：node examples/lessons/102-metrics.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用直方图算 P50/P95/P99 =====
// 模拟延迟直方图分桶（毫秒）
const buckets = [10, 25, 50, 100, 250, 500, 1000, Infinity]
const counts = [120, 300, 400, 140, 30, 8, 2, 0]
const total = counts.reduce((a, b) => a + b, 0)
function percentile(p) {
  const target = Math.ceil(total * p)
  let acc = 0
  for (let i = 0; i < counts.length; i++) {
    acc += counts[i]
    if (acc >= target) return buckets[i]
  }
  return buckets.at(-1)
}
console.log('样本数:', total)
console.log('P50/P95/P99:', percentile(0.5), percentile(0.95), percentile(0.99))
console.log('平均延迟会被长尾掩盖，分位数才能反映真实体验')
console.log('最小看板: Rate / Errors / Duration(P95,P99) + 饱和度(队列长度)')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 样本数: 1000
// P50/P95/P99: 50 250 500
// 平均延迟会被长尾掩盖，分位数才能反映真实体验
// 最小看板: Rate / Errors / Duration(P95,P99) + 饱和度(队列长度)
