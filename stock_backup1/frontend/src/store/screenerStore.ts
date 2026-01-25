import { create } from 'zustand'
import { api } from '../services/api'

export interface ScreenerStock {
    symbol: string
    name: string
    sector: string
    industry: string
    current_price: number | null
    market_cap: number | null
    pe_ratio: number | null
    pb_ratio: number | null
    roe: number | null
    revenue_growth: number | null
    debt_to_equity: number | null
    dividend_yield: number | null
    fifty_two_week_high: number | null
    fifty_two_week_low: number | null
}

export interface ScreenerResult {
    query: string
    interpreted_query: string
    filters_applied: Record<string, unknown>
    results: ScreenerStock[]
    count: number
    universe_size: number
}

interface ScreenerState {
    query: string
    result: ScreenerResult | null
    loading: boolean
    error: string | null
    setQuery: (query: string) => void
    searchStocks: (query: string) => Promise<void>
    clearResults: () => void
}

export const useScreenerStore = create<ScreenerState>()((set, get) => ({
    query: '',
    result: null,
    loading: false,
    error: null,

    setQuery: (query: string) => set({ query }),

    searchStocks: async (query: string) => {
        set({ loading: true, error: null, query })

        try {
            const provider = localStorage.getItem('stockinsight-provider') || 'lmstudio'
            const result = await api.screenStocks(query, provider)
            set({ result, loading: false })
        } catch (err) {
            const errorMessage = err instanceof Error ? err.message : 'Failed to screen stocks'
            set({ error: errorMessage, loading: false })
        }
    },

    clearResults: () => set({ result: null, error: null, query: '' }),
}))
