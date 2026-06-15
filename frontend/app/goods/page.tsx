"use client";

/** 商品排行 — B4 商品销量 Top10 + E3 商品销售额 Top10 + E4 */

import { useEffect } from "react";
import { BarChart } from "@/components/BarChart";
import { RankingTable } from "@/components/RankingTable";
import { useDashboardStore } from "@/stores/dashboardStore";

export default function GoodsPage() {
  const data = useDashboardStore((s) => s.data);
  const loading = useDashboardStore((s) => s.loading);
  const fetchData = useDashboardStore((s) => s.fetchData);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  return (
    <div className="space-y-6">
      <h2 className="text-xl font-bold">🛒 商品分析</h2>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <RankingTable
          title="商品销量 Top10"
          data={data?.goods_ranking ?? []}
          columns={[
            { key: "goods_no", label: "商品编号" },
            { key: "sale_count", label: "销量" },
          ]}
          loading={loading}
        />
        <RankingTable
          title="商品销售额 Top10"
          data={(data?.goods_sale_ranking ?? []).map((r) => ({
            ...r,
            total_sale: `¥${Number(r.total_sale).toFixed(0)}`,
          }))}
          columns={[
            { key: "goods_no", label: "商品编号" },
            { key: "total_sale", label: "销售额" },
          ]}
          loading={loading}
        />
      </div>

      <BarChart
        title="商品销售额对比"
        data={data?.goods_sale_ranking ?? []}
        xKey="goods_no"
        yKey="total_sale"
        yName="销售额(元)"
        loading={loading}
      />
    </div>
  );
}
