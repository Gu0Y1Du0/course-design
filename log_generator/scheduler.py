"""scheduler.py — 定时任务调度器

支持两种调度方式:
  1. Linux crontab (生产环境推荐)
  2. Python schedule 库 (开发环境、跨平台)
"""

import signal
import sys
import time
from typing import NoReturn

import schedule

from .generator import write_batch


def run_scheduler(
    output_dir: str,
    interval_seconds: int = 60,
    batch_size: int = 1000,
) -> NoReturn:
    """定时调度日志生成任务

    Args:
        output_dir: 日志文件输出目录
        interval_seconds: 调度间隔（秒），默认 60
        batch_size: 每批生成的行数，默认 1000
    """
    schedule.every(interval_seconds).seconds.do(
        write_batch, output_dir=output_dir, batch_size=batch_size
    )

    print(
        f"[scheduler] 启动 — 每 {interval_seconds}s 生成 {batch_size} 条日志 → {output_dir}"
    )
    print("[scheduler] 按 Ctrl+C 停止")

    # 优雅退出
    def _handle_exit(signum: int, frame) -> None:
        print("\n[scheduler] 收到停止信号，正在退出...")
        sys.exit(0)

    signal.signal(signal.SIGINT, _handle_exit)
    signal.signal(signal.SIGTERM, _handle_exit)

    while True:
        schedule.run_pending()
        time.sleep(1)


# CLI 入口
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="电商日志定时调度器 — 按固定间隔自动生成日志文件"
    )
    parser.add_argument(
        "--output-dir",
        default="./data/logs",
        help="日志文件输出目录（默认 ./data/logs）",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=60,
        help="生成间隔（秒），默认 60",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=1000,
        help="每批生成的行数（默认 1000）",
    )
    args = parser.parse_args()
    run_scheduler(args.output_dir, args.interval, args.batch_size)
