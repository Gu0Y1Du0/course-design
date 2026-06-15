"""test_basic_metrics.py — 基础指标业务逻辑测试

测试 B1-B4 的核心聚合算法（窗口聚合 + Top10 排序）。
"""

import pytest
from pipeline.utils import safe_divide, top_n_by_value


# ============================================================
# top_n_by_value 测试
# ============================================================

def test_top_n_basic():
    """基本 Top N 排序"""
    counter = {"a": 5, "b": 3, "c": 10, "d": 1}
    result = top_n_by_value(counter, n=3)
    assert result == [("c", 10), ("a", 5), ("b", 3)]


def test_top_n_exact():
    """N 等于元素数量"""
    counter = {"a": 5, "b": 3}
    result = top_n_by_value(counter, n=2)
    assert len(result) == 2


def test_top_n_more_than_elements():
    """N 大于元素数量，返回所有元素"""
    counter = {"a": 5, "b": 3}
    result = top_n_by_value(counter, n=10)
    assert len(result) == 2


def test_top_n_empty():
    """空字典返回空列表"""
    result = top_n_by_value({}, n=10)
    assert result == []


def test_top_n_single():
    """单元素字典"""
    result = top_n_by_value({"only": 100}, n=10)
    assert result == [("only", 100)]


def test_top_n_tie_breaker():
    """同值时的稳定性"""
    counter = {"a": 5, "b": 5, "c": 3}
    result = top_n_by_value(counter, n=2)
    # 同值情况下任一在前均可
    assert len(result) == 2
    assert result[0][1] == 5
    assert result[1][1] == 5


def test_top_n_int_values():
    """整数值 Top N"""
    counter = {"goods_1": 150, "goods_2": 89, "goods_3": 200, "goods_4": 45}
    result = top_n_by_value(counter, n=2)
    assert result == [("goods_3", 200), ("goods_1", 150)]


# ============================================================
# safe_divide 测试
# ============================================================

def test_safe_divide_normal():
    """正常除法"""
    assert safe_divide(10.0, 2.0) == 5.0


def test_safe_divide_zero_denominator():
    """分母为 0 返回默认值"""
    assert safe_divide(10.0, 0.0) == 0.0


def test_safe_divide_zero_default():
    """自定义默认值"""
    assert safe_divide(10.0, 0.0, default=-1.0) == -1.0


def test_safe_divide_int():
    """整数除法"""
    assert safe_divide(10, 4) == 2.5


# ============================================================
# 窗口聚合逻辑测试（模拟 Flink 窗口）
# ============================================================

def test_visit_count_aggregation():
    """模拟 B1 窗口聚合: 所有记录 sum count"""
    # 模拟窗口内的记录: [(date, count), ...]
    window_records = [
        ("2026-06-15", 1.0),
        ("2026-06-15", 1.0),
        ("2026-06-15", 1.0),
        ("2026-06-15", 1.0),
        ("2026-06-15", 1.0),
    ]
    total = sum(c for _, c in window_records)
    assert total == 5.0


def test_sale_volume_aggregation():
    """模拟 B2 窗口聚合: buy 的价格求和，非 buy 为 0.0"""
    window_records = [
        ("2026-06-15", 100.0),
        ("2026-06-15", 0.0),  # pv
        ("2026-06-15", 50.0),
        ("2026-06-15", 0.0),  # cart
        ("2026-06-15", 25.0),
    ]
    total = sum(c for _, c in window_records)
    assert total == 175.0


def test_store_sale_aggregation():
    """模拟 B3 窗口聚合: 按 (date, store_id) 分组 sum price"""
    # store 313012 的记录
    store_a = [
        (("2026-06-15", "313012"), 100.0),
        (("2026-06-15", "313012"), 50.0),
    ]
    # store 313015 的记录
    store_b = [
        (("2026-06-15", "313015"), 200.0),
    ]
    total_a = sum(c for _, c in store_a)
    total_b = sum(c for _, c in store_b)
    assert total_a == 150.0
    assert total_b == 200.0


def test_goods_ranking_aggregation():
    """模拟 B4 窗口聚合: 按 goods_no 计数 → 排序 → Top10"""
    records = [
        ("220902", 1),
        ("430031", 1),
        ("220902", 1),
        ("550012", 1),
        ("220902", 1),  # 220902: 3
        ("430031", 1),  # 430031: 2
        ("650012", 1),  # 650012: 1
    ]
    # 手动聚合
    counter = {}
    for goods, cnt in records:
        counter[goods] = counter.get(goods, 0) + cnt
    # Top2
    top2 = top_n_by_value(counter, n=2)
    assert top2 == [("220902", 3), ("430031", 2)]


# ============================================================
# B3 复合 key 测试
# ============================================================

def test_composite_key_grouping():
    """B3 复合 key (date, store_id) 的正确分组"""
    from collections import defaultdict

    raw = [
        (("2026-06-15", "313012"), 100.0),
        (("2026-06-15", "313012"), 50.0),
        (("2026-06-15", "313015"), 200.0),
        (("2026-06-16", "313012"), 75.0),
    ]

    aggregated = defaultdict(float)
    for key, value in raw:
        aggregated[key] += value

    assert aggregated[("2026-06-15", "313012")] == 150.0
    assert aggregated[("2026-06-15", "313015")] == 200.0
    assert aggregated[("2026-06-16", "313012")] == 75.0
    # 共 3 个不同的 (date, store) 组合
    assert len(aggregated) == 3
