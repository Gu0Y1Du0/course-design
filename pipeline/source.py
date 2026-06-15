"""source.py — Kafka Source Connector

从 Kafka topic "shop" 消费电商日志数据，生成 PyFlink DataStream。

对应原始 Scala: 各 Job 中的 FlinkKafkaConsumer 创建逻辑
"""

from pyflink.datastream import StreamExecutionEnvironment
from pyflink.datastream.connectors.kafka import FlinkKafkaConsumer
from pyflink.common.serialization import SimpleStringSchema


def create_kafka_source(
    env: StreamExecutionEnvironment,
    bootstrap_servers: str = "localhost:9092",
    topic: str = "shop",
    group_id: str = "fk_shop",
):
    """创建 Kafka Source，从 topic "shop" 消费日志数据

    Args:
        env: Flink StreamExecutionEnvironment
        bootstrap_servers: Kafka broker 地址
        topic: Kafka topic 名称
        group_id: Consumer Group ID

    Returns:
        DataStream[str]: 原始日志行流
    """
    props = {
        "bootstrap.servers": bootstrap_servers,
        "group.id": group_id,
    }

    consumer = FlinkKafkaConsumer(
        topics=topic,
        deserialization_schema=SimpleStringSchema(),
        properties=props,
    )
    # 从最早 offset 开始消费，确保不丢历史数据
    consumer.set_start_from_earliest()

    return env.add_source(consumer, "Kafka Source - shop")
