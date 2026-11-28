/**
 * 第 091 讲 · 阶段综合：视频热度榜与推荐服务
 * 课程页：/data/capstone
 * 运行：node examples/lessons/091-capstone.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：热度榜的写入、衰减与读取 =====
const zset = new Map()        // videoId -> score
const processed = new Set()   // 幂等键
const queue = [
  { key: 'e1', video: 'v1', kind: 'like', at: 100 },
  { key: 'e1', video: 'v1', kind: 'like', at: 100 },  // 重复投递
  { key: 'e2', video: 'v2', kind: 'play', at: 95 },
  { key: 'e3', video: 'v1', kind: 'comment', at: 90 },
]
const WEIGHT = { like: 3, play: 1, comment: 5 }

function consume() {
  for (const e of queue) {
    if (processed.has(e.key)) continue           // 幂等去重
    processed.add(e.key)
    const decay = 1 / (1 + (100 - e.at) / 50)   // 时间衰减
    zset.set(e.video, (zset.get(e.video) ?? 0) + WEIGHT[e.kind] * decay)
  }
}
function top(n) {
  return [...zset.entries()].sort((a, b) => b[1] - a[1]).slice(0, n)
    .map(([id, score]) => ({ id, score: +score.toFixed(2) }))
}
consume()
console.log('处理后的事件数:', processed.size)
console.log('热度榜:', JSON.stringify(top(3)))
console.log('重复事件未重复计分，读路径只做排序不做重算')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 处理后的事件数: 3
// 热度榜: [{"id":"v1",...},{"id":"v2",...}]
// 重复事件未重复计分，读路径只做排序不做重算
