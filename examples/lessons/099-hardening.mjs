/**
 * 第 099 讲 · 进程加固、权限最小化与 HTTP 头
 * 课程页：/security/hardening
 * 运行：node examples/lessons/099-hardening.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：上线加固自检 =====
const checklist = {
  nonRoot: true,
  readOnlyRootFs: true,
  writablePaths: ['/tmp', '/app/uploads'],
  exposedPorts: [3000],
  ulimitNoFile: 65536,
  headers: ['nosniff', 'CSP', 'HSTS', 'Referrer-Policy', 'frame-ancestors'],
  removeFingerprint: ['x-powered-by'],
  errorBodyLeaks: false,
}
for (const [k, v] of Object.entries(checklist)) console.log(k.padEnd(20), JSON.stringify(v))

const err = new Error('db password wrong')
function publicError(e, isProd) {
  return isProd
    ? { code: 'INTERNAL', message: '服务暂时不可用', traceId: 't-1' }
    : { code: 'INTERNAL', message: e.message, stack: e.stack }
}
console.log('生产错误体:', JSON.stringify(publicError(err, true)))
console.log('开发错误体含堆栈:', 'stack' in publicError(err, false))
console.log('原则：权限最小化 + 默认安全头 + 不泄露内部信息')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// nonRoot              true
// readOnlyRootFs       true
// writablePaths        ["/tmp","/app/uploads"]
// exposedPorts         [3000]
// ulimitNoFile         65536
// headers              ["nosniff","CSP","HSTS","Referrer-Policy","frame-ancestors"]
// removeFingerprint    ["x-powered-by"]
// errorBodyLeaks       false
// 生产错误体: {"code":"INTERNAL","message":"服务暂时不可用","traceId":"t-1"}
// 开发错误体含堆栈: true
// 原则：权限最小化 + 默认安全头 + 不泄露内部信息
