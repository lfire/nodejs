/**
 * 第 118 讲 · 阶段综合：千万级流量的部署拓扑
 * 课程页：/deploy/capstone
 * 运行：node examples/lessons/118-capstone.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：拓扑的故障域与降级表 =====
const topology = [
  { layer: 'DNS / GSLB',   single: '区域级故障', degrade: '切流量到备用区域' },
  { layer: 'CDN',          single: '回源风暴',   degrade: '静态兜底页 + 回源限流' },
  { layer: 'L4 / L7 网关', single: '入口过载',   degrade: '限流 + 熔断非核心接口' },
  { layer: 'Node 副本',    single: '单实例崩溃', degrade: '健康检查摘除 + HPA 扩容' },
  { layer: 'Redis 缓存',   single: '缓存不可用', degrade: '静态快照，禁止直穿 DB' },
  { layer: '消息队列',     single: '积压',       degrade: '暂停非核心消费者 + 告警' },
  { layer: '数据库',       single: '主库故障',   degrade: '读副本只读 + 写侧排队' },
]
console.log('层级 / 单点风险 / 降级动作')
for (const x of topology) console.log(` ${x.layer.padEnd(14)} ${x.single.padEnd(12)} ${x.degrade}`)
const slo = { availability: '99.95%', rto: '5min', rpo: '1min' }
console.log('容灾目标:', JSON.stringify(slo))
console.log('原则: 每一层都写清「挂了会怎样」，否则拓扑只是装饰图')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 层级 / 单点风险 / 降级动作
//  DNS / GSLB     区域级故障     切流量到备用区域
//  CDN            回源风暴       静态兜底页 + 回源限流
//  L4 / L7 网关   入口过载       限流 + 熔断非核心接口
//  Node 副本      单实例崩溃     健康检查摘除 + HPA 扩容
//  Redis 缓存     缓存不可用     静态快照，禁止直穿 DB
//  消息队列       积压           暂停非核心消费者 + 告警
//  数据库         主库故障       读副本只读 + 写侧排队
// 容灾目标: {"availability":"99.95%","rto":"5min","rpo":"1min"}
// 原则: 每一层都写清「挂了会怎样」，否则拓扑只是装饰图
