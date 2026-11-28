---
title: 第 109 讲 Linux 基础、进程资源与 ulimit
description: 能看懂线上进程的资源限制与文件描述符；部署、高可用与云原生 · 基础 · 约 45 分钟
---

# 第 109 讲 · Linux 基础、进程资源与 ulimit

应用跑在操作系统上，很多线上怪现象其实来自资源限制：文件描述符耗尽、端口范围、时区、ulimit、OOM Killer。这一讲把 Node 进程与 Linux 资源边界对上。

<StageHeader stage='部署、高可用与云原生' level='基础' time='45 分钟' goal='能看懂线上进程的资源限制与文件描述符' prereq='第 059 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/109-linux-runtime.mjs`，在仓库根目录执行 `node examples/lessons/109-linux-runtime.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 45 分钟，建议 14 分钟读讲义、22 分钟跑与改示例、9 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 很多线上怪现象来自资源限制

很多线上怪现象其实来自资源限制：文件描述符耗尽、端口范围、时区、ulimit、OOM Killer，而不是应用代码。

为什么并发一上来就报 EMFILE？为什么容器里 `process.cpuUsage` 与宿主机看到的不一致？为什么时区不对会导致日志检索错位？

「资源与症状」按「限制」划分：ulimit -n 对应 EMFILE、连接失败；cgroup 内存 对应 进程突然消失；cgroup CPU 配额 对应 CPU 不高但吞吐上不去。后面几项同样落在这套划分里：时区/NTP 对应 日志时间错位。最后一列「排查」依次是 lsof -p、连接池上限；平台 OOM 事件、堆外内存；`cpu.max` / 节流统计；统一 UTC 并校时。

资源边界分三层：V8 堆上限、进程级 ulimit、容器/内核 cgroup 配额。每个 TCP 连接、打开的文件与监听套接字都占一个 fd，ulimit -n 决定上限；fd 耗尽的错误码是 EMFILE。

V8 堆没满却进程突然消失，多半是 cgroup OOM Killer 杀掉的：Buffer、原生插件与线程栈都在堆外。平台事件与内核日志是唯一证据，应用来不及写自己的错误日志。

填空处要补的是 `n`。进程级 fd 上限。高并发服务要把它与连接池、监听套接字数量一起规划。

**读取进程与系统资源视图**

```js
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
```

<OutputBox title='读取进程与系统资源视图 · 运行结果' output='平台: darwin/arm64（或 linux/x64）\n可用并行度: &lt;核数&gt; 总内存GB: &lt;数值&gt;\n空闲内存GB: &lt;数值&gt;\nV8 堆上限MB: &lt;数值&gt;\n负载均值: ...\n时区偏移(分钟): ...\ncgroup 限额可读: (当前环境无 cgroup v2 文件或平台不同)\n排查 EMFILE 时看: ulimit -n、lsof -p &lt;pid&gt;、连接池大小' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**资源与症状**

| 限制 | 症状 | 排查 |
| --- | --- | --- |
| ulimit -n | EMFILE、连接失败 | lsof -p、连接池上限 |
| cgroup 内存 | 进程突然消失 | 平台 OOM 事件、堆外内存 |
| cgroup CPU 配额 | CPU 不高但吞吐上不去 | `cpu.max` / 节流统计 |
| 时区/NTP | 日志时间错位 | 统一 UTC 并校时 |


### 每个 socket 都占一个 fd

**进程资源**

每个 TCP 连接、打开的文件、监听套接字都占一个文件描述符，ulimit -n 决定上限；Node 的异步 IO 还会占用线程池。容器里要看 cgroup 的 CPU/内存限额，而不是宿主机的总核数与总内存。


### 堆没满也可能被 OOM Killer 杀掉

**系统配置**

时区统一 UTC、NTP 同步；ephemeral port 范围与 TIME_WAIT 会影响高并发出站连接；内核参数（somaxconn、tcp_tw_reuse 等）决定连接队列行为。OOM Killer 杀进程时应用只会看到突然退出，需要结合平台事件排查。

