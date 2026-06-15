"""test_health.py — 健康检查 + 全部 API 端点测试"""

import asyncio

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from backend.main import app


@pytest_asyncio.fixture
async def client():
    """创建异步 HTTP 测试客户端"""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_health_check(client):
    """健康检查返回 200 + status ok"""
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "timestamp" in data


@pytest.mark.asyncio
async def test_visit_count_empty(client):
    """空数据库返回空数组 + 统一响应格式"""
    response = await client.get("/api/v1/metrics/visit-count?limit=5")
    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert data["message"] == "success"
    assert data["data"] == []


@pytest.mark.asyncio
async def test_dashboard_structure(client):
    """仪表盘返回完整 10 字段结构"""
    response = await client.get("/api/v1/metrics/dashboard")
    assert response.status_code == 200
    data = response.json()
    dashboard = data["data"]
    keys = [
        "visit_count_trend", "sale_volume_trend", "store_sale_today",
        "goods_ranking", "behavior_stats", "conversion_rates",
        "avg_order_value", "store_visit_ranking", "store_sale_ranking",
        "goods_sale_ranking",
    ]
    for key in keys:
        assert key in dashboard, f"缺少字段: {key}"


@pytest.mark.asyncio
async def test_all_metrics_endpoints_return_200(client):
    """全部 10 个指标端点返回 200 + 统一格式"""
    endpoints = [
        "/api/v1/metrics/visit-count",
        "/api/v1/metrics/sale-volume",
        "/api/v1/metrics/store-sale",
        "/api/v1/metrics/goods-ranking",
        "/api/v1/metrics/behavior-stats",
        "/api/v1/metrics/conversion-rates",
        "/api/v1/metrics/avg-order-value",
        "/api/v1/metrics/store-visit-ranking",
        "/api/v1/metrics/store-sale-ranking",
        "/api/v1/metrics/goods-sale-ranking",
    ]
    for endpoint in endpoints:
        response = await client.get(endpoint)
        assert response.status_code == 200, f"{endpoint}: {response.status_code}"
        data = response.json()
        assert data["code"] == 200, f"{endpoint}: code != 200"


def test_sse_route_imports():
    """SSE 路由模块可正确导入（EventSourceResponse 可用）"""
    from backend.routers.realtime import router
    # 验证路由有 /stream 端点
    routes = [r.path for r in router.routes]
    assert "/realtime/stream" in routes
