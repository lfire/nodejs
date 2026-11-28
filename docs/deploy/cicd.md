---
title: 第 117 讲 CI/CD、GitOps 与可复现构建
description: 能把构建、测试、发布串成可审计流水线；部署、高可用与云原生 · 进阶 · 约 50 分钟
---

# 第 117 讲 · CI/CD、GitOps 与可复现构建

CI/CD 的目标不是「自动跑命令」，而是让每一次上线都可复现、可审计、可回滚。这一讲把构建、测试、镜像、部署与 GitOps 串成一条流水线，并说明凭据与制品管理为什么是安全边界。

<StageHeader stage='部署、高可用与云原生' level='进阶' time='50 分钟' goal='能把构建、测试、发布串成可审计流水线' prereq='第 070 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/117-cicd.mjs`，在仓库根目录执行 `node examples/lessons/117-cicd.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。
- **进阶练习**：本讲有练习会用到 docker 等外部服务或框架；主示例仍然零依赖可跑。没有环境时先跳过进阶练习，按讲义思路用内置模块做等价推演，不必为了这一讲去搭一套集群。


## CI/CD 的目标是每次上线可复现可回滚

CI/CD 的目标不是自动跑命令，而是让每次上线可复现、可审计、可回滚。

「流水线阶段」按「阶段」划分：check 对应 测试与静态检查结果；build 对应 dist + 镜像；预发验证 对应 冒烟/契约测试结果。后面几项同样落在这套划分里：灰度生产 对应 带版本标签的指标；GitOps 同步 对应 期望状态 diff。最后一列「门禁」依次是 任一失败即停；可复现、带 SHA；通过后才能进生产；回滚阈值。

填空处要补的是 `sha`。用提交哈希作为镜像标签的一部分。它把制品与具体代码版本绑定，回滚目标明确。

**生成一份可审计的发布元数据**

```js
import { createHash } from 'node:crypto'

const meta = {
  service: 'node-api',
  sha: 'a1b2c3d4e5f6',
  version: '1.8.0',
  builtAt: new Date().toISOString(),
  checks: ['lint', 'typecheck', 'test', 'build'],
}
const digest = createHash('sha256').update(JSON.stringify(meta)).digest('hex').slice(0, 12)
console.log('镜像 tag:', `${meta.service}:${meta.sha.slice(0, 8)}-${digest}`)
console.log('构建检查项:', meta.checks.join(' -> '))
console.log('发布记录:', JSON.stringify({ ...meta, imageDigest: digest, env: 'production', approver: 'release-bot' }))
console.log('原则: 一次构建多环境复用、制品带 SHA、期望状态入仓、凭据短期化')
```

<OutputBox title='生成一份可审计的发布元数据 · 运行结果' output='镜像 tag: node-api:a1b2c3d4-&lt;构建标识&gt;\n构建检查项: lint -&gt; typecheck -&gt; test -&gt; build\n发布记录: {&quot;service&quot;:&quot;node-api&quot;,&quot;sha&quot;:&quot;a1b2c3d4e5f6&quot;,&quot;version&quot;:&quot;1.8.0&quot;,&quot;builtAt&quot;:&quot;...&quot;,&quot;checks&quot;:[...],&quot;imageDigest&quot;:&quot;...&quot;,&quot;env&quot;:&quot;production&quot;,&quot;approver&quot;:&quot;release-bot&quot;}\n原则: 一次构建多环境复用、制品带 SHA、期望状态入仓、凭据短期化' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## check 到灰度的六个阶段

流水线的六个阶段是 check → build → 生成 SBOM 与签名 → 打镜像 tag → 预发冒烟 → 灰度生产。制品只构建一次，各环境复用同一个 digest；任何环境重新构建都会引入新的不确定性。

**流水线阶段**

check（lint/typecheck/test）→ build → 生成 SBOM 与签名 → 构建镜像并用 commit SHA 打 tag → 推到仓库 → 部署到预发 → 冒烟/契约测试 → 灰度生产。每一步失败即停，制品只构建一次并在各环境复用同一个 digest。

GitOps 把期望状态写进版本库，由控制器拉取并对齐，生产变更因此都有 commit 可追溯。谁在什么时间把哪个镜像推到生产，应该能直接用 git log 回答，而不是翻聊天记录。

「镜像用 latest tag」的根因：回滚时不知道回到哪个版本。用 SHA/版本打不可变 tag。

动手验证时，「基础：写流水线配置」对应的是：用 YAML 写出 check → build → image → staging → smoke → canary 六步，标出每步失败条件。

**流水线阶段**

