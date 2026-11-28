<script setup lang="ts">
import { computed, ref } from 'vue'
import { withBase } from 'vitepress'

interface Row { cat: string; name: string; desc: string; level: number; prereq: string; link: string }

/** 由 tools/course/gen_course.py 生成：12 大类、60 个工程场景。 */
const rows: Row[] = [
  {
    "cat": "命令行与工具链",
    "name": "可发布的脚手架 CLI",
    "desc": "commander、交互式问答、模板下载、进度提示与 npm 发布",
    "level": 2,
    "prereq": "L2 运行时",
    "link": "/projects/scaffold-cli"
  },
  {
    "cat": "命令行与工具链",
    "name": "批量文件整理器",
    "desc": "流式遍历、dry-run、审计日志与可撤销路径",
    "level": 2,
    "prereq": "L4 流",
    "link": "/stream/large-files"
  },
  {
    "cat": "命令行与工具链",
    "name": "代码生成器与模板引擎",
    "desc": "AST 解析、模板渲染、插件注册与入口点",
    "level": 3,
    "prereq": "L2 运行时",
    "link": "/advanced/optimization"
  },
  {
    "cat": "命令行与工具链",
    "name": "日志实时查看器",
    "desc": "文件监听、逐行读取、高亮与背压控制",
    "level": 2,
    "prereq": "L4 流",
    "link": "/stream/capstone"
  },
  {
    "cat": "命令行与工具链",
    "name": "发布流水线脚本",
    "desc": "语义化版本、变更日志、预发布校验",
    "level": 3,
    "prereq": "L7 工程化",
    "link": "/engineering/release"
  },
  {
    "cat": "文件与数据管道",
    "name": "大日志 ETL 管道",
    "desc": "Transform、对象模式、脏数据隔离与窗口聚合",
    "level": 3,
    "prereq": "L4 流",
    "link": "/stream/capstone"
  },
  {
    "cat": "文件与数据管道",
    "name": "CSV 与 SQL 查询工具",
    "desc": "流式解析、表达式求值与批量写入",
    "level": 3,
    "prereq": "L4 流",
    "link": "/stream/transform"
  },
  {
    "cat": "文件与数据管道",
    "name": "图片批量压缩服务",
    "desc": "zlib、流式转换、并发上限与内存边界",
    "level": 3,
    "prereq": "L4 流",
    "link": "/stream/compression"
  },
  {
    "cat": "文件与数据管道",
    "name": "增量备份与归档",
    "desc": "原子写、校验和、断点续传与清理策略",
    "level": 3,
    "prereq": "L2 运行时",
    "link": "/runtime/fs"
  },
  {
    "cat": "文件与数据管道",
    "name": "字符集修复工具",
    "desc": "Buffer、BOM、编码探测与无损转换",
    "level": 2,
    "prereq": "L2 运行时",
    "link": "/stream/compression"
  },
  {
    "cat": "网络服务",
    "name": "生产级短链服务",
    "desc": "Base62、缓存、限流、301/302 与压测",
    "level": 3,
    "prereq": "L8 Web",
    "link": "/web/capstone"
  },
  {
    "cat": "网络服务",
    "name": "RESTful 开放平台 API",
    "desc": "OpenAPI、幂等键、版本策略与契约测试",
    "level": 4,
    "prereq": "L8 Web",
    "link": "/web/rest-openapi"
  },
  {
    "cat": "网络服务",
    "name": "文件上传与对象存储",
    "desc": "multipart、上传校验、ETag 与预签名直传",
    "level": 3,
    "prereq": "L8 Web",
    "link": "/web/body-parse"
  },
  {
    "cat": "网络服务",
    "name": "BFF 聚合层",
    "desc": "并行下游调用、超时、部分失败与字段裁剪",
    "level": 4,
    "prereq": "L8 Web",
    "link": "/async/concurrency"
  },
  {
    "cat": "网络服务",
    "name": "API 网关",
    "desc": "路由、鉴权、限流、审计与灰度分流",
    "level": 4,
    "prereq": "L10 安全",
    "link": "/security/capstone"
  },
  {
    "cat": "实时通信",
    "name": "多人聊天室",
    "desc": "WebSocket 握手、心跳、房间广播与断线重连",
    "level": 3,
    "prereq": "L8 Web",
    "link": "/web/realtime"
  },
  {
    "cat": "实时通信",
    "name": "在线状态与协同光标",
    "desc": "连接注册表、节流广播与状态合并",
    "level": 4,
    "prereq": "L8 Web",
    "link": "/web/realtime"
  },
  {
    "cat": "实时通信",
    "name": "SSE 任务进度推送",
    "desc": "分块传输、重连与 Last-Event-ID 续传",
    "level": 3,
    "prereq": "L4 流",
    "link": "/stream/http-core"
  },
  {
    "cat": "实时通信",
    "name": "跨实例消息广播",
    "desc": "Redis Pub/Sub、粘性会话与一致性边界",
    "level": 4,
    "prereq": "L9 数据",
    "link": "/data/redis-core"
  },
  {
    "cat": "实时通信",
    "name": "实时指标大盘",
    "desc": "采样、聚合窗口、背压与推送频率控制",
    "level": 4,
    "prereq": "L11 可观测",
    "link": "/observability/metrics"
  },
  {
    "cat": "数据与存储",
    "name": "订单库建模与事务",
    "desc": "索引、连接池、隔离级别与死锁排查",
    "level": 3,
    "prereq": "L9 数据",
    "link": "/data/sql"
  },
  {
    "cat": "数据与存储",
    "name": "内容库文档建模",
    "desc": "嵌入与引用、索引与聚合管道",
    "level": 3,
    "prereq": "L9 数据",
    "link": "/data/mongodb"
  },
  {
    "cat": "数据与存储",
    "name": "视频热度排行榜",
    "desc": "有序集合、时间衰减与分页游标",
    "level": 3,
    "prereq": "L9 数据",
    "link": "/data/capstone"
  },
  {
    "cat": "数据与存储",
    "name": "缓存一致性方案",
    "desc": "旁路缓存、延迟双删与最终一致",
    "level": 4,
    "prereq": "L9 数据",
    "link": "/data/cache-pattern"
  },
  {
    "cat": "数据与存储",
    "name": "日志检索服务",
    "desc": "倒排思路、字段建模与查询 DSL",
    "level": 4,
    "prereq": "L9 数据",
    "link": "/observability/elk"
  },
  {
    "cat": "微服务与中间件",
    "name": "自研 RPC 框架",
    "desc": "协议帧、序列化、超时与错误传播",
    "level": 4,
    "prereq": "L4 流",
    "link": "/stream/net-tcp"
  },
  {
    "cat": "微服务与中间件",
    "name": "分布式任务队列",
    "desc": "可靠投递、重试退避、死信与可观测",
    "level": 4,
    "prereq": "L9 数据",
    "link": "/data/mq"
  },
  {
    "cat": "微服务与中间件",
    "name": "分布式锁与幂等",
    "desc": "租约、看门狗与幂等键去重",
    "level": 4,
    "prereq": "L9 数据",
    "link": "/data/idempotency"
  },
  {
    "cat": "微服务与中间件",
    "name": "服务发现与客户端负载均衡",
    "desc": "权重、健康摘除与注册心跳",
    "level": 4,
    "prereq": "L12 部署",
    "link": "/deploy/rpc-balance"
  },
  {
    "cat": "微服务与中间件",
    "name": "配置中心客户端",
    "desc": "长轮询、本地缓存与变更推送",
    "level": 3,
    "prereq": "L7 工程化",
    "link": "/engineering/project-layout"
  },
  {
    "cat": "测试与质量",
    "name": "核心模块单测套件",
    "desc": "node:test、替身隔离与参数化用例",
    "level": 2,
    "prereq": "L7 工程化",
    "link": "/engineering/node-test"
  },
  {
    "cat": "测试与质量",
    "name": "接口契约测试",
    "desc": "OpenAPI 驱动、消费者契约与 CI 门禁",
    "level": 3,
    "prereq": "L8 Web",
    "link": "/web/rest-openapi"
  },
  {
    "cat": "测试与质量",
    "name": "端到端关键路径",
    "desc": "登录到下单、环境隔离与失败截图",
    "level": 3,
    "prereq": "L7 工程化",
    "link": "/engineering/mock"
  },
  {
    "cat": "测试与质量",
    "name": "性能基线与回归",
    "desc": "基准、压测、阈值与火焰图联动",
    "level": 4,
    "prereq": "L7 工程化",
    "link": "/engineering/benchmark"
  },
  {
    "cat": "测试与质量",
    "name": "覆盖率门禁",
    "desc": "行/分支覆盖、变异测试与有效性评估",
    "level": 3,
    "prereq": "L7 工程化",
    "link": "/engineering/coverage"
  },
  {
    "cat": "安全与治理",
    "name": "统一鉴权网关",
    "desc": "JWT 校验、刷新、撤销与审计日志",
    "level": 4,
    "prereq": "L10 安全",
    "link": "/web/auth"
  },
  {
    "cat": "安全与治理",
    "name": "CSRF 与 XSS 加固",
    "desc": "同源校验、令牌、转义与 CSP",
    "level": 3,
    "prereq": "L10 安全",
    "link": "/security/xss-csrf"
  },
  {
    "cat": "安全与治理",
    "name": "依赖供应链审计",
    "desc": "锁文件、来源白名单、SBOM 与告警",
    "level": 3,
    "prereq": "L10 安全",
    "link": "/security/supply-chain"
  },
  {
    "cat": "安全与治理",
    "name": "密钥托管与轮换",
    "desc": "环境变量、最小权限、泄漏检测",
    "level": 4,
    "prereq": "L10 安全",
    "link": "/security/supply-chain"
  },
  {
    "cat": "安全与治理",
    "name": "上传文件安全网关",
    "desc": "类型校验、路径遍历、大小与病毒扫描",
    "level": 3,
    "prereq": "L10 安全",
    "link": "/security/injection"
  },
  {
    "cat": "可观测与 SRE",
    "name": "结构化日志平台",
    "desc": "字段规范、trace 关联、分级与采样",
    "level": 3,
    "prereq": "L11 可观测",
    "link": "/observability/logging"
  },
  {
    "cat": "可观测与 SRE",
    "name": "指标看板与告警",
    "desc": "RED/USE 指标、阈值与告警降噪",
    "level": 3,
    "prereq": "L11 可观测",
    "link": "/observability/metrics"
  },
  {
    "cat": "可观测与 SRE",
    "name": "全链路追踪",
    "desc": "OpenTelemetry、span 传播与采样策略",
    "level": 4,
    "prereq": "L11 可观测",
    "link": "/observability/tracing"
  },
  {
    "cat": "可观测与 SRE",
    "name": "错误聚合平台",
    "desc": "Sentry 指纹、source map 与归属路由",
    "level": 3,
    "prereq": "L11 可观测",
    "link": "/observability/sentry"
  },
  {
    "cat": "可观测与 SRE",
    "name": "故障复盘机制",
    "desc": "时间线、根因、改进项与验证方式",
    "level": 4,
    "prereq": "L11 可观测",
    "link": "/observability/capstone"
  },
  {
    "cat": "部署与云原生",
    "name": "多阶段镜像构建",
    "desc": "层数、非 root、锁文件与冷启动",
    "level": 3,
    "prereq": "L12 部署",
    "link": "/deploy/docker"
  },
  {
    "cat": "部署与云原生",
    "name": "K8s 部署与 HPA",
    "desc": "资源限制、探针、优雅退出与扩缩",
    "level": 4,
    "prereq": "L12 部署",
    "link": "/deploy/k8s"
  },
  {
    "cat": "部署与云原生",
    "name": "金丝雀灰度发布",
    "desc": "流量比例、指标联动与自动回滚",
    "level": 4,
    "prereq": "L12 部署",
    "link": "/deploy/release-strategy"
  },
  {
    "cat": "部署与云原生",
    "name": "健康检查与优雅摘流",
    "desc": "存活/就绪分离、连接排空与 SIGTERM",
    "level": 3,
    "prereq": "L12 部署",
    "link": "/observability/health-check"
  },
  {
    "cat": "部署与云原生",
    "name": "多区域容灾拓扑",
    "desc": "DNS、四层七层、故障转移与数据一致性",
    "level": 5,
    "prereq": "L12 部署",
    "link": "/deploy/capstone"
  },
  {
    "cat": "性能与底层",
    "name": "CPU 火焰图定位",
    "desc": "0x、采样、热点函数与优化验证",
    "level": 4,
    "prereq": "L11 可观测",
    "link": "/observability/apm-flame"
  },
  {
    "cat": "性能与底层",
    "name": "内存泄漏排查",
    "desc": "堆快照对比、retaining path 与修复",
    "level": 4,
    "prereq": "L5 核心",
    "link": "/core/capstone"
  },
  {
    "cat": "性能与底层",
    "name": "事件循环延迟诊断",
    "desc": "延迟直方图、阻塞定位与任务拆分",
    "level": 4,
    "prereq": "L3 异步",
    "link": "/async/threadpool"
  },
  {
    "cat": "性能与底层",
    "name": "N-API 热点加速",
    "desc": "ABI 稳定、参数转换与回退路径",
    "level": 5,
    "prereq": "L13 资深",
    "link": "/advanced/addon-wasm"
  },
  {
    "cat": "性能与底层",
    "name": "WASM 插件沙箱",
    "desc": "导入白名单、内存上限与资源隔离",
    "level": 5,
    "prereq": "L13 资深",
    "link": "/core/napi"
  },
  {
    "cat": "前端协同",
    "name": "服务端渲染与流式输出",
    "desc": "模板、流式 HTML、注水与缓存",
    "level": 3,
    "prereq": "L8 Web",
    "link": "/web/capstone"
  },
  {
    "cat": "前端协同",
    "name": "构建工具插件",
    "desc": "模块解析、虚拟模块与 HMR 钩子",
    "level": 3,
    "prereq": "L2 运行时",
    "link": "/runtime/esm"
  },
  {
    "cat": "前端协同",
    "name": "Monorepo 工具链",
    "desc": "工作区、共享配置与增量构建",
    "level": 3,
    "prereq": "L7 工程化",
    "link": "/engineering/project-layout"
  },
  {
    "cat": "前端协同",
    "name": "组件文档站生成器",
    "desc": "AST 提取、类型解析与静态产出",
    "level": 4,
    "prereq": "L7 工程化",
    "link": "/engineering/type-design"
  },
  {
    "cat": "前端协同",
    "name": "本地开发代理",
    "desc": "请求转发、mock、HTTPS 与热更新",
    "level": 2,
    "prereq": "L12 部署",
    "link": "/deploy/nginx"
  }
]
const cats = ["全部", "命令行与工具链", "文件与数据管道", "网络服务", "实时通信", "数据与存储", "微服务与中间件", "测试与质量", "安全与治理", "可观测与 SRE", "部署与云原生", "性能与底层", "前端协同"]
const active = ref('全部')
const shown = computed(() => active.value === '全部' ? rows : rows.filter(r => r.cat === active.value))
function badge(l: number) { return 'l' + Math.min(5, Math.max(1, l)) }
function stars(l: number) { return '★'.repeat(l) + '☆'.repeat(5 - l) }
</script>

