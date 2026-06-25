"""schemas.py — Pydantic 响应模型

定义 API 返回的数据结构，用于 FastAPI 自动文档和类型校验。
所有 endpoint 返回统一包装格式: {"code": 200, "message": "success", "data": ...}
"""

from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


# ════════════════════════════════════════════════
# 统一响应包装
# ════════════════════════════════════════════════


class ApiResponse(BaseModel, Generic[T]):
    code: int = 200
    message: str = "success"
    data: T | None = None


# ════════════════════════════════════════════════
# 基础指标
# ════════════════════════════════════════════════


class VisitCountOut(BaseModel):
    datetime: str
    visitcount: int

    model_config = {"from_attributes": True}


class SaleVolumeOut(BaseModel):
    datetime: str
    salevolume: float

    model_config = {"from_attributes": True}


class StoreSaleOut(BaseModel):
    datetime: str
    store_id: str
    sale: float

    model_config = {"from_attributes": True}


class GoodsRankingOut(BaseModel):
    goods_no: str
    sale_count: int

    model_config = {"from_attributes": True}


# ════════════════════════════════════════════════
# 扩展指标
# ════════════════════════════════════════════════


class BehaviorStatOut(BaseModel):
    behavior_type: str
    count: int

    model_config = {"from_attributes": True}


class ConversionRatesOut(BaseModel):
    datetime: str
    purchase_rate: float
    cart_rate: float
    fav_rate: float

    model_config = {"from_attributes": True}


class AvgOrderValueOut(BaseModel):
    datetime: str
    avg_value: float

    model_config = {"from_attributes": True}


class StoreVisitRankingOut(BaseModel):
    store_id: str
    visit_count: int

    model_config = {"from_attributes": True}


class StoreSaleRankingOut(BaseModel):
    store_id: str
    total_sale: float

    model_config = {"from_attributes": True}


class GoodsSaleRankingOut(BaseModel):
    goods_no: str
    total_sale: float

    model_config = {"from_attributes": True}


# ════════════════════════════════════════════════
# 仪表盘汇总
# ════════════════════════════════════════════════


class DashboardOut(BaseModel):
    visit_count_trend: list[VisitCountOut] = []
    sale_volume_trend: list[SaleVolumeOut] = []
    store_sale_today: list[StoreSaleOut] = []
    goods_ranking: list[GoodsRankingOut] = []
    behavior_stats: list[BehaviorStatOut] = []
    conversion_rates_trend: list[ConversionRatesOut] = []
    avg_order_value_trend: list[AvgOrderValueOut] = []
    store_visit_ranking: list[StoreVisitRankingOut] = []
    store_sale_ranking: list[StoreSaleRankingOut] = []
    goods_sale_ranking: list[GoodsSaleRankingOut] = []
