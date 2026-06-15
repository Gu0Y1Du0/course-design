"""routers/realtime.py — SSE 实时数据推送

Server-Sent Events 端点，每 5 秒从数据库拉取最新指标推送给前端。
前端通过 EventSource API 接收更新。

事件类型:
  - visit-update: 最新访问量
  - sale-update: 最新销售额
  - ranking-update: 最新商品 Top10
"""

import asyncio
import json

from fastapi import APIRouter
from sqlalchemy import desc, func, select
from sse_starlette.sse import EventSourceResponse

from ..database import async_session
from ..models import GoodsRanking, SaleVolume, VisitCount

router = APIRouter(prefix="/realtime", tags=["实时推送"])


@router.get("/stream")
async def stream():
    """SSE 实时数据流"""

    async def event_generator():
        while True:
            try:
                async with async_session() as db:
                    # 最新访问量
                    stmt = (
                        select(VisitCount)
                        .order_by(desc(VisitCount.datetime))
                        .limit(1)
                    )
                    result = await db.execute(stmt)
                    visit = result.scalars().first()
                    if visit:
                        yield {
                            "event": "visit-update",
                            "data": json.dumps({
                                "datetime": visit.datetime,
                                "visitcount": visit.visitcount,
                            }, ensure_ascii=False),
                        }

                    # 最新销售额
                    stmt = (
                        select(SaleVolume)
                        .order_by(desc(SaleVolume.datetime))
                        .limit(1)
                    )
                    result = await db.execute(stmt)
                    sale = result.scalars().first()
                    if sale:
                        yield {
                            "event": "sale-update",
                            "data": json.dumps({
                                "datetime": sale.datetime,
                                "salevolume": sale.salevolume,
                            }, ensure_ascii=False),
                        }

                    # 最新商品 Top10
                    subq = select(func.max(GoodsRanking.datetime)).scalar_subquery()
                    stmt = (
                        select(GoodsRanking)
                        .where(GoodsRanking.datetime == subq)
                        .order_by(desc(GoodsRanking.sale_count))
                        .limit(10)
                    )
                    result = await db.execute(stmt)
                    rankings = [
                        {"goods_no": r.goods_no, "sale_count": r.sale_count}
                        for r in result.scalars().all()
                    ]
                    yield {
                        "event": "ranking-update",
                        "data": json.dumps({"goods_ranking": rankings}, ensure_ascii=False),
                    }

            except Exception as e:
                yield {
                    "event": "error",
                    "data": json.dumps({"message": str(e)}),
                }

            await asyncio.sleep(5)  # 每 5 秒推送一次

    return EventSourceResponse(event_generator())