<template>
  <div>
    <div style="display:flex;gap:.35rem;flex-wrap:wrap;margin-bottom:1rem">
      <button v-for="c in cats" :key="c" class="go-btn ghost"
        :style="{fontSize:'12px',padding:'5px 11px',borderColor: active===c ? 'var(--go-brand)':'var(--go-line)', color: active===c ? 'var(--go-brand)':'var(--go-ink)', background: active===c ? 'var(--go-brand-soft)':'transparent'}"
        @click="active = c">{{ c }}</button>
    </div>
    <div style="overflow:hidden;border:1px solid var(--go-line);border-radius:12px;box-shadow:var(--go-shadow)">
      <table class="go-matrix" style="margin:0;width:100%">
        <colgroup>
          <col style="width:14%" /><col style="width:22%" /><col style="width:36%" />
          <col style="width:10%" /><col style="width:18%" />
        </colgroup>
        <thead><tr><th>场景分类</th><th>项目 / 能力</th><th>你会练到什么</th><th>难度</th><th>建议前置</th></tr></thead>
        <tbody>
          <tr v-for="(r, i) in shown" :key="i">
            <td><span class="go-badge" :class="badge(r.level)">{{ r.cat }}</span></td>
            <td><a :href="withBase(r.link)" style="font-weight:700;text-decoration:none">{{ r.name }}</a></td>
            <td style="color:var(--go-muted);line-height:1.65">{{ r.desc }}</td>
            <td class="go-stars">{{ stars(r.level) }}</td>
            <td style="color:var(--go-muted);font-size:12px">{{ r.prereq }}</td>
          </tr>
        </tbody>
      </table>
    </div>
    <div class="go-sub" style="margin-top:.6rem">
      共 <b>60 个场景</b>覆盖 <b>12 类工程领域</b>，类内按 ★ 到 ★★★★★ 递进；点击分类标签可筛选。
    </div>
  </div>
</template>
