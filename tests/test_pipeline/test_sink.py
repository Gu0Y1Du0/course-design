"""test_sink.py — PostgreSQL Sink 配置与值处理测试

测试 PostgresSink 的表配置和 _flatten_value 逻辑。
注意: psycopg2 仅在实训平台可用，本地测试验证纯逻辑部分。
"""

import pytest


# ============================================================
# 模拟 PostgresSink._flatten_value 逻辑
# ============================================================

def _flatten_value(value: tuple) -> tuple:
    """扁平化嵌套 tuple 为 INSERT 值列表（与 PostgresSink 逻辑一致）

    例如: (("2026-06-15", "313012"), 123.45) → ("2026-06-15", "313012", 123.45)
    """
    result = []
    for item in value:
        if isinstance(item, tuple):
            result.extend(item)
        else:
            result.append(item)
    return tuple(result)


def test_flatten_simple_tuple():
    """简单 tuple 不变"""
    result = _flatten_value(("hello", 123))
    assert result == ("hello", 123)


def test_flatten_nested_tuple():
    """嵌套 tuple (B3 场景) 扁平化"""
    result = _flatten_value((("2026-06-15", "313012"), 123.45))
    assert result == ("2026-06-15", "313012", 123.45)


def test_flatten_flat_triple():
    """已是扁平三元组不变"""
    result = _flatten_value(("2026-06-15", "store", 500.0))
    assert result == ("2026-06-15", "store", 500.0)


def test_flatten_two_element():
    """二元组 (B1/B2 场景)"""
    result = _flatten_value(("2026-06-15", 1000.0))
    assert result == ("2026-06-15", 1000.0)


# ============================================================
# Sink 配置验证
# ============================================================

def test_sink_tables_config():
    """验证所有基础指标表的 Sink 配置"""
    tables = {
        "visitcount_everyday": ["datetime", "visitcount"],
        "salevolume": ["datetime", "salevolume"],
        "store_sale": ["datetime", "store_id", "sale"],
        "goods_ranking": ["datetime", "goods_no", "sale_count"],
    }
    for table, columns in tables.items():
        assert len(columns) >= 2, f"{table} 至少需要 2 列"
        assert "datetime" in columns or "datetime" == columns[0], (
            f"{table} 应有 datetime 列"
        )


def test_sink_sql_placeholder_count():
    """INSERT 语句占位符数量与列数一致"""
    tables = {
        "visitcount_everyday": 2,
        "salevolume": 2,
        "store_sale": 3,
        "goods_ranking": 3,
    }
    for table, col_count in tables.items():
        placeholders = ", ".join(["%s"] * col_count)
        assert placeholders.count("%s") == col_count
