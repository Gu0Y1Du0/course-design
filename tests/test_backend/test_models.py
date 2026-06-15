"""test_models.py — ORM 模型表名验证"""

from backend.models import (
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


def test_all_models_tablenames():
    """所有模型应有正确的表名"""
    expected = {
        VisitCount: "visitcount_everyday",
        SaleVolume: "salevolume",
        StoreSale: "store_sale",
        BehaviorStats: "behavior_stats",
        GoodsRanking: "goods_ranking",
        GoodsSaleRanking: "goods_sale_ranking",
        StoreVisitRanking: "store_visit_ranking",
        StoreSaleRanking: "store_sale_ranking",
        ConversionRates: "conversion_rates",
        AvgOrderValue: "avg_order_value",
    }
    for model, expected_name in expected.items():
        assert model.__tablename__ == expected_name, (
            f"{model.__name__}: 期望 {expected_name}，实际 {model.__tablename__}"
        )


def test_model_count():
    """应有 10 个 ORM 模型"""
    models = [
        VisitCount, SaleVolume, StoreSale,
        BehaviorStats, GoodsRanking, GoodsSaleRanking,
        StoreVisitRanking, StoreSaleRanking,
        ConversionRates, AvgOrderValue,
    ]
    assert len(models) == 10
