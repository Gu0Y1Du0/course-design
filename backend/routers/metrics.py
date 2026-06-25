"""routers/metrics.py — 指标查询 REST API

提供所有指标的历史数据和最新快照查询。
13 个端点: 健康检查 + 11 个指标查询 + 仪表盘汇总
"""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models import (
    AvgOrderValue,
    BehaviorStats,
    ConversionRates,
    GoodsRanking,
    GoodsSaleRanking,
    SaleVolume,
    StoreSale,
    StoreSaleRanking,
    StoreVisitRanking,
    VisitCount,
)
from ..schemas import (
    ApiResponse,
    AvgOrderValueOut,
    BehaviorStatOut,
    ConversionRatesOut,
    DashboardOut,
    GoodsRankingOut,
    GoodsSaleRankingOut,
    SaleVolumeOut,
    StoreSaleOut,
    StoreSaleRankingOut,
    StoreVisitRankingOut,
    VisitCountOut,
)

router = APIRouter(prefix="/metrics", tags=["指标查询"])


# ── 辅助函数 ──


def ok(data):
    """构建统一成功响应"""
    return {"code": 200, "message": "success", "data": data}


# ════════════════════════════════════════════════
# B1: 每日访问量
# ════════════════════════════════════════════════


@router.get("/visit-count")
async def get_visit_count(
    limit: int = Query(default=30, ge=1, le=365, description="返回最近 N 条记录"),
    db: AsyncSession = Depends(get_db),
):
    """获取每日访问量趋势（最近 N 天）"""
    stmt = (
        select(VisitCount)
        .order_by(desc(VisitCount.datetime))
        .limit(limit)
    )
    result = await db.execute(stmt)
    rows = result.scalars().all()
    return ok([VisitCountOut.model_validate(r).model_dump() for r in reversed(rows)])


# ════════════════════════════════════════════════
# B2: 每日销售额
# ════════════════════════════════════════════════


