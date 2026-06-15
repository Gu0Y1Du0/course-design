"""routers/demo.py — Demo 数据生成

无 PyFlink 数据时提供模拟数据，便于前端开发和演示。
"""

import random
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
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

router = APIRouter(prefix="/demo", tags=["Demo 数据"])

# ── 常量 ──
GOODS_LIST = ["220902", "430031", "550012", "650012", "532120", "230121", "250983", "480071", "580016", "950013"]
STORE_LIST = ["313012", "313013", "313014", "313015", "313016", "313017", "313018", "313019", "313020", "313021"]
BEHAVIORS = ["pv", "buy", "cart", "fav", "scan"]


@router.post("/seed")
async def seed_demo_data(db: AsyncSession = Depends(get_db)):
    """生成最近 30 天的模拟数据"""
    from sqlalchemy import delete

    # 清空旧数据
    tables = [VisitCount, SaleVolume, StoreSale, BehaviorStats, GoodsRanking,
              GoodsSaleRanking, StoreVisitRanking, StoreSaleRanking, ConversionRates, AvgOrderValue]
    for t in tables:
        await db.execute(delete(t))
    await db.commit()

    today = datetime.now()
    base_visit = 12000
    base_sale = 450000.0

    for day_offset in range(30):
        day = today - timedelta(days=day_offset)
        date_str = day.strftime("%Y-%m-%d")
        # 周末流量低 20%
        is_weekend = day.weekday() >= 5
        factor = 0.8 if is_weekend else 1.0

        # B1: 访问量
        visit = int(base_visit * factor * random.uniform(0.85, 1.15))
        db.add(VisitCount(datetime=date_str, visitcount=visit))

        # B2: 销售额
        sale = base_sale * factor * random.uniform(0.85, 1.15)
        db.add(SaleVolume(datetime=date_str, salevolume=round(sale, 2)))

        # B3: 门店销售
        for sid in STORE_LIST:
            store_sale = (sale / len(STORE_LIST)) * random.uniform(0.5, 1.5)
            db.add(StoreSale(datetime=date_str, store_id=sid, sale=round(store_sale, 2)))

        # E1+E2: 行为统计
        behavior_ratios = {"pv": 0.55, "buy": 0.07, "cart": 0.16, "fav": 0.07, "scan": 0.15}
        for btype, ratio in behavior_ratios.items():
            bcount = int(visit * ratio)
            db.add(BehaviorStats(datetime=date_str, behavior_type=btype, count=bcount))

        # E7-E9: 转化率
        db.add(ConversionRates(
            datetime=date_str,
            purchase_rate=round(random.uniform(0.06, 0.09), 4),
            cart_rate=round(random.uniform(0.14, 0.18), 4),
            fav_rate=round(random.uniform(0.06, 0.10), 4),
        ))

        # E10: 客单价
        buy_count = int(visit * 0.07)
        avg_val = sale / buy_count if buy_count > 0 else 0
        db.add(AvgOrderValue(datetime=date_str, avg_value=round(avg_val, 2)))

        # B4+E4: 商品销量 Top10
        goods_volume = sorted([(g, int(visit * 0.07 * random.uniform(0.3, 1.0))) for g in GOODS_LIST], key=lambda x: x[1], reverse=True)
        for gno, cnt in goods_volume:
            db.add(GoodsRanking(datetime=date_str, goods_no=gno, sale_count=cnt))

        # E3: 商品销售额 Top10
        goods_sales = sorted([(g, sale * random.uniform(0.03, 0.18)) for g in GOODS_LIST], key=lambda x: x[1], reverse=True)
        for gno, gsale in goods_sales:
            db.add(GoodsSaleRanking(datetime=date_str, goods_no=gno, total_sale=round(gsale, 2)))

        # E5: 门店访问 Top10
        store_visits = sorted([(s, int(visit * random.uniform(0.03, 0.15))) for s in STORE_LIST], key=lambda x: x[1], reverse=True)
        for sid, vcnt in store_visits:
            db.add(StoreVisitRanking(datetime=date_str, store_id=sid, visit_count=vcnt))

        # E6: 门店销售 Top10
        store_sales = sorted([(s, sale * random.uniform(0.03, 0.18)) for s in STORE_LIST], key=lambda x: x[1], reverse=True)
        for sid, ssale in store_sales:
            db.add(StoreSaleRanking(datetime=date_str, store_id=sid, total_sale=round(ssale, 2)))

    await db.commit()
    return {"code": 200, "message": f"Generated 30 days of demo data", "data": {"days": 30}}
