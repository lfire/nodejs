---
title: 第 024 讲 fs 模块：文件句柄、原子写与监听
description: 能写出崩溃安全的文件写入与可靠的变更监听；运行时、模块与包 · 基础 · 约 50 分钟
---

# 第 024 讲 · fs 模块：文件句柄、原子写与监听

文件写入最怕的不是写不进去，而是写了一半进程崩了，留下一个内容不完整的文件。这一讲把 fs 的同步/异步形态、文件句柄、临时文件 + rename 的原子写、以及监听的可靠性问题一次讲清。

<StageHeader stage='运行时、模块与包' level='基础' time='50 分钟' goal='能写出崩溃安全的文件写入与可靠的变更监听' prereq='第 023 讲' />

**动手前先看这里**

- **示例**：`examples/lessons/024-fs.mjs`，在仓库根目录执行 `node examples/lessons/024-fs.mjs` 就能跑起来；只用 Node 内置模块，不需要先建项目或安装依赖。
- **陌生名词**：这一讲会先遇到 事件循环、背压、句柄、unref；它们会在 L3、L4 展开，这里按字面理解即可，不必停下来查资料。
- **怎么练**：先跑一遍示例，从上到下看清定义了哪些函数、最后按什么顺序调用；再只改一处输入或时序，对照讲义里的边界条件判断输出是否符合预期。
- **时间怎么分配**：这一讲标注约 50 分钟，建议 15 分钟读讲义、25 分钟跑与改示例、10 分钟做练习和自检；只读不练达不到通关标准。
- **看结果**：讲义里展示的运行结果只示意格式；带「约」「随机器」「<…>」的是说明或占位，版本、进程号、内存、耗时这类数值以你自己机器上跑出来的为准。


## 写一半崩了，留下半个 JSON

文件写入最怕的不是写不进去，而是写了一半进程崩了，留下一个不完整的 JSON。原子写解决的正是这件事：先写同目录临时文件、sync 落盘、再 rename 覆盖，读者只会看到旧版或新版。

为什么直接 writeFile 覆盖配置在崩溃时会留下半个 JSON？为什么 `fs.watch` 在编辑器保存时会触发两次甚至不触发？为什么服务里要显式 close 句柄？

原子写的完整顺序是写同目录临时文件、`handle.sync()` 刷盘、fsync 目录（严格场景）、rename 覆盖。同目录保证 rename 在同一文件系统内是原子操作；跨挂载点会退化成复制加删除，原子性消失。失败路径要 unlink 临时文件，否则目录会积累垃圾。

`fs.watch` 依赖平台事件：macOS 用 FSEvents、Linux 用 inotify、Windows 用 ReadDirectoryChangesW，事件可能重复、合并或丢失。编辑器保存常先写临时文件再 rename，一次保存会触发多次事件。生产里用「监听 + 去抖 + 重新读取内容校验」，而不是直接信任事件流。

填空处要补的是 `rename`。同目录重命名是原子操作。读者要么看到旧文件要么看到新文件，不存在中间态。

**一次原子写入与句柄清理**

```js
import { open, rename, unlink, readFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join, dirname } from 'node:path'

const target = join(tmpdir(), 'nodejs-tutorial-config.json')
const tmp = target + '.tmp'
let handle
try {
  handle = await open(tmp, 'w')
  await handle.writeFile(JSON.stringify({ version: 2, enabled: true }, null, 2))
  await handle.sync()
} finally {
  await handle?.close()
}
await rename(tmp, target)
console.log('读取结果:', await readFile(target, 'utf8'))
await unlink(target)

// 监听要在退出前关闭，否则句柄会阻止进程自然退出
console.log('目录:', dirname(target))
```

<OutputBox title='一次原子写入与句柄清理 · 运行结果' output='读取结果: {\n  &quot;version&quot;: 2,\n  &quot;enabled&quot;: true\n}\n目录: /var/folders/.../T（或系统临时目录）' note='框内是示意输出：带「约」「随机器」「&lt;…&gt;」或省略号的是说明与占位，不是程序真会打印的内容；若示例里提示要发信号或发请求，需按提示触发后才看得到后续行。版本、进程号、耗时等数值一律以你本机执行结果为准。' guess='true' />