@router.get("/sale-volume")
async def get_sale_volume(
    limit: int = Query(default=30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """获取每日销售额趋势（最近 N 天）"""
    stmt = (
        select(SaleVolume)
        .order_by(desc(SaleVolume.datetime))
        .limit(limit)
    )
    result = await db.execute(stmt)
    rows = result.scalars().all()
    return ok([SaleVolumeOut.model_validate(r).model_dump() for r in reversed(rows)])


# ════════════════════════════════════════════════
# B3: 门店销售额（按日期）
# ════════════════════════════════════════════════


@router.get("/store-sale")
async def get_store_sale(
    date: str = Query(default=None, description="查询日期，不传则返回最新"),
    db: AsyncSession = Depends(get_db),
):
    """获取每日各门店销售额"""
    if date:
        stmt = (
            select(StoreSale)
            .where(StoreSale.datetime == date)
            .order_by(desc(StoreSale.sale))
        )
    else:
        # 查最新一条记录的日期
        subq = select(func.max(StoreSale.datetime)).scalar_subquery()
        stmt = (
            select(StoreSale)
            .where(StoreSale.datetime == subq)
            .order_by(desc(StoreSale.sale))
        )
    result = await db.execute(stmt)
    rows = result.scalars().all()
    return ok([StoreSaleOut.model_validate(r).model_dump() for r in rows])


# ════════════════════════════════════════════════
# B4: 商品销量 Top10
# ════════════════════════════════════════════════


@router.get("/goods-ranking")
async def get_goods_ranking(
    limit: int = Query(default=10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """获取商品销量 Top10"""
    # 取最新日期数据
    subq = select(func.max(GoodsRanking.datetime)).scalar_subquery()
    stmt = (
        select(GoodsRanking)
        .where(GoodsRanking.datetime == subq)
        .order_by(desc(GoodsRanking.sale_count))
        .limit(limit)
    )
    result = await db.execute(stmt)
    rows = result.scalars().all()
    return ok([GoodsRankingOut.model_validate(r).model_dump() for r in rows])


# ════════════════════════════════════════════════
# E1+E2: 行为类型统计
# ════════════════════════════════════════════════


@router.get("/behavior-stats")
async def get_behavior_stats(
    date: str = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    """获取行为类型分布"""
    if date:
        stmt = (
            select(BehaviorStats)
            .where(BehaviorStats.datetime == date)
        )
    else:
        subq = select(func.max(BehaviorStats.datetime)).scalar_subquery()
        stmt = select(BehaviorStats).where(BehaviorStats.datetime == subq)
    result = await db.execute(stmt)
    rows = result.scalars().all()
    return ok([BehaviorStatOut.model_validate(r).model_dump() for r in rows])


# ════════════════════════════════════════════════
# E7-E9: 转化率
# ════════════════════════════════════════════════


@router.get("/conversion-rates")
async def get_conversion_rates(
    date: str = Query(default=None),
    limit: int = Query(default=30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """获取转化率趋势（最近 N 天，或指定日期）"""
    if date:
        stmt = select(ConversionRates).where(ConversionRates.datetime == date)
    else:
        stmt = (
            select(ConversionRates)
            .order_by(desc(ConversionRates.datetime))
            .limit(limit)
        )
    result = await db.execute(stmt)
    if date:
        row = result.scalars().first()
        return ok(ConversionRatesOut.model_validate(row).model_dump() if row else None)
    rows = result.scalars().all()
    return ok([ConversionRatesOut.model_validate(r).model_dump() for r in reversed(rows)])


# ════════════════════════════════════════════════
# E10: 客单价
# ════════════════════════════════════════════════


@router.get("/avg-order-value")
async def get_avg_order_value(
    date: str = Query(default=None),
    limit: int = Query(default=30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """获取客单价趋势（最近 N 天，或指定日期）"""
    if date:
        stmt = select(AvgOrderValue).where(AvgOrderValue.datetime == date)
    else:
        stmt = (
            select(AvgOrderValue)
            .order_by(desc(AvgOrderValue.datetime))
            .limit(limit)
        )
    result = await db.execute(stmt)
    if date:
        row = result.scalars().first()
        return ok(AvgOrderValueOut.model_validate(row).model_dump() if row else None)
    rows = result.scalars().all()
    return ok([AvgOrderValueOut.model_validate(r).model_dump() for r in reversed(rows)])


# ════════════════════════════════════════════════
# E5: 门店访问量 Top10
# ════════════════════════════════════════════════


@router.get("/store-visit-ranking")
async def get_store_visit_ranking(
    limit: int = Query(default=10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """获取门店访问量 Top10"""
    subq = select(func.max(StoreVisitRanking.datetime)).scalar_subquery()
    stmt = (
        select(StoreVisitRanking)
        .where(StoreVisitRanking.datetime == subq)
        .order_by(desc(StoreVisitRanking.visit_count))
        .limit(limit)
    )
    result = await db.execute(stmt)
    rows = result.scalars().all()
    return ok([StoreVisitRankingOut.model_validate(r).model_dump() for r in rows])


# ════════════════════════════════════════════════
# E6: 门店销售额 Top10
# ════════════════════════════════════════════════


@router.get("/store-sale-ranking")
async def get_store_sale_ranking(
    limit: int = Query(default=10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """获取门店销售额 Top10"""
    subq = select(func.max(StoreSaleRanking.datetime)).scalar_subquery()
    stmt = (
        select(StoreSaleRanking)
        .where(StoreSaleRanking.datetime == subq)
        .order_by(desc(StoreSaleRanking.total_sale))
        .limit(limit)
    )
    result = await db.execute(stmt)
    rows = result.scalars().all()
    return ok([StoreSaleRankingOut.model_validate(r).model_dump() for r in rows])


# ════════════════════════════════════════════════
# E3: 商品销售额 Top10
# ════════════════════════════════════════════════


@router.get("/goods-sale-ranking")
async def get_goods_sale_ranking(
    limit: int = Query(default=10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """获取商品销售额 Top10（按营收贡献）"""
    subq = select(func.max(GoodsSaleRanking.datetime)).scalar_subquery()
    stmt = (
        select(GoodsSaleRanking)
        .where(GoodsSaleRanking.datetime == subq)
        .order_by(desc(GoodsSaleRanking.total_sale))
        .limit(limit)
    )
    result = await db.execute(stmt)
    rows = result.scalars().all()
    return ok([GoodsSaleRankingOut.model_validate(r).model_dump() for r in rows])


# ════════════════════════════════════════════════
# Dashboard: 仪表盘汇总
# ════════════════════════════════════════════════


@router.get("/dashboard")
async def get_dashboard(
    db: AsyncSession = Depends(get_db),
):
    """仪表盘汇总 — 一次性返回全部指标的最新数据"""
    # 访问量趋势（最近 30 天）
    stmt = select(VisitCount).order_by(desc(VisitCount.datetime)).limit(30)
    result = await db.execute(stmt)
    visit_trend = [VisitCountOut.model_validate(r).model_dump() for r in reversed(result.scalars().all())]

    # 销售额趋势
    stmt = select(SaleVolume).order_by(desc(SaleVolume.datetime)).limit(30)
    result = await db.execute(stmt)
    sale_trend = [SaleVolumeOut.model_validate(r).model_dump() for r in reversed(result.scalars().all())]

    # 门店销售额（今日）
    subq = select(func.max(StoreSale.datetime)).scalar_subquery()
    stmt = select(StoreSale).where(StoreSale.datetime == subq)
    result = await db.execute(stmt)
    store_today = [StoreSaleOut.model_validate(r).model_dump() for r in result.scalars().all()]

    # 商品排行
    subq = select(func.max(GoodsRanking.datetime)).scalar_subquery()
    stmt = select(GoodsRanking).where(GoodsRanking.datetime == subq).limit(10)
    result = await db.execute(stmt)
    goods_rank = [GoodsRankingOut.model_validate(r).model_dump() for r in result.scalars().all()]

    # 行为统计
    subq = select(func.max(BehaviorStats.datetime)).scalar_subquery()
    stmt = select(BehaviorStats).where(BehaviorStats.datetime == subq)
    result = await db.execute(stmt)
    behavior = [BehaviorStatOut.model_validate(r).model_dump() for r in result.scalars().all()]

    # 转化率趋势（最近 30 天）
    stmt = select(ConversionRates).order_by(desc(ConversionRates.datetime)).limit(30)
    result = await db.execute(stmt)
    conversion_trend = [ConversionRatesOut.model_validate(r).model_dump() for r in reversed(result.scalars().all())]

    # 客单价趋势（最近 30 天）
    stmt = select(AvgOrderValue).order_by(desc(AvgOrderValue.datetime)).limit(30)
    result = await db.execute(stmt)
    avg_trend = [AvgOrderValueOut.model_validate(r).model_dump() for r in reversed(result.scalars().all())]

    # 门店访问排行
    subq = select(func.max(StoreVisitRanking.datetime)).scalar_subquery()
    stmt = select(StoreVisitRanking).where(StoreVisitRanking.datetime == subq).limit(10)
    result = await db.execute(stmt)
    store_visits = [StoreVisitRankingOut.model_validate(r).model_dump() for r in result.scalars().all()]

    # 门店销售排行
    subq = select(func.max(StoreSaleRanking.datetime)).scalar_subquery()
    stmt = select(StoreSaleRanking).where(StoreSaleRanking.datetime == subq).limit(10)
    result = await db.execute(stmt)
    store_sales = [StoreSaleRankingOut.model_validate(r).model_dump() for r in result.scalars().all()]

    # 商品销售排行
    subq = select(func.max(GoodsSaleRanking.datetime)).scalar_subquery()
    stmt = select(GoodsSaleRanking).where(GoodsSaleRanking.datetime == subq).limit(10)
    result = await db.execute(stmt)
    goods_sales = [GoodsSaleRankingOut.model_validate(r).model_dump() for r in result.scalars().all()]

    dashboard = DashboardOut(
        visit_count_trend=visit_trend,
        sale_volume_trend=sale_trend,
        store_sale_today=store_today,
        goods_ranking=goods_rank,
        behavior_stats=behavior,
        conversion_rates_trend=conversion_trend,
        avg_order_value_trend=avg_trend,
        store_visit_ranking=store_visits,
        store_sale_ranking=store_sales,
        goods_sale_ranking=goods_sales,
    )

    return ok(dashboard.model_dump())
