"""generator.py — 批量日志文件生成器

读取 fields.py 的字段生成函数，批量生成指定数量的日志行并写入文件。
"""

import os
from datetime import datetime

from .fields import generate_log_line


def generate_batch(batch_size: int = 1000) -> list[str]:
    """生成一批日志行

    Args:
        batch_size: 每批生成的行数

    Returns:
        日志行列表，每行为逗号分隔的字符串
    """
    return [generate_log_line() for _ in range(batch_size)]


def write_batch(output_dir: str, batch_size: int = 1000) -> str:
    """生成一批日志并写入文件

    Args:
        output_dir: 输出目录路径
        batch_size: 每批行数

    Returns:
        生成的文件路径
    """
    os.makedirs(output_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d-%H-%M-%S-%f")
    filename = f"{timestamp}.log"
    filepath = os.path.join(output_dir, filename)

    lines = generate_batch(batch_size)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"[generator] 生成 {batch_size} 条日志 → {filepath}")
    return filepath


# TODO: CLI 入口
# if __name__ == "__main__":
#     import argparse
#     parser = argparse.ArgumentParser()
#     parser.add_argument("output_dir")
#     parser.add_argument("--batch-size", type=int, default=1000)
#     args = parser.parse_args()
#     write_batch(args.output_dir, args.batch_size)


# CLI 入口
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="电商用户行为日志生成器 — 批量生成模拟日志文件"
    )
    parser.add_argument(
        "output_dir",
        help="日志文件输出目录",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=1000,
        help="每批生成的行数（默认 1000）",
    )
    args = parser.parse_args()
    write_batch(args.output_dir, args.batch_size)
