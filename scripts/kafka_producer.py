"""kafka_producer.py — 本地 Kafka 生产者（模拟 Flume Spooldir → Kafka）

用途:
  - 本地开发环境中替代 Flume，将 log_generator 生成的日志文件发送到 Kafka
  - 行为模拟 Flume Spooldir Source: 读取目录中的 .log 文件，逐行发送到 Kafka topic "shop"
  - 发送完成后将文件重命名为 .COMPLETED（与 Flume 行为一致）

使用方式:
  # 单次处理（处理目录中所有 .log 文件）
  uv run python scripts/kafka_producer.py --input-dir ./data/logs/

  # 持续监控模式（类似 Flume spooldir）
  uv run python scripts/kafka_producer.py --input-dir ./data/logs/ --watch --interval 5
"""

import argparse
import os
import sys
import time
from datetime import datetime
from typing import Optional


def create_producer(bootstrap_servers: str = "localhost:9092"):
    """创建 Kafka Producer 实例"""
    from confluent_kafka import Producer

    config = {
        "bootstrap.servers": bootstrap_servers,
        "client.id": "local-flume-simulator",
    }
    return Producer(config)


def delivery_report(err, msg) -> None:
    """Kafka 消息投递回调"""
    if err is not None:
        print(f"[kafka_producer] 投递失败: {err}", file=sys.stderr)
    else:
        pass  # 成功消息不打印（避免刷屏）


def send_file(
    producer,
    filepath: str,
    topic: str = "shop",
) -> int:
    """将日志文件的内容逐行发送到 Kafka

    Args:
        producer: confluent_kafka Producer 实例
        filepath: 日志文件路径
        topic: Kafka topic 名称

    Returns:
        发送的消息数
    """
    count = 0
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            producer.produce(topic, value=line.encode("utf-8"), callback=delivery_report)
            count += 1

    producer.flush()
    return count


def mark_completed(filepath: str) -> str:
    """将文件重命名为 .COMPLETED（模拟 Flume 行为）

    Args:
        filepath: 原始文件路径

    Returns:
        重命名后的文件路径
    """
    completed_path = filepath + ".COMPLETED"
    os.rename(filepath, completed_path)
    return completed_path


def process_directory(
    input_dir: str,
    bootstrap_servers: str = "localhost:9092",
    topic: str = "shop",
) -> tuple[int, int]:
    """处理目录中所有 .log 文件，逐行发送到 Kafka

    Args:
        input_dir: 日志文件目录
        bootstrap_servers: Kafka broker 地址
        topic: Kafka topic 名称

    Returns:
        (处理的文件数, 发送的消息数)
    """
    if not os.path.isdir(input_dir):
        print(f"[kafka_producer] 目录不存在: {input_dir}", file=sys.stderr)
        return 0, 0

    # 收集所有 .log 文件（不包括已处理的 .COMPLETED 文件）
    log_files = sorted([
        f for f in os.listdir(input_dir)
        if f.endswith(".log") and not f.endswith(".COMPLETED")
    ])

    if not log_files:
        print("[kafka_producer] 没有待处理的 .log 文件")
        return 0, 0

    producer = create_producer(bootstrap_servers)
    total_files = 0
    total_messages = 0

    for filename in log_files:
        filepath = os.path.join(input_dir, filename)
        count = send_file(producer, filepath, topic)
        completed_path = mark_completed(filepath)
        print(
            f"[kafka_producer] {filename} → {count} 条消息 → {os.path.basename(completed_path)}"
        )
        total_files += 1
        total_messages += count

    return total_files, total_messages


def watch_directory(
    input_dir: str,
    bootstrap_servers: str = "localhost:9092",
    topic: str = "shop",
    interval: int = 5,
) -> None:
    """持续监控目录，发现新 .log 文件时自动发送到 Kafka

    Args:
        input_dir: 日志文件目录
        bootstrap_servers: Kafka broker 地址
        topic: Kafka topic 名称
        interval: 扫描间隔（秒）
    """
    print(
        f"[kafka_producer] 监控模式 — 每 {interval}s 扫描 {input_dir} → Kafka(topic={topic})"
    )
    print("[kafka_producer] 按 Ctrl+C 停止")

    try:
        while True:
            files, messages = process_directory(input_dir, bootstrap_servers, topic)
            if files > 0:
                print(f"[kafka_producer] 本轮处理: {files} 文件, {messages} 条消息")
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\n[kafka_producer] 停止监控")


# CLI 入口
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="本地 Kafka 生产者 — 模拟 Flume Spooldir → Kafka 采集链路"
    )
    parser.add_argument(
        "--input-dir",
        default="./data/logs",
        help="日志文件目录（默认 ./data/logs）",
    )
    parser.add_argument(
        "--bootstrap-servers",
        default="localhost:9092",
        help="Kafka broker 地址（默认 localhost:9092）",
    )
    parser.add_argument(
        "--topic",
        default="shop",
        help="Kafka topic 名称（默认 shop）",
    )
    parser.add_argument(
        "--watch",
        action="store_true",
        help="持续监控模式（默认单次处理）",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=5,
        help="监控模式扫描间隔（秒），默认 5",
    )
    args = parser.parse_args()

    if args.watch:
        watch_directory(args.input_dir, args.bootstrap_servers, args.topic, args.interval)
    else:
        files, messages = process_directory(args.input_dir, args.bootstrap_servers, args.topic)
        print(f"[kafka_producer] 完成 — {files} 个文件, {messages} 条消息 → Kafka topic '{args.topic}'")
