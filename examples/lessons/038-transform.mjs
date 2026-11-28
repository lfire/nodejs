/**
 * 第 038 讲 · 自定义 Transform 与对象模式
 * 课程页：/stream/transform
 * 运行：node examples/lessons/038-transform.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：一个逐行解析 + 过滤的 Transform =====
import { Transform, Readable } from 'node:stream'
import { pipeline } from 'node:stream/promises'

class LineFilter extends Transform {
  constructor(keyword) {
    super({ readableObjectMode: true })
    this.keyword = keyword
    this.rest = ''
  }
  _transform(chunk, _enc, cb) {
    this.rest += String(chunk)
    const lines = this.rest.split('\n')
    this.rest = lines.pop()          // 保留最后一段不完整的行
    for (const line of lines) {
      if (line.includes(this.keyword)) this.push({ line, length: line.length })
    }
    cb()
  }
  _flush(cb) {
    if (this.rest.includes(this.keyword)) this.push({ line: this.rest, length: this.rest.length })
    cb()
  }
}

const src = Readable.from(['INFO ok\nERROR ', 'disk full\nWARN low\nERROR end'])
const out = []
await pipeline(
  src,
  new LineFilter('ERROR'),
  async function* (iterable) { for await (const x of iterable) out.push(x) },
)
console.log(JSON.stringify(out))

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// [{"line":"ERROR disk full","length":15},{"line":"ERROR end","length":9}]