## 同步、回调、流三种 API 形态

fs 的三种形态按阻塞性区分：*Sync 直接在主线程执行，只适合启动期读小配置；回调与 Promise API 提交 libuv 线程池，适合运行时；createReadStream 走流，适合大文件。FileHandle 是 `fs.promises.open` 返回的显式句柄，必须用 finally close，否则进程不退出。

「两种写入策略」不是两种可以互换的写法：直接覆盖这一侧，简单，但写入中途崩溃会留下不完整文件；临时文件 + rename这一侧，同目录 rename 是原子操作，读者只会看到旧版或新版。

同步 fs API 阻塞主线程，只适合启动期读小配置；Promise API 走线程池，流适合大文件。FileHandle 提供显式生命周期。rename 的原子性由文件系统保证，但要求同一挂载点，跨分区会退化成拷贝加删除；fsync 确保数据不在页缓存里停留。

「fs API 选型」按「形态」划分：*Sync 对应 启动期读小配置；promises / callback 对应 运行中读写；createReadStream 对应 大文件。后面几项同样落在这套划分里：`fs.watch` 对应 变更通知。最后一列「风险」依次是 运行时会阻塞事件循环；线程池排队；需处理背压与错误事件；事件可能重复或丢失。

先把「FileHandle」的范围划清楚：`fs.promises` 里代表一个已打开文件的对象，提供读写与 close，生命周期需要显式管理。后面凡是用到这个词的判断，都以此处定义为准。

动手验证时，「基础：实现 writeJsonAtomic」对应的是：把示例封装成函数，覆盖写入失败时清理临时文件的分支。

**fs API 选型**

| 形态 | 适用 | 风险 |
| --- | --- | --- |
| *Sync | 启动期读小配置 | 运行时会阻塞事件循环 |
| promises / callback | 运行中读写 | 线程池排队 |
| createReadStream | 大文件 | 需处理背压与错误事件 |
| `fs.watch` | 变更通知 | 事件可能重复或丢失 |


### FileHandle 的显式生命周期


同步 API 会阻塞主线程，只适合启动阶段的小配置读取；回调/Promise API 走线程池，适合运行时；createReadStream 走流，适合大文件。FileHandle 提供显式生命周期，配合 finally 能保证 close。


### 为什么 rename 要求同目录

**原子写与监听**

写到同目录的临时文件、fsync、再 rename 覆盖，是崩溃安全的常见做法（同目录保证 rename 原子）。`fs.watch` 依赖平台事件，可能重复、丢失或合并；生产里通常用「监听 + 去抖 + 重新读取校验」而不是直接信任事件。

<CodeTabs title='两种写入策略' :tabs='[{"label":"直接覆盖","code":"await fs.writeFile(path, data)","note":"简单，但写入中途崩溃会留下不完整文件。"},{"label":"临时文件 + rename","code":"await fs.writeFile(tmp, data)\nawait fs.rename(tmp, path)","note":"同目录 rename 是原子操作，读者只会看到旧版或新版。"}]' />


## 原子写 = 临时文件 + sync + rename

rename 的原子性由文件系统保证，但前提是临时文件与目标在同一目录、同一挂载点；跨分区会退化成拷贝+删除。fsync 则确保数据真正落盘而不是只停在页缓存，对配置与状态文件很重要。

把原子写封装成 writeJsonAtomic 时应覆盖四条：临时文件命名唯一（避免并发互相覆盖）、finally 关句柄、catch 清理临时文件、rename 成功后再返回。再写一个崩溃注入测试（在 sync 后、rename 前杀进程），验证目标文件要么旧要么新，不会出现半截 JSON。

关于「await `handle.sync()` 的作用是？」，先自己给出判断再往下看：它降低断电/崩溃时丢失已写入数据的概率。

