---
title: 第 115 讲 Docker 多阶段构建与镜像瘦身
description: 能写出层数少、非 root、含锁文件的镜像；部署、高可用与云原生 · 基础 · 约 50 分钟
---

# 第 115 讲 · Docker 多阶段构建与镜像瘦身

容器把「在我机器上能跑」变成可复现的交付物。多阶段构建、层数、非 root 与锁文件，决定了镜像是否小、是否安全、是否可复现。这一讲给出一份能直接用的 Dockerfile 思路。

<StageHeader stage='部署、高可用与云原生' level='基础' time='50 分钟' goal='能写出层数少、非 root、含锁文件的镜像' prereq='第 062 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/115-docker.mjs`，在仓库根目录执行 `node examples/lessons/115-docker.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。
- **进阶练习**：本讲有练习会用到 docker 等外部服务或框架；主示例仍然零依赖可跑。没有环境时先跳过进阶练习，按讲义思路用内置模块做等价推演，不必为了这一讲去搭一套集群。


## 镜像层顺序决定缓存命中率

为什么把 node_modules 整个 COPY 进镜像会很糟？为什么多阶段构建能显著减小体积？为什么 npm ci 必须和锁文件一起复制？

镜像层是有序只读快照，任一层变化会让它之后的层全部失效。把变动少的层（基础镜像、锁文件、依赖安装）放前面，源码放后面，能显著提高构建缓存命中率；COPY package*.json 与 RUN npm ci 的顺序就是为此。

「镜像要点」按「项」划分：多阶段 对应 builder 构建、runtime 只带产物；层缓存 对应 先 COPY 锁文件再装依赖；npm ci --omit=dev 对应 只装生产依赖。后面几项同样落在这套划分里：USER node 对应 非 root 运行。最后一列「收益」依次是 体积小、攻击面小；源码改动不触发重装；减少体积与漏洞面；限制被攻破后权限。

镜像层是有序只读快照，任一层变化会让其后的层全部失效。把锁文件与依赖安装放在源码之前，能利用缓存；runtime 阶段只复制产物并用 npm ci --omit=dev 装生产依赖。

镜像层是有序的只读快照：任一层变化会让其后的所有层失效。把锁文件与依赖安装放在源码之前，能把高频的源码改动与低频的依赖安装解耦。runtime 阶段重新 npm ci --omit=dev，则避免把编译工具链带进生产镜像。

**解析一份多阶段 Dockerfile**

```js
const dockerfile = `# ---------- builder ----------
FROM node:20.18.0-alpine AS builder
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY tsconfig.json ./
COPY src ./src
RUN npm run build

# ---------- runtime ----------
FROM node:20.18.0-alpine AS runtime
WORKDIR /app
ENV NODE_ENV=production
COPY package.json package-lock.json ./
RUN npm ci --omit=dev && npm cache clean --force
COPY --from=builder /app/dist ./dist
USER node
EXPOSE 3000
CMD ["node", "dist/index.js"]`
const lines = dockerfile.split('\n')
console.log('构建阶段数:', (dockerfile.match(/^FROM /gm) || []).length)
console.log('关键指令:')
for (const l of lines.filter(x => /^(FROM|RUN npm|COPY|USER|CMD)/.test(x))) console.log(' ', l)
console.log('.dockerignore 至少要排除 node_modules .git dist 日志与本地 .env')
```

<OutputBox title='解析一份多阶段 Dockerfile · 运行结果' output='构建阶段数: 2\n关键指令:\n  FROM node:20.18.0-alpine AS builder\n  COPY package.json package-lock.json ./\n  RUN npm ci\n  COPY tsconfig.json ./\n  COPY src ./src\n  RUN npm run build\n  FROM node:20.18.0-alpine AS runtime\n  COPY package.json package-lock.json ./\n  RUN npm ci --omit=dev &amp;&amp; npm cache clean --force\n  COPY --from=builder /app/dist ./dist\n  USER node\n  CMD [&quot;node&quot;, &quot;dist/index.js&quot;]\n.dockerignore 至少要排除 node_modules .git dist 日志与本地 .env' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />

**镜像要点**

| 项 | 做法 | 收益 |
| --- | --- | --- |
| 多阶段 | builder 构建、runtime 只带产物 | 体积小、攻击面小 |
| 层缓存 | 先 COPY 锁文件再装依赖 | 源码改动不触发重装 |
| npm ci --omit=dev | 只装生产依赖 | 减少体积与漏洞面 |
| USER node | 非 root 运行 | 限制被攻破后权限 |


