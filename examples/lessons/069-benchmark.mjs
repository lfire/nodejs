/**
 * 第 069 讲 · 基准测试、性能回归与 Artillery 压测
 * 课程页：/engineering/benchmark
 * 运行：node examples/lessons/069-benchmark.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：可复现的微基准骨架 =====
import { performance } from 'node:perf_hooks'

function bench(label, fn, iterations = 2e6) {
  let sink = 0
  for (let i = 0; i < 1e4; i++) sink += fn(i)          // 预热 JIT
  const t = performance.now()
  for (let i = 0; i < iterations; i++) sink += fn(i)   // 结果被使用，避免被消掉
  const ms = performance.now() - t
  console.log(label, ms.toFixed(1), 'ms', 'sink>0:', sink > 0)
  return ms
}
const a = bench('Math.sqrt', Math.sqrt)
const b = bench('恒等函数', x => x)
console.log('比值:', (a / b).toFixed(2), '（多次运行取中位数更可靠）')
console.log('宏压测：artillery quick --count 20 --num 100 http://127.0.0.1:3000/api')
console.log('关注 P95/P99 与错误率，不要只看平均延迟')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// Math.sqrt <约 20–60 ms> sink>0: true
// 恒等函数 <约 5–20 ms> sink>0: true
// 比值: 视机器与 V8 版本而定
// 宏压测：artillery quick --count 20 --num 100 http://127.0.0.1:3000/api
// 关注 P95/P99 与错误率，不要只看平均延迟
