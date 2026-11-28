/**
 * 第 119 讲 · Node 源码结构与启动流程
 * 课程页：/advanced/node-source
 * 运行：node examples/lessons/119-node-source.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：观察启动阶段留下的痕迹 =====
import { builtinModules } from 'node:module'
import { getHeapStatistics } from 'node:v8'

console.log('内置模块数:', builtinModules.length)
console.log('前 8 个:', builtinModules.slice(0, 8).join(', '))
console.log('node: 前缀模块数:', builtinModules.filter(m => m.startsWith('node:')).length)
console.log('全局注入:', ['process', 'Buffer', 'setTimeout', 'queueMicrotask'].map(k => `${k}=${typeof globalThis[k]}`).join(' '))
console.log('V8 堆已创建:', getHeapStatistics().total_heap_size > 0)
console.log('阅读路径: src/node_main.cc -> Environment -> lib/internal/bootstrap -> uv_run')
console.log('内置模块边界: lib/*.js (JS) <-> src/*.cc (C++) <-> deps/uv (libuv)')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 内置模块数: 约 60+
// 前 8 个: _http_agent, _http_client, _http_common, ...
// node: 前缀模块数: 约 60
// 全局注入: process=object Buffer=function setTimeout=function queueMicrotask=function
// V8 堆已创建: true
// 阅读路径: src/node_main.cc -> Environment -> lib/internal/bootstrap -> uv_run
// 内置模块边界: lib/*.js (JS) <-> src/*.cc (C++) <-> deps/uv (libuv)
