/**
 * 第 131 讲 · 实战六：Koa / Egg / Nest 三框架重构对照
 * 课程页：/projects/framework-migration
 * 运行：node examples/lessons/131-framework-migration.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：三种适配层的结构对照 =====
const shapes = {
  koa: [
    'app.use(async (ctx, next) => { /* 计时 */ await next() })',
    'router.get(\'/videos\', async ctx => { ctx.body = await service.list() })',
    '最外层 try/catch 统一处理 await 链错误',
  ],
  egg: [
    'app/router.js -> controller/videos.js',
    'app/service/videos.js -> 业务逻辑（约定目录）',
    'config/plugin.js -> 插件与配置开关',
  ],
  nest: [
    '@Module({ controllers: [VideosController], providers: [VideosService] })',
    '@Get(\'/videos\') list() { return this.service.list() }',
    'constructor(private readonly service: VideosService) {}',
  ],
}
for (const [name, lines] of Object.entries(shapes)) {
  console.log(`[${name}]`)
  for (const l of lines) console.log(' ', l)
}
const metrics = { contractTests: 24, serviceFilesChanged: 0, adaptersChanged: 3 }
console.log('\n迁移指标:', JSON.stringify(metrics))
console.log('结论依据: 改动面 / 可测试性 / 团队约定，而不是单次 benchmark')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// [koa]
//   app.use(async (ctx, next) => { /* 计时 */ await next() })
//   router.get('/videos', async ctx => { ctx.body = await service.list() })
//   最外层 try/catch 统一处理 await 链错误
// [egg]
//   app/router.js -> controller/videos.js
//   app/service/videos.js -> 业务逻辑（约定目录）
//   config/plugin.js -> 插件与配置开关
// [nest]
//   @Module({ controllers: [VideosController], providers: [VideosService] })
//   @Get('/videos') list() { return this.service.list() }
//   constructor(private readonly service: VideosService) {}
// 
// 迁移指标: {"contractTests":24,"serviceFilesChanged":0,"adaptersChanged":3}
// 结论依据: 改动面 / 可测试性 / 团队约定，而不是单次 benchmark
