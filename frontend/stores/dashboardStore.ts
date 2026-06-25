"use client";

/** dashboardStore — Zustand 全局状态

管理仪表盘数据、加载状态、SSE 连接状态。
每个页面通过 selector 获取需要的数据子集，ECharts 增量更新不闪烁。
*/

import { create } from "zustand";
import { fetchMetrics } from "@/lib/api";

// ── 类型定义 ──

export interface VisitTrend {
  datetime: string;
  visitcount: number;
}

export interface SaleTrend {
  datetime: string;
  salevolume: number;
}

export interface BehaviorStat {
  behavior_type: string;
  count: number;
}

export interface GoodsRanking {
  goods_no: string;
  sale_count: number;
}

export interface GoodsSaleRanking {
  goods_no: string;
  total_sale: number;
}

export interface StoreVisitRanking {
  store_id: string;
  visit_count: number;
}

export interface StoreSaleRanking {
  store_id: string;
  total_sale: number;
}

export interface ConversionRates {
  datetime: string;
  purchase_rate: number;
  cart_rate: number;
  fav_rate: number;
}

export interface AvgOrderValue {
  datetime: string;
  avg_value: number;
}

export interface StoreSaleToday {
  datetime: string;
  store_id: string;
  sale: number;
}

export interface DashboardData {
  visit_count_trend: VisitTrend[];
  sale_volume_trend: SaleTrend[];
  store_sale_today: StoreSaleToday[];
  goods_ranking: GoodsRanking[];
  behavior_stats: BehaviorStat[];
  conversion_rates_trend: ConversionRates[];
  avg_order_value_trend: AvgOrderValue[];
  store_visit_ranking: StoreVisitRanking[];
  store_sale_ranking: StoreSaleRanking[];
  goods_sale_ranking: GoodsSaleRanking[];
}

interface DashboardState {
  data: DashboardData | null;
  loading: boolean;
  sseConnected: boolean;
  lastUpdate: number; // timestamp of last data fetch
  fetchData: () => Promise<void>;
  setSseConnected: (v: boolean) => void;
  seedDemoData: () => Promise<void>;
}

// ── 空数据默认值 ──

const EMPTY_DATA: DashboardData = {
  visit_count_trend: [],
  sale_volume_trend: [],
  store_sale_today: [],
  goods_ranking: [],
  behavior_stats: [],
  conversion_rates_trend: [],
  avg_order_value_trend: [],
  store_visit_ranking: [],
  store_sale_ranking: [],
  goods_sale_ranking: [],
};

// ── Store ──

export const useDashboardStore = create<DashboardState>((set) => ({
  data: null,
  loading: true,
  sseConnected: false,
  lastUpdate: 0,

  fetchData: async () => {
    try {
      const data = await fetchMetrics<DashboardData>("/metrics/dashboard");
      set({ data, loading: false, lastUpdate: Date.now() });
    } catch {
      // API 不可用时使用空数据
      set({ data: EMPTY_DATA, loading: false });
    }
  },

  setSseConnected: (v) => set({ sseConnected: v }),

  seedDemoData: async () => {
    try {
      await fetch(`${process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000/api/v1"}/demo/seed`, {
        method: "POST",
      });
      // 重新拉取数据
      const data = await fetchMetrics<DashboardData>("/metrics/dashboard");
      set({ data, loading: false, lastUpdate: Date.now() });
    } catch {
      console.warn("Demo seed failed");
    }
  },
}));
