/**
 * 第 110 讲 · Nginx 反向代理、静态与缓存
 * 课程页：/deploy/nginx
 * 运行：node examples/lessons/110-nginx.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：一份可读的反向代理配置片段 =====
const conf = `# /etc/nginx/conf.d/app.conf（节选）
upstream node_app {
  server 127.0.0.1:3000 max_fails=3 fail_timeout=10s;
  keepalive 32;
}
server {
  listen 443 ssl http2;
  server_name app.example.com;
  client_max_body_size 10m;

  location /static/ { root /srv/app/public; expires 7d; }

  location / {
    proxy_pass http://node_app;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_read_timeout 30s;
  }

  location /events {
    proxy_pass http://node_app;
    proxy_buffering off;      # SSE 必须关闭缓冲
    proxy_read_timeout 3600s;
  }
}`
console.log(conf.split('\n').filter(l => l.includes('proxy_') || l.includes('client_max')).join('\n'))
console.log('要点: 透传真实 IP/协议、超时与业务匹配、SSE 关闭缓冲、WS 透传 Upgrade')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
//   client_max_body_size 10m;
//     proxy_pass http://node_app;
//     proxy_http_version 1.1;
//     proxy_set_header Host $host;
//     proxy_set_header X-Real-IP $remote_addr;
//     proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
//     proxy_set_header X-Forwarded-Proto $scheme;
//     proxy_read_timeout 30s;
//     proxy_pass http://node_app;
//     proxy_buffering off;      # SSE 必须关闭缓冲
//     proxy_read_timeout 3600s;
// 要点: 透传真实 IP/协议、超时与业务匹配、SSE 关闭缓冲、WS 透传 Upgrade
