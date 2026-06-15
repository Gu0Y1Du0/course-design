"""extensions.py — E1-E10: 全部 10 项扩展指标

扩展指标清单:
  E1:  行为类型统计    — COUNT by behavior_type
  E2:  行为占比分析    — 各类型 / 总量
  E3:  商品销售额Top10 — SUM(price) by goods_no
  E4:  商品销量Top10   — COUNT(buy) by goods_no (复用 B4 逻辑)
  E5:  门店访问量Top10 — COUNT by store_id
  E6:  门店销售额Top10 — SUM(price) by store_id
  E7:  购买转化率      — buy_count / pv_count
  E8:  加购转化率      — cart_count / pv_count
  E9:  收藏转化率      — fav_count / pv_count
  E10: 客单价          — total_sales / buy_count
"""

from collections import defaultdict
from typing import Iterable

from pyflink.datastream import DataStream
from pyflink.datastream.functions import ProcessWindowFunction
from pyflink.common import Time
from pyflink.datastream.window import TumblingProcessingTimeWindows

from ..utils import (
    compute_avg_order_value,
    compute_conversion_rates,
    count_by_behavior,
    extract_behavior_count,
    extract_goods_sale,
    extract_store_sale,
    extract_store_visit,
    is_buy,
    is_valid_record,
    parse_csv,
    safe_divide,
    top_n_by_value,
)


# ============================================================
# Custom Window Functions for Top-N metrics
# ============================================================

class _TopNSumWindowFn(ProcessWindowFunction):
    """通用 Top-N Window Function: 窗口内按 key 累加 → 排序 → TopN

    用于 E3 (商品销售额), E5 (门店访问量), E6 (门店销售额)
    """

    def __init__(self, n: int = 10):
        super().__init__()
        self.n = n

    def process(self, key, context, elements: Iterable) -> Iterable:
        counter: dict[str, float] = defaultdict(float)
        for k, v in elements:
            counter[k] += v
        top = top_n_by_value(counter, self.n)
        for k, v in top:
            yield (k, v)


# ============================================================
# E1+E2: 行为类型统计 + 占比
# ============================================================

def process_behavior_stats(stream: DataStream) -> DataStream:
    """E1+E2: 行为类型统计

    Pipeline:
      parse CSV → filter valid → map (behavior_type, 1) → keyBy type →
      TumblingWindow(60s) → sum → (behavior_type, count)

    占比计算由下游（后端 API）完成：
      ratio = type_count / sum(all type_counts)

    Args:
        stream: 原始日志行 DataStream[str]

    Returns:
        DataStream[tuple[str, int]]: (行为类型, 计数)
    """
    return (
        stream
        .map(parse_csv, output_type=None)
        .filter(is_valid_record)
        .map(extract_behavior_count, output_type=None)
        .key_by(lambda x: x[0])
        .window(TumblingProcessingTimeWindows.of(Time.seconds(60)))
        .sum(1)
    )


# ============================================================
# E3: 商品销售额 Top10
# ============================================================

def process_goods_sale_ranking(stream: DataStream) -> DataStream:
    """E3: 商品销售额 Top10

    Pipeline:
      parse CSV → filter valid+buy → map (goods_no, price) →
      keyBy goods_no → TumblingWindow(60s) → process(TopNSumWindowFn) →
      (goods_no, total_sale)

    Args:
        stream: 原始日志行 DataStream[str]

    Returns:
        DataStream[tuple[str, float]]: (商品编号, 销售额)
    """
    return (
        stream
        .map(parse_csv, output_type=None)
        .filter(lambda fields: is_valid_record(fields) and is_buy(fields))
        .map(extract_goods_sale, output_type=None)
        .key_by(lambda x: x[0])
        .window(TumblingProcessingTimeWindows.of(Time.seconds(60)))
        .process(_TopNSumWindowFn(n=10), output_type=None)
    )


# ============================================================
# E4: 商品销量 Top10 (复用 B4 — goods_ranking)
# ============================================================

# E4 直接复用 pipeline.processors.goods_ranking.process_goods_ranking
# 在 main.py 中通过不同的 Sink 表名区分 (goods_ranking 表同时服务 B4 和 E4)


# ============================================================
# E5: 门店访问量 Top10
# ============================================================

