/**
 * 第 115 讲 · Docker 多阶段构建与镜像瘦身
 * 课程页：/deploy/docker
 * 运行：node examples/lessons/115-docker.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：解析一份多阶段 Dockerfile =====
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

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 构建阶段数: 2
// 关键指令:
//   FROM node:20.18.0-alpine AS builder
//   COPY package.json package-lock.json ./
//   RUN npm ci
//   COPY tsconfig.json ./
//   COPY src ./src
//   RUN npm run build
//   FROM node:20.18.0-alpine AS runtime
//   COPY package.json package-lock.json ./
//   RUN npm ci --omit=dev && npm cache clean --force
//   COPY --from=builder /app/dist ./dist
//   USER node
//   CMD ["node", "dist/index.js"]
// .dockerignore 至少要排除 node_modules .git dist 日志与本地 .env
