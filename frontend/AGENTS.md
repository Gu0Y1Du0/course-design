# frontend/ — Next.js 可视化前端

React + Next.js (App Router) + ECharts + TailwindCSS 构建的实时数据仪表盘。

## 技术栈

- Next.js 14+ (App Router)
- React 18.3+
- TypeScript 5.5+
- ECharts 5.5+ + echarts-for-react 3.0+
- TailwindCSS 3.4+

## 目录结构

```
frontend/
├── AGENTS.md             # 本文件
├── package.json
├── tsconfig.json
├── tailwind.config.ts
│   ├── next.config.mjs
├── postcss.config.js     # (如需要)
│
├── app/                  # Next.js App Router
│   ├── layout.tsx        # 根布局 — 标题 + 全局样式
│   ├── page.tsx          # 首页 — 仪表盘排版
│   └── globals.css       # Tailwind 基础样式
│
├── components/           # 图表组件
│   ├── Dashboard.tsx     # 仪表盘顶层容器
│   ├── MetricsCard.tsx   # 指标卡片（访问量/销售额）
│   ├── LineChart.tsx     # 折线图 — 访问量/销售额趋势
│   ├── BarChart.tsx      # 柱状图 — 门店销售额对比
│   ├── PieChart.tsx      # 饼图 — 行为类型占比
│   └── RankingTable.tsx  # 排行榜 — TopN 商品/门店
│
└── lib/
    └── api.ts            # API 客户端 — fetch 封装 + SSE 连接
```

## 页面布局规划

```
┌──────────────────────────────────────────────────┐
│             电商用户行为实时分析系统                │
│              (标题栏 + 项目简介)                   │
├──────────────┬──────────────┬────────────────────┤
│ 实时访问量    │ 实时销售额    │ 转化率指标          │
│ 128,456      │ ¥567,890     │ 购买7% 加购16%     │
│ (MetricsCard)│ (MetricsCard) │ (MetricsCard)      │
├──────────────┴──────────────┴────────────────────┤
│                                                  │
│  ┌─────────────────────┐  ┌──────────────────┐   │
│  │ 访问量/销售额趋势    │  │ 行为类型占比      │   │
│  │ (LineChart 折线图)  │  │ (PieChart 饼图)  │   │
│  └─────────────────────┘  └──────────────────┘   │
│                                                  │
├──────────────────────────────────────────────────┤
│  ┌─────────────────────┐  ┌──────────────────┐   │
│  │ 门店销售额对比       │  │ 商品销量 Top10    │   │
│  │ (BarChart 柱状图)   │  │ (RankingTable)   │   │
│  └─────────────────────┘  └──────────────────┘   │
└──────────────────────────────────────────────────┘
```

## 关键组件模板

### MetricsCard — 指标卡片
```tsx
interface MetricsCardProps {
  title: string;
  value: string | number;
  unit?: string;
  trend?: "up" | "down";
}
export function MetricsCard({ title, value, unit, trend }: MetricsCardProps) {
  return (
    <div className="rounded-xl border bg-card p-4 shadow-sm">
      <p className="text-sm text-muted-foreground">{title}</p>
      <p className="text-2xl font-bold">{value}<span className="text-sm">{unit}</span></p>
    </div>
  );
}
```

### LineChart — ECharts 折线图
```tsx
import ReactECharts from "echarts-for-react";
export function LineChart({ data, xField, yField }: LineChartProps) {
  const option = {
    xAxis: { type: "category", data: data.map(d => d[xField]) },
    yAxis: { type: "value" },
    series: [{ data: data.map(d => d[yField]), type: "line", smooth: true }],
  };
  return <ReactECharts option={option} style={{ height: 300 }} />;
}
```

### lib/api.ts — API 客户端
```typescript
const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000/api/v1";

export async function fetchMetrics<T>(endpoint: string): Promise<T> {
  const res = await fetch(`${API_BASE}${endpoint}`);
  const json = await res.json();
  return json.data;
}

// SSE 连接
export function connectSSE(onEvent: (event: string, data: any) => void): EventSource {
  const es = new EventSource(`${API_BASE}/realtime/stream`);
  es.addEventListener("visit-update", (e) => onEvent("visit-update", JSON.parse(e.data)));
  // ...
  return es;
}
```

## 数据刷新策略

1. **首次加载**: SSR / 客户端 fetch 获取历史数据
2. **实时更新**: SSE 连接推送最新指标
3. **兜底**: 每30秒轮询一次 `/dashboard` 端点

## 目标规则

### 模块目标
构建电商用户行为实时分析仪表盘，展示全部 14 项指标，支持 SSE 实时更新。

### 量化验收标准
| 维度 | 标准 | 验证方式 |
|------|------|---------|
| 组件完整 | 6 个组件全部正常渲染（不抛错误） | `pnpm dev` 页面无报错 |
| 实时更新 | SSE 推送数据后 10s 内页面更新 | 手动验证：数据变化→页面刷新 |
| 状态覆盖 | 每个组件 4 种状态：loading/empty/data/error | 逐个组件检查 |
| 响应式 | 桌面 2 列 / 平板 2 列 / 手机 1 列 | 浏览器 DevTools 切换设备 |
| TypeScript | 无 `any` 类型，严格模式通过 | `pnpm build` 无类型错误 |
| 数据通道 | 所有 API 调用走 `lib/api.ts` | grep 检查无组件直接 fetch |

### 组件状态矩阵
| 组件 | loading | empty | data | error |
|------|---------|-------|------|-------|
| MetricsCard | 骨架屏 | "--" | 数值+单位+趋势 | 红色提示 |
| LineChart | 加载动画 | "暂无数据" | 图表 | "加载失败" |
| BarChart | 加载动画 | "暂无数据" | 图表 | "加载失败" |
| PieChart | 加载动画 | "暂无数据" | 图表 | "加载失败" |
| RankingTable | 骨架行 | "暂无排行" | 表格 | "加载失败" |
| Dashboard | 组合加载 | 组合空态 | 正常布局 | 全局错误 |

### 布局规范
```
桌面(≥1280px): grid-cols-3(顶行) + grid-cols-2(中行) + grid-cols-2(底行)
平板(768-1279px): grid-cols-2 + grid-cols-1 + grid-cols-1
手机(<768px): grid-cols-1 全部单列
```

### 禁止事项
- ❌ 组件内直接 `fetch()`（必须通过 `lib/api.ts`）
- ❌ 使用 `any` 类型（TypeScript strict mode）
- ❌ 跳过 loading/error/empty 状态处理
- ❌ SSE 不做重连逻辑
- ❌ 硬编码 API 地址（从 `NEXT_PUBLIC_API_BASE` 环境变量读取）

## 依赖管理铁律

**可自由引入：**
- next, react, react-dom
- echarts, echarts-for-react
- tailwindcss, @tailwindcss/*
- typescript, @types/react, @types/node
- vitest, @testing-library/react (测试用)

**需要确认：**
- UI 组件库 (如 shadcn/ui — 可自由使用，但请在 AGENTS.md 标注)
- 状态管理库 (Redux, Zustand, Jotai — 一般不需要)

## 测试要求

完成每个组件后必须写测试，放入 `tests/test_frontend/`（或内联 co-located）。
至少测试: 组件渲染、数据展示、SSE 连接。

```bash
cd frontend && pnpm test
```

## 启动命令

```bash
cd frontend
pnpm install
pnpm dev        # http://localhost:3000
```
