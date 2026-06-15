"""fields.py — 日志字段定义与随机生成策略

每个字段有独立生成函数，便于扩展新字段或修改生成规则。
字段顺序（11个，逗号分隔）：
  0: rowkey        2位随机数+10位时间戳
  1: username      随机5位字母（首字母大写）
  2: age           18-60随机
  3: sex           man/woman
  4: goods_no      12个预定义商品编号随机
  5: goods_price   1-999整数 + 0.01-0.99小数
  6: store_id      12个预定义门店随机
  7: behavior_type pv/buy/cart/fav/scan
  8: phone         130-199前缀 + 8位随机数字
  9: email         用户名@随机域名
 10: date          当前时间戳格式化
"""

import random
import string
import time

# === 预定义数据池 ===

GOODS_NO_LIST = [
    "220902", "430031", "550012", "650012", "532120",
    "230121", "250983", "480071", "580016", "950013",
    "152121", "230121",
]

STORE_ID_LIST = [
    "313012", "313013", "313014", "313015", "313016",
    "313017", "313018", "313019", "313020", "313021",
    "313022", "313023",
]

BEHAVIOR_TYPES = ["pv", "buy", "cart", "fav", "scan"]

PHONE_PREFIXES = [
    "130", "131", "132", "133", "134", "135", "136", "137", "138", "139",
    "150", "151", "152", "153", "155", "156", "157", "158", "159",
    "180", "181", "182", "183", "184", "185", "186", "187", "188", "189",
    "170", "171", "172", "173", "174", "175", "176", "177", "178", "179",
    "190", "191", "192", "193", "195", "196", "197", "198", "199",
]

EMAIL_DOMAINS = ["qq.com", "163.com", "gmail.com", "outlook.com", "126.com", "sina.com"]

UPPER_LETTERS = string.ascii_uppercase
LOWER_LETTERS = string.ascii_lowercase
DIGITS = string.digits

# 已生成的 rowkey 缓存（保证唯一性）
_rowkey_cache: set[str] = set()


def _random_sample(pool: list | str, length: int) -> str:
    """从指定序列随机选取 length 个元素组成字符串"""
    return "".join(random.sample(pool, length))


def generate_rowkey() -> str:
    """生成唯一 rowkey: 2位随机数(补零) + 10位时间戳"""
    while True:
        num = str(random.randint(0, 99)).zfill(2)
        timestamp = str(int(time.time()))
        rowkey = num + timestamp
        if rowkey not in _rowkey_cache:
            _rowkey_cache.add(rowkey)
            return rowkey


def generate_username() -> str:
    """随机用户名: 首字母大写 + 4位小写字母"""
    first = random.choice(UPPER_LETTERS)
    rest = _random_sample(LOWER_LETTERS, 4)
    return first + rest


def generate_age() -> str:
    """随机年龄: 18-60"""
    return str(random.randint(18, 60))


def generate_sex() -> str:
    """随机性别"""
    return random.choice(["man", "woman"])


def generate_goods_no() -> str:
    """随机商品编号"""
    return random.choice(GOODS_NO_LIST)


def generate_goods_price() -> str:
    """随机商品价格: 1-999.01-999.99"""
    price_int = random.randint(1, 999)
    price_decimal = random.randint(1, 99) * 0.01
    return f"{price_int + price_decimal:.2f}"


def generate_store_id() -> str:
    """随机门店编号"""
    return random.choice(STORE_ID_LIST)


def generate_behavior_type() -> str:
    """随机行为类型"""
    return random.choice(BEHAVIOR_TYPES)


def generate_phone() -> str:
    """随机电话号码: 3位前缀 + 8位数字"""
    prefix = random.choice(PHONE_PREFIXES)
    suffix = "".join(random.choices(DIGITS, k=8))
    return prefix + suffix


def generate_email(username: str) -> str:
    """根据用户名生成邮箱"""
    domain = random.choice(EMAIL_DOMAINS)
    return f"{username.lower()}@{domain}"


def generate_date() -> str:
    """当前日期字符串: YYYY-MM-DD-HH-MM-SS"""
    return time.strftime("%Y-%m-%d-%H-%M-%S", time.localtime())


def generate_log_line() -> str:
    """生成一条完整的逗号分隔日志行"""
    rowkey = generate_rowkey()
    username = generate_username()
    age = generate_age()
    sex = generate_sex()
    goods_no = generate_goods_no()
    goods_price = generate_goods_price()
    store_id = generate_store_id()
    behavior_type = generate_behavior_type()
    phone = generate_phone()
    email = generate_email(username)
    date = generate_date()

    return ",".join([
        rowkey, username, age, sex, goods_no, goods_price,
        store_id, behavior_type, phone, email, date,
    ])
