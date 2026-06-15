"use client";

/** LineChart — ECharts 折线图

用于展示访问量/销售额随时间变化趋势。
*/

import ReactECharts from "echarts-for-react";

// eslint-disable-next-line @typescript-eslint/no-explicit-any
interface LineChartProps {
  title: string;
  data: Record<string, any>[];
  xKey: string;
  yKey: string;
  yName?: string;
  loading?: boolean;
}

export function LineChart({ title, data, xKey, yKey, yName, loading }: LineChartProps) {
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
    tooltip: { trigger: "axis" as const },
    xAxis: {
      type: "category" as const,
      data: data.map((d) => d[xKey]),
      axisLabel: { rotate: 45, fontSize: 10 },
    },
    yAxis: {
      type: "value" as const,
      name: yName,
    },
    series: [
      {
        data: data.map((d) => d[yKey]),
        type: "line" as const,
        smooth: true,
        areaStyle: { opacity: 0.1 },
      },
    ],
    grid: { bottom: 80, left: 60, right: 20 },
  };

  return (
    <div className="rounded-xl border bg-white p-4 shadow-sm">
      <ReactECharts option={option} style={{ height: 350 }} />
    </div>
  );
}
