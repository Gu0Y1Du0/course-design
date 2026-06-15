"""store_sale.py — B3: 每门店每日销售额

按 (日期, 门店) 分组统计 buy 行为的销售额。

对应原始 Scala: StoreSale.scala
  stream.map{x => x.split(",")}
    .filter{x => x.nonEmpty && x.length == 11 && x(7).contains("buy")}
    .map{x => ((x(10),x(6)),x(5).toDouble)}
    .keyBy(0).timeWindow(Time.minutes(1)).sum(1)
    // → sink store_sale: (date, store_id, sale)
"""

from pyflink.datastream import DataStream
from pyflink.common import Time
from pyflink.datastream.window import TumblingProcessingTimeWindows

from ..utils import extract_date_store_sale, is_buy, is_valid_record, parse_csv


def process_store_sale(stream: DataStream) -> DataStream:
    """B3: 每门店销售额计算

    Pipeline:
      parse CSV → filter valid+buy → map ((date, store_id), price) →
      keyBy composite → TumblingWindow(60s) → sum → ((date, store_id), total_sale)

    Args:
        stream: 原始日志行 DataStream[str]

    Returns:
        DataStream[tuple[tuple[str, str], float]]: ((日期, 门店), 销售额)
    """
    return (
        stream
        .map(parse_csv, output_type=None)
        .filter(lambda fields: is_valid_record(fields) and is_buy(fields))
        .map(extract_date_store_sale, output_type=None)
        .key_by(lambda x: x[0])
        .window(TumblingProcessingTimeWindows.of(Time.seconds(60)))
        .sum(1)
    )