### 先 COPY 锁文件再装依赖

**多阶段与层缓存**

builder 阶段装全部依赖并构建产物；runtime 阶段只复制 dist、`package.json` 与生产依赖，用 npm ci --omit=dev。把变动少的层（锁文件、依赖安装）放在前面，利用构建缓存；.dockerignore 排除 node_modules、.git、日志与本地产物。


### 可复现与安全


基础镜像固定到具体版本（别用 latest），固定平台与 Node 版本；用非 root 用户运行、只读根文件系统、只暴露必要端口；构建产物与运行时镜像都带版本标签，便于回滚与审计。

容器把「在我机器上能跑」变成可复现的交付物。多阶段构建、层数、非 root 与锁文件，决定镜像是否小、安全、可复现。

.dockerignore 排除 node_modules、.git、dist 与本地 .env（漏掉会把密钥打进镜像层）。基础镜像固定到具体版本，非 root 运行、只读根、只暴露必要端口。


## .dockerignore 漏掉 .env 的后果

.dockerignore 要排除 node_modules、.git、dist 与本地 .env——漏掉 .env 会把密钥打进镜像层，即使后面删文件也仍留在历史层里。构建参数不要通过 ARG 传密钥，用 secret mount 或运行时注入。

填空处要补的是 `omit`。跳过 devDependencies。它同时减小镜像体积与潜在漏洞面。

多阶段构建把 builder 与 runtime 分开：builder 装全部依赖并构建，runtime 只复制 dist、`package.json` 与锁文件，再 npm ci --omit=dev 装生产依赖。这样镜像不含编译工具链与开发依赖，体积与漏洞面同时下降。

「基础：补 .dockerignore」要验证的是：写一份 .dockerignore，并说明每一项排除了什么、为什么会影响缓存或安全。动手时把 「排除 .env」、「排除本地 node_modules」 作为观察点。漏掉 .env 会直接把本地密钥打进镜像层。


## 固定基础镜像版本与非 root

「基础镜像用 latest」的根因：构建随时间漂移，无法复现。固定到具体 Node 版本与 digest。

基础镜像固定到具体版本甚至 digest，别用 latest；用非 root 用户、只读根文件系统、只暴露必要端口，并用 HEALTHCHECK 与 USER 把安全约束写进镜像，而不是部署时的口头约定。

「runtime 里保留全部 devDependencies」的根因：镜像变大、漏洞面变广。--omit=dev 安装生产依赖。

「把本地 node_modules COPY 进去」的根因：平台差异与体积膨胀。用 .dockerignore 排除并在镜像内安装。

本讲的核心结论：多阶段构建：builder 编译、runtime 只带产物与生产依赖；层顺序决定缓存命中率，先锁文件后源码；固定基础镜像版本、非 root、只读根、最小端口；.dockerignore 排除 node_modules/.git/.env，避免密钥进镜像。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 基础镜像用 latest | 构建随时间漂移，无法复现 | 固定到具体 Node 版本与 digest |
| 把本地 node_modules COPY 进去 | 平台差异与体积膨胀 | 用 .dockerignore 排除并在镜像内安装 |
| runtime 里保留全部 devDependencies | 镜像变大、漏洞面变广 | --omit=dev 安装生产依赖 |


## 对比单阶段与多阶段镜像体积

验证镜像可复现：两次构建比较 digest，多阶段与单阶段比较层数与体积，docker run 后用 ps 看 uid、用 curl -I 看响应头。三项分别覆盖构建、体积与运行时权限。

「多阶段构建最直接的收益是？」的正确答案是「运行镜像不含编译工具链与开发依赖」：体积与攻击面同时下降。

关于「示例中 runtime 阶段安装依赖用了？」，先自己给出判断再往下看：严格按锁文件只装生产依赖。

「进阶：对比镜像体积」要验证的是：分别构建单阶段与多阶段镜像，记录层数、体积与启动时间。动手时把 「用 docker image ls」、「固定同一基础镜像」 作为观察点。数字比原则更有说服力。

验证 digest：两次构建比较镜像差异，多阶段与单阶段比较层数与体积。

动手验证时，「基础：补 .dockerignore」对应的是：写一份 .dockerignore，并说明每一项排除了什么、为什么会影响缓存或安全。

**在本机复现这一讲**



