/**
 * 第 077 讲 · Nest：模块、依赖注入与装饰器
 * 课程页：/web/nest
 * 运行：node examples/lessons/077-nest.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：用原生代码模拟 DI 容器 =====
// 演示容器按构造函数声明解析依赖，不引入框架
class Container {
  constructor() { this.registry = new Map() }
  register(token, factory, deps = []) { this.registry.set(token, { factory, deps }) }
  resolve(token) {
    const rec = this.registry.get(token)
    if (!rec) throw new Error('未注册: ' + token)
    return rec.factory(...rec.deps.map(d => this.resolve(d)))
  }
}
class Repo { find(id) { return { id, name: 'Ada' } } }
class Service {
  constructor(repo) { this.repo = repo }
  get(id) { return this.repo.find(id) }
}
class Controller {
  constructor(service) { this.service = service }
  handle(id) { return this.service.get(id) }
}
const c = new Container()
c.register('Repo', () => new Repo())
c.register('Service', repo => new Service(repo), ['Repo'])
c.register('Controller', svc => new Controller(svc), ['Service'])
console.log('解析结果:', JSON.stringify(c.resolve('Controller').handle(7)))

// 测试里替换实现，调用方无需改动
c.register('Repo', () => ({ find: id => ({ id, name: 'fake' }) }))
console.log('替换后:', JSON.stringify(c.resolve('Controller').handle(7)))

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// 解析结果: {"id":7,"name":"Ada"}
// 替换后: {"id":7,"name":"fake"}
