"""utils.py — 纯 Python 工具函数（无 Flink 依赖，可独立测试）

PyFlink 处理器中所有可测试的纯逻辑提取到此模块。
"""

from typing import Optional


# ============================================================
# CSV 解析与验证
# ============================================================

def parse_csv(line: str) -> list[str]:
    """解析逗号分隔的日志行

    Args:
        line: 原始日志行（逗号分隔）

    Returns:
        字段列表
    """
    return line.split(",")


def is_valid_record(fields: list[str]) -> bool:
    """验证记录是否有完整 11 个字段

    Args:
        fields: parse_csv 输出的字段列表

    Returns:
        字段数 == 11
    """
    return len(fields) == 11


def is_buy(fields: list[str]) -> bool:
    """判断是否为购买行为

    Args:
        fields: 有效记录的字段列表

    Returns:
        behavior_type == "buy"
    """
    return fields[7] == "buy"


# ============================================================
# 字段提取（按索引）
# ============================================================

# 字段索引常量
F_DATE = 10       # 日期时间
F_GOODS_NO = 4    # 商品编号
F_GOODS_PRICE = 5  # 商品价格
F_STORE_ID = 6    # 门店编号
F_BEHAVIOR = 7    # 行为类型


def get_date(fields: list[str]) -> str:
    """提取日期字段"""
    return fields[F_DATE]


def get_price(fields: list[str]) -> float:
    """提取价格字段（转换为 float）

    处理可能的格式异常（如空字符串、非数字），返回 0.0 作为兜底。
    """
    try:
        return float(fields[F_GOODS_PRICE])
    except (ValueError, IndexError):
        return 0.0


def get_goods_no(fields: list[str]) -> str:
    """提取商品编号"""
    return fields[F_GOODS_NO]


def get_store_id(fields: list[str]) -> str:
    """提取门店编号"""
    return fields[F_STORE_ID]


def get_behavior(fields: list[str]) -> str:
    """提取行为类型"""
    return fields[F_BEHAVIOR]


# ============================================================
# B1 每日访问量 — extract: (date, 1.0)
# ============================================================

def extract_date_count(fields: list[str]) -> tuple[str, float]:
    """B1: 提取 (date, 1.0) — 每条记录计为 1 次访问"""
    return (get_date(fields), 1.0)


# ============================================================
# B2 每日销售额 — extract: (date, price) if buy else (date, 0.0)
# ============================================================

def extract_date_sale(fields: list[str]) -> tuple[str, float]:
    """B2: 提取 (date, sale_amount)
    - buy 行为: price
    - 其他行为: 0.0
    """
    if is_buy(fields):
        return (get_date(fields), get_price(fields))
    return (get_date(fields), 0.0)


# ============================================================
# B3 每门店销售额 — extract: ((date, store_id), price)
# ============================================================

def extract_date_store_sale(fields: list[str]) -> tuple[tuple[str, str], float]:
    """B3: 提取 ((date, store_id), price) — 仅用于 buy 记录"""
    return ((get_date(fields), get_store_id(fields)), get_price(fields))


# ============================================================
# B4 商品销量 Top10 — extract: (goods_no, 1)
# ============================================================

def extract_goods_count(fields: list[str]) -> tuple[str, int]:
    """B4: 提取 (goods_no, 1) — 每条 buy 记录计为 1 次销量"""
    return (get_goods_no(fields), 1)


# ============================================================
# Top-N 排序工具
# ============================================================

def top_n_by_value(
    counter: dict[str, float],
    n: int = 10,
) -> list[tuple[str, float]]:
    """对计数器按值降序排列，取前 N 个

    Args:
        counter: {key: count} 字典
        n: 取前 N 个

    Returns:
        [(key, value), ...] 降序排列
    """
    sorted_items = sorted(counter.items(), key=lambda x: x[1], reverse=True)
    return sorted_items[:n]


# ============================================================
# 安全除法（除零保护）
# ============================================================

def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """安全除法，分母为 0 时返回默认值

    Args:
        numerator: 分子
        denominator: 分母
        default: 除零时的默认值

    Returns:
        除法结果或默认值
    """
    if denominator == 0:
        return default
    return numerator / denominator


# ============================================================
# E1+E2 行为类型统计 — extract: (behavior_type, 1)
# ============================================================

def extract_behavior_count(fields: list[str]) -> tuple[str, int]:
    """E1: 提取 (behavior_type, 1) — 每条记录按行为类型计 1 次"""
    return (get_behavior(fields), 1)


# ============================================================
# E3 商品销售额 Top10 — extract: (goods_no, price) for buy
# ============================================================

def extract_goods_sale(fields: list[str]) -> tuple[str, float]:
    """E3: 提取 (goods_no, price) — 仅用于 buy 记录"""
    return (get_goods_no(fields), get_price(fields))


# ============================================================
# E5 门店访问量 Top10 — extract: (store_id, 1)
# ============================================================

def extract_store_visit(fields: list[str]) -> tuple[str, int]:
    """E5: 提取 (store_id, 1) — 每条记录按门店计 1 次访问"""
    return (get_store_id(fields), 1)


# ============================================================
# E6 门店销售额 Top10 — extract: (store_id, price) for buy
# ============================================================

def extract_store_sale(fields: list[str]) -> tuple[str, float]:
    """E6: 提取 (store_id, price) — 仅用于 buy 记录"""
    return (get_store_id(fields), get_price(fields))


# ============================================================
# E7-E9 转化率计算
# ============================================================

def count_by_behavior(records: list[tuple[str, int]]) -> dict[str, int]:
    """按行为类型汇总计数

    Args:
        records: [(behavior_type, count), ...]

    Returns:
        {behavior_type: total_count}
    """
    counter: dict[str, int] = {}
    for behavior, count in records:
        counter[behavior] = counter.get(behavior, 0) + count
    return counter


def compute_conversion_rates(
    behavior_counts: dict[str, int],
) -> dict[str, float]:
    """从行为计数计算转化率 (E7-E9)

    Args:
        behavior_counts: {behavior_type: count} 如 {"pv": 5000, "buy": 350, "cart": 800, "fav": 420}

    Returns:
        {"purchase_rate": 0.07, "cart_rate": 0.16, "fav_rate": 0.084}
    """
    pv = behavior_counts.get("pv", 0)
    buy = behavior_counts.get("buy", 0)
    cart = behavior_counts.get("cart", 0)
    fav = behavior_counts.get("fav", 0)

    return {
        "purchase_rate": safe_divide(buy, pv),
        "cart_rate": safe_divide(cart, pv),
        "fav_rate": safe_divide(fav, pv),
    }


# ============================================================
# E10 客单价
# ============================================================

def compute_avg_order_value(total_sales: float, buy_count: int) -> float:
    """E10: 计算客单价

    Args:
        total_sales: 销售额总和
        buy_count: 购买次数

    Returns:
        avg_order_value = total_sales / buy_count
    """
    return safe_divide(total_sales, buy_count)
