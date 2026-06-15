"use client";

/** Sidebar — 侧边栏导航

5 个页面入口 + SSE 实时连接状态指示灯。
*/

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useDashboardStore } from "@/stores/dashboardStore";

const NAV_ITEMS = [
  { href: "/", label: "总览", icon: "📊" },
  { href: "/traffic", label: "流量分析", icon: "👤" },
  { href: "/sales", label: "销售分析", icon: "💰" },
  { href: "/goods", label: "商品排行", icon: "🛒" },
  { href: "/stores", label: "门店排行", icon: "🏪" },
];

export function Sidebar() {
  const pathname = usePathname();
  const sseConnected = useDashboardStore((s) => s.sseConnected);

  return (
    <aside className="fixed left-0 top-0 flex h-screen w-52 flex-col border-r bg-white shadow-sm">
      {/* Logo / Title */}
      <div className="border-b px-4 py-5">
        <h1 className="text-sm font-bold leading-tight">
          电商实时分析
        </h1>
        <p className="mt-0.5 text-xs text-gray-400">Flink Pipeline</p>
      </div>

      {/* Nav Items */}
      <nav className="flex-1 space-y-0.5 px-2 py-3">
        {NAV_ITEMS.map((item) => {
          const isActive = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-2 rounded-lg px-3 py-2 text-sm transition-colors ${
                isActive
                  ? "bg-blue-50 font-medium text-blue-700"
                  : "text-gray-600 hover:bg-gray-100"
              }`}
            >
              <span>{item.icon}</span>
              <span>{item.label}</span>
            </Link>
          );
        })}
      </nav>

      {/* SSE Status */}
      <div className="border-t px-4 py-3">
        <div className="flex items-center gap-2 text-xs">
          <span
            className={`inline-block h-2 w-2 rounded-full ${
              sseConnected ? "bg-green-500" : "bg-red-400"
            }`}
          />
          <span className="text-gray-400">
            {sseConnected ? "实时连接" : "已断开"}
          </span>
        </div>
      </div>
    </aside>
  );
}
