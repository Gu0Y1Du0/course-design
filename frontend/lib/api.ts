/** api.ts — API 客户端

封装后端 REST API 调用和 SSE 实时连接。
*/

const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000/api/v1";

// ════════════════════════════════════════════════
// 通用 REST 请求
// ════════════════════════════════════════════════

export async function fetchMetrics<T>(endpoint: string): Promise<T> {
  const res = await fetch(`${API_BASE}${endpoint}`);
  if (!res.ok) {
    throw new Error(`API error: ${res.status} ${res.statusText}`);
  }
  const json = await res.json();
  if (json.code !== 200) {
    throw new Error(`API error: ${json.message}`);
  }
  return json.data as T;
}

// ════════════════════════════════════════════════
// SSE 实时连接
// ════════════════════════════════════════════════

type SSEEventHandler = (eventType: string, data: unknown) => void;

export function connectSSE(onEvent: SSEEventHandler): EventSource {
  const es = new EventSource(`${API_BASE}/realtime/stream`);

  es.addEventListener("visit-update", (e) => {
    onEvent("visit-update", JSON.parse(e.data));
  });

  es.addEventListener("sale-update", (e) => {
    onEvent("sale-update", JSON.parse(e.data));
  });

  es.addEventListener("ranking-update", (e) => {
    onEvent("ranking-update", JSON.parse(e.data));
  });

  es.addEventListener("error", () => {
    // EventSource 会自动重连，无需额外处理
    console.warn("[SSE] connection error, auto-reconnecting...");
  });

  es.onerror = () => {
    console.warn("[SSE] connection lost, auto-reconnecting...");
  };

  return es;
}
