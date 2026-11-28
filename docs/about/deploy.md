---
title: 本地运行与 GitHub Pages 部署
description: 如何在本地预览、构建，以及推送后由 GitHub Actions 自动部署到 Pages。
---

# 本地运行与 GitHub Pages 部署

本站是一个标准的 VitePress 静态站点，源码在 `docs/`，构建产物在 `docs/.vitepress/dist/`。**不需要数据库、不需要服务端、不需要密钥**。

## 目录结构

```text
nodejs/                        # 仓库根目录
├── docs/                      # VitePress 源码（174 篇 Markdown）
│   ├── .vitepress/
│   │   ├── config.mts         # 站点配置：base / 15 阶段导航 / 侧栏
│   │   ├── components/        # 27 个交互组件（24 个全局注册 + StepLab 别名）
│   │   ├── theme/             # 自定义主题、设计系统 CSS、代码块与表格增强
│   │   ├── richtext.ts        # 组件属性里的最小 Markdown 解析
│   │   └── utils.ts           # 进度清单（15 阶段 / 132 讲 / 专题 / 附录）与本地存储
│   ├── index.md               # 首页
│   ├── guide/ basics/ runtime/ async/ stream/ core/ concurrency/  # L0–L6
│   ├── engineering/ web/ data/ security/ observability/ deploy/   # L7–L12
│   ├── advanced/ projects/    # L13–L14
│   ├── topics/ practice/ examples/ about/   # 12 专题 / 6 附录 / 示例索引 / 运维
│   └── public/favicon.svg
├── tools/course/              # 唯一数据源 + 渲染器 + 生成器 + 校验器
│   ├── course_data.py         # 阶段 / 132 讲 / 60 场景 / 12 专题 / 6 附录
│   ├── content/part_*.py      # 13 个分批文件，逐讲专属正文数据
│   ├── render_lesson.py       # 逐讲自定义章节 + 组件装配
│   ├── gen_course.py          # 生成全站 Markdown / 配置 / 组件数据 / 示例
│   └── verify.py              # 26 项全量校验
├── examples/                  # 144 个可运行的 .mjs 示例
├── .github/workflows/deploy.yml   # Pages 自动部署
├── package.json
└── package-lock.json
```

内容全部由数据源驱动。改结构请修改 `tools/course/course_data.py` 后重跑 `python3 tools/course/gen_course.py`；只润色文字可以直接改对应的 `.md`，但下次重跑生成器会覆盖，长期维护建议改 `content/part_*.py`。改完依次执行 `python3 tools/course/verify.py` 与 `npm run build`。

## 本地开发

```bash
npm install
npm run dev          # 启动开发服务器，默认 http://localhost:5173/nodejs/
```

其他常用命令：

```bash
npm run build        # 构建静态站点到 docs/.vitepress/dist/
npm run preview      # 本地预览构建产物
```

<Callout type="tip" title="改了交互组件没生效？" text="修改 .vitepress/components/ 下的 .vue 文件后，若开发服务器没有热更新，重启一次 npm run dev 即可。构建产物是纯静态文件，浏览器端不需要 Node。" />

## 部署到 GitHub Pages

仓库已配置好工作流 `.github/workflows/deploy.yml`，流程是：

```text
push 到 main
   → actions/checkout 拉代码（fetch-depth: 0，供 lastUpdated 使用）
   → setup-node + npm ci
   → npm run build（生成 docs/.vitepress/dist/）
   → actions/configure-pages + upload-pages-artifact
   → actions/deploy-pages 发布
```

### 首次启用只需做一次

1. 打开仓库的 **Settings → Pages**。
2. 在 **Build and deployment → Source** 里选择 **GitHub Actions**（不是 "Deploy from a branch"）。
3. 推送代码到 `main` 分支，Actions 会自动跑完并给出站点地址。

部署完成后，站点地址为：

```text
https://lfire.github.io/nodejs/
```

<Callout type="warn" title="base 必须和仓库名一致" text="config.mts 里 base = '/nodejs/' 对应仓库名 nodejs。如果改了仓库名、或改用自定义域名／用户主页仓库，必须同步修改 base，否则页面的 CSS / JS 会 404。" />

修改方式（二选一）：

- 直接改 `docs/.vitepress/config.mts` 里的 `const BASE`；
- 或在构建时通过环境变量注入：`VP_BASE=/ npm run build`（适用于自定义域名根路径）。

## 自定义域名（可选）

1. 在 `docs/public/` 下放一个名为 `CNAME` 的文件，内容只有一行你的域名。
2. 在域名服务商处添加 CNAME 记录指向 `lfire.github.io`。
3. 在 Settings → Pages → Custom domain 填入同一域名，并建议开启 Enforce HTTPS。
4. 把 base 改成 `/`（`VP_BASE=/` 或直接改配置常量）后重新部署。

## 常见问题

| 现象 | 检查 |
| --- | --- |
| 页面能开但样式全丢 | `base` 与仓库名不匹配，或 Pages 的 Source 选错了 |
| Actions 报 `npm ci` 失败 | 提交时记得带上 `package-lock.json` |
| 中文文件名/路径 404 | VitePress 会自动处理，检查是否用了未提交的本地文件 |
| 交互按钮点了没反应 | 浏览器禁用了 JavaScript，或构建产物不完整；重新 `npm run build` |
| 搜索结果不全 | 本地搜索索引在构建时生成，新增页面后需重新构建部署 |
| 打卡进度串到别的教程站 | `utils.ts` 里的 localStorage 键名要按站点区分，见下表 |

## 换站点身份要改哪几处

| 内容 | 位置 |
| --- | --- |
| 站点标题 / 描述 / 主题色 / GitHub 链接 | `docs/.vitepress/config.mts` |
| 品牌色数值（浅色与深色两套） | `docs/.vitepress/theme/custom.css` 顶部 `:root` 与 `.dark` |
| favicon | `docs/public/favicon.svg` |
| 首页文案与能力介绍 | `docs/.vitepress/components/HomePage.vue` |
| 课程页面清单 / 阶段定义 | `docs/.vitepress/utils.ts` |
| 代码块「在线运行」目标 | `docs/.vitepress/theme/index.ts` 的 `RUN_TARGETS` |
| 进度存储键名（同域名下必须唯一） | `docs/.vitepress/utils.ts` 的 `KEY` / `CHECK_KEY` |

<Callout type="idea" title="内容维护" text="新增一页只要在 docs/ 下加 .md 文件，并在 .vitepress/config.mts 的侧栏里补一条；如果希望它计入学习进度，再在 .vitepress/utils.ts 的 LESSONS 数组里加一项即可。首页的路线图、场景矩阵、概念图与进度汇总都从这些数据读取。" />

[返回关于本站 →](/about/)
