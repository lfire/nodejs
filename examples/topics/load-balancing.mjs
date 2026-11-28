/**
 * 专题：负载均衡与网关深潜
 * 课程页：/topics/load-balancing
 * 运行：node examples/topics/load-balancing.mjs
 */

// 取自第 110 讲的最小示例，其余片段见专题页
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
