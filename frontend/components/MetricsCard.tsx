"use client";

/** MetricsCard — 指标卡片

展示单个 KPI 指标（访问量 / 销售额 / 转化率等）。
支持 loading 骨架屏和数值格式化。
*/

interface MetricsCardProps {
  title: string;
  value: string | number;
  unit?: string;
  loading?: boolean;
}

export function MetricsCard({ title, value, unit, loading }: MetricsCardProps) {
  if (loading) {
    return (
      <div className="animate-pulse rounded-xl border bg-white p-4 shadow-sm">
        <div className="mb-2 h-4 w-20 rounded bg-gray-200" />
        <div className="h-8 w-28 rounded bg-gray-200" />
      </div>
    );
  }

  return (
    <div className="rounded-xl border bg-white p-4 shadow-sm transition-shadow hover:shadow-md">
      <p className="text-sm text-gray-500">{title}</p>
      <p className="mt-1 text-2xl font-bold tabular-nums">
        {value}
        {unit && <span className="ml-1 text-sm font-normal text-gray-400">{unit}</span>}
      </p>
    </div>
  );
}
