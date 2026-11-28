/**
 * 第 120 讲 · libuv 事件循环源码与线程池调度
 * 课程页：/advanced/libuv-source
 * 运行：node examples/lessons/120-libuv-source.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用一次 tick 解释六阶段的来源 =====
const phases = [
  ['timers',          'uv__run_timers：执行到期的 uv_timer_t'],
  ['pending',         'uv__run_pending：处理上轮延后的 IO 回调'],
  ['idle / prepare',  'uv__run_idle / uv__run_prepare：内部钩子'],
  ['poll',            'uv__io_poll：等待就绪事件，可能阻塞'],
  ['check',           'uv__run_check：setImmediate 回调'],
  ['close',           'uv__run_closing_handles：执行 close 回调'],
]
for (const [name, desc] of phases) console.log(name.padEnd(15), desc)

const mapping = [
  ['net / http socket', 'uv_tcp_t / uv__io_poll', '不需要线程池'],
  ['fs.readFile',       'uv_fs_t -> 线程池',      '完成后回调回主线程'],
  ['dns.lookup',        'uv_getaddrinfo_t',       '线程池'],
  ['setTimeout',        'uv_timer_t',             '最小堆按到期时间'],
]
console.log('\nAPI -> libuv 结构')
for (const [api, impl, note] of mapping) console.log(` ${api.padEnd(18)} ${impl.padEnd(24)} ${note}`)

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// timers          uv__run_timers：执行到期的 uv_timer_t
// pending         uv__run_pending：处理上轮延后的 IO 回调
// idle / prepare  uv__run_idle / uv__run_prepare：内部钩子
// poll            uv__io_poll：等待就绪事件，可能阻塞
// check           uv__run_check：setImmediate 回调
// close           uv__run_closing_handles：执行 close 回调
// 
// API -> libuv 结构
//  net / http socket   uv_tcp_t / uv__io_poll   不需要线程池
//  fs.readFile         uv_fs_t -> 线程池        完成后回调回主线程
//  dns.lookup          uv_getaddrinfo_t         线程池
//  setTimeout          uv_timer_t               最小堆按到期时间
