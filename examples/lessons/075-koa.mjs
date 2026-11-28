/**
 * 第 075 讲 · Koa 洋葱模型与 Context 设计
 * 课程页：/web/koa
 * 运行：node examples/lessons/075-koa.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用原生函数模拟洋葱模型 =====
// 不引入依赖，用 compose 还原 Koa 的 await next() 语义
function compose(middlewares) {
  return function (ctx) {
    let index = -1
    function dispatch(i) {
      if (i <= index) return Promise.reject(new Error('next() 被调用多次'))
      index = i
      const fn = middlewares[i]
      if (!fn) return Promise.resolve()
      try { return Promise.resolve(fn(ctx, () => dispatch(i + 1))) }
      catch (e) { return Promise.reject(e) }
    }
    return dispatch(0)
  }
}
const app = compose([
  async (ctx, next) => { ctx.log.push('外层-前'); await next(); ctx.log.push('外层-后') },
  async (ctx, next) => { ctx.log.push('内层-前'); await next(); ctx.log.push('内层-后') },
  async (ctx) => { ctx.log.push('业务'); ctx.body = 'done' },
])
const ctx = { log: [], body: '' }
try { await app(ctx); console.log('顺序:', ctx.log.join(' -> ')); console.log('结果:', ctx.body) }
catch (e) { console.log('错误:', e.message) }

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 顺序: 外层-前 -> 内层-前 -> 业务 -> 内层-后 -> 外层-后
// 结果: done
