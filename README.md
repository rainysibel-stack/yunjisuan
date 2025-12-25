# 容器化微服务应用部署与监控系统

## 项目概述

本项目实现了一个基于容器化技术的微服务应用系统，包含两个独立的微服务、Docker Compose 编排、以及完整的 Prometheus + Grafana 监控系统。

## 系统架构

```
                    ┌─────────────────────────────────────────┐
                    │           Docker Compose 编排            │
                    └─────────────────────────────────────────┘
                                        │
        ┌───────────────┬───────────────┼───────────────┬───────────────┐
        │               │               │               │               │
        ▼               ▼               ▼               ▼               ▼
┌───────────────┐ ┌───────────────┐ ┌───────────────┐ ┌───────────────┐
│  Auth Service │ │  Time Service │ │  Prometheus   │ │    Grafana    │
│   (5001)      │ │    (5002)     │ │    (9090)     │ │    (3000)     │
└───────────────┘ └───────────────┘ └───────────────┘ └───────────────┘
        │               │                   │               │
        └───────────────┴───────────────────┴───────────────┘
                                │
                    ┌───────────────────────┐
                    │  microservices-network │
                    └───────────────────────┘
```

## 目录结构

```
cloud-project/
├── services/
│   ├── auth-service/           # 用户认证服务
│   │   ├── app.py
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   └── time-service/           # 时间信息服务
│       ├── app.py
│       ├── requirements.txt
│       └── Dockerfile
├── monitoring/
│   ├── prometheus/
│   │   ├── prometheus.yml      # Prometheus 配置
│   │   └── alert.rules.yml     # 告警规则
│   └── grafana/
│       └── provisioning/
│           ├── datasources/    # 数据源配置
│           └── dashboards/     # 仪表板配置
├── docker-compose.yml          # 编排文件
└── README.md
```

## 快速开始

### 前置要求

- Docker 20.10+
- Docker Compose 2.0+

### 一键启动

```bash
# 克隆项目后，在项目根目录执行
docker-compose up -d --build
```

### 停止服务

```bash
docker-compose down
```

### 查看日志

```bash
# 查看所有服务日志
docker-compose logs -f

# 查看单个服务日志
docker-compose logs -f auth-service
```

---

## API 文档

### 服务A: 用户认证服务 (端口 5001)

#### 1. 用户登录

```http
GET /login?name=<用户名>
```

**请求参数:**
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| name | string | 是 | 用户名 |

**成功响应 (200):**
```json
{
    "status": "success",
    "message": "Hello, 张三",
    "timestamp": "2024-01-01T12:00:00.000000"
}
```

**错误响应 (400):**
```json
{
    "status": "error",
    "message": "Missing required parameter: name",
    "timestamp": "2024-01-01T12:00:00.000000"
}
```

#### 2. 健康检查

```http
GET /health
```

**响应:**
```json
{
    "status": "healthy",
    "service": "auth-service",
    "timestamp": "2024-01-01T12:00:00.000000"
}
```

#### 3. Prometheus 指标

```http
GET /metrics
```

---

### 服务B: 时间信息服务 (端口 5002)

#### 1. 获取当前时间

```http
GET /time?timezone=<时区>
```

**请求参数:**
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| timezone | string | 否 | 时区，默认 Asia/Shanghai |

**成功响应 (200):**
```json
{
    "status": "success",
    "current_time": "2024-01-01 12:00:00",
    "timezone": "Asia/Shanghai"
}
```

**支持的时区示例:**
- `Asia/Shanghai` (默认)
- `UTC`
- `America/New_York`
- `Europe/London`

#### 2. 健康检查

```http
GET /health
```

#### 3. Prometheus 指标

```http
GET /metrics
```

---

## 监控系统

### Prometheus (端口 9090)

访问地址: http://localhost:9090

**监控指标:**
- `auth_service_requests_total` - 认证服务请求总数
- `auth_service_request_latency_seconds` - 认证服务请求延迟
- `auth_service_login_total` - 登录次数统计
- `time_service_requests_total` - 时间服务请求总数
- `time_service_request_latency_seconds` - 时间服务请求延迟
- `time_service_query_total` - 时间查询次数

### Grafana (端口 3000)

访问地址: http://localhost:3000

**默认登录凭据:**
- 用户名: `admin`
- 密码: `admin123`

**预配置仪表板:**
1. **服务健康状态仪表板** - 显示各服务在线状态
2. **性能监控仪表板** - 显示 QPS、延迟、请求数等

---

## 测试指南

### 功能测试

```bash
# 测试认证服务
curl "http://localhost:5001/login?name=张三"
curl "http://localhost:5001/health"

# 测试时间服务
curl "http://localhost:5002/time"
curl "http://localhost:5002/time?timezone=UTC"
curl "http://localhost:5002/health"
```

### 压力测试

使用 Apache Bench (ab):

```bash
# 对认证服务进行压力测试 (1000次请求，100并发)
ab -n 1000 -c 100 "http://localhost:5001/login?name=test"

# 对时间服务进行压力测试
ab -n 1000 -c 100 "http://localhost:5002/time"
```

使用 hey (推荐):

```bash
# 安装 hey: go install github.com/rakyll/hey@latest
hey -n 1000 -c 100 "http://localhost:5001/login?name=test"
```

### 监控验证

1. 访问 Prometheus: http://localhost:9090/targets 确认所有目标状态为 UP
2. 访问 Grafana: http://localhost:3000 查看仪表板数据

---

## 配置说明

### 资源限制

每个微服务配置:
- CPU 限制: 0.5 核
- 内存限制: 256MB
- CPU 预留: 0.1 核
- 内存预留: 128MB

### 网络配置

所有服务运行在 `cloud-project-network` 桥接网络中，服务间通过容器名称通信。

### 数据持久化

- `prometheus-data`: Prometheus 时序数据
- `grafana-data`: Grafana 配置和仪表板数据

---

## 故障排查

### 服务无法启动

```bash
# 查看容器状态
docker-compose ps

# 查看详细日志
docker-compose logs <service-name>
```

### Prometheus 无法抓取指标

1. 检查服务是否正常运行
2. 检查 `/metrics` 端点是否可访问
3. 检查 Prometheus 配置文件

### Grafana 无数据显示

1. 检查 Prometheus 数据源配置
2. 确认 Prometheus 正在正常采集数据
3. 检查仪表板时间范围设置

---

## 技术栈

| 组件 | 版本 | 说明 |
|------|------|------|
| Python | 3.11 | 编程语言 |
| Flask | 3.0.0 | Web 框架 |
| Prometheus | 2.47.0 | 监控系统 |
| Grafana | 10.1.0 | 可视化平台 |
| Docker Compose | 3.8 | 容器编排 |

---

## 作者

云计算技术与实践 - 期末大作业