V8 堆没满却进程突然消失，先查平台 OOM 事件（堆外 Buffer 也算在内）。统一 UTC 时间并校时，否则聚合检索的时间线会错位；按峰值连接估算 ulimit 与连接池。


## CPU 配额被节流时指标反而不高

容器里要看 cgroup 的 CPU/内存值，而不是宿主机总核数与总内存。`availableParallelism()` 会考虑亲和性与配额，比 `os.cpus()`.length 更贴近实际可用并行度。CPU 配额被节流时指标反而不高，但延迟上升。

每个 TCP 连接、打开的文件与监听套接字都占一个 fd，ulimit -n 决定上限。容器里要看 cgroup 的 CPU/内存限额，而不是宿主机总核数与总内存；CPU 配额被节流时指标反而不高。

Node 进程的可用资源由三层共同决定：V8 堆上限、进程级 ulimit、容器/内核 cgroup 配额。只看其中一层会误判：例如堆没满却进程消失，往往是被 cgroup 的 OOM Killer 终止；CPU 使用率不高却吞吐受限，可能是 CPU 配额被节流。

「各服务用本地时区写日志」的根因：聚合检索时间线错位。统一 ISO8601 UTC。

「只看 V8 堆判断内存」的根因：Buffer 与原生内存在堆外。同时看 rss 与 cgroup 限额。

验证 OOM：分配大量 Buffer，观察 external 上涨、used_heap 不动、平台事件里的 OOM Kill 记录。

把三层资源边界连起来：V8 堆、ulimit、cgroup 配额；fd 耗尽报 EMFILE，CPU 节流时指标反而不高。

动手验证时，「基础：做资源清单」对应的是：列出你的服务需要的 fd 数、V8 堆、堆外 Buffer 与 CPU 配额，并给出配置建议。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 把宿主机核数当容器可用核数 | 线程池与并发度配错 | 读 cgroup 配额或 availableParallelism |
| 只看 V8 堆判断内存 | Buffer 与原生内存在堆外 | 同时看 rss 与 cgroup 限额 |
| 各服务用本地时区写日志 | 聚合检索时间线错位 | 统一 ISO8601 UTC |


## 列一份资源清单并复现 EMFILE

「容器里出现 EMFILE 最可能关联？」的正确答案是「文件描述符 ulimit 与连接数」：每个 socket 与文件都占一个 fd。

把资源清单做实：按峰值连接数估算 ulimit -n、连接池大小与线程数，留出余量；用 lsof -p 与 cgroup 文件对照实际用量。估算比出事后调参省事得多。

「进程突然消失且无异常日志，优先查？」的正确答案是「平台 OOM Killer / cgroup 事件」：被内核杀掉时应用没有机会写日志。

关于「示例中 `availableParallelism()` 相比 `os.cpus()`.length 更能反映？」，先自己给出判断再往下看：它会考虑 cgroup 与 CPU 亲和性限制。

「基础：做资源清单」要验证的是：列出你的服务需要的 fd 数、V8 堆、堆外 Buffer 与 CPU 配额，并给出配置建议。动手时把 「按峰值连接估算」、「留余量」 作为观察点。估算比出事后调参更省事。

「进阶：复现 EMFILE」要验证的是：在受控环境里调低 ulimit 并打开大量文件，观察错误码与日志，再验证连接池上限能防住它。动手时把 「别在主力机器做」、「记录错误传播路径」 作为观察点。能复现并识别错误码，排障时间会大幅缩短。

动手验证时，「进阶：复现 EMFILE」对应的是：在受控环境里调低 ulimit 并打开大量文件，观察错误码与日志，再验证连接池上限能防住它。

**在本机复现这一讲**



