/**
 * 第 130 讲 · 实战五：视频上传、VoD 与 Redis 热度
 * 课程页：/projects/media-platform
 * 运行：node examples/lessons/130-media-platform.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：内容平台的核心数据模型 =====
const videos = new Map()
const subscriptions = new Map()   // channel -> Set<userId>
const likes = new Set()           // `${videoId}:${userId}` 去重
const hot = new Map()             // videoId -> score
let clock = 0                     // 模拟递增时间戳，真实项目用 createdAt 字段

function publish({ id, owner, title }) {
  clock += 1
  videos.set(id, { id, owner, title, createdAt: clock })
  hot.set(id, 0)
  return videos.get(id)
}
function subscribe(channel, user) {
  if (!subscriptions.has(channel)) subscriptions.set(channel, new Set())
  subscriptions.get(channel).add(user)
  return subscriptions.get(channel).size
}
function like(videoId, user, eventId) {
  const key = `${videoId}:${user}`
  if (likes.has(key)) return { duplicate: true }
  likes.add(key)
  hot.set(videoId, (hot.get(videoId) ?? 0) + 1)
  return { duplicate: false, eventId }
}
// 组合游标：先按 createdAt、再按 id 排序；游标是上一页最后一项的 (createdAt, id)
// 只按时间戳过滤会在同一时间戳处漏项或重复，所以排序键必须唯一组合
function page(cursor = null, size = 2) {
  const sorted = [...videos.values()].sort((a, b) =>
    a.createdAt - b.createdAt || a.id.localeCompare(b.id))
  const start = cursor
    ? sorted.findIndex(v => v.createdAt === cursor.createdAt && v.id === cursor.id) + 1
    : 0
  return sorted.slice(start, start + size)
}
publish({ id: 'v1', owner: 'u1', title: 'Node 入门' })
publish({ id: 'v2', owner: 'u1', title: 'Stream 深入' })
publish({ id: 'v3', owner: 'u2', title: '事件循环' })
console.log('订阅数:', subscribe('u1', 'u9'))
console.log('点赞:', JSON.stringify(like('v1', 'u9', 'e1')), JSON.stringify(like('v1', 'u9', 'e1')))
const first = page(null, 2)
const last = first[first.length - 1]
console.log('第一页:', first.map(v => v.id).join(','))
console.log('第二页:', page({ createdAt: last.createdAt, id: last.id }, 2).map(v => v.id).join(','))
console.log('热度:', JSON.stringify([...hot.entries()]))
console.log('生产要点: 预签名直传 / 游标分页 / 事件幂等 / 读路径不算分')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 订阅数: 1
// 点赞: {"duplicate":false,"eventId":"e1"} {"duplicate":true}
// 第一页: v1,v2
// 第二页: v3
// 热度: [["v1",1],["v2",0],["v3",0]]
// 生产要点: 预签名直传 / 游标分页 / 事件幂等 / 读路径不算分
