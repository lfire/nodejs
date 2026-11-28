/**
 * 专题：Web 安全纵深：从攻击面到防线
 * 课程页：/topics/web-security
 * 运行：node examples/topics/web-security.mjs
 */

// 取自第 092 讲的最小示例，其余片段见专题页
const sinks = [
  { input: '查询参数 id', sink: 'SQL WHERE', control: '参数化查询 + zod 类型校验' },
  { input: 'URL 字段 url', sink: '出站 fetch', control: '协议/域名白名单 + 禁内网地址' },
  { input: '文件名 name', sink: 'fs path.join', control: '白名单 + resolve 后校验前缀' },
  { input: '用户内容 text', sink: 'HTML 模板', control: '按上下文转义 + CSP' },
  { input: '上传文件 file', sink: '磁盘/对象存储', control: '类型、大小、重命名、隔离目录' },
]
console.log('输入 -> 汇点 -> 控制措施')
for (const s of sinks) console.log(` ${s.input.padEnd(14)} -> ${s.sink.padEnd(14)} -> ${s.control}`)

const trust = { client: false, gateway: false, internalService: false, database: '受限可信' }
console.log('信任边界:', JSON.stringify(trust))
console.log('纵深防御：边界校验 + 汇点编码 + 最小权限 + 监控告警')
