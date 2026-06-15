# log_generator/ — 日志生成模块

模拟电商用户行为日志数据，定时生成 CSV 格式文件供 Flume 采集。

## 技术栈

- Python 3.11+ 标准库 (random, string, time, os, datetime)
- 可选: `schedule` 库用于 Python 原生定时任务

## 目录结构

```
log_generator/
├── AGENTS.md          # 本文件
├── __init__.py
├── generator.py       # 核心生成逻辑 — 单批次生成1000条
├── fields.py          # 字段定义 + 随机策略函数
└── scheduler.py       # 定时任务调度 (crontab 或 schedule)
```

## 字段定义 (11个，逗号分隔)

| 位置 | 字段名 | 类型 | 生成策略 | 说明 |
|------|--------|------|---------|------|
| 0 | rowkey | str | 2位随机数+10位时间戳 | 唯一标识 |
| 1 | username | str | 随机5位字母(首字母大写) | 用户名 |
| 2 | age | int | random(18,60) | 年龄 |
| 3 | sex | str | "man"\|"woman" | 性别 |
| 4 | goods_no | str | 12个预定义编号随机 | 商品编号 |
| 5 | goods_price | float | 1-999整数+0.01-0.99小数 | 商品价格 |
| 6 | store_id | str | 12个预定义门店随机 | 门店编号 |
| 7 | behavior_type | str | pv/buy/cart/fav/scan | 行为类型 |
| 8 | phone | str | 130-199前缀+8位随机数 | 电话号码 |
| 9 | email | str | 用户名@随机域名 | 邮箱 |
| 10 | date | str | 当前时间戳格式化 | 行为日期 |

## 关键代码模板

### fields.py 核心结构
```python
import random
import string
import time

# 预定义数据池
GOODS_NO_LIST = ["220902", "430031", "550012", "650012", "532120",
                 "230121", "250983", "480071", "580016", "950013",
                 "152121", "230121"]
STORE_ID_LIST = ["313012", "313013", "313014", "313015", "313016",
                 "313017", "313018", "313019", "313020", "313021",
                 "313022", "313023"]
BEHAVIOR_TYPES = ["pv", "buy", "cart", "fav", "scan"]
PHONE_PREFIXES = ["130","131","132",...,"199"]
EMAIL_DOMAINS = ["qq.com", "163.com", "gmail.com", "outlook.com"]

def generate_rowkey() -> str:
    """2位随机数 + 10位时间戳，保证唯一"""
    ...

def generate_log_line() -> str:
    """生成一条完整的逗号分隔日志"""
    ...
```

### generator.py 核心结构
```python
def generate_batch(batch_size: int = 1000) -> list[str]:
    """生成一批日志行"""
    return [generate_log_line() for _ in range(batch_size)]

def write_batch(output_dir: str, batch_size: int = 1000) -> str:
    """生成并写入一个日志文件，返回文件路径"""
    timestamp = datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
    filename = f"{output_dir}/{timestamp}.log"
    ...
```

## 目标规则

### 模块目标
生成结构正确、数据合理的电商用户行为模拟日志，供下游 Flume → Kafka → PyFlink 链路消费。

### 量化验收标准
| 维度 | 标准 | 验证方式 |
|------|------|---------|
| 生成速率 | 每 60 秒生成 1000 条 | `scheduler.py` 运行 2 分钟，目录下 ≥ 2 个文件 |
| rowkey 唯一性 | 100% 唯一（100000 条内无碰撞） | `test_fields.py` 批量生成后 set 去重 |
| 字段完整性 | 每条日志 11 个逗号分隔字段，无空字段 | `test_generator.py` 逐条解析检查 |
| 文件写入 | 成功率 100%，文件可读 | 生成后 `cat` 检查内容 |
| CLI 可用 | `python -m log_generator.generator <dir> --batch-size N` | 命令行直接运行 |

### 字段约束
- `rowkey`: 2 位随机数 + 10 位时间戳，杜绝重复
- `goods_price`: 整数部分 1-999 + 小数部分 0.01-0.99（浮点数 2 位精度）
- `behavior_type`: 仅限 pv/buy/cart/fav/scan 五种
- `phone`: 130-199 前缀 + 8 位随机数字（共 11 位）
- `date`: 格式 `yyyy-MM-dd HH:mm:ss`

### 禁止事项
- ❌ 硬编码输出目录路径（从 CLI 参数或环境变量读取）
- ❌ 跳过字段验证直接生成
- ❌ rowkey 使用简单递增（必须保证随机唯一性）

## 依赖管理铁律

**可自由引入：**
- Python 标准库: random, string, time, os, datetime, pathlib
- schedule (如选择 Python 原生调度)

**需要确认：**
- 任何非标准库第三方依赖

## 测试要求

完成本模块功能后必须编写测试，放入 `tests/test_log_generator/`。
至少测试: 字段格式正确性、rowkey 唯一性、文件写入完整性。

```bash
uv run pytest tests/test_log_generator/ -v
```

## 启动命令

```bash
# 方式1: crontab (Linux)
* * * * * uv run python -m log_generator.generator ./data/logs/ 1000

# 方式2: Python scheduler
uv run python -m log_generator.scheduler
```
