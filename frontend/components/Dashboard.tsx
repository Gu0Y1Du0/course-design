"use client";

/** Dashboard — 仪表盘顶层容器

组合所有图表组件，从后端 API 拉取数据，响应式网格布局。
*/

import { useEffect, useState } from "react";

import { fetchMetrics } from "@/lib/api";
import { BarChart } from "./BarChart";
import { LineChart } from "./LineChart";
import { MetricsCard } from "./MetricsCard";
import { PieChart } from "./PieChart";
import { RankingTable } from "./RankingTable";

interface DashboardData {
  visit_count_trend: { datetime: string; visitcount: number }[];
  sale_volume_trend: { datetime: string; salevolume: number }[];
  store_sale_today: { datetime: string; store_id: string; sale: number }[];
  goods_ranking: { goods_no: string; sale_count: number }[];
  behavior_stats: { behavior_type: string; count: number }[];
  conversion_rates: { purchase_rate: number; cart_rate: number; fav_rate: number } | null;
  avg_order_value: { avg_value: number } | null;
  store_visit_ranking: { store_id: string; visit_count: number }[];
  store_sale_ranking: { store_id: string; total_sale: number }[];
  goods_sale_ranking: { goods_no: string; total_sale: number }[];
}

const BEHAVIOR_LABELS: Record<string, string> = {
  pv: "浏览",
  buy: "购买",
  cart: "加购",
  fav: "收藏",
  scan: "扫码",
};

export function Dashboard() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchMetrics<DashboardData>("/metrics/dashboard")
      .then(setData)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  // ── 最新指标值 ──
  const latestVisit = data?.visit_count_trend?.at(-1)?.visitcount ?? "--";
  const latestSale = data?.sale_volume_trend?.at(-1)?.salevolume ?? "--";
  const purchaseRate = data?.conversion_rates
    ? `${(data.conversion_rates.purchase_rate * 100).toFixed(1)}%`
    : "--";
  const avgValue = data?.avg_order_value
    ? `¥${data.avg_order_value.avg_value.toFixed(2)}`
    : "--";

  return (
    <div className="space-y-6">
      {/* ── 顶部 KPI 卡片 ── */}
      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        <MetricsCard title="实时访问量" value={latestVisit} loading={loading} />
        <MetricsCard title="实时销售额" value={latestSale} unit="元" loading={loading} />
        <MetricsCard title="购买转化率" value={purchaseRate} loading={loading} />
        <MetricsCard title="客单价" value={avgValue} loading={loading} />
      </div>

      {/* ── 趋势图 ── */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <LineChart
          title="访问量趋势（最近 30 天）"
          data={data?.visit_count_trend ?? []}
          xKey="datetime"
          yKey="visitcount"
          yName="访问量"
          loading={loading}
        />
        <LineChart
          title="销售额趋势（最近 30 天）"
          data={data?.sale_volume_trend ?? []}
          xKey="datetime"
          yKey="salevolume"
          yName="销售额(元)"
          loading={loading}
        />
      </div>

      {/* ── 行为分布 + 排行 ── */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <PieChart
          title="用户行为类型分布"
          data={
            data?.behavior_stats?.map((b) => ({
              behavior_type: BEHAVIOR_LABELS[b.behavior_type] ?? b.behavior_type,
              count: b.count,
            })) ?? []
          }
          nameKey="behavior_type"
          valueKey="count"
          loading={loading}
        />
        <RankingTable
          title="商品销量 Top10"
          data={data?.goods_ranking ?? []}
          columns={[
            { key: "goods_no", label: "商品编号" },
            { key: "sale_count", label: "销量" },
          ]}
          loading={loading}
        />
      </div>

      {/* ── 门店排行 ── */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <BarChart
          title="门店销售额 Top10"
          data={data?.store_sale_ranking ?? []}
          xKey="store_id"
          yKey="total_sale"
          yName="销售额(元)"
          loading={loading}
        />
        <BarChart
          title="门店访问量 Top10"
          data={data?.store_visit_ranking ?? []}
          xKey="store_id"
          yKey="visit_count"
          yName="访问量"
          loading={loading}
        />
      </div>

      {/* ── 商品销售排行 ── */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <RankingTable
          title="商品销售额 Top10"
          data={data?.goods_sale_ranking ?? []}
          columns={[
            { key: "goods_no", label: "商品编号" },
            { key: "total_sale", label: "销售额(元)" },
          ]}
          loading={loading}
        />
        <BarChart
          title="门店当日销售额"
          data={data?.store_sale_today ?? []}
          xKey="store_id"
          yKey="sale"
          yName="销售额(元)"
          loading={loading}
        />
      </div>
    </div>
  );
}