本讲的核心结论：同步 fs 只用于启动期，运行时用 Promise API 或流；原子写 = 同目录临时文件 + sync + rename；`fs.watch` 事件可能重复/丢失，要去抖并复读校验；句柄与 watcher 必须显式 close，否则进程不退出。

把原子写和并发连起来：多个进程同时写同一目标时，临时文件名要唯一（含 pid 与随机串），否则互相覆盖；rename 后旧文件句柄仍指向旧 inode，读者不会看到半截内容。

动手验证时，「进阶：给 watch 加去抖」对应的是：监听一个目录，把 100ms 内的多次事件合并成一次，再读取内容确认真的变了。


## fs.watch 的事件不能全信

「崩溃后配置变半个 JSON」的根因：直接覆盖写入。临时文件 + sync + rename。

「`fs.watch` 触发两次」的根因：编辑器先写临时文件再重命名。去抖并重新读取内容校验。

路径处理有两个常见坑：`path.join` 只做拼接不校验越界，用户传入 ../ 可能逃出根目录，必须 resolve 后校验前缀；Windows 的大小写与分隔符差异要用 path 模块而不是手写字符串切片。`fs.realpath` 还能处理符号链接带来的路径绕过。

失败路径要删临时文件，否则目录里会积累垃圾。`fs.watch` 的事件可能重复、丢失或合并，生产里用「监听 + 去抖 + 重新读取校验」而不是直接信任事件。所有句柄和 watcher 都要显式 close，否则进程不会自然退出。

验证监听可靠性：用编辑器保存方式（写临时文件再 rename）触发事件，统计回调次数；再加 100ms 去抖并复读文件内容，确认只处理一次且内容一致。

**常见错因与修正**

| 现象 | 真正的原因 | 怎么改 |
| --- | --- | --- |
| 崩溃后配置变半个 JSON | 直接覆盖写入 | 临时文件 + sync + rename |
| `fs.watch` 触发两次 | 编辑器先写临时文件再重命名 | 去抖并重新读取内容校验 |
| 进程不退出 | 句柄或 watcher 未 close | finally 里 close，或显式 unref |

<StepBox title='文件句柄、原子写与监听 · 排查顺序' :steps='[{"title":"排查：崩溃后配置变半个 JSON","body":"根因：直接覆盖写入。修正：临时文件 + sync + rename。"},{"title":"排查：fs.watch 触发两次","body":"根因：编辑器先写临时文件再重命名。修正：去抖并重新读取内容校验。"},{"title":"排查：进程不退出","body":"根因：句柄或 watcher 未 close。修正：finally 里 close，或显式 unref。"}]' startLabel='从第一步开始' />


## 实现 writeJsonAtomic 并验证崩溃路径

「为什么原子写要求临时文件与目标同目录？」的正确答案是「保证 rename 在同一文件系统内原子完成」：跨挂载点会退化成复制，原子性消失。

「运行时读取大配置文件应该用？」的正确答案是「`fs.promises.readFile` 或流」：同步 API 会阻塞主线程；超大文件还要进一步用流。

「基础：实现 writeJsonAtomic」要验证的是：把示例封装成函数，覆盖写入失败时清理临时文件的分支。动手时把 「try/finally 关句柄」、「catch 里 unlink tmp」 作为观察点。失败路径要删临时文件，否则目录里会积累垃圾。

「进阶：给 watch 加去抖」要验证的是：监听一个目录，把 100ms 内的多次事件合并成一次，再读取内容确认真的变了。动手时把 「用 setTimeout 去抖」、「记录内容哈希」 作为观察点。事件只是提示，真正的一致性判断要靠重新读取。

收束时把三种 API 形态和场景对应写清：启动期同步、运行时 Promise、大文件流。选错形态不会立刻报错，但会在并发或数据量上来之后以完全不同 symptom 暴露。

关于「三种 API 形态」：同步 API 会阻塞主线程，只适合启动阶段的小配置读取；回调/Promise API 走线程池，适合运行时；createReadStream 走流，适合大文件。

