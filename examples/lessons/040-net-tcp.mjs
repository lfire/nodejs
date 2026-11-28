/**
 * 第 040 讲 · net 模块、TCP 粘包与协议帧设计
 * 课程页：/stream/net-tcp
 * 运行：node examples/lessons/040-net-tcp.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：长度前缀帧的编码与解析 =====
function encode(obj) {
  const body = Buffer.from(JSON.stringify(obj), 'utf8')
  const head = Buffer.alloc(4)
  head.writeUInt32BE(body.length)
  return Buffer.concat([head, body])
}

class FrameDecoder {
  constructor(onFrame) { this.buf = Buffer.alloc(0); this.onFrame = onFrame }
  push(chunk) {
    this.buf = this.buf.length ? Buffer.concat([this.buf, chunk]) : chunk
    while (this.buf.length >= 4) {
      const len = this.buf.readUInt32BE(0)
      if (len > 1 << 20) throw new Error('帧过大')
      if (this.buf.length < 4 + len) return       // 半包：等下一块
      const body = this.buf.subarray(4, 4 + len)
      this.onFrame(JSON.parse(body.toString('utf8')))
      this.buf = this.buf.subarray(4 + len)       // 保留剩余字节
    }
  }
}

const frames = []
const dec = new FrameDecoder(f => frames.push(f))
const wire = Buffer.concat([encode({ id: 1 }), encode({ id: 2 })])
// 模拟粘包 + 半包：先给 7 字节，再给剩下的
dec.push(wire.subarray(0, 7))
dec.push(wire.subarray(7))
console.log('解出的帧:', JSON.stringify(frames))

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 解出的帧: [{"id":1},{"id":2}]
