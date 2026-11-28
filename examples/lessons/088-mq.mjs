/**
 * 第 088 讲 · 消息队列：BullMQ / RabbitMQ / Kafka
 * 课程页：/data/mq
 * 运行：node examples/lessons/088-mq.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：带重试、幂等与死信的消费者 =====
const queue = [
  { id: 't1', payload: 1 }, { id: 't2', payload: 2 },
  { id: 't1', payload: 1 },   // 模拟重复投递
]
const done = new Set()
const dead = []
const log = []

async function handle(task) {
  if (task.payload === 2 && log.filter(x => x.startsWith('retry t2')).length < 2)
    throw new Error('临时故障')
  return task.payload * 10
}
for (const task of queue) {
  if (done.has(task.id)) { log.push('skip duplicate ' + task.id); continue }
  let ok = false
  for (let attempt = 0; attempt < 3 && !ok; attempt++) {
    try { log.push('result ' + task.id + '=' + await handle(task)); done.add(task.id); ok = true }
    catch { log.push('retry t' + task.payload); await new Promise(r => setTimeout(r, 5 * (attempt + 1))) }
  }
  if (!ok) dead.push(task)
}
console.log('处理日志:', log.join(' | '))
console.log('已完成 id:', [...done].join(','), '死信数:', dead.length)
console.log('结论：至少一次投递 + 消费者幂等，比追求恰好一次更现实')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 处理日志: result t1=10 | retry t2 | retry t2 | result t2=20 | skip duplicate t1
// 已完成 id: t1,t2 死信数: 0
// 结论：至少一次投递 + 消费者幂等，比追求恰好一次更现实
