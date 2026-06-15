"""test_parsing.py — CSV 解析与数据验证测试

测试 pipeline/utils.py 中的解析、过滤、字段提取函数。
覆盖: 正常输入、边界情况、错误处理。
"""

import pytest
from pipeline.utils import (
    extract_date_count,
    extract_date_sale,
    extract_date_store_sale,
    extract_goods_count,
    get_behavior,
    get_date,
    get_goods_no,
    get_price,
    get_store_id,
    is_buy,
    is_valid_record,
    parse_csv,
)


# ============================================================
# parse_csv 测试
# ============================================================

def test_parse_csv_normal():
    """正常 11 字段 CSV 解析"""
    line = "rk,user,25,man,G001,99.99,S001,pv,13800138000,test@qq.com,2026-06-15 10:00:00"
    fields = parse_csv(line)
    assert len(fields) == 11
    assert fields[0] == "rk"
    assert fields[10] == "2026-06-15 10:00:00"


def test_parse_csv_with_prices():
    """价格字段正确解析"""
    line = "rk,user,25,man,220902,456.78,313012,buy,13800138000,test@qq.com,2026-06-15 10:00:00"
    fields = parse_csv(line)
    assert fields[5] == "456.78"
    assert fields[6] == "313012"


# ============================================================
# is_valid_record 测试
# ============================================================

def test_is_valid_record_true():
    """11 字段记录有效"""
    assert is_valid_record(["a"] * 11) is True


def test_is_valid_record_false_short():
    """少于 11 字段无效"""
    assert is_valid_record(["a"] * 10) is False


def test_is_valid_record_false_long():
    """多于 11 字段无效"""
    assert is_valid_record(["a"] * 12) is False


def test_is_valid_record_empty():
    """空列表无效"""
    assert is_valid_record([]) is False


# ============================================================
# is_buy 测试
# ============================================================

def test_is_buy_true():
    """behavior_type=buy 返回 True"""
    fields = ["", "", "", "", "", "", "", "buy", "", "", ""]
    assert is_buy(fields) is True


def test_is_buy_false_pv():
    """behavior_type=pv 返回 False"""
    fields = ["", "", "", "", "", "", "", "pv", "", "", ""]
    assert is_buy(fields) is False


def test_is_buy_false_cart():
    """behavior_type=cart 返回 False"""
    fields = ["", "", "", "", "", "", "", "cart", "", "", ""]
    assert is_buy(fields) is False


# ============================================================
# 字段提取测试
# ============================================================

FIXTURE_FIELDS = [
    "rk",
    "TestU",
    "30",
    "man",
    "220902",
    "123.45",
    "313012",
    "buy",
    "13800138000",
    "test@qq.com",
    "2026-06-15-10-00-00",
]


def test_get_date():
    assert get_date(FIXTURE_FIELDS) == "2026-06-15-10-00-00"


def test_get_price():
    assert get_price(FIXTURE_FIELDS) == 123.45


def test_get_price_invalid():
    """无效价格返回 0.0"""
    fields = ["", "", "", "", "", "not_a_number", "", "", "", "", ""]
    assert get_price(fields) == 0.0


def test_get_goods_no():
    assert get_goods_no(FIXTURE_FIELDS) == "220902"


def test_get_store_id():
    assert get_store_id(FIXTURE_FIELDS) == "313012"


def test_get_behavior():
    assert get_behavior(FIXTURE_FIELDS) == "buy"


# ============================================================
# B1-B4 提取函数测试
# ============================================================

def test_extract_date_count():
    """B1: 每条记录计为 1 次访问"""
    result = extract_date_count(FIXTURE_FIELDS)
    assert result == ("2026-06-15-10-00-00", 1.0)


def test_extract_date_sale_buy():
    """B2: buy 行为提取价格"""
    result = extract_date_sale(FIXTURE_FIELDS)
    assert result == ("2026-06-15-10-00-00", 123.45)


def test_extract_date_sale_non_buy():
    """B2: 非 buy 行为提取 0.0"""
    fields = FIXTURE_FIELDS.copy()
    fields[7] = "pv"
    result = extract_date_sale(fields)
    assert result == ("2026-06-15-10-00-00", 0.0)


def test_extract_date_store_sale():
    """B3: buy 行为提取复合 key + 价格"""
    result = extract_date_store_sale(FIXTURE_FIELDS)
    assert result == (("2026-06-15-10-00-00", "313012"), 123.45)


def test_extract_goods_count():
    """B4: 提取商品编号 + 计数 1"""
    result = extract_goods_count(FIXTURE_FIELDS)
    assert result == ("220902", 1)


# ============================================================
# 与 log_generator 真实数据集成测试
# ============================================================

def test_parse_real_log_line():
    """用 log_generator 真实数据验证解析管道"""
    from log_generator.fields import generate_log_line

    for _ in range(100):
        line = generate_log_line()
        fields = parse_csv(line)
        # 验证
        assert is_valid_record(fields), f"字段数: {len(fields)}"
        # B1
        date, count = extract_date_count(fields)
        assert isinstance(date, str)
        assert count == 1.0
        # B2
        date2, sale = extract_date_sale(fields)
        assert isinstance(sale, float)
        assert sale >= 0.0
        # B4
        goods, cnt = extract_goods_count(fields)
        assert isinstance(goods, str)
        assert cnt == 1
