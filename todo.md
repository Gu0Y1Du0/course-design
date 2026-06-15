# todo.md — 当前行动清单

> **完成规则（‼️ 严格遵循）**:
> 1. 完成代码实现 → 编写测试 → 全部测试通过
> 2. 在 `docs/log.md` 中记录完成日志
> 3. 更新 `docs/tasks.md` 中对应任务状态
> 4. **只有以上三步全部完成，才能勾选 `[x]`**
>
> **状态图例**: `- [ ]` 未开始 · `- [x]` 已完成 · `- [!]` 阻塞 · `- [~]` 进行中

---

# 🎉 全部阶段完成！40/40 任务

> 所有 8 个阶段 40 个任务已全部完成。

### 阶段 0: 开发环境搭建 ✅

- [x] **T0-1** Docker 环境启动
- [x] **T0-2** Python 虚拟环境
- [x] **T0-3** 前端依赖

### 阶段 1: 日志生成模块 ✅

- [x] **T1-1** `fields.py`
- [x] **T1-2** `generator.py` CLI
- [x] **T1-3** `scheduler.py` 定时调度

### 阶段 2: Flume + Kafka 数据采集 ✅

- [x] **T2-1** Kafka topic
- [x] **T2-2** Flume 配置
- [x] **T2-3** 端到端验证

### 阶段 3: PyFlink 基础指标 ✅

- [x] **T3-1** `source.py`
- [x] **T3-2** `visit_count.py` + `sale_volume.py`
- [x] **T3-3** `store_sale.py`
- [x] **T3-4** `goods_ranking.py`
- [x] **T3-5** `postgres_sink.py`
- [x] **T3-6** `main.py`

### 阶段 4: PyFlink 扩展指标 ✅

- [x] **T4-1** ~ **T4-7** 全部完成

### 阶段 5: FastAPI 后端 ✅

- [x] **T5-1** `config.py` + `database.py`
- [x] **T5-2** `models.py` (10 个 ORM)
- [x] **T5-3** `schemas.py` (Pydantic)
- [x] **T5-4** `routers/metrics.py` (12 端点)
- [x] **T5-5** `routers/realtime.py` (SSE)
- [x] **T5-6** `main.py` (FastAPI 入口)

---


### 阶段 7: 集成测试与交付 ✅

- [x] **T7-1** 全链路联调
- [x] **T7-2** 异常处理完善
- [x] **T7-3** 实践报告
- [x] **T7-4** 答辩准备

---

## 依赖关系

```
T0 (环境) ──→ T1 (日志) ──→ T2 (Flume+Kafka) ──→ T3 (基础指标)
                                                      │
                                                      ├──→ T4 (扩展指标)
                                                      │
                                                      └──→ T5 (后端) ──→ T6 (前端)
                                                                           │
                                                    T7 (联调+报告) ←────────┘
```

## 工时估算

| 阶段 | 内容 | 预估 |
|------|------|------|
| 0 | 环境搭建 | 1.7h |
| 1 | 日志生成 | 1.3h |
| 2 | Flume+Kafka | 1.7h |
| 3 | PyFlink 基础指标 | 7h |
| 4 | PyFlink 扩展指标 | 4.3h |
| 5 | FastAPI 后端 | 4.1h |
| 6 | Next.js 前端 | 3.4h |
| 7 | 联调+报告+答辩 | 8h |
| **合计** | | **~31.5h** |

> 详细任务描述和验收标准见 [docs/tasks.md](docs/tasks.md)
