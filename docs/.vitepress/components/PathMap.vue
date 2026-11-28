<script setup lang="ts">
import { withBase } from 'vitepress'

/** 由 tools/course/gen_course.py 生成：15 个阶段与 config.mts / utils.ts 同源。 */
const stages = [
  {
    "lv": "L0 · 建立地图",
    "name": "建立地图",
    "desc": "先把 Node.js 放在整条请求链路里看清，再决定从哪一步开始",
    "link": "/guide/",
    "color": "#868e96",
    "meta": "5 讲"
  },
  {
    "lv": "L1 · JavaScript 语言地基",
    "name": "JavaScript 语言地基",
    "desc": "把异步、闭包、原型、迭代这些 Node.js 天天依赖的语言语义夯实",
    "link": "/basics/",
    "color": "#2b8a3e",
    "meta": "10 讲"
  },
  {
    "lv": "L2 · 运行时、模块与包",
    "name": "运行时、模块与包",
    "desc": "从架构总览到 CommonJS / ESM 双包、锁文件与 CLI 发布",
    "link": "/runtime/",
    "color": "#1c7ed6",
    "meta": "10 讲"
  },
  {
    "lv": "L3 · 事件循环与异步编程",
    "name": "事件循环与异步编程",
    "desc": "把一次 tick 走通，再谈微任务、线程池、并发控制与取消",
    "link": "/async/",
    "color": "#7048e8",
    "meta": "10 讲"
  },
  {
    "lv": "L4 · Stream、Buffer 与网络 IO",
    "name": "Stream、Buffer 与网络 IO",
    "desc": "用流和背压处理大数据，理解 TCP / UDP / HTTP 的字节边界",
    "link": "/stream/",
    "color": "#e8590c",
    "meta": "9 讲"
  },
  {
    "lv": "L5 · V8、内存与 libuv 底层",
    "name": "V8、内存与 libuv 底层",
    "desc": "编译流水线、隐藏类、GC、堆快照与源码级句柄生命周期",
    "link": "/core/",
    "color": "#495057",
    "meta": "9 讲"
  },
  {
    "lv": "L6 · 多进程、线程与并发",
    "name": "多进程、线程与并发",
    "desc": "用 cluster、worker_threads 与进程守护把多核真正用起来",
    "link": "/concurrency/",
    "color": "#e8590c",
    "meta": "8 讲"
  },
  {
    "lv": "L7 · 工程化、TypeScript 与测试",
    "name": "工程化、TypeScript 与测试",
    "desc": "从项目结构到类型设计、单测、压测与 npm 发布",
    "link": "/engineering/",
    "color": "#0ca678",
    "meta": "10 讲"
  },
  {
    "lv": "L8 · Web 服务与主流框架",
    "name": "Web 服务与主流框架",
    "desc": "原生 http 起步，横向对照 Express / Koa / Fastify / Nest…",
    "link": "/web/",
    "color": "#1c7ed6",
    "meta": "11 讲"
  },
  {
    "lv": "L9 · 数据持久化与中间件",
    "name": "数据持久化与中间件",
    "desc": "SQL / ORM / MongoDB / Redis / 消息队列与一致性边界",
    "link": "/data/",
    "color": "#7048e8",
    "meta": "9 讲"
  },
  {
    "lv": "L10 · 安全与稳定性",
    "name": "安全与稳定性",
    "desc": "OWASP 攻击面、注入与越权、供应链、限流熔断与错误兜底",
    "link": "/security/",
    "color": "#c92a2a",
    "meta": "9 讲"
  },
  {
    "lv": "L11 · 可观测与线上排查",
    "name": "可观测与线上排查",
    "desc": "结构化日志、指标、APM 火焰图、ELK / Sentry、链路追踪与故障复盘",
    "link": "/observability/",
    "color": "#495057",
    "meta": "8 讲"
  },
  {
    "lv": "L12 · 部署、高可用与云原生",
    "name": "部署、高可用与云原生",
    "desc": "Nginx / TLS / 负载均衡 / 灰度发布 / Docker / K8s…",
    "link": "/deploy/",
    "color": "#1c7ed6",
    "meta": "10 讲"
  },
  {
    "lv": "L13 · 源码、性能与资深进阶",
    "name": "源码、性能与资深进阶",
    "desc": "Node 启动流程、libuv 源码、V8 Isolate、极致优化与运行时取舍",
    "link": "/advanced/",
    "color": "#7048e8",
    "meta": "7 讲"
  },
  {
    "lv": "L14 · 工程实战贯穿线",
    "name": "工程实战贯穿线",
    "desc": "七个里程碑，把前十四阶段的能力拼成一套可上线的系统",
    "link": "/projects/",
    "color": "#c92a2a",
    "meta": "7 讲"
  }
]
</script>

<template>
  <div class="go-path">
    <a v-for="(s, i) in stages" :key="i" class="go-path-card" :href="withBase(s.link)" :style="{borderTop:'3px solid '+s.color}">
      <div class="lv" :style="{color:s.color}">{{ s.lv }} <span style="color:var(--go-muted);font-weight:600">· {{ s.meta }}</span></div>
      <div class="nm">{{ s.name }}</div>
      <div class="ds">{{ s.desc }}</div>
      <div style="margin-top:.7rem;font-size:12px;font-weight:700" :style="{color:s.color}">进入阶段 →</div>
    </a>
  </div>
</template>
