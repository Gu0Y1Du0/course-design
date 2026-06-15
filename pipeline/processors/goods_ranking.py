"""goods_ranking.py — B4: 商品销量 Top10

统计每个窗口内 buy 行为中商品销量前 10 名。

对应原始 Scala: GoodsOrder.scala
  stream.map{x => x.split(",")}
    .filter{x => x.nonEmpty && x.length == 11 && x(7).contains("buy")}
    .map{x => (x(4),1.0)}
    .keyBy(0).timeWindow(Time.minutes(1))
    .process(ProcessWindowFunction)  // 按 goods_no 计数 → 排序 → Top10
    // → sink goods_ranking: (goods_no, sale_count)
"""

from collections import defaultdict
from typing import Iterable

from pyflink.datastream import DataStream
from pyflink.datastream.functions import ProcessWindowFunction
from pyflink.common import Time
from pyflink.datastream.window import TumblingProcessingTimeWindows

from ..utils import extract_goods_count, is_buy, is_valid_record, parse_csv, top_n_by_value


class GoodsTop10WindowFn(ProcessWindowFunction):
    """自定义 Window Function: 窗口内按商品编号汇总 → 排序 → Top10

    对应原始 Scala: GoodsOrder.scala 中的 ProcessWindowFunction
    """

    def process(self, key, context, elements: Iterable) -> Iterable:
        """窗口触发时处理所有元素

        Args:
            key: 窗口的 key（此处为 goods_no 字符串）
            context: 窗口上下文
            elements: 窗口内该 key 对应的所有元素 [(goods_no, count), ...]

        Yields:
            str: Top10 结果字符串（由调用方 sink 解析入库）
        """
        # 汇总: goods_no → 总销量
        goods_counter: dict[str, int] = defaultdict(int)

        for goods_no, count in elements:
            goods_counter[goods_no] += count

        # 排序取 Top10
        top10 = top_n_by_value(goods_counter, n=10)

        for goods_no, total_count in top10:
            yield (goods_no, total_count)


def process_goods_ranking(stream: DataStream) -> DataStream:
    """B4: 商品销量 Top10 计算

    Pipeline:
      parse CSV → filter valid+buy → map (goods_no, 1) →
      keyBy goods_no → TumblingWindow(60s) → process(GoodsTop10WindowFn) →
      (goods_no, sale_count)

    Args:
        stream: 原始日志行 DataStream[str]

    Returns:
        DataStream[tuple[str, int]]: (商品编号, 销售数量)
    """
    return (
        stream
        .map(parse_csv, output_type=None)
        .filter(lambda fields: is_valid_record(fields) and is_buy(fields))
        .map(extract_goods_count, output_type=None)
        .key_by(lambda x: x[0])
        .window(TumblingProcessingTimeWindows.of(Time.seconds(60)))
        .process(GoodsTop10WindowFn(), output_type=None)
    )
