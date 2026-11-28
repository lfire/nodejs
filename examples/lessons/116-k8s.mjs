/**
 * 第 116 讲 · Kubernetes 部署、探针与 HPA
 * 课程页：/deploy/k8s
 * 运行：node examples/lessons/116-k8s.mjs
 *
 * 本文件包含本讲的主示例；对照写法、原理验证与工程片段在课程页中逐段展示，
 * 并各自带逐行讲解与运行结果，便于边读边改。
 */

// ===== 主示例：一份 Deployment 的关键片段 =====
const yaml = `apiVersion: apps/v1
kind: Deployment
metadata: { name: node-api }
spec:
  replicas: 3
  template:
    spec:
      containers:
        - name: api
          image: registry.example.com/node-api:v1.8.0
          ports: [{ containerPort: 3000 }]
          resources:
            requests: { cpu: "200m", memory: "256Mi" }
            limits:   { cpu: "1000m", memory: "512Mi" }
          startupProbe:  { httpGet: { path: /health/live, port: 3000 }, failureThreshold: 30, periodSeconds: 2 }
          livenessProbe: { httpGet: { path: /health/live, port: 3000 }, periodSeconds: 10 }
          readinessProbe:{ httpGet: { path: /health/ready, port: 3000 }, periodSeconds: 5 }
          lifecycle:
            preStop: { exec: { command: ["sh","-c","sleep 5"] } }
  strategy: { type: RollingUpdate, rollingUpdate: { maxSurge: 1, maxUnavailable: 0 } }`
console.log(yaml.split('\n').filter(l => /replicas|image:|limits:|Probe:|preStop|strategy|maxUnavailable/.test(l)).join('\n'))
console.log('terminationGracePeriodSeconds 要大于应用清理超时 + preStop 时间')
console.log('CPU limit 过低会被节流：延迟上升但 CPU 指标不高')

// 输出示意（与课程页输出框一致）：带「约」「<…>」或省略号的是说明与占位，
// 数值、进程号、耗时都以你本机实跑结果为准；标点也可能与示意不同。
//   replicas: 3
//           image: registry.example.com/node-api:v1.8.0
//             limits:   { cpu: "1000m", memory: "512Mi" }
//           startupProbe:  { httpGet: { path: /health/live, port: 3000 }, failureThreshold: 30, periodSeconds: 2 }
//           livenessProbe: { httpGet: { path: /health/live, port: 3000 }, periodSeconds: 10 }
//           readinessProbe:{ httpGet: { path: /health/ready, port: 3000 }, periodSeconds: 5 }
//             preStop: { exec: { command: ["sh","-c","sleep 5"] } }
//   strategy: { type: RollingUpdate, rollingUpdate: { maxSurge: 1, maxUnavailable: 0 } }
// terminationGracePeriodSeconds 要大于应用清理超时 + preStop 时间
// CPU limit 过低会被节流：延迟上升但 CPU 指标不高