<Exercise title='基础：实现 writeJsonAtomic' task='把示例封装成函数，覆盖写入失败时清理临时文件的分支。' :hints='["try/finally 关句柄","catch 里 unlink tmp"]' solution='async function writeJsonAtomic(p, obj) {\n  const t = p + &#39;.tmp&#39;\n  const h = await open(t, &#39;w&#39;)\n  try { await h.writeFile(JSON.stringify(obj)); await h.sync() } finally { await h.close() }\n  await rename(t, p)\n}' explain='失败路径要删临时文件，否则目录里会积累垃圾。' />

<Exercise title='进阶：给 watch 加去抖' task='监听一个目录，把 100ms 内的多次事件合并成一次，再读取内容确认真的变了。' :hints='["用 setTimeout 去抖","记录内容哈希"]' solution='let timer\nwatcher.on(&#39;change&#39;, () =&gt; {\n  clearTimeout(timer)\n  timer = setTimeout(reload, 100)\n})' explain='事件只是提示，真正的一致性判断要靠重新读取。' />

<Predict no='024-1' q='await handle.sync() 的作用是？' :options='["刷新 JS 缓存","关闭文件","把数据刷到磁盘而非只停在页缓存","重命名"]' answer='2' output='把数据刷到磁盘而非只停在页缓存' explain='它降低断电/崩溃时丢失已写入数据的概率。' />

<FillBlank no='024-2' tpl='await fs.___(tmp, target) // 原子替换目标文件' :answers='["rename"]' hint='同目录重命名是原子操作。' explain='读者要么看到旧文件要么看到新文件，不存在中间态。' />

<Quiz no='024-3' q='为什么原子写要求临时文件与目标同目录？' :options='["更快","Node 的限制","避免权限问题","保证 rename 在同一文件系统内原子完成"]' answer='3' explain='跨挂载点会退化成复制，原子性消失。' />

<Quiz no='024-4' q='运行时读取大配置文件应该用？' :options='["fs.promises.readFile 或流","readFileSync","require 直接加载","Buffer.alloc"]' answer='0' explain='同步 API 会阻塞主线程；超大文件还要进一步用流。' />


## 句柄必须 close，否则进程不退出

「进程不退出」的根因：句柄或 watcher 未 close。finally 里 close，或显式 unref。

文件与二进制就绪，这一阶段用一个真正能发布的 CLI 包收束。

把 fs 与第 47 讲的堆外内存、第 109 讲的 ulimit 连起来：大文件用流、句柄要 close、fd 数受 ulimit 限制。三者共同决定文件操作的稳定性边界。

关于「原子写与监听」：写到同目录的临时文件、fsync、再 rename 覆盖，是崩溃安全的常见做法（同目录保证 rename 原子）。

<KnowledgeCard title='第 024 讲 · 一页纸速记' :points='["同步 fs 只用于启动期，运行时用 Promise API 或流","原子写 = 同目录临时文件 + sync + rename","fs.watch 事件可能重复/丢失，要去抖并复读校验","句柄与 watcher 必须显式 close，否则进程不退出"]' :pitfalls='["崩溃后配置变半个 JSON","fs.watch 触发两次","进程不退出"]' summary='文件与二进制就绪，这一阶段用一个真正能发布的 CLI 包收束。' />


<CheckList id='LESSON-024' title='本讲达标判据 · 四条都能做到，再点顶部「标记学完」' :items='["合上讲义，能用自己的话解释「同步 fs 只用于启动期，运行时用 Promise API 或流」，并举出本讲示例里的一处输出说明它为什么成立。","能在终端跑通 node examples/lessons/024-fs.mjs，并说出输出里每一行对应代码的哪一句。","能独立完成「基础：实现 writeJsonAtomic」：把示例封装成函数，覆盖写入失败时清理临时文件的分支。","遇到「崩溃后配置变半个 JSON」时，能说出原因并给出修正：临时文件 + sync + rename"]' />

---

配套示例：`examples/lessons/024-fs.mjs`，运行 `node examples/lessons/024-fs.mjs` 即可复现本讲主示例。

[上一讲](/runtime/buffer) · [返回课程总目录](/guide/curriculum) · [下一讲](/runtime/capstone)
