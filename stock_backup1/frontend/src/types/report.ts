export interface CompanyInfo {
  symbol: string
  name: string
  sector: string
  industry: string
  country: string
  website: string
  description: string
  employees: number | null
  market_cap: number | null
  enterprise_value: number | null
  currency: string
  exchange: string
}

export interface FinancialMetrics {
  current_price: number | null
  previous_close: number | null
  fifty_two_week_high: number | null
  fifty_two_week_low: number | null
  pe_ratio: number | null
  forward_pe: number | null
  pb_ratio: number | null
  dividend_yield: number | null
  eps: number | null
  revenue: number | null
  revenue_growth: number | null
  gross_margins: number | null
  operating_margins: number | null
  profit_margins: number | null
  roe: number | null
  roa: number | null
  debt_to_equity: number | null
  current_ratio: number | null
  quick_ratio: number | null
  free_cash_flow: number | null
  operating_cash_flow: number | null
  beta: number | null
}

export interface EarningsData {
  quarterly_earnings: Array<{
    quarter: string
    revenue: number | null
    earnings: number | null
  }>
  earnings_history: Array<{
    quarter: string
    eps_estimate: number | null
    eps_actual: number | null
    surprise_percent: number | null
  }>
  recommendations: Array<{
    firm: string
    grade: string
    action: string
  }>
  analysis: string
}

export interface ProsCons {
  pros: string[]
  cons: string[]
}

export interface Competitors {
  peers: Array<{
    name: string
    cmp: string
    pe: string
    market_cap: string
  }>
  analysis: string
}

export interface Forensics {
  earnings_quality?: string
  cash_conversion?: string
  cash_flow_trends?: string
  balance_sheet?: string
  red_flags?: string[]
  risk_rating: string
  summary?: string
  shareholding?: Record<string, string>
  raw?: string
  error?: string
}

export interface Presentation {
  note: string
  highlights: string
}

export interface ConcallSummary {
  available: boolean
  note?: string
  summary?: string
  comparison?: string
  num_transcripts?: number
  latest_quarter?: string
  previous_quarter?: string
  source_urls?: string[]
}

export interface Overview {
  business_description: string
  sector: string
  industry: string
  employees: number | null
  country: string
  website: string
}

export interface NewsArticle {
  title: string
  publisher: string
  link: string
  published: string
  type: string
}

export interface NewsData {
  articles: NewsArticle[]
  sentiment: {
    sentiment: string
    confidence: number
    positive_count?: number
    negative_count?: number
    neutral_count?: number
  }
}

export interface ReportMeta {
  ticker: string
  generated_at: string
  provider: string
  from_cache: boolean
}

export interface Report {
  meta: ReportMeta
  company_info: CompanyInfo
  overview: Overview
  pros_cons: ProsCons
  competitors: Competitors
  earnings: EarningsData
  presentation: Presentation
  concall_summary: ConcallSummary
  forensics: Forensics
  financial_metrics: FinancialMetrics
  news: NewsData
}

export interface ReportState {
  report: Report | null
  loading: boolean
  error: string | null
  provider: string
  setReport: (report: Report | null) => void
  setLoading: (loading: boolean) => void
  setError: (error: string | null) => void
  setProvider: (provider: string) => void
  fetchReport: (ticker: string) => Promise<void>
}

