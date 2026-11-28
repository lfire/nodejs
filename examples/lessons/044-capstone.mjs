/**
 * 第 044 讲 · 阶段综合：可背压的日志 ETL 管道
 * 课程页：/stream/capstone
 * 运行：node examples/lessons/044-capstone.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：一条可背压的日志 ETL 管道 =====
import { Readable, Transform } from 'node:stream'
import { pipeline } from 'node:stream/promises'
import { createGzip } from 'node:zlib'
import { Writable } from 'node:stream'

const logs = [
  'INFO user=1 cost=12\nERROR user=2 ',
  'cost=30 phone=13800138000\nINFO user=3 cost=8\nERROR user=1 cost=44',
]

class Lines extends Transform {
  constructor() { super({ readableObjectMode: true }); this.rest = '' }
  _transform(c, _e, cb) {
    const parts = (this.rest + String(c)).split('\n')
    this.rest = parts.pop()
    for (const l of parts) if (l) this.push(l)
    cb()
  }
  _flush(cb) { if (this.rest) this.push(this.rest); cb() }
}

const stats = { errors: 0, info: 0, totalCost: 0, dirty: 0 }
const out = []
await pipeline(
  Readable.from(logs),
  new Lines(),
  new Transform({
    writableObjectMode: true,   // 输入是对象，输出回到字节流
    transform(line, _e, cb) {
      if (!/^(INFO|ERROR)/.test(line)) { stats.dirty++; return cb() }
      const level = line.startsWith('ERROR') ? 'errors' : 'info'
      const cost = Number(/cost=(\d+)/.exec(line)?.[1] ?? 0)
      stats[level]++; stats.totalCost += cost
      cb(null, line.replace(/phone=\d+/, 'phone=***') + '\n')
    },
  }),
  createGzip(),
  new Writable({ write(c, _e, cb) { out.push(c.length); cb() } }),
)
console.log('压缩后分块数:', out.length)
console.log('统计:', JSON.stringify(stats))

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 压缩后分块数: 1（gzip 输出块数随实现而变）
// 统计: {"errors":2,"info":2,"totalCost":94,"dirty":0}