| 阶段 | 产物 | 门禁 |
| --- | --- | --- |
| check | 测试与静态检查结果 | 任一失败即停 |
| build | dist + 镜像 | 可复现、带 SHA |
| 预发验证 | 冒烟/契约测试结果 | 通过后才能进生产 |
| 灰度生产 | 带版本标签的指标 | 回滚阈值 |
| GitOps 同步 | 期望状态 diff | 变更可追溯 |


## 制品只构建一次，按 digest 复用

流水线 check → build → 生成 SBOM 与签名 → 镜像用 commit SHA 打 tag → 推仓库 → 预发冒烟 → 灰度生产。制品只构建一次，各环境复用同一 digest。

可复现构建的关键是「同一个制品、同一个 digest」贯穿所有环境；任何环境重新构建一次，都引入了新的不确定性。可审计则靠把期望状态与变更记录放进版本库：谁在什么时间把哪个镜像推到生产，必须能直接从 commit 里读出来。

「「一次构建、多环境复用」主要防的是？」的正确答案是「各环境重新构建引入差异」：同一个 digest 才能保证预发验证的就是上线的那份。

把制品与 digest 连起来：各环境复用同一个 digest，任何环境重新构建都会引入不确定性。

动手验证时，「进阶：设计回滚记录」对应的是：定义发布记录字段（SHA、digest、approver、阈值、回滚目标），并写出一次回滚的完整记录。


### tag 用 SHA 不用 latest

**GitOps 与凭据**

期望状态写在仓库里，由控制器拉取并对齐，生产变更因此都有 commit 可追溯。CI 用短期 OIDC 凭据，不存长期 PAT；部署权限按环境分离，生产发布保留审批点；部署记录关联 release、SHA 与回滚目标。


## GitOps 让生产变更都有 commit

「GitOps 让生产变更可追溯，是因为？」的正确答案是「期望状态在版本库里，变更都有 commit」：审计问题可以靠 git log 直接回答。

发布记录要关联 release、commit SHA、镜像 digest 与回滚目标；tag 用 SHA 而不是 latest。回滚动作应该是「切回上一个 digest」这样确定的操作，而不是临时重新构建。

关于「示例中镜像 tag 不包含？」，先自己给出判断再往下看：可审计的 tag 用 SHA 与摘要，避免浮动引用。

本讲的核心结论：流水线 check → build → 镜像 → 预发 → 灰度，失败即停；同一制品同一 digest 贯穿环境，tag 用 SHA 不用 latest；GitOps 让生产变更都有 commit 可追溯；CI 用短期 OIDC 凭据，生产发布保留审批点。

关于「流水线阶段」：check（lint/typecheck/test）→ build → 生成 SBOM 与签名 → 构建镜像并用 commit SHA 打 tag → 推到仓库 → 部署到预发 → 冒烟/契约测试 → 灰度生产。


## 短期 OIDC 凭据与环境隔离

凭据用短期 OIDC 令牌而非长期 PAT，权限按仓库与环境分离，生产发布保留审批点。构建缓存与制品仓库也要纳入权限模型，否则供应链的最后一环仍然敞开。

「生产长期密钥放 CI 变量」的根因：泄漏影响面大。短期 OIDC 凭据 + 环境隔离。

「CI 用 npm install」的根因：锁文件被更新，构建漂移。统一 npm ci。

把凭据与权限连起来：短期 OIDC、按环境分离、生产审批点；构建缓存与制品仓库也要纳入权限模型。

关于「GitOps 与凭据」：期望状态写在仓库里，由控制器拉取并对齐，生产变更因此都有 commit 可追溯。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| CI 用 npm install | 锁文件被更新，构建漂移 | 统一 npm ci |
| 镜像用 latest tag | 回滚时不知道回到哪个版本 | 用 SHA/版本打不可变 tag |
| 生产长期密钥放 CI 变量 | 泄漏影响面大 | 短期 OIDC 凭据 + 环境隔离 |


## 写流水线配置与回滚记录

「基础：写流水线配置」要验证的是：用 YAML 写出 check → build → image → staging → smoke → canary 六步，标出每步失败条件。动手时把 「失败即停」、「产物传递用 digest」 作为观察点。把门禁写进配置，而不是靠值班同学记流程。

「进阶：设计回滚记录」要验证的是：定义发布记录字段（SHA、digest、approver、阈值、回滚目标），并写出一次回滚的完整记录。动手时把 「关联指标快照」、「记录回滚原因」 作为观察点。能复盘，才算真的可回滚。

验证可追溯：用 git log 回答「谁把哪个镜像推到生产」，并检查发布记录里的回滚目标。

把流水线和发布策略连起来：金丝雀的流量比例、回滚阈值与指标标签都写在期望状态里，控制器按指标自动推进或回滚。可复现、可审计、可回滚三者齐备，自动化发布才值得信任。

