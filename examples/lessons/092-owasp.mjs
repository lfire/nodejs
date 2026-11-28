/**
 * 第 092 讲 · OWASP Top 10 与 Node 应用的攻击面
 * 课程页：/security/owasp
 * 运行：node examples/lessons/092-owasp.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：画出输入到汇点的路径 =====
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

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 输入 -> 汇点 -> 控制措施
//  查询参数 id   -> SQL WHERE      -> 参数化查询 + zod 类型校验
//  URL 字段 url  -> 出站 fetch    -> 协议/域名白名单 + 禁内网地址
//  文件名 name   -> fs path.join  -> 白名单 + resolve 后校验前缀
//  用户内容 text -> HTML 模板     -> 按上下文转义 + CSP
//  上传文件 file -> 磁盘/对象存储 -> 类型、大小、重命名、隔离目录
// 信任边界: {"client":false,"gateway":false,"internalService":false,"database":"受限可信"}
// 纵深防御：边界校验 + 汇点编码 + 最小权限 + 监控告警
