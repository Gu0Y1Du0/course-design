"use client";

/** RootLayout — Sidebar + 主内容区 + SSE 连接 + 30s 轮询兜底 */

import { useCallback, useEffect, useRef } from "react";
import { ErrorBoundary } from "@/components/ErrorBoundary";
import { Sidebar } from "@/components/Sidebar";
import { connectSSE } from "@/lib/api";
import { useDashboardStore } from "@/stores/dashboardStore";
import "./globals.css";

export default function RootLayout({ children }: { children: React.ReactNode }) {
  const setSseConnected = useDashboardStore((s) => s.setSseConnected);
  const fetchData = useDashboardStore((s) => s.fetchData);
  const seedDemoData = useDashboardStore((s) => s.seedDemoData);
  const hasData = useDashboardStore((s) => !!s.data?.visit_count_trend?.length);
  const refreshTimer = useRef<ReturnType<typeof setInterval> | null>(null);

  const handleSSEEvent = useCallback(
    (_eventType: string, _payload: unknown) => {
      fetchData();
    },
    [fetchData],
  );

  useEffect(() => {
    // SSE 连接
    const es = connectSSE(handleSSEEvent);
    es.onopen = () => setSseConnected(true);
    es.onerror = () => setSseConnected(false);

    // 30s 轮询兜底
    refreshTimer.current = setInterval(() => fetchData(), 30_000);

    // 首次加载数据
    fetchData();

    return () => {
      es.close();
      if (refreshTimer.current) clearInterval(refreshTimer.current);
    };
  }, [handleSSEEvent, fetchData, setSseConnected]);

  // 无数据时自动注入 demo 数据
  const seeded = useRef(false);
  useEffect(() => {
    if (!hasData && !seeded.current) {
      seeded.current = true;
      seedDemoData();
    }
  }, [hasData, seedDemoData]);

  return (
    <html lang="zh-CN">
      <body className="min-h-screen bg-gray-50 antialiased">
        <ErrorBoundary>
          <div className="flex min-h-screen">
            <Sidebar />
            <main className="ml-52 flex-1 p-6">{children}</main>
          </div>
        </ErrorBoundary>
      </body>
    </html>
  );
}