def process_store_visit_ranking(stream: DataStream) -> DataStream:
    """E5: 门店访问量 Top10

    Pipeline:
      parse CSV → filter valid → map (store_id, 1) →
      keyBy store_id → TumblingWindow(60s) → process(TopNSumWindowFn) →
      (store_id, visit_count)

    Args:
        stream: 原始日志行 DataStream[str]

    Returns:
        DataStream[tuple[str, int]]: (门店编号, 访问量)
    """
    return (
        stream
        .map(parse_csv, output_type=None)
        .filter(is_valid_record)
        .map(extract_store_visit, output_type=None)
        .key_by(lambda x: x[0])
        .window(TumblingProcessingTimeWindows.of(Time.seconds(60)))
        .process(_TopNSumWindowFn(n=10), output_type=None)
    )


# ============================================================
# E6: 门店销售额 Top10
# ============================================================

def process_store_sale_ranking(stream: DataStream) -> DataStream:
    """E6: 门店销售额 Top10

    Pipeline:
      parse CSV → filter valid+buy → map (store_id, price) →
      keyBy store_id → TumblingWindow(60s) → process(TopNSumWindowFn) →
      (store_id, total_sale)

    Args:
        stream: 原始日志行 DataStream[str]

    Returns:
        DataStream[tuple[str, float]]: (门店编号, 销售额)
    """
    return (
        stream
        .map(parse_csv, output_type=None)
        .filter(lambda fields: is_valid_record(fields) and is_buy(fields))
        .map(extract_store_sale, output_type=None)
        .key_by(lambda x: x[0])
        .window(TumblingProcessingTimeWindows.of(Time.seconds(60)))
        .process(_TopNSumWindowFn(n=10), output_type=None)
    )


# ============================================================
# E7-E9: 转化率 (购买/加购/收藏)
# ============================================================

class ConversionRateWindowFn(ProcessWindowFunction):
    """窗口内统计所有行为类型，计算转化率

    收集窗口内所有元素 → 按 behavior_type 计数 → 计算三个转化率
    """

    def process(self, key, context, elements: Iterable) -> Iterable:
        # 收集窗口内所有 (behavior_type, count) 记录
        records = list(elements)
        behavior_counts = count_by_behavior(records)
        rates = compute_conversion_rates(behavior_counts)

        # 返回三元组: (purchase_rate, cart_rate, fav_rate)
        yield (rates["purchase_rate"], rates["cart_rate"], rates["fav_rate"])


def process_conversion_rates(stream: DataStream) -> DataStream:
    """E7-E9: 转化率计算

    Pipeline:
      parse CSV → filter valid → map (behavior_type, 1) →
      keyBy constant → TumblingWindow(60s) →
      process(ConversionRateWindowFn) → (purchase_rate, cart_rate, fav_rate)

    注意: key_by 使用常量将所有数据路由到同一窗口，便于统计全局比例。

    Args:
        stream: 原始日志行 DataStream[str]

    Returns:
        DataStream[tuple[float, float, float]]: (购买转化率, 加购转化率, 收藏转化率)
    """
    return (
        stream
        .map(parse_csv, output_type=None)
        .filter(is_valid_record)
        .map(extract_behavior_count, output_type=None)
        .key_by(lambda x: "__global__")  # 全局窗口
        .window(TumblingProcessingTimeWindows.of(Time.seconds(60)))
        .process(ConversionRateWindowFn(), output_type=None)
    )


# ============================================================
# E10: 客单价
# ============================================================

class AvgOrderValueWindowFn(ProcessWindowFunction):
    """窗口内统计 buy 行为的总销售额和购买次数，计算客单价"""

    def process(self, key, context, elements: Iterable) -> Iterable:
        total_sales = 0.0
        buy_count = 0

        # elements 来自 stream 的 map 结果: (price, is_buy_flag)
        # 但实际上我们需要区分。更简洁的方式：从上游同时传 price 和 count
        # 这里假设 elements 是 buy 行为的 (date, price) 记录
        for _, price in elements:
            total_sales += price
            buy_count += 1

        avg_value = compute_avg_order_value(total_sales, buy_count)
        yield (avg_value,)


def process_avg_order_value(stream: DataStream) -> DataStream:
    """E10: 客单价

    Pipeline:
      parse CSV → filter valid+buy → map (date, price) →
      keyBy date → TumblingWindow(60s) → process(AvgOrderValueWindowFn) →
      (avg_value,)

    Args:
        stream: 原始日志行 DataStream[str]

    Returns:
        DataStream[tuple[float]]: (客单价,)
    """
    return (
        stream
        .map(parse_csv, output_type=None)
        .filter(lambda fields: is_valid_record(fields) and is_buy(fields))
        .map(lambda fields: (fields[10], float(fields[5])), output_type=None)
        .key_by(lambda x: x[0])
        .window(TumblingProcessingTimeWindows.of(Time.seconds(60)))
        .process(AvgOrderValueWindowFn(), output_type=None)
    )
