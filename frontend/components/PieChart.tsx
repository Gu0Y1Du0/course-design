"use client";

/** PieChart — ECharts 饼图

用于展示用户行为类型占比分析。
*/

import ReactECharts from "echarts-for-react";

// eslint-disable-next-line @typescript-eslint/no-explicit-any
interface PieChartProps {
  title: string;
  data: Record<string, any>[];
  nameKey: string;
  valueKey: string;
  loading?: boolean;
}

export function PieChart({ title, data, nameKey, valueKey, loading }: PieChartProps) {
  if (loading) {
    return (
      <div className="animate-pulse rounded-xl border bg-white p-4 shadow-sm">
        <div className="mb-4 h-5 w-32 rounded bg-gray-200" />
        <div className="h-[300px] w-full rounded bg-gray-100" />
      </div>
    );
  }

  if (data.length === 0) {
    return (
      <div className="flex h-[350px] items-center justify-center rounded-xl border bg-white p-4 shadow-sm">
        <p className="text-gray-400">暂无数据</p>
      </div>
    );
  }

  const option = {
    title: { text: title, left: "center", textStyle: { fontSize: 14 } },
    tooltip: { trigger: "item" as const },
    legend: { bottom: 0, type: "scroll" as const },
    series: [
      {
        type: "pie" as const,
        radius: ["40%", "70%"],
        center: ["50%", "45%"],
        data: data.map((d) => ({
          name: String(d[nameKey]),
          value: d[valueKey],
        })),
        label: { show: true, formatter: "{b}\n{d}%" },
      },
    ],
  };

  return (
    <div className="rounded-xl border bg-white p-4 shadow-sm">
      <ReactECharts option={option} style={{ height: 350 }} />
    </div>
  );
}