**在本机复现这一讲**



```bash

node examples/lessons/117-cicd.mjs

```



这份示例只用 Node 20+ 内置模块，不需要安装依赖或新建项目。`examples/lessons/117-cicd.mjs` 里的输入规模、超时、阈值等常量都可以直接改，改完再跑一次，就能看到讲义中边界条件对应的输出变化。

<CheckList id='L117' title='第 117 讲 · 落地自检' :items='["验证「CI 用 npm install」不会复现：统一 npm ci","验证「镜像用 latest tag」不会复现：用 SHA/版本打不可变 tag","完成练习「基础：写流水线配置」"]' />

<StepBox title='CI/CD、GitOps 与可复现构建 · 排查顺序' :steps='[{"title":"排查：CI 用 npm install","body":"根因：锁文件被更新，构建漂移。修正：统一 npm ci。"},{"title":"排查：镜像用 latest tag","body":"根因：回滚时不知道回到哪个版本。修正：用 SHA/版本打不可变 tag。"},{"title":"排查：生产长期密钥放 CI 变量","body":"根因：泄漏影响面大。修正：短期 OIDC 凭据 + 环境隔离。"}]' startLabel='从第一步开始' />

<Exercise title='基础：写流水线配置' task='用 YAML 写出 check → build → image → staging → smoke → canary 六步，标出每步失败条件。' :hints='["失败即停","产物传递用 digest"]' solution='- run: npm run check\n- run: docker build -t app:${{ github.sha }} .' explain='把门禁写进配置，而不是靠值班同学记流程。' />

<Exercise title='进阶：设计回滚记录' task='定义发布记录字段（SHA、digest、approver、阈值、回滚目标），并写出一次回滚的完整记录。' :hints='["关联指标快照","记录回滚原因"]' solution='{ sha, digest, rollbackTo, reason: &#39;5xx&gt;1%&#39; }' explain='能复盘，才算真的可回滚。' />

<Predict no='117-1' q='示例中镜像 tag 不包含？' :options='["服务名","latest","内容摘要","commit SHA 前缀"]' answer='1' output='latest' explain='可审计的 tag 用 SHA 与摘要，避免浮动引用。' />

<FillBlank no='117-2' tpl='image: registry/node-api:${{ github.___ }}  # 不可变 tag' :answers='["sha"]' hint='用提交哈希作为镜像标签的一部分。' explain='它把制品与具体代码版本绑定，回滚目标明确。' />

<Quiz no='117-3' q='「一次构建、多环境复用」主要防的是？' :options='["构建慢","磁盘占用","各环境重新构建引入差异","测试用例不足"]' answer='2' explain='同一个 digest 才能保证预发验证的就是上线的那份。' />

<Quiz no='117-4' q='GitOps 让生产变更可追溯，是因为？' :options='["用了 YAML","禁止人工操作","自动合并 PR","期望状态在版本库里，变更都有 commit"]' answer='3' explain='审计问题可以靠 git log 直接回答。' />


## 谁改了生产，必须一句话答得出来

为什么 CI 里不能用 npm install？为什么镜像 tag 不能用 latest？为什么「谁改了生产」这个问题必须能一句话答出来？

生产变更写在版本库里由控制器对齐，谁改了生产能一句话答出来。CI 用短期 OIDC 凭据、权限按环境分离、生产发布保留审批点；记录关联 release、SHA 与回滚目标。

收束时把这一讲与第 21 讲锁文件、第 114 讲灰度、第 118 讲拓扑连起来：流水线是三者的执行载体。

<KnowledgeCard title='第 117 讲 · 一页纸速记' :points='["流水线 check → build → 镜像 → 预发 → 灰度，失败即停","同一制品同一 digest 贯穿环境，tag 用 SHA 不用 latest","GitOps 让生产变更都有 commit 可追溯","CI 用短期 OIDC 凭据，生产发布保留审批点"]' :pitfalls='["CI 用 npm install","镜像用 latest tag","生产长期密钥放 CI 变量"]' summary='流水线齐了，L12 用一张千万级流量拓扑收束。' />


<CheckList id='LESSON-117' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「流水线 check → build → 镜像 → 预发 → 灰度，失败即停」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/117-cicd.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：写流水线配置」：用 YAML 写出 check → build → image → staging → smoke → canary 六步，标出每步失败条件。","遇到「CI 用 npm install」时，能说出原因并给出修正：统一 npm ci"]' />

---

配套示例：`examples/lessons/117-cicd.mjs`，运行 `node examples/lessons/117-cicd.mjs` 即可复现本讲主示例。

[上一讲](/deploy/k8s) · [返回课程总目录](/guide/curriculum) · [下一讲](/deploy/capstone)
