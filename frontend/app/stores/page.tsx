"use client";

/** 门店排行 — B3 门店当日销售 + E5 门店访问 Top10 + E6 门店销售 Top10 */

import { useEffect } from "react";
import { BarChart } from "@/components/BarChart";
import { RankingTable } from "@/components/RankingTable";
import { useDashboardStore } from "@/stores/dashboardStore";

export default function StoresPage() {
  const data = useDashboardStore((s) => s.data);
  const loading = useDashboardStore((s) => s.loading);
  const fetchData = useDashboardStore((s) => s.fetchData);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  return (
    <div className="space-y-6">
      <h2 className="text-xl font-bold">门店分析</h2>

      <BarChart
        title="门店当日销售额"
        data={data?.store_sale_today ?? []}
        xKey="store_id"
        yKey="sale"
        yName="销售额(元)"
        loading={loading}
      />

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <RankingTable
          title="门店访问量 Top10"
          data={data?.store_visit_ranking ?? []}
          columns={[
            { key: "store_id", label: "门店编号" },
            { key: "visit_count", label: "访问量" },
          ]}
          loading={loading}
        />
        <RankingTable
          title="门店销售额 Top10"
          data={(data?.store_sale_ranking ?? []).map((r) => ({
            store_id: r.store_id,
            total_sale: `¥${r.total_sale.toFixed(0)}`,
          }))}
          columns={[
            { key: "store_id", label: "门店编号" },
            { key: "total_sale", label: "销售额" },
          ]}
          loading={loading}
        />
      </div>
    </div>
  );
}
