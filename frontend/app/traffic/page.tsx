"use client";

/** 流量分析 — B1 访问量趋势 + E1/E2 行为分布 + 行为占比表 */

import { useEffect } from "react";
import { LineChart } from "@/components/LineChart";
import { PieChart } from "@/components/PieChart";
import { RankingTable } from "@/components/RankingTable";
import { useDashboardStore } from "@/stores/dashboardStore";

const B_LABELS: Record<string, string> = {
  pv: "浏览",
  buy: "购买",
  cart: "加购",
  fav: "收藏",
  scan: "扫码",
};

export default function TrafficPage() {
  const data = useDashboardStore((s) => s.data);
  const loading = useDashboardStore((s) => s.loading);
  const fetchData = useDashboardStore((s) => s.fetchData);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const total = (data?.behavior_stats ?? []).reduce((s, b) => s + b.count, 0);

  return (
    <div className="space-y-6">
      <h2 className="text-xl font-bold">流量分析</h2>

      <LineChart
        title="每日访问量趋势"
        data={data?.visit_count_trend ?? []}
        xKey="datetime"
        yKey="visitcount"
        yName="访问量"
        loading={loading}
      />

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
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
        <RankingTable
          title="行为类型统计"
          data={(data?.behavior_stats ?? []).map((b) => ({
            ...b,
            behavior_type: B_LABELS[b.behavior_type] ?? b.behavior_type,
            ratio: total > 0 ? `${((b.count / total) * 100).toFixed(1)}%` : "-",
          }))}
          columns={[
            { key: "behavior_type", label: "行为" },
            { key: "count", label: "次数" },
            { key: "ratio", label: "占比" },
          ]}
          loading={loading}
        />
      </div>
    </div>
  );
}
