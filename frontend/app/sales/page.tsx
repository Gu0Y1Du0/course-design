"use client";

/** 销售分析 — B2 销售额趋势 + E7-E9 转化率 + E10 客单价 */

import { useEffect } from "react";
import { LineChart } from "@/components/LineChart";
import { MetricsCard } from "@/components/MetricsCard";
import { useDashboardStore } from "@/stores/dashboardStore";

export default function SalesPage() {
  const data = useDashboardStore((s) => s.data);
  const loading = useDashboardStore((s) => s.loading);
  const fetchData = useDashboardStore((s) => s.fetchData);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  return (
    <div className="space-y-6">
      <h2 className="text-xl font-bold">销售分析</h2>

      {/* 转化率 KPI */}
      <div className="grid grid-cols-3 gap-4">
        <MetricsCard
          title="购买转化率"
          value={
            data?.conversion_rates_trend?.length
              ? `${(data.conversion_rates_trend.at(-1)!.purchase_rate * 100).toFixed(1)}%`
              : "--"
          }
          loading={loading}
        />
        <MetricsCard
          title="加购转化率"
          value={
            data?.conversion_rates_trend?.length
              ? `${(data.conversion_rates_trend.at(-1)!.cart_rate * 100).toFixed(1)}%`
              : "--"
          }
          loading={loading}
        />
        <MetricsCard
          title="收藏转化率"
          value={
            data?.conversion_rates_trend?.length
              ? `${(data.conversion_rates_trend.at(-1)!.fav_rate * 100).toFixed(1)}%`
              : "--"
          }
          loading={loading}
        />
      </div>

      <LineChart
        title="每日销售额趋势"
        data={data?.sale_volume_trend ?? []}
        xKey="datetime"
        yKey="salevolume"
        yName="销售额(元)"
        loading={loading}
      />

      <LineChart
        title="客单价趋势"
        data={data?.avg_order_value_trend ?? []}
        xKey="datetime"
        yKey="avg_value"
        yName="客单价(元)"
        loading={loading}
      />
    </div>
  );
}