```bash

node examples/lessons/115-docker.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/115-docker.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<CheckList id='L115' title='第 115 讲 · 落地自检' :items='["验证「基础镜像用 latest」不会复现：固定到具体 Node 版本与 digest","验证「把本地 node_modules COPY 进去」不会复现：用 .dockerignore 排除并在镜像内安装","完成练习「基础：补 .dockerignore」"]' />

<StepBox title='Docker 多阶段构建与镜像瘦身 · 排查顺序' :steps='[{"title":"排查：基础镜像用 latest","body":"根因：构建随时间漂移，无法复现。修正：固定到具体 Node 版本与 digest。"},{"title":"排查：把本地 node_modules COPY 进去","body":"根因：平台差异与体积膨胀。修正：用 .dockerignore 排除并在镜像内安装。"},{"title":"排查：runtime 里保留全部 devDependencies","body":"根因：镜像变大、漏洞面变广。修正：--omit=dev 安装生产依赖。"}]' startLabel='从第一步开始' />

<Exercise title='基础：补 .dockerignore' task='写一份 .dockerignore，并说明每一项排除了什么、为什么会影响缓存或安全。' :hints='["排除 .env","排除本地 node_modules"]' solution='node_modules\n.git\n.env\ndist\ncoverage' explain='漏掉 .env 会直接把本地密钥打进镜像层。' />

<Exercise title='进阶：对比镜像体积' task='分别构建单阶段与多阶段镜像，记录层数、体积与启动时间。' :hints='["用 docker image ls","固定同一基础镜像"]' solution='docker build -t app:one . &amp;&amp; docker build -t app:multi .' explain='数字比原则更有说服力。' />

<Predict no='115-1' q='示例中 runtime 阶段安装依赖用了？' :options='["npm install","不安装","yarn","npm ci --omit=dev"]' answer='3' output='npm ci --omit=dev' explain='严格按锁文件只装生产依赖。' />

<FillBlank no='115-2' tpl='RUN npm ci --___=dev  # 运行镜像只装生产依赖' :answers='["omit"]' hint='跳过 devDependencies。' explain='它同时减小镜像体积与潜在漏洞面。' />

<Quiz no='115-3' q='多阶段构建最直接的收益是？' :options='["运行镜像不含编译工具链与开发依赖","构建更快","自动扩容","免写 Dockerfile"]' answer='0' explain='体积与攻击面同时下降。' />

<Quiz no='115-4' q='为什么先 COPY package-lock.json 再 RUN npm ci？' :options='["顺序无所谓","利用层缓存，源码改动不触发依赖重装","npm 要求","减小锁文件"]' answer='1' explain='层缓存按层失效，顺序决定命中率。' />


## 可复现交付物不依赖「我机器上有」

「为什么先 COPY package-lock.json 再 RUN npm ci？」的正确答案是「利用层缓存，源码改动不触发依赖重装」：层缓存按层失效，顺序决定命中率。

把缓存层顺序连起来：COPY package*.json → npm ci → COPY src → build，任一层变动会让其后失效。

收束时把这一讲与第 99 讲加固、第 117 讲制品 digest 连起来：镜像是部署链路里唯一被各环境复用的产物。

把 secret 与镜像层连起来：ARG 传密钥会留在历史层，用 secret mount 或运行时注入。

动手验证时，「进阶：对比镜像体积」对应的是：分别构建单阶段与多阶段镜像，记录层数、体积与启动时间。

<KnowledgeCard title='第 115 讲 · 一页纸速记' :points='["多阶段构建：builder 编译、runtime 只带产物与生产依赖","层顺序决定缓存命中率，先锁文件后源码","固定基础镜像版本、非 root、只读根、最小端口",".dockerignore 排除 node_modules/.git/.env，避免密钥进镜像"]' :pitfalls='["基础镜像用 latest","把本地 node_modules COPY 进去","runtime 里保留全部 devDependencies"]' summary='镜像固化了，下一讲把多个副本编排起来。' />


<CheckList id='LESSON-115' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「多阶段构建：builder 编译、runtime 只带产物与生产依赖」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/115-docker.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：补 .dockerignore」：写一份 .dockerignore，并说明每一项排除了什么、为什么会影响缓存或安全。","遇到「基础镜像用 latest」时，能说出原因并给出修正：固定到具体 Node 版本与 digest"]' />

---

配套示例：`examples/lessons/115-docker.mjs`，运行 `node examples/lessons/115-docker.mjs` 即可复现本讲主示例。

[上一讲](/deploy/release-strategy) · [返回课程总目录](/guide/curriculum) · [下一讲](/deploy/k8s)
