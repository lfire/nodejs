import { defineConfig } from 'vitepress'

// 由 tools/course/gen_course.py 生成；结构变更请改数据源后重新运行。
// GitHub 项目页部署在子路径下，base 与仓库名一致。
// 改用自定义域名 / 用户主页仓库时，构建时传 VP_BASE=/ 即可，无需改代码。
const BASE = process.env.VP_BASE || '/nodejs/'

const SITE_TITLE = 'Node.js 零基础通关'
const SITE_DESC = '一套从零基础到资深的交互式 Node.js 中文教程：15 个递进阶段、132 讲、60 个工程场景与贯穿式实战。'

export default defineConfig({
  lang: 'zh-CN',
  title: SITE_TITLE,
  description: SITE_DESC,
  base: BASE,
  outDir: '.vitepress/dist',
  cacheDir: '.vitepress/cache',
  lastUpdated: true,
  cleanUrls: true,
  ignoreDeadLinks: true,
  metaChunk: true,
  head: [
    ['link', { rel: 'icon', type: 'image/svg+xml', href: `${BASE}favicon.svg` }],
    ['meta', { name: 'theme-color', content: '#3c873a' }],
    ['meta', { name: 'og:title', content: `${SITE_TITLE} · 从零到资深` }],
    ['meta', { name: 'og:description', content: SITE_DESC }],
  ],
  vite: {
    build: {
      // 本地全文搜索索引只在打开搜索框时懒加载；提高阈值避免构建时输出无害的体积提示。
      chunkSizeWarningLimit: 5000,
    },
  },
  markdown: {
    lineNumbers: true,
    container: {
      tipLabel: '小贴士',
      warningLabel: '注意',
      dangerLabel: '当心',
      infoLabel: '说明',
      detailsLabel: '展开查看详情',
    },
    html: true,
  },
  themeConfig: {
    logo: '/favicon.svg',
    siteTitle: SITE_TITLE,
    outline: { level: [2, 3], label: '本页目录' },
    docFooter: { prev: '上一节', next: '下一节' },
    darkModeSwitchLabel: '外观',
    lightModeSwitchTitle: '切换到浅色模式',
    darkModeSwitchTitle: '切换到深色模式',
    sidebarMenuLabel: '课程目录',
    returnToTopLabel: '回到顶部',
    search: {
      provider: 'local',
      options: {
        translations: {
          button: { buttonText: '搜索课程', buttonAriaLabel: '搜索课程' },
          modal: {
            noResultsText: '没有找到相关内容',
            resetButtonTitle: '清除搜索',
            backButtonTitle: '返回',
            displayDetails: '展开详情',
            footer: { selectText: '选择', navigateText: '切换', closeText: '关闭' },
          },
        },
      },
    },
    nav: [
      {
        "text": "编程地基（零基础）",
        "link": "/foundation/"
      },
      {
        "text": "开始之前",
        "link": "/guide/before-you-start"
      },
      {
        "text": "课程总目录",
        "link": "/guide/curriculum"
      },
      {
        "text": "高级实战手册",
        "link": "/senior/"
      },
      {
        "text": "学习路线",
        "link": "/guide/"
      },
      {
        "text": "阶段课程",
        "items": [
          {
            "text": "导学 · 建立地图",
            "link": "/guide/"
          },
          {
            "text": "JavaScript 语言地基",
            "link": "/basics/"
          },
          {
            "text": "运行时、模块与包",
            "link": "/runtime/"
          },
          {
            "text": "事件循环与异步编程",
            "link": "/async/"
          },
          {
            "text": "Stream、Buffer 与网络 IO",
            "link": "/stream/"
          },
          {
            "text": "V8、内存与 libuv 底层",
            "link": "/core/"
          },
          {
            "text": "多进程、线程与并发",
            "link": "/concurrency/"
          },
          {
            "text": "工程化、TypeScript 与测试",
            "link": "/engineering/"
          },
          {
            "text": "Web 服务与主流框架",
            "link": "/web/"
          },
          {
            "text": "数据持久化与中间件",
            "link": "/data/"
          },
          {
            "text": "安全与稳定性",
            "link": "/security/"
          },
          {
            "text": "可观测与线上排查",
            "link": "/observability/"
          },
          {
            "text": "部署、高可用与云原生",
            "link": "/deploy/"
          },
          {
            "text": "源码、性能与资深进阶",
            "link": "/advanced/"
          },
          {
            "text": "工程实战贯穿线",
            "link": "/projects/"
          }
        ]
      },
      {
        "text": "专题补遗",
        "link": "/topics/"
      },
      {
        "text": "工程场景",
        "link": "/practice/ecosystem"
      },
      {
        "text": "示例代码",
        "link": "/examples/"
      },
      {
        "text": "练习与速查",
        "link": "/practice/"
      },
      {
        "text": "关于",
        "link": "/about/"
      }
    ],
    sidebar: {
      "/foundation/": [
        {
          "text": "编程地基 · 零基础第一课",
          "collapsed": false,
          "items": [
            {
              "text": "从没写过代码到能读第 001 讲",
              "link": "/foundation/"
            }
          ]
        }
      ],
      "/senior/": [
        {
          "text": "高级工程师实战手册",
          "collapsed": false,
          "items": [
            {
              "text": "多包 · 遗留系统 · 容量 · 发布治理",
              "link": "/senior/"
            }
          ]
        }
      ],
      "/guide/": [
        {
          "text": "导学 · 建立地图",
          "collapsed": false,
          "items": [
            {
              "text": "阶段导览 · 导学 · 建立地图",
              "link": "/guide/"
            },
            {
              "text": "开始之前 · 教程使用说明",
              "link": "/guide/before-you-start"
            },
            {
              "text": "课程总目录（132 讲）",
              "link": "/guide/curriculum"
            },
            {
              "text": "001 开篇：Node.js 是什么，为什么值得学",
              "link": "/guide/what-is-nodejs"
            },
            {
              "text": "002 环境与版本：Node LTS、版本管理与第一行代码",
              "link": "/guide/setup"
            },
            {
              "text": "003 从源码到执行：一次 node 命令的完整链路",
              "link": "/guide/execution-model"
            },
            {
              "text": "004 工具链全景：包管理、调试、格式化与质量门禁",
              "link": "/guide/toolchain"
            },
            {
              "text": "005 学习路线：十五个阶段如何递进",
              "link": "/guide/roadmap"
            }
          ]
        }
      ],
      "/basics/": [
        {
          "text": "JavaScript 语言地基",
          "collapsed": false,
          "items": [
            {
              "text": "阶段导览 · JavaScript 语言地基",
              "link": "/basics/"
            },
            {
              "text": "006 ECMAScript、宿主环境与 V8 的分工",
              "link": "/basics/ecmascript-v8"
            },
            {
              "text": "007 作用域、词法环境与闭包的真实代价",
              "link": "/basics/scope-closure"
            },
            {
              "text": "008 this 绑定规则、原型链与 class 语法糖",
              "link": "/basics/this-prototype"
            },
            {
              "text": "009 类型系统、装箱与隐式转换的边界",
              "link": "/basics/types-coercion"
            },
            {
              "text": "010 属性描述符、Proxy 与 Reflect",
              "link": "/basics/object-descriptors"
            },
            {
              "text": "011 迭代协议、生成器与惰性求值",
              "link": "/basics/iteration"
            },
            {
              "text": "012 Promise 状态机与 then 的调度语义",
              "link": "/basics/promise-state"
            },
            {
              "text": "013 async / await、错误传播与并发组合",
              "link": "/basics/async-await"
            },
            {
              "text": "014 异常类型、错误因果与异步栈",
              "link": "/basics/errors"
            },
            {
              "text": "015 阶段综合：手写符合 A+ 的 Promise",
              "link": "/basics/capstone"
            }
          ]
        }
      ],
      "/runtime/": [
        {
          "text": "运行时、模块与包",
          "collapsed": false,
          "items": [
            {
              "text": "阶段导览 · 运行时、模块与包",
              "link": "/runtime/"
            },
            {
              "text": "016 Node.js 架构总览：V8 / libuv / 标准库",
              "link": "/runtime/architecture"
            },
            {
              "text": "017 CommonJS 加载原理、模块包装与 require 缓存",
              "link": "/runtime/commonjs"
            },
            {
              "text": "018 Node 中的 ESM：解析、实例化与求值",
              "link": "/runtime/esm"
            },
            {
              "text": "019 双包共存、exports 映射与条件导出",
              "link": "/runtime/dual-package"
            },
            {
              "text": "020 package.json 全字段与发布清单",
              "link": "/runtime/package-json"
            },
            {
              "text": "021 依赖树、锁文件与 npm / pnpm / yarn",
              "link": "/runtime/dependency-tree"
            },
            {
              "text": "022 npm scripts、生命周期与 bin 全局指令",
              "link": "/runtime/scripts-bin"
            },
            {
              "text": "023 Buffer、TypedArray 与字符编码",
              "link": "/runtime/buffer"
            },
            {
              "text": "024 fs 模块：文件句柄、原子写与监听",
              "link": "/runtime/fs"
            },
            {
              "text": "025 阶段综合：发布一个可用的 CLI 包",
              "link": "/runtime/capstone"
            }
          ]
        }
      ],
      "/async/": [
        {
          "text": "事件循环与异步编程",
          "collapsed": false,
          "items": [
            {
              "text": "阶段导览 · 事件循环与异步编程",
              "link": "/async/"
            },
            {
              "text": "026 事件循环六阶段与一次 tick 的完整路径",
              "link": "/async/event-loop"
            },
            {
              "text": "027 微任务队列、nextTick 与饥饿问题",
              "link": "/async/microtasks"
            },
            {
              "text": "028 setTimeout / setInterval / setImmediate 的真实语义",
              "link": "/async/timers"
            },
            {
              "text": "029 libuv 线程池与阻塞的分界线",
              "link": "/async/threadpool"
            },
            {
              "text": "030 Promise 深入：thenable、聚合器与 unhandledRejection",
              "link": "/async/promise-internals"
            },
            {
              "text": "031 异步错误传播、边界与进程兜底",
              "link": "/async/async-errors"
            },
            {
              "text": "032 AsyncLocalStorage 与请求级上下文",
              "link": "/async/async-local-storage"
            },
            {
              "text": "033 并发控制：限流、批次、重试与退避",
              "link": "/async/concurrency"
            },
            {
              "text": "034 AbortController / AbortSignal 与可取消任务",
              "link": "/async/abort"
            },
            {
              "text": "035 阶段综合：带并发上限与取消能力的任务队列",
              "link": "/async/capstone"
            }
          ]
        }
      ],
      "/stream/": [
        {
          "text": "Stream、Buffer 与网络 IO",
          "collapsed": false,
          "items": [
            {
              "text": "阶段导览 · Stream、Buffer 与网络 IO",
              "link": "/stream/"
            },
            {
              "text": "036 四种流、状态机与事件契约",
              "link": "/stream/stream-model"
            },
            {
              "text": "037 highWaterMark、pipe 与背压传播",
              "link": "/stream/backpressure"
            },
            {
              "text": "038 自定义 Transform 与对象模式",
              "link": "/stream/transform"
            },
            {
              "text": "039 大文件处理、逐行解析与内存边界",
              "link": "/stream/large-files"
            },
            {
              "text": "040 net 模块、TCP 粘包与协议帧设计",
              "link": "/stream/net-tcp"
            },
            {
              "text": "041 UDP / dgram 与无连接通信",
              "link": "/stream/udp"
            },
            {
              "text": "042 原生 http / http2 与分块传输",
              "link": "/stream/http-core"
            },
            {
              "text": "043 zlib、字符集与编码陷阱",
              "link": "/stream/compression"
            },
            {
              "text": "044 阶段综合：可背压的日志 ETL 管道",
              "link": "/stream/capstone"
            }
          ]
        }
      ],
      "/core/": [
        {
          "text": "V8、内存与 libuv 底层",
          "collapsed": false,
          "items": [
            {
              "text": "阶段导览 · V8、内存与 libuv 底层",
              "link": "/core/"
            },
            {
              "text": "045 V8 编译流水线：解析、Ignition 与 TurboFan",
              "link": "/core/v8-pipeline"
            },
            {
              "text": "046 隐藏类、内联缓存与可优化写法",
              "link": "/core/hidden-class"
            },
            {
              "text": "047 堆布局、新生代 / 老生代与 GC 触发",
              "link": "/core/heap-gc"
            },
            {
              "text": "048 内存泄漏的常见形态与定位路径",
              "link": "/core/memory-leak"
            },
            {
              "text": "049 堆快照、分配时间线与对比分析",
              "link": "/core/heap-snapshot"
            },
            {
              "text": "050 libuv 源码视角：句柄、请求与循环",
              "link": "/core/libuv-loop"
            },
            {
              "text": "051 句柄、请求与异步资源的生命周期",
              "link": "/core/handles"
            },
            {
              "text": "052 N-API、原生插件与 WASM 沙箱",
              "link": "/core/napi"
            },
            {
              "text": "053 阶段综合：定位并修复一处真实泄漏",
              "link": "/core/capstone"
            }
          ]
        }
      ],
      "/concurrency/": [
        {
          "text": "多进程、线程与并发",
          "collapsed": false,
          "items": [
            {
              "text": "阶段导览 · 多进程、线程与并发",
              "link": "/concurrency/"
            },
            {
              "text": "054 spawn / exec / fork 与 stdio 管道",
              "link": "/concurrency/child-process"
            },
            {
              "text": "055 cluster 主从模型、端口共享与 sticky session",
              "link": "/concurrency/cluster"
            },
            {
              "text": "056 worker_threads、消息传递与线程池",
              "link": "/concurrency/worker-threads"
            },
            {
              "text": "057 SharedArrayBuffer、Atomics 与数据竞争",
              "link": "/concurrency/shared-memory"
            },
            {
              "text": "058 进程间通信、序列化与协议设计",
              "link": "/concurrency/ipc"
            },
            {
              "text": "059 进程守护、PM2 与崩溃重启策略",
              "link": "/concurrency/daemon"
            },
            {
              "text": "060 优雅退出：信号、连接排空与 SIGTERM",
              "link": "/concurrency/graceful-exit"
            },
            {
              "text": "061 阶段综合：多进程任务调度器",
              "link": "/concurrency/capstone"
            }
          ]
        }
      ],
      "/engineering/": [
        {
          "text": "工程化、TypeScript 与测试",
          "collapsed": false,
          "items": [
            {
              "text": "阶段导览 · 工程化、TypeScript 与测试",
              "link": "/engineering/"
            },
            {
              "text": "062 项目结构、src 布局与分层边界",
              "link": "/engineering/project-layout"
            },
            {
              "text": "063 TypeScript 接入：配置、编译与运行",
              "link": "/engineering/typescript-setup"
            },
            {
              "text": "064 类型设计：泛型、narrowing 与声明文件",
              "link": "/engineering/type-design"
            },
            {
              "text": "065 ESLint / Prettier / editorconfig 与门禁",
              "link": "/engineering/lint-format"
            },
            {
              "text": "066 node:test 与单元测试的组织方式",
              "link": "/engineering/node-test"
            },
            {
              "text": "067 测试替身：时间、网络、随机与模块替换",
              "link": "/engineering/mock"
            },
            {
              "text": "068 覆盖率、变异测试与测试有效性",
              "link": "/engineering/coverage"
            },
            {
              "text": "069 基准测试、性能回归与 Artillery 压测",
              "link": "/engineering/benchmark"
            },
            {
              "text": "070 版本语义、变更日志与发布 npm",
              "link": "/engineering/release"
            },
            {
              "text": "071 阶段综合：把脚本重构成可发布的包",
              "link": "/engineering/capstone"
            }
          ]
        }
      ],
      "/web/": [
        {
          "text": "Web 服务与主流框架",
          "collapsed": false,
          "items": [
            {
              "text": "阶段导览 · Web 服务与主流框架",
              "link": "/web/"
            },
            {
              "text": "072 原生 http 服务器：请求、路由与响应",
              "link": "/web/http-server"
            },
            {
              "text": "073 请求体解析、上传与内容协商",
              "link": "/web/body-parse"
            },
            {
              "text": "074 Express：中间件链与路由分层",
              "link": "/web/express"
            },
            {
              "text": "075 Koa 洋葱模型与 Context 设计",
              "link": "/web/koa"
            },
            {
              "text": "076 Fastify：schema、钩子与序列化性能",
              "link": "/web/fastify"
            },
            {
              "text": "077 Nest：模块、依赖注入与装饰器",
              "link": "/web/nest"
            },
            {
              "text": "078 Egg 约定式与 Hono 边缘运行时",
              "link": "/web/egg-hono"
            },
            {
              "text": "079 RESTful 设计、幂等与 OpenAPI 契约",
              "link": "/web/rest-openapi"
            },
            {
              "text": "080 Session / JWT / OAuth2 与鉴权中间件",
              "link": "/web/auth"
            },
            {
              "text": "081 WebSocket / SSE / 长轮询与实时推送",
              "link": "/web/realtime"
            },
            {
              "text": "082 阶段综合：生产级短链服务",
              "link": "/web/capstone"
            }
          ]
        }
      ],
      "/data/": [
        {
          "text": "数据持久化与中间件",
          "collapsed": false,
          "items": [
            {
              "text": "阶段导览 · 数据持久化与中间件",
              "link": "/data/"
            },
            {
              "text": "083 SQL 建模、连接池与事务边界",
              "link": "/data/sql"
            },
            {
              "text": "084 Prisma / TypeORM / Sequelize 选型与迁移",
              "link": "/data/orm"
            },
            {
              "text": "085 MongoDB、Mongoose 与文档建模",
              "link": "/data/mongodb"
            },
            {
              "text": "086 Redis 数据结构与 Node 客户端",
              "link": "/data/redis-core"
            },
            {
              "text": "087 缓存穿透 / 击穿 / 雪崩与一致性",
              "link": "/data/cache-pattern"
            },
            {
              "text": "088 消息队列：BullMQ / RabbitMQ / Kafka",
              "link": "/data/mq"
            },
            {
              "text": "089 幂等、分布式锁与最终一致",
              "link": "/data/idempotency"
            },
            {
              "text": "090 zod 校验、DTO 与边界防护",
              "link": "/data/validation"
            },
            {
              "text": "091 阶段综合：视频热度榜与推荐服务",
              "link": "/data/capstone"
            }
          ]
        }
      ],
      "/security/": [
        {
          "text": "安全与稳定性",
          "collapsed": false,
          "items": [
            {
              "text": "阶段导览 · 安全与稳定性",
              "link": "/security/"
            },
            {
              "text": "092 OWASP Top 10 与 Node 应用的攻击面",
              "link": "/security/owasp"
            },
            {
              "text": "093 注入、SSRF、路径遍历与原型污染",
              "link": "/security/injection"
            },
            {
              "text": "094 XSS / CSRF / CORS / CSP 的防线",
              "link": "/security/xss-csrf"
            },
            {
              "text": "095 越权、会话固定与 JWT 常见误用",
              "link": "/security/authz"
            },
            {
              "text": "096 依赖供应链、锁文件审计与密钥管理",
              "link": "/security/supply-chain"
            },
            {
              "text": "097 限流算法与熔断降级",
              "link": "/security/rate-limit"
            },
            {
              "text": "098 错误分类、重试策略与兜底",
              "link": "/security/error-strategy"
            },
            {
              "text": "099 进程加固、权限最小化与 HTTP 头",
              "link": "/security/hardening"
            },
            {
              "text": "100 阶段综合：给服务加一层安全网关",
              "link": "/security/capstone"
            }
          ]
        }
      ],
      "/observability/": [
        {
          "text": "可观测与线上排查",
          "collapsed": false,
          "items": [
            {
              "text": "阶段导览 · 可观测与线上排查",
              "link": "/observability/"
            },
            {
              "text": "101 结构化日志、级别与 trace 关联",
              "link": "/observability/logging"
            },
            {
              "text": "102 三类指标、StatsD 与 Grafana 看板",
              "link": "/observability/metrics"
            },
            {
              "text": "103 APM、0x 火焰图与 CPU 剖析",
              "link": "/observability/apm-flame"
            },
            {
              "text": "104 ELK 日志平台与检索建模",
              "link": "/observability/elk"
            },
            {
              "text": "105 Sentry 错误聚合、source map 与告警",
              "link": "/observability/sentry"
            },
            {
              "text": "106 分布式追踪、OpenTelemetry 与采样",
              "link": "/observability/tracing"
            },
            {
              "text": "107 健康检查、就绪探针与优雅摘流",
              "link": "/observability/health-check"
            },
            {
              "text": "108 阶段综合：一次线上故障的完整复盘",
              "link": "/observability/capstone"
            }
          ]
        }
      ],
      "/deploy/": [
        {
          "text": "部署、高可用与云原生",
          "collapsed": false,
          "items": [
            {
              "text": "阶段导览 · 部署、高可用与云原生",
              "link": "/deploy/"
            },
            {
              "text": "109 Linux 基础、进程资源与 ulimit",
              "link": "/deploy/linux-runtime"
            },
            {
              "text": "110 Nginx 反向代理、静态与缓存",
              "link": "/deploy/nginx"
            },
            {
              "text": "111 TLS / HTTPS / HSTS 与证书轮换",
              "link": "/deploy/https"
            },
            {
              "text": "112 四层七层、LVS / Nginx 与负载均衡算法",
              "link": "/deploy/load-balancing"
            },
            {
              "text": "113 RPC 负载均衡与服务发现",
              "link": "/deploy/rpc-balance"
            },
            {
              "text": "114 金丝雀 / 蓝绿 / 滚动与灰度回滚",
              "link": "/deploy/release-strategy"
            },
            {
              "text": "115 Docker 多阶段构建与镜像瘦身",
              "link": "/deploy/docker"
            },
            {
              "text": "116 Kubernetes 部署、探针与 HPA",
              "link": "/deploy/k8s"
            },
            {
              "text": "117 CI/CD、GitOps 与可复现构建",
              "link": "/deploy/cicd"
            },
            {
              "text": "118 阶段综合：千万级流量的部署拓扑",
              "link": "/deploy/capstone"
            }
          ]
        }
      ],
      "/advanced/": [
        {
          "text": "源码、性能与资深进阶",
          "collapsed": false,
          "items": [
            {
              "text": "阶段导览 · 源码、性能与资深进阶",
              "link": "/advanced/"
            },
            {
              "text": "119 Node 源码结构与启动流程",
              "link": "/advanced/node-source"
            },
            {
              "text": "120 libuv 事件循环源码与线程池调度",
              "link": "/advanced/libuv-source"
            },
            {
              "text": "121 V8 Isolate、嵌入与内存上限",
              "link": "/advanced/v8-embed"
            },
            {
              "text": "122 极致优化：从剖析到热路径重写",
              "link": "/advanced/optimization"
            },
            {
              "text": "123 原生插件、N-API 与 WASM 插件沙箱",
              "link": "/advanced/addon-wasm"
            },
            {
              "text": "124 Bun / Deno / Node 的取舍与迁移",
              "link": "/advanced/runtimes"
            },
            {
              "text": "125 阶段综合：架构设计与技术选型",
              "link": "/advanced/capstone"
            }
          ]
        }
      ],
      "/projects/": [
        {
          "text": "工程实战贯穿线",
          "collapsed": false,
          "items": [
            {
              "text": "阶段导览 · 工程实战贯穿线",
              "link": "/projects/"
            },
            {
              "text": "126 实战一：打造自己的脚手架工具",
              "link": "/projects/scaffold-cli"
            },
            {
              "text": "127 实战二：原生 Node 构建 Web 服务器",
              "link": "/projects/native-http"
            },
            {
              "text": "128 实战三：Express 重构与用户系统",
              "link": "/projects/express-refactor"
            },
            {
              "text": "129 实战四：持久化、校验与 JWT 鉴权",
              "link": "/projects/data-layer"
            },
            {
              "text": "130 实战五：视频上传、VoD 与 Redis 热度",
              "link": "/projects/media-platform"
            },
            {
              "text": "131 实战六：Koa / Egg / Nest 三框架重构对照",
              "link": "/projects/framework-migration"
            },
            {
              "text": "132 实战七：从单体到高可用集群收束",
              "link": "/projects/high-availability"
            }
          ]
        }
      ],
      "/topics/": [
        {
          "text": "专题补遗",
          "collapsed": false,
          "items": [
            {
              "text": "专题导览",
              "link": "/topics/"
            },
            {
              "text": "Web 安全纵深：从攻击面到防线",
              "link": "/topics/web-security"
            },
            {
              "text": "APM 与火焰图实战",
              "link": "/topics/apm"
            },
            {
              "text": "日志与错误平台搭建",
              "link": "/topics/elk-sentry"
            },
            {
              "text": "优雅退出与发布策略",
              "link": "/topics/graceful-exit"
            },
            {
              "text": "负载均衡与网关深潜",
              "link": "/topics/load-balancing"
            },
            {
              "text": "内存泄漏排查实战",
              "link": "/topics/memory-leak"
            },
            {
              "text": "测试体系深潜",
              "link": "/topics/testing-deep"
            },
            {
              "text": "脚手架与 CLI 工程",
              "link": "/topics/cli-scaffold"
            },
            {
              "text": "五大框架对照重构",
              "link": "/topics/framework-compare"
            },
            {
              "text": "TypeScript 工程化深潜",
              "link": "/topics/ts-nodejs"
            },
            {
              "text": "高频面试与异步执行逻辑",
              "link": "/topics/interview"
            },
            {
              "text": "参考课程对照与学习路线",
              "link": "/topics/reference-map"
            }
          ]
        }
      ],
      "/practice/": [
        {
          "text": "练习与速查",
          "collapsed": false,
          "items": [
            {
              "text": "练习与速查",
              "link": "/practice/"
            },
            {
              "text": "语法与标准库速查表",
              "link": "/practice/cheatsheet"
            },
            {
              "text": "常见坑与反模式",
              "link": "/practice/pitfalls"
            },
            {
              "text": "零基础常见问题",
              "link": "/practice/faq"
            },
            {
              "text": "面试与能力自评",
              "link": "/practice/interview"
            },
            {
              "text": "Node.js 生态与选型地图",
              "link": "/practice/ecosystem"
            },
            {
              "text": "术语表",
              "link": "/practice/glossary"
            }
          ]
        }
      ],
      "/examples/": [
        {
          "text": "示例代码",
          "collapsed": false,
          "items": [
            {
              "text": "示例代码索引",
              "link": "/examples/"
            }
          ]
        }
      ],
      "/about/": [
        {
          "text": "关于本站",
          "collapsed": false,
          "items": [
            {
              "text": "关于本站",
              "link": "/about/"
            },
            {
              "text": "本地运行与 Pages 部署",
              "link": "/about/deploy"
            }
          ]
        }
      ]
    },
    socialLinks: [{ icon: 'github', link: 'https://github.com/lfire/nodejs' }],
    footer: {
      message: '逐行讲解 · 先猜后看 · 随堂检测 · 可放大图示 · 本地进度 · 132 讲直达源码与架构',
      copyright: '© 2026 Node.js 零基础通关',
    },
  },
})
