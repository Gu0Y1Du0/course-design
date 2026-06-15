"""postgres_sink.py — 通用 PostgreSQL Sink

将流计算结果写入 PostgreSQL 的自定义 RichSinkFunction。

对应原始 Scala: SaleSQLSink.scala + StoreSQLSink.scala（泛型统一实现）
"""

from typing import Any

import psycopg2
from pyflink.datastream.functions import RichSinkFunction


class PostgresSink(RichSinkFunction):
    """通用 PostgreSQL Sink — 替代 SaleSQLSink + StoreSQLSink

    通过构造函数传入表名和列名，适配不同指标表的写入。
    使用 psycopg2 参数化查询防止 SQL 注入。包含事务回滚异常处理。

    使用示例:
        sink = PostgresSink(
            table="visitcount_everyday",
            columns=["datetime", "visitcount"],
            db_url="postgresql://ecommerce:ecommerce123@localhost:5432/ecommerce_realtime",
        )
        stream.add_sink(sink)
    """

    def __init__(self, table: str, columns: list[str], db_url: str):
        """初始化 Sink

        Args:
            table: 目标表名
            columns: 列名列表（顺序需与流数据字段一致）
            db_url: PostgreSQL 连接 URL
        """
        self.table = table
        self.columns = columns
        self.db_url = db_url
        self.connection: Any = None
        self.cursor: Any = None

    def open(self, runtime_context) -> None:
        """打开数据库连接（RichSinkFunction 生命周期方法）"""
        self.connection = psycopg2.connect(self.db_url)
        self.connection.autocommit = False
        self.cursor = self.connection.cursor()

    def invoke(self, value, context) -> None:
        """写入一条记录到数据库

        Args:
            value: 流数据元素（tuple 类型），格式与 columns 参数对应
                   支持嵌套 tuple 如 ((date, store_id), sale)
            context: Flink sink context
        """
        # 构建参数化 INSERT 语句
        placeholders = ", ".join(["%s"] * len(self.columns))
        col_names = ", ".join(self.columns)
        sql = f"INSERT INTO {self.table} ({col_names}) VALUES ({placeholders})"

        # 提取值：tuple 扁平化处理复合 key
        if isinstance(value, tuple):
            values = self._flatten_value(value)
        else:
            values = (str(value),)

        try:
            self.cursor.execute(sql, values)
            self.connection.commit()
        except Exception:
            self.connection.rollback()
            raise

    def _flatten_value(self, value: tuple) -> tuple:
        """扁平化嵌套 tuple 为 INSERT 值列表

        例如: (("2026-06-15", "313012"), 123.45) → ("2026-06-15", "313012", 123.45)
              ("2026-06-15", 500.0) → ("2026-06-15", 500.0)
        """
        result = []
        for item in value:
            if isinstance(item, tuple):
                result.extend(item)
            else:
                result.append(item)
        return tuple(result)

    def close(self) -> None:
        """关闭数据库连接（RichSinkFunction 生命周期方法）"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
