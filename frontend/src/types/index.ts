// ---------- Chat ----------
export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
  tools?: string[]
}

export interface ChatResponse {
  answer: string
  tools_used: string[]
  session_id?: string
}

// ---------- Forecast ----------
export interface ForecastPoint {
  date: string
  predicted_sales?: number
  predicted_revenue?: number
}

export interface ForecastResponse {
  points: ForecastPoint[]
  model_version?: string
  generated_at?: string
  days?: number
}

// ---------- Analytics: Revenue ----------
export interface RevenueSummary {
  start_date: string
  end_date: string
  gross_revenue: number
  total_discount: number
  net_revenue: number
  transaction_count: number
  line_item_count: number
}

// ---------- Analytics: Profit ----------
export interface ProfitSummary {
  start_date: string
  end_date: string
  net_revenue: number
  cogs: number
  gross_profit: number
  operating_expenses: number
  operating_profit: number
  gross_margin_pct: number
  operating_margin_pct: number
  data_complete: boolean
  notes: string[]
}

// ---------- Analytics: Products ----------
export interface ProductPerformance {
  product_id: string
  product_name: string
  units_sold: number
  revenue: number
  gross_profit: number
}

// ---------- Analytics: Low Stock ----------
export interface LowStockItem {
  product_id: string
  product_name: string
  current_stock: number
  selling_price: number
}

// ---------- Analytics: Monthly Trend ----------
export interface MonthlyTrendRow {
  month: string
  net: number
  revenue?: number
}

// ---------- Upload ----------
export interface UploadResult {
  filename: string
  rows_total: number
  rows_inserted: number
  rows_skipped: number
  rows_duplicate: number
  errors: string[]
  status: string
}