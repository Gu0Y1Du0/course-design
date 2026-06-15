# tech-stack.md — 技术栈选型

## 选型总览

| 层级 | 技术 | 版本 | 选型理由 |
|------|------|------|---------|
| 日志生成 | Python 3 | 3.11+ | 用户主力语言，原 Scala 脚本移植 |
| 数据采集 | Apache Flume | 1.9.0 | 任务书指定，Spooldir→Kafka 成熟方案 |
| 消息队列 | Apache Kafka | 3.0.0 | 任务书指定，高吞吐、解耦 |
| 流计算 | Apache Flink (PyFlink) | 1.18+ | 任务书核心，Python API 替代 Scala |
| 存储 | PostgreSQL | 16 | 生产级 RDBMS，替代 MySQL |
| 存储(开发) | SQLite | 3 | 零配置本地开发 |
| 后端 | FastAPI | 0.115+ | 异步、自动文档、Pydantic 集成 |
| 前端 | Next.js | 14+ (App Router) | React 生态 + SSR/SSG 能力 |
| 图表 | ECharts | 5.5+ | 国内主流，图表类型丰富 |
| 样式 | TailwindCSS | 3.4+ | 原子化 CSS，快速开发 |
| 语言 | TypeScript | 5+ | 类型安全 |

## Python 依赖清单

### 流处理 (pipeline/)
```
apache-flink==1.18.1          # PyFlink 核心
apache-flink-libraries==1.18.1 # Kafka/SQL connector
```

### 后端 (backend/)
```
fastapi==0.115.0              # Web 框架
uvicorn[standard]==0.30.0     # ASGI 服务器
sqlalchemy==2.0.35            # ORM
psycopg2-binary==2.9.9        # PostgreSQL 驱动
aiosqlite==0.20.0             # SQLite 异步驱动
pydantic==2.9.0               # 数据验证
pydantic-settings==2.5.0      # 环境变量管理
httpx==0.27.0                 # HTTP 客户端（测试用）
sse-starlette==2.1.0          # Server-Sent Events
```

### 日志生成 (log_generator/)
```
（仅使用 Python 标准库: random, string, time, os, datetime, schedule 或 crontab）
schedule==1.2.0               # 可选：Python 定时任务
```

## 前端依赖

```json
{
  "next": "14.2.x",
  "react": "18.3.x",
  "react-dom": "18.3.x",
  "echarts": "5.5.x",
  "echarts-for-react": "3.0.x",
  "tailwindcss": "3.4.x",
  "typescript": "5.5.x",
  "@types/react": "18.3.x",
  "@types/node": "20.x"
}
```

## 基础设施 (Docker Compose)

```yaml
services:
  kafka:      # bitnami/kafka:3.6
  postgres:   # postgres:16-alpine
  # Flume:    # 手动安装或通过 Docker
  # PyFlink:  # 本地 Python 运行
```

## 依赖管理铁律

**可自由引入：**
- 上述清单中已列出的依赖
- Python 标准库
- 类型注解相关: `typing`, `typing_extensions`

**需要先确认才能引入：**
- 新的第三方库（尤其是非 PyFlink 生态的流处理库）
- 新的数据库驱动
- 前端状态管理库 (Redux, Zustand, Jotai 等)
- UI 组件库 (shadcn/ui 除外 — 可自由使用)
- 任何需要 API Key 的云服务 SDK
