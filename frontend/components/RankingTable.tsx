"use client";

/** RankingTable — TopN 排行榜表格

用于展示商品销量/销售额排行、门店访问/销售排行等。
*/

interface Column {
  key: string;
  label: string;
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
interface RankingTableProps {
  title: string;
  data: Record<string, any>[];
  columns: Column[];
  loading?: boolean;
}

export function RankingTable({ title, data, columns, loading }: RankingTableProps) {
  if (loading) {
    return (
      <div className="animate-pulse rounded-xl border bg-white p-4 shadow-sm">
        <div className="mb-4 h-5 w-24 rounded bg-gray-200" />
        <div className="space-y-2">
          {Array.from({ length: 5 }).map((_, i) => (
            <div key={i} className="h-8 w-full rounded bg-gray-100" />
          ))}
        </div>
      </div>
    );
  }

  if (data.length === 0) {
    return (
      <div className="flex h-[200px] items-center justify-center rounded-xl border bg-white p-4 shadow-sm">
        <p className="text-gray-400">暂无排行数据</p>
      </div>
    );
  }

  return (
    <div className="rounded-xl border bg-white p-4 shadow-sm">
      <h3 className="mb-3 text-center text-sm font-medium">{title}</h3>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b text-gray-500">
              <th className="px-2 py-1 text-center">#</th>
              {columns.map((col) => (
                <th key={col.key} className="px-2 py-1">
                  {col.label}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data.map((row, idx) => (
              <tr key={idx} className="border-b last:border-0 hover:bg-gray-50">
                <td className="px-2 py-1.5 text-center text-gray-400">{idx + 1}</td>
                {columns.map((col) => (
                  <td key={col.key} className="px-2 py-1.5">
                    {String(row[col.key] ?? "-")}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
