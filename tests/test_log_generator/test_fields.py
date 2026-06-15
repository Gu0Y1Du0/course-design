"""test_fields.py — 字段生成函数测试

测试 log_generator/fields.py 中所有 11 个字段生成函数的正确性。
覆盖: 正常输入、边界情况、唯一性验证。
"""

import pytest
from log_generator.fields import (
    BEHAVIOR_TYPES,
    GOODS_NO_LIST,
    PHONE_PREFIXES,
    STORE_ID_LIST,
    generate_age,
    generate_behavior_type,
    generate_date,
    generate_email,
    generate_goods_no,
    generate_goods_price,
    generate_log_line,
    generate_phone,
    generate_rowkey,
    generate_sex,
    generate_store_id,
    generate_username,
)


# === rowkey 测试 ===

def test_rowkey_format():
    """rowkey 应为 12 位数字字符串（2位随机+10位时间戳）"""
    rowkey = generate_rowkey()
    assert len(rowkey) == 12, f"rowkey 长度应为 12，实际为 {len(rowkey)}"
    assert rowkey.isdigit(), f"rowkey 应全为数字，实际为 {rowkey}"


def test_rowkey_uniqueness():
    """10000 条 rowkey 应全部唯一"""
    keys = [generate_rowkey() for _ in range(10000)]
    assert len(keys) == len(set(keys)), (
        f"10000 条 rowkey 中有 {len(keys) - len(set(keys))} 个重复"
    )


# === 基础字段测试 ===

def test_username_format():
    """用户名: 首字母大写 + 4 位小写"""
    username = generate_username()
    assert len(username) == 5
    assert username[0].isupper()
    assert username[1:].islower()


def test_age_range():
    """年龄应在 18-60 之间"""
    ages = [int(generate_age()) for _ in range(1000)]
    assert all(18 <= a <= 60 for a in ages), f"年龄超范围: {min(ages)}-{max(ages)}"


def test_sex_valid():
    """性别应为 man 或 woman"""
    sexes = [generate_sex() for _ in range(100)]
    assert all(s in ("man", "woman") for s in sexes)


def test_goods_no_from_pool():
    """商品编号应来自预定义列表"""
    goods_nos = [generate_goods_no() for _ in range(100)]
    assert all(g in GOODS_NO_LIST for g in goods_nos)


def test_goods_price_range():
    """商品价格应在 1.00-999.99 之间，精度 2 位"""
    prices = [float(generate_goods_price()) for _ in range(1000)]
    assert all(1.00 <= p <= 999.99 for p in prices), (
        f"价格超范围: {min(prices)}-{max(prices)}"
    )


def test_goods_price_format():
    """商品价格应为 2 位小数"""
    price = generate_goods_price()
    parts = price.split(".")
    assert len(parts) == 2
    assert len(parts[1]) == 2


def test_store_id_from_pool():
    """门店编号应来自预定义列表"""
    store_ids = [generate_store_id() for _ in range(100)]
    assert all(s in STORE_ID_LIST for s in store_ids)


def test_behavior_type_valid():
    """行为类型仅限 pv/buy/cart/fav/scan"""
    behaviors = [generate_behavior_type() for _ in range(100)]
    assert all(b in BEHAVIOR_TYPES for b in behaviors)


def test_phone_format():
    """电话号码: 11 位数字，130-199 前缀"""
    phones = [generate_phone() for _ in range(100)]
    for p in phones:
        assert len(p) == 11, f"号码长度应为 11: {p}"
        assert p.isdigit(), f"号码应全为数字: {p}"
        prefix = p[:3]
        assert prefix in PHONE_PREFIXES, f"前缀 {prefix} 不在允许范围"


def test_email_format():
    """邮箱格式: 用户名@域名"""
    email = generate_email("TestUser")
    assert "@" in email
    assert email == "testuser@" + email.split("@")[1]
    local, domain = email.split("@")
    assert local.islower()
    assert "." in domain


def test_date_format():
    """日期格式: YYYY-MM-DD-HH-MM-SS"""
    date_str = generate_date()
    parts = date_str.split("-")
    assert len(parts) == 6, f"日期应有 6 段: {date_str}"
    assert len(parts[0]) == 4  # 年份


# === 完整日志行测试 ===

def test_log_line_field_count():
    """每条日志应有 11 个逗号分隔字段"""
    lines = [generate_log_line() for _ in range(100)]
    for line in lines:
        fields = line.split(",")
        assert len(fields) == 11, f"字段数应为 11，实际 {len(fields)}: {line[:50]}..."


def test_log_line_no_empty_fields():
    """日志行不应有空字段"""
    lines = [generate_log_line() for _ in range(1000)]
    for line in lines:
        fields = line.split(",")
        for i, f in enumerate(fields):
            assert f.strip(), f"第 {i} 个字段为空: {line[:80]}"


def test_log_line_rowkey_unique_in_batch():
    """同一批次中 rowkey 应唯一"""
    lines = [generate_log_line() for _ in range(5000)]
    rowkeys = [l.split(",")[0] for l in lines]
    assert len(rowkeys) == len(set(rowkeys)), "批次中存在重复 rowkey"
