/**
 * 第 052 讲 · N-API、原生插件与 WASM 沙箱
 * 课程页：/core/napi
 * 运行：node examples/lessons/052-napi.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：加载并运行一段最小 WASM 模块 =====
// WAT 等价：导出一个 add(a, b) -> a + b
// 用最小二进制字节数组构造，避免依赖外部工具链
const bytes = new Uint8Array([
  0x00,0x61,0x73,0x6d, 0x01,0x00,0x00,0x00,
  0x01,0x07,0x01, 0x60,0x02,0x7f,0x7f,0x01,0x7f,
  0x03,0x02,0x01,0x00,
  0x07,0x07,0x01, 0x03,0x61,0x64,0x64,0x00,0x00,
  0x0a,0x09,0x01, 0x07,0x00,0x20,0x00,0x20,0x01,0x6a,0x0b,
])
const { module, instance } = await WebAssembly.instantiate(bytes)
console.log('WASM add(2, 3) =', instance.exports.add(2, 3))
console.log('导入为空，默认无文件/网络能力:', WebAssembly.Module.imports(module).length === 0)
console.log('线性内存:', instance.exports.memory ? '有' : '未导出')
console.log('N-API 插件需要 .node 二进制与编译链，此处只做选型对比')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// WASM add(2, 3) = 5
// 导入为空，默认无文件/网络能力: true
// 线性内存: 未导出
// N-API 插件需要 .node 二进制与编译链，此处只做选型对比
