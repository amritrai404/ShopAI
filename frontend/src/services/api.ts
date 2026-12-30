import type {
  ChatResponse,
  ForecastResponse,
  LowStockItem,
  MonthlyTrendRow,
  ProductPerformance,
  ProfitSummary,
  RevenueSummary,
} from '../types'

// Production mein Render ka backend URL, local mein proxy fallback
const BASE = import.meta.env.VITE_API_URL || '/api'

async function get<T>(path: string, params?: Record<string, string | number>): Promise<T> {
  const url = new URL(BASE + path, window.location.origin)
  if (params) {
    Object.entries(params).forEach(([k, v]) => url.searchParams.set(k, String(v)))
  }
  const res = await fetch(url.toString())
  if (!res.ok) {
    const body = await res.text()
    throw new Error(`API ${res.status}: ${body}`)
  }
  return res.json()
}

async function post<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(BASE + path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!res.ok) {
    const text = await res.text()
    throw new Error(`API ${res.status}: ${text}`)
  }
  return res.json()
}

export interface UploadResult {
  filename: string
  rows_total: number
  rows_inserted: number
  rows_skipped: number
  rows_duplicate: number
  errors: string[]
  status: string
}

export interface LatestRange {
  start: string
  end: string
}

export const api = {
  health: () => get<{ status: string; app: string }>('/health'),

  // NEW: latest data month range (Dashboard default)
  latestRange: () => get<LatestRange>('/analytics/latest-range'),

  revenue: (start: string, end: string) =>
    get<RevenueSummary>('/analytics/revenue', { start, end }),
  profit: (start: string, end: string) =>
    get<ProfitSummary>('/analytics/profit', { start, end }),
  topProducts: (limit = 5, by: 'revenue' | 'units' = 'revenue') =>
    get<ProductPerformance[]>('/analytics/top-products', { limit, by }),
  lowStock: (threshold = 50) =>
    get<LowStockItem[]>('/analytics/low-stock', { threshold }),
  monthlyTrend: (start: string, end: string) =>
    get<MonthlyTrendRow[]>('/analytics/monthly-trend', { start, end }),
  forecast: (days = 7) => get<ForecastResponse>('/forecast', { days }),
  chat: (message: string, sessionId?: string | null) =>
    post<ChatResponse>('/chat', { message, session_id: sessionId ?? null, mode: 'local' }),

  uploadCsv: async (file: File): Promise<UploadResult> => {
    const formData = new FormData()
    formData.append('file', file)
    const res = await fetch(`${BASE}/data/upload`, {
      method: 'POST',
      body: formData,
    })
    if (!res.ok) {
      const text = await res.text()
      throw new Error(`Upload failed: ${text}`)
    }
    const text = await res.text()
    if (!text) {
      throw new Error('Server returned empty response. Check backend logs.')
    }
    return JSON.parse(text) as UploadResult
  },
}