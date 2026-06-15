"""models.py — SQLAlchemy ORM 模型

映射 PyFlink 写入的全部 10 张结果表。
表名与 scripts/init_db.sql 一致，与原 MySQL 表名保持兼容。
"""

from sqlalchemy import Float, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


# ════════════════════════════════════════════════
# 基础指标表 (B1-B4)
# ════════════════════════════════════════════════


class VisitCount(Base):
    """B1: 每日访问量"""
    __tablename__ = "visitcount_everyday"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    datetime: Mapped[str] = mapped_column(String(20))
    visitcount: Mapped[float] = mapped_column(Float)


class SaleVolume(Base):
    """B2: 每日销售额"""
    __tablename__ = "salevolume"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    datetime: Mapped[str] = mapped_column(String(20))
    salevolume: Mapped[float] = mapped_column(Float)


class StoreSale(Base):
    """B3: 每门店每日销售额"""
    __tablename__ = "store_sale"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    datetime: Mapped[str] = mapped_column(String(20))
    store_id: Mapped[str] = mapped_column(String(20))
    sale: Mapped[float] = mapped_column(Float)


# ════════════════════════════════════════════════
# 扩展指标表 (E1-E10)
# ════════════════════════════════════════════════


class BehaviorStats(Base):
    """E1+E2: 行为类型统计"""
    __tablename__ = "behavior_stats"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    datetime: Mapped[str] = mapped_column(String(20))
    behavior_type: Mapped[str] = mapped_column(String(10))
    count: Mapped[int] = mapped_column(Integer)


class GoodsRanking(Base):
    """B4+E4: 商品销量 Top10"""
    __tablename__ = "goods_ranking"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    datetime: Mapped[str] = mapped_column(String(20))
    goods_no: Mapped[str] = mapped_column(String(20))
    sale_count: Mapped[int] = mapped_column(Integer)


class GoodsSaleRanking(Base):
    """E3: 商品销售额 Top10"""
    __tablename__ = "goods_sale_ranking"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    datetime: Mapped[str] = mapped_column(String(20))
    goods_no: Mapped[str] = mapped_column(String(20))
    total_sale: Mapped[float] = mapped_column(Float)


class StoreVisitRanking(Base):
    """E5: 门店访问量 Top10"""
    __tablename__ = "store_visit_ranking"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    datetime: Mapped[str] = mapped_column(String(20))
    store_id: Mapped[str] = mapped_column(String(20))
    visit_count: Mapped[int] = mapped_column(Integer)


class StoreSaleRanking(Base):
    """E6: 门店销售额 Top10"""
    __tablename__ = "store_sale_ranking"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    datetime: Mapped[str] = mapped_column(String(20))
    store_id: Mapped[str] = mapped_column(String(20))
    total_sale: Mapped[float] = mapped_column(Float)


class ConversionRates(Base):
    """E7-E9: 转化率"""
    __tablename__ = "conversion_rates"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    datetime: Mapped[str] = mapped_column(String(20))
    purchase_rate: Mapped[float] = mapped_column(Float, default=0.0)
    cart_rate: Mapped[float] = mapped_column(Float, default=0.0)
    fav_rate: Mapped[float] = mapped_column(Float, default=0.0)


class AvgOrderValue(Base):
    """E10: 客单价"""
    __tablename__ = "avg_order_value"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    datetime: Mapped[str] = mapped_column(String(20))
    avg_value: Mapped[float] = mapped_column(Float)
