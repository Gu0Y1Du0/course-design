"""sale_volume.py — B2: 每日销售额

统计每日 buy 行为的总销售额。

对应原始 Scala: SaleVolumn.scala 中 salevolume 的写入逻辑
  // 同一条流，map 判断 buy 提取 price，非 buy 为 0.0
  // → sink salevolume: (date, totalSales)
"""

from pyflink.datastream import DataStream
from pyflink.common import Time
from pyflink.datastream.window import TumblingProcessingTimeWindows

from ..utils import extract_date_sale, is_valid_record, parse_csv


def process_sale_volume(stream: DataStream) -> DataStream:
    """B2: 每日销售额计算

    Pipeline:
      parse CSV → filter valid → map (date, sale_amount) → keyBy date →
      TumblingWindow(60s) → sum → (date, total_sales)

    Args:
        stream: 原始日志行 DataStream[str]

    Returns:
        DataStream[tuple[str, float]]: (日期, 销售额)
    """
    return (
        stream
        .map(parse_csv, output_type=None)
        .filter(is_valid_record)
        .map(extract_date_sale, output_type=None)
        .key_by(lambda x: x[0])
        .window(TumblingProcessingTimeWindows.of(Time.seconds(60)))
        .sum(1)
    )
