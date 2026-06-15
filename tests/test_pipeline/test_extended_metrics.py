"""test_extended_metrics.py — 扩展指标 E1-E10 业务逻辑测试

测试 pipeline/utils.py 中扩展指标相关的纯逻辑函数。
"""

import pytest
from pipeline.utils import (
    compute_avg_order_value,
    compute_conversion_rates,
    count_by_behavior,
    extract_behavior_count,
    extract_goods_sale,
    extract_store_sale,
    extract_store_visit,
    safe_divide,
    top_n_by_value,
)


# ============================================================
# E1+E2: 行为类型统计
# ============================================================

FIELDS_PV = ["", "", "", "", "", "", "", "pv", "", "", "2026-06-15"]
FIELDS_BUY = ["", "", "", "", "220902", "100.0", "313012", "buy", "", "", "2026-06-15"]
FIELDS_CART = ["", "", "", "", "", "", "", "cart", "", "", "2026-06-15"]
FIELDS_FAV = ["", "", "", "", "", "", "", "fav", "", "", "2026-06-15"]
FIELDS_SCAN = ["", "", "", "", "", "", "", "scan", "", "", "2026-06-15"]


def test_extract_behavior_count():
    """E1: 各行为类型提取"""
    assert extract_behavior_count(FIELDS_PV) == ("pv", 1)
    assert extract_behavior_count(FIELDS_BUY) == ("buy", 1)
    assert extract_behavior_count(FIELDS_CART) == ("cart", 1)
    assert extract_behavior_count(FIELDS_FAV) == ("fav", 1)


def test_count_by_behavior():
    """E1: 行为类型汇总"""
    records = [
        ("pv", 1), ("pv", 1), ("pv", 1), ("pv", 1), ("pv", 1),  # 5 pv
        ("buy", 1), ("buy", 1), ("buy", 1),  # 3 buy
        ("cart", 1), ("cart", 1),  # 2 cart
        ("fav", 1),  # 1 fav
    ]
    counts = count_by_behavior(records)
    assert counts == {"pv": 5, "buy": 3, "cart": 2, "fav": 1}


def test_count_by_behavior_empty():
    """空列表返回空字典"""
    assert count_by_behavior([]) == {}


# ============================================================
# E3: 商品销售额提取
# ============================================================

def test_extract_goods_sale():
    """E3: 提取商品编号+价格"""
    assert extract_goods_sale(FIELDS_BUY) == ("220902", 100.0)


# ============================================================
# E5: 门店访问量提取
# ============================================================

def test_extract_store_visit():
    """E5: 提取门店编号+计数"""
    assert extract_store_visit(FIELDS_BUY) == ("313012", 1)
    assert extract_store_visit(FIELDS_PV) == ("", 1)  # store_id 在第 6 位


# ============================================================
# E6: 门店销售额提取
# ============================================================

def test_extract_store_sale():
    """E6: 提取门店编号+价格"""
    assert extract_store_sale(FIELDS_BUY) == ("313012", 100.0)


# ============================================================
# E7-E9: 转化率计算
# ============================================================

def test_compute_conversion_rates_normal():
    """正常场景"""
    counts = {"pv": 10000, "buy": 700, "cart": 1600, "fav": 840}
    rates = compute_conversion_rates(counts)
    assert rates["purchase_rate"] == 0.07
    assert rates["cart_rate"] == 0.16
    assert rates["fav_rate"] == pytest.approx(0.084)


def test_compute_conversion_rates_zero_pv():
    """pv=0 时所有转化率为 0（除零保护）"""
    counts = {"pv": 0, "buy": 0, "cart": 0, "fav": 0}
    rates = compute_conversion_rates(counts)
    assert rates["purchase_rate"] == 0.0
    assert rates["cart_rate"] == 0.0
    assert rates["fav_rate"] == 0.0


def test_compute_conversion_rates_missing_keys():
    """缺少某些行为类型"""
    counts = {"pv": 5000, "buy": 500}
    rates = compute_conversion_rates(counts)
    assert rates["purchase_rate"] == 0.1  # 500/5000
    assert rates["cart_rate"] == 0.0  # 默认 0
    assert rates["fav_rate"] == 0.0  # 默认 0


def test_compute_conversion_rates_all_buy():
    """极端情况: 所有人都是购买"""
    counts = {"pv": 100, "buy": 100}
    rates = compute_conversion_rates(counts)
    assert rates["purchase_rate"] == 1.0


# ============================================================
# E10: 客单价
# ============================================================

def test_compute_avg_order_value():
    """正常计算"""
    assert compute_avg_order_value(10000.0, 100) == 100.0


def test_compute_avg_order_value_zero_buy():
    """buy_count=0 时返回 0（除零保护）"""
    assert compute_avg_order_value(5000.0, 0) == 0.0


def test_compute_avg_order_value_fractional():
    """小数结果"""
    avg = compute_avg_order_value(1000.0, 3)
    assert avg == pytest.approx(333.33, rel=0.01)


# ============================================================
# E3/E5/E6 Top-N 排序测试
# ============================================================

def test_top_n_goods_sale():
    """E3: 商品销售额 Top3"""
    from collections import defaultdict

    # 模拟窗口内的 (goods_no, price) 记录
    records = [
        ("220902", 100.0),
        ("430031", 200.0),
        ("220902", 150.0),  # 220902 total: 250
        ("550012", 50.0),
        ("430031", 300.0),  # 430031 total: 500
        ("650012", 75.0),
    ]
    counter = defaultdict(float)
    for goods, price in records:
        counter[goods] += price
    top3 = top_n_by_value(counter, n=3)
    assert top3 == [("430031", 500.0), ("220902", 250.0), ("650012", 75.0)]


def test_top_n_store_visit():
    """E5: 门店访问量 Top3"""
    from collections import defaultdict

    records = [
        ("313012", 1), ("313012", 1), ("313012", 1),  # 3
        ("313015", 1), ("313015", 1),  # 2
        ("313020", 1),  # 1
    ]
    counter = defaultdict(int)
    for store, cnt in records:
        counter[store] += cnt
    top2 = top_n_by_value(counter, n=2)
    assert top2[0][0] == "313012"
    assert top2[0][1] == 3


# ============================================================
# 集成: 完整窗口模拟
# ============================================================

def test_full_window_conversion_rates():
    """模拟转化率窗口: 完整的 E7-E9 计算管道"""
    # 模拟 60s 窗口内的行为记录
    window_behaviors = (
        ["pv"] * 5000
        + ["buy"] * 350
        + ["cart"] * 800
        + ["fav"] * 420
        + ["scan"] * 1000
    )

    # 转为 (behavior_type, 1) 格式
    records = [(b, 1) for b in window_behaviors]
    counts = count_by_behavior(records)
    rates = compute_conversion_rates(counts)

    assert rates["purchase_rate"] == 0.07  # 350/5000
    assert rates["cart_rate"] == 0.16  # 800/5000
    assert rates["fav_rate"] == pytest.approx(0.084)  # 420/5000
    assert counts["scan"] == 1000  # scan 也被统计但不算转化率


def test_avg_order_value_from_behavior_counts():
    """E10: 从行为计数的完整窗口模拟"""
    # 模拟 buy 行为的 (date, price) 记录
    buy_records = [
        ("2026-06-15", 50.0),
        ("2026-06-15", 100.0),
        ("2026-06-15", 75.0),
        ("2026-06-15", 25.0),
    ]
    total_sales = sum(p for _, p in buy_records)
    buy_count = len(buy_records)
    avg = compute_avg_order_value(total_sales, buy_count)
    assert avg == 62.5  # 250/4