```bash

node examples/lessons/109-linux-runtime.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/109-linux-runtime.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<Exercise title='基础：做资源清单' task='列出你的服务需要的 fd 数、V8 堆、堆外 Buffer 与 CPU 配额，并给出配置建议。' :hints='["按峰值连接估算","留余量"]' solution='// 峰值连接 5000 -&gt; ulimit -n 至少 10000' explain='估算比出事后调参更省事。' />

<Exercise title='进阶：复现 EMFILE' task='在受控环境里调低 ulimit 并打开大量文件，观察错误码与日志，再验证连接池上限能防住它。' :hints='["别在主力机器做","记录错误传播路径"]' solution='for (...) await fs.promises.open(file)' explain='能复现并识别错误码，排障时间会大幅缩短。' />

<Predict no='109-1' q='示例中 availableParallelism() 相比 os.cpus().length 更能反映？' :options='["CPU 主频","当前进程实际可用的并行度","内存大小","磁盘 IO"]' answer='1' output='当前进程实际可用的并行度' explain='它会考虑 cgroup 与 CPU 亲和性限制。' />

<FillBlank no='109-2' tpl='ulimit -___  # 查看单进程可打开的文件描述符数' :answers='["n"]' hint='进程级 fd 上限。' explain='高并发服务要把它与连接池、监听套接字数量一起规划。' />

<Quiz no='109-3' q='容器里出现 EMFILE 最可能关联？' :options='["V8 堆上限","磁盘容量","文件描述符 ulimit 与连接数","DNS"]' answer='2' explain='每个 socket 与文件都占一个 fd。' />

<Quiz no='109-4' q='进程突然消失且无异常日志，优先查？' :options='["未捕获异常","npm 版本","代码语法","平台 OOM Killer / cgroup 事件"]' answer='3' explain='被内核杀掉时应用没有机会写日志。' />


## 别把宿主机总资源当容器可用资源

「把宿主机核数当容器可用核数」的根因：线程池与并发度配错。读 cgroup 配额或 availableParallelism。

时区与 NTP 也属资源边界：各服务时区不统一会让日志时间线错位，聚合检索窗口查不到结果。统一 ISO8601 UTC 并校时，是可观测体系的基础前提。

本讲的核心结论：Node 资源边界分三层：V8 堆、进程 ulimit、cgroup 配额；容器里看 cgroup 而不是宿主机总资源；EMFILE 对应 fd 上限，进程突然消失先查 OOM Killer；统一 UTC 时间，避免日志时间线错位。

收束时把这一讲与第 47 讲堆外内存、第 116 讲 requests/limits 连起来：应用看到的是 cgroup，不是宿主机。

把时区连起来：统一 ISO8601 UTC 并校时，否则日志时间线错位会让检索窗口查不到结果。

<KnowledgeCard title='第 109 讲 · 一页纸速记' :points='["Node 资源边界分三层：V8 堆、进程 ulimit、cgroup 配额","容器里看 cgroup 而不是宿主机总资源","EMFILE 对应 fd 上限，进程突然消失先查 OOM Killer","统一 UTC 时间，避免日志时间线错位"]' :pitfalls='["把宿主机核数当容器可用核数","只看 V8 堆判断内存","各服务用本地时区写日志"]' summary='系统边界清楚了，下一讲把 Nginx 放在应用前面。' />


<CheckList id='LESSON-109' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「Node 资源边界分三层：V8 堆、进程 ulimit、cgroup 配额」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/109-linux-runtime.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：做资源清单」：列出你的服务需要的 fd 数、V8 堆、堆外 Buffer 与 CPU 配额，并给出配置建议。","遇到「把宿主机核数当容器可用核数」时，能说出原因并给出修正：读 cgroup 配额或 availableParallelism"]' />

---

配套示例：`examples/lessons/109-linux-runtime.mjs`，运行 `node examples/lessons/109-linux-runtime.mjs` 即可复现本讲主示例。

[上一讲](/observability/capstone) · [返回课程总目录](/guide/curriculum) · [下一讲](/deploy/nginx)
