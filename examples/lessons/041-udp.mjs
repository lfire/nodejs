/**
 * 第 041 讲 · UDP / dgram 与无连接通信
 * 课程页：/stream/udp
 * 运行：node examples/lessons/041-udp.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用 dgram 发一次数据报 =====
import dgram from 'node:dgram'

const server = dgram.createSocket('udp4')
const client = dgram.createSocket('udp4')

server.on('message', (msg, rinfo) => {
  console.log('收到数据报:', msg.toString(), '来自端口', rinfo.port)
  server.send(Buffer.from('ack:' + msg.toString()), rinfo.port, rinfo.address)
})
await new Promise(r => server.bind(0, '127.0.0.1', r))

client.on('message', (msg) => {
  console.log('收到回复:', msg.toString())
  client.close(); server.close()
})
const { port } = server.address()
client.send(Buffer.from('ping'), port, '127.0.0.1')
console.log('已发送，不等待连接建立')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 已发送，不等待连接建立
// 收到数据报: ping 来自端口 <客户端端口>
// 收到回复: ack:ping
