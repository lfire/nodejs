/**
 * 第 014 讲 · 异常类型、错误因果与异步栈
 * 课程页：/basics/errors
 * 运行：node examples/lessons/014-errors.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：带 cause 的错误链与兜底 =====
class ServiceError extends Error {
  constructor(message, options) {
    super(message, options)
    this.name = 'ServiceError'
    this.code = 'UPSTREAM_FAILED'
  }
}

async function callUpstream() {
  try {
    throw new Error('ECONNRESET')
  } catch (cause) {
    throw new ServiceError('拉取用户信息失败', { cause })
  }
}

try {
  await callUpstream()
} catch (err) {
  console.log(err.name, err.code, err.message)
  console.log('cause:', err.cause?.message)
  console.log('instanceof:', err instanceof ServiceError)
}

process.on('unhandledRejection', (reason) => {
  console.log('兜底记录:', String(reason))
})
Promise.reject(new Error('忘了 catch'))

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
// ServiceError UPSTREAM_FAILED 拉取用户信息失败
// cause: ECONNRESET
// instanceof: true
// 兜底记录: Error: 忘了 catch
