"""main.py — PyFlink Job 入口

组装 Kafka Source + 4 个基础指标 Processor + 10 个扩展指标 Processor +
PostgreSQL Sink，启动 Flink 流处理任务。

对应原始 Scala: SaleVolumn.scala + StoreSale.scala + GoodsOrder.scala 的 main 函数
扩展指标: 基于基础指标的窗口聚合模式扩展
"""

import os

from pyflink.datastream import StreamExecutionEnvironment

from .source import create_kafka_source
from .processors.visit_count import process_visit_count
from .processors.sale_volume import process_sale_volume
from .processors.store_sale import process_store_sale
from .processors.goods_ranking import process_goods_ranking
from .processors.extensions import (
    process_avg_order_value,
    process_behavior_stats,
    process_conversion_rates,
    process_goods_sale_ranking,
    process_store_sale_ranking,
    process_store_visit_ranking,
)
from .sinks.postgres_sink import PostgresSink


def main():
    """启动电商实时分析 Flink Job — 基础指标 (B1-B4) + 扩展指标 (E1-E10)

    环境变量:
        KAFKA_BOOTSTRAP_SERVERS: Kafka broker 地址（默认 localhost:9092）
        DATABASE_URL: PostgreSQL 连接 URL
    """
    # ── 配置 ──
    bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
    db_url = os.getenv(
        "DATABASE_URL",
        "postgresql://ecommerce:ecommerce123@localhost:5432/ecommerce_realtime",
    )

    # ── 创建执行环境 ──
    env = StreamExecutionEnvironment.get_execution_environment()
    env.set_parallelism(1)

    # ── Kafka Source ──
    raw_stream = create_kafka_source(
        env,
        bootstrap_servers=bootstrap_servers,
        topic="shop",
        group_id="fk_shop",
    )

    # ════════════════════════════════════════════════════════
    # 基础指标 B1-B4
    # ════════════════════════════════════════════════════════

    # B1: 每日访问量
    process_visit_count(raw_stream).add_sink(
        PostgresSink(
            table="visitcount_everyday",
            columns=["datetime", "visitcount"],
            db_url=db_url,
        )
    )

    # B2: 每日销售额
    process_sale_volume(raw_stream).add_sink(
        PostgresSink(
            table="salevolume",
            columns=["datetime", "salevolume"],
            db_url=db_url,
        )
    )

    # B3: 每门店每日销售额
    process_store_sale(raw_stream).add_sink(
        PostgresSink(
            table="store_sale",
            columns=["datetime", "store_id", "sale"],
            db_url=db_url,
        )
    )

    # B4: 商品销量 Top10
    process_goods_ranking(raw_stream).add_sink(
        PostgresSink(
            table="goods_ranking",
            columns=["datetime", "goods_no", "sale_count"],
            db_url=db_url,
        )
    )

    # ════════════════════════════════════════════════════════
    # 扩展指标 E1-E10
    # ════════════════════════════════════════════════════════

    # E1+E2: 行为类型统计 + 占比
    process_behavior_stats(raw_stream).add_sink(
        PostgresSink(
            table="behavior_stats",
            columns=["datetime", "behavior_type", "count"],
            db_url=db_url,
        )
    )

    # E3: 商品销售额 Top10
    process_goods_sale_ranking(raw_stream).add_sink(
        PostgresSink(
            table="goods_sale_ranking",
            columns=["datetime", "goods_no", "total_sale"],
            db_url=db_url,
        )
    )

    # E4: 商品销量 Top10 (复用 B4 逻辑，写入同一张表 goods_ranking)
    # B4 已处理，此处不再重复

    # E5: 门店访问量 Top10
    process_store_visit_ranking(raw_stream).add_sink(
        PostgresSink(
            table="store_visit_ranking",
            columns=["datetime", "store_id", "visit_count"],
            db_url=db_url,
        )
    )

    # E6: 门店销售额 Top10
    process_store_sale_ranking(raw_stream).add_sink(
        PostgresSink(
            table="store_sale_ranking",
            columns=["datetime", "store_id", "total_sale"],
            db_url=db_url,
        )
    )

    # E7-E9: 转化率 (购买/加购/收藏)
    process_conversion_rates(raw_stream).add_sink(
        PostgresSink(
            table="conversion_rates",
            columns=["datetime", "purchase_rate", "cart_rate", "fav_rate"],
            db_url=db_url,
        )
    )

    # E10: 客单价
    process_avg_order_value(raw_stream).add_sink(
        PostgresSink(
            table="avg_order_value",
            columns=["datetime", "avg_value"],
            db_url=db_url,
        )
    )

    # ── 执行 ──
    env.execute("Ecommerce Realtime Analysis - All Metrics")


if __name__ == "__main__":
    main()
