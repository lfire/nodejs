/**
 * 第 109 讲 · Linux 基础、进程资源与 ulimit
 * 课程页：/deploy/linux-runtime
 * 运行：node examples/lessons/109-linux-runtime.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：读取进程与系统资源视图 =====
import os from 'node:os'
import { getHeapStatistics } from 'node:v8'
import { readFileSync, existsSync } from 'node:fs'

console.log('平台:', process.platform, process.arch)
console.log('可用并行度:', os.availableParallelism(), '总内存GB:', +(os.totalmem() / 1024 ** 3).toFixed(1))
console.log('空闲内存GB:', +(os.freemem() / 1024 ** 3).toFixed(1))
console.log('V8 堆上限MB:', +(getHeapStatistics().heap_size_limit / 1e6).toFixed(0))
console.log('负载均值:', os.loadavg().map(x => x.toFixed(2)).join(' '))
console.log('时区偏移(分钟):', new Date().getTimezoneOffset())
const quota = '/sys/fs/cgroup/cpu.max'
console.log('cgroup 限额可读:', existsSync(quota) ? readFileSync(quota, 'utf8').trim() : '(当前环境无 cgroup v2 文件或平台不同)')
console.log('排查 EMFILE 时看: ulimit -n、lsof -p <pid>、连接池大小')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 平台: darwin/arm64（或 linux/x64）
// 可用并行度: <核数> 总内存GB: <数值>
// 空闲内存GB: <数值>
// V8 堆上限MB: <数值>
// 负载均值: ...
// 时区偏移(分钟): ...
// cgroup 限额可读: (当前环境无 cgroup v2 文件或平台不同)
// 排查 EMFILE 时看: ulimit -n、lsof -p <pid>、连接池大小
