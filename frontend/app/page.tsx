"use client";

/** 总览 — KPI 卡片 + 访问趋势 + 行为分布 */

import { useEffect } from "react";
import { BarChart } from "@/components/BarChart";
import { LineChart } from "@/components/LineChart";
import { MetricsCard } from "@/components/MetricsCard";
import { PieChart } from "@/components/PieChart";
import { useDashboardStore } from "@/stores/dashboardStore";

const B_LABELS: Record<string, string> = {
  pv: "浏览",
  buy: "购买",
  cart: "加购",
  fav: "收藏",
  scan: "扫码",
};

export default function OverviewPage() {
  const data = useDashboardStore((s) => s.data);
  const loading = useDashboardStore((s) => s.loading);
  const fetchData = useDashboardStore((s) => s.fetchData);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const latestVisit = data?.visit_count_trend?.at(-1)?.visitcount ?? "--";
  const latestSale = data?.sale_volume_trend?.at(-1)?.salevolume ?? "--";
  const purchaseRate = data?.conversion_rates_trend?.length
    ? `${(data.conversion_rates_trend.at(-1)!.purchase_rate * 100).toFixed(1)}%`
    : "--";
  const avgValue = data?.avg_order_value_trend?.length
    ? `¥${data.avg_order_value_trend.at(-1)!.avg_value.toFixed(0)}`
    : "--";

  return (
    <div className="space-y-6">
      <h2 className="text-xl font-bold">仪表盘总览</h2>

      {/* KPI */}
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <MetricsCard title="实时访问量" value={latestVisit} loading={loading} />
        <MetricsCard title="实时销售额" value={latestSale} unit="元" loading={loading} />
        <MetricsCard title="购买转化率" value={purchaseRate} loading={loading} />
        <MetricsCard title="客单价" value={avgValue} loading={loading} />
      </div>

      {/* 趋势 + 行为 */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <LineChart
          title="访问量趋势 (30天)"
          data={data?.visit_count_trend ?? []}
          xKey="datetime"
          yKey="visitcount"
          yName="访问量"
          loading={loading}
        />
        <PieChart
          title="行为类型分布"
          data={(data?.behavior_stats ?? []).map((b) => ({
            behavior_type: B_LABELS[b.behavior_type] ?? b.behavior_type,
            count: b.count,
          }))}
          nameKey="behavior_type"
          valueKey="count"
          loading={loading}
        />
      </div>

      {/* 销售额趋势 */}
      <LineChart
        title="销售额趋势 (30天)"
        data={data?.sale_volume_trend ?? []}
        xKey="datetime"
        yKey="salevolume"
        yName="销售额(元)"
        loading={loading}
      />
    </div>
  );
}
