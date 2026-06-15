"""visit_count.py — B1: 每日访问量

统计每日所有行为类型的总访问量。

对应原始 Scala: SaleVolumn.scala 中 visitcount_everyday 的写入逻辑
  stream.map(x => x.split(","))
    .filter(x => x.nonEmpty && x.length == 11)
    .map{x => if(x(7).contains("buy"))(x(10),(x(5).toDouble,1.0))
              else (x(10),(0.0,1.0))}
    .keyBy(0).timeWindow(Time.minutes(1))
    .reduce((x,y)=>(x._1,(x._2._1+y._2._1,x._2._2+y._2._2)))
    // → sink visitcount_everyday: (date, visitCount)
"""

from pyflink.datastream import DataStream
from pyflink.common import Time
from pyflink.datastream.window import TumblingProcessingTimeWindows

from ..utils import extract_date_count, is_valid_record, parse_csv


def process_visit_count(stream: DataStream) -> DataStream:
    """B1: 每日访问量计算

    Pipeline:
      parse CSV → filter valid → map (date, 1.0) → keyBy date →
      TumblingWindow(60s) → sum → (date, total_visits)

    Args:
        stream: 原始日志行 DataStream[str]

    Returns:
        DataStream[tuple[str, float]]: (日期, 访问量)
    """
    return (
        stream
        .map(parse_csv, output_type=None)
        .filter(is_valid_record)
        .map(extract_date_count, output_type=None)
        .key_by(lambda x: x[0])
        .window(TumblingProcessingTimeWindows.of(Time.seconds(60)))
        .sum(1)
    )
