# api-spec.md — 后端 API 接口规范

## Base URL

```
开发环境: http://localhost:8000/api/v1
```

## 认证

当前阶段无认证要求（本地开发）。后续如需 JWT，在请求头添加：
```
Authorization: Bearer <token>
```

## 通用响应格式

```json
{
  "code": 200,
  "message": "success",
  "data": { ... }
}
```

错误响应：
```json
{
  "code": 500,
  "message": "Internal Server Error",
  "detail": "..."
}
```

## 端点清单

### 1. 健康检查

```
GET /api/v1/health
```

Response:
```json
{
  "status": "ok",
  "timestamp": "2026-06-15T10:30:00Z"
}
```

### 2. 每日访问量

```
GET /api/v1/metrics/visit-count?limit=30
```

Response:
```json
{
  "code": 200,
  "data": [
    {"datetime": "2026-06-15", "visitcount": 12345},
    {"datetime": "2026-06-14", "visitcount": 11890}
  ]
}
```

### 3. 每日销售额

```
GET /api/v1/metrics/sale-volume?limit=30
```

Response:
```json
{
  "code": 200,
  "data": [
    {"datetime": "2026-06-15", "salevolume": 456789.50},
    {"datetime": "2026-06-14", "salevolume": 432100.00}
  ]
}
```

### 4. 门店销售额

```
GET /api/v1/metrics/store-sale?date=2026-06-15
```

Response:
```json
{
  "code": 200,
  "data": [
    {"datetime": "2026-06-15", "store_id": "313012", "sale": 123456.00},
    {"datetime": "2026-06-15", "store_id": "313013", "sale": 98765.50}
  ]
}
```

### 5. 商品销量 Top10

```
GET /api/v1/metrics/goods-ranking?limit=10
```

Response:
```json
{
  "code": 200,
  "data": [
    {"goods_no": "220902", "sale_count": 567},
    {"goods_no": "430031", "sale_count": 432}
  ]
}
```

### 6. 行为类型统计

```
GET /api/v1/metrics/behavior-stats?date=2026-06-15
```

Response:
```json
{
  "code": 200,
  "data": [
    {"behavior_type": "pv", "count": 50000},
    {"behavior_type": "buy", "count": 3500},
    {"behavior_type": "cart", "count": 8000},
    {"behavior_type": "fav", "count": 4200},
    {"behavior_type": "scan", "count": 12000}
  ]
}
```

### 7. 转化率

```
GET /api/v1/metrics/conversion-rates?date=2026-06-15
```

Response:
```json
{
  "code": 200,
  "data": {
    "purchase_rate": 0.07,
    "cart_rate": 0.16,
    "fav_rate": 0.084
  }
}
```

### 8. 客单价

```
GET /api/v1/metrics/avg-order-value?date=2026-06-15
```

Response:
```json
{
  "code": 200,
  "data": {
    "date": "2026-06-15",
    "avg_order_value": 130.50
  }
}
```

### 9. 门店访问量 Top10

```
GET /api/v1/metrics/store-visit-ranking?limit=10
```

Response:
```json
{
  "code": 200,
  "data": [
    {"store_id": "313012", "visit_count": 8900},
    {"store_id": "313020", "visit_count": 7600}
  ]
}
```

### 10. 门店销售额 Top10

```
GET /api/v1/metrics/store-sale-ranking?limit=10
```

Response:
```json
{
  "code": 200,
  "data": [
    {"store_id": "313012", "sale": 456000.00},
    {"store_id": "313015", "sale": 389000.00}
  ]
}
```

### 11. 商品销售额 Top10

```
GET /api/v1/metrics/goods-sale-ranking?limit=10
```

Response:
```json
{
  "code": 200,
  "data": [
    {"goods_no": "220902", "total_sale": 123456.00},
    {"goods_no": "430031", "total_sale": 98765.00}
  ]
}
```

### 12. 实时数据推送 (SSE)

```
GET /api/v1/realtime/stream
```

Event stream (text/event-stream):
```
event: visit-update
data: {"datetime":"2026-06-15 10:31:00","visitcount":12600}

event: sale-update
data: {"datetime":"2026-06-15 10:31:00","salevolume":467890.50}

event: ranking-update
data: {"goods_ranking":[{"goods_no":"220902","count":580}],...}
```

### 13. 仪表盘汇总

```
GET /api/v1/metrics/dashboard
```

一次性返回仪表盘所需全部数据（优化前端请求数）：
```json
{
  "code": 200,
  "data": {
    "visit_count_trend": [...],
    "sale_volume_trend": [...],
    "store_sale_today": [...],
    "goods_ranking": [...],
    "behavior_stats": [...],
    "conversion_rates": {...},
    "avg_order_value": {...}
  }
}
```
