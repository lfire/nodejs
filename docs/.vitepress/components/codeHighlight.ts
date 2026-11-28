/**
 * 组件内代码段的轻量语法着色。
 *
 * Markdown 里的 ```js 围栏由 VitePress/Shiki 高亮；但通过组件 props 传入的
 * 代码（CodeTabs / Compare / LineByLine / Exercise / FillBlank）不经过
 * markdown-it，只会显示成灰白纯文本。这里做一次同步、SSR 安全的分词着色，
 * 保持与 Shiki 相近的视觉层次，且不在客户端引入额外高亮依赖。
 *
 * 只识别通用 token（注释 / 字符串 / 关键字 / 数字 / 调用名），足以覆盖教程里
 * 的 JS、TS、JSON、配置与命令片段；未知语法一律按普通文本转义输出，不会破坏内容。
 */

const KEYWORDS = new Set([
  'const', 'let', 'var', 'function', 'return', 'await', 'async', 'import',
  'export', 'from', 'default', 'if', 'else', 'for', 'of', 'in', 'while',
  'new', 'class', 'extends', 'try', 'catch', 'finally', 'throw', 'typeof',
  'instanceof', 'delete', 'void', 'yield', 'static', 'get', 'set', 'this',
  'super', 'switch', 'case', 'break', 'continue', 'do', 'as', 'interface',
  'type', 'enum', 'implements', 'public', 'private', 'protected', 'readonly',
  'null', 'undefined', 'true', 'false',
])

// 顺序很重要：注释、字符串要先于关键字/数字匹配，避免把字符串内容着色。
const TOKEN = /(\/\/[^\n]*|\/\*[\s\S]*?\*\/|`(?:\\[\s\S]|[^`\\])*`|'(?:\\[\s\S]|[^'\\])*'|"(?:\\[\s\S]|[^"\\])*"|\b[A-Za-z_$][\w$]*\b|\b\d+(?:\.\d+)?\b)/g

function escapeHtml(s: string): string {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;')
    .replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;')
}

function classify(t: string, rest: string): string {
  if (t.startsWith('//') || t.startsWith('/*')) return 'hl-comment'
  if (/^['"`]/.test(t)) return 'hl-string'
  if (/^\d/.test(t)) return 'hl-number'
  if (KEYWORDS.has(t)) return 'hl-keyword'
  // 标识符后紧跟左括号，视为调用/声明名
  if (/^[A-Za-z_$]/.test(t) && /^\s*\(/.test(rest)) return 'hl-fn'
  return ''
}

export function highlightCode(source: unknown): string {
  const code = String(source ?? '')
  if (!code) return ''
  let out = ''
  let last = 0
  for (const m of code.matchAll(TOKEN)) {
    const at = m.index ?? 0
    const token = m[0]
    out += escapeHtml(code.slice(last, at))
    const cls = classify(token, code.slice(at + token.length))
    out += cls ? `<span class="${cls}">${escapeHtml(token)}</span>` : escapeHtml(token)
    last = at + token.length
  }
  out += escapeHtml(code.slice(last))
  return out
}
