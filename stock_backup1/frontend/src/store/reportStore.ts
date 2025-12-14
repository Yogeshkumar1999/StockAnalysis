import { create } from 'zustand'
import type { Report, ReportState } from '../types/report'
import { api } from '../services/api'

// Clear any old storage keys and get provider
const getStoredProvider = (): string => {
    // Clear old keys that might exist
    localStorage.removeItem('stock-insight-store')

    const stored = localStorage.getItem('stockinsight-provider')
    console.log('📦 Provider from localStorage:', stored)

    // If no stored value, return empty and let user choose
    return stored || ''
}

interface ExtendedReportState extends ReportState {
    initialized: boolean
}

export const useReportStore = create<ExtendedReportState>()((set, get) => ({
    report: null,
    loading: false,
    error: null,
    provider: getStoredProvider(),
    initialized: false,

    setReport: (report: Report | null) => set({ report }),
    setLoading: (loading: boolean) => set({ loading }),
    setError: (error: string | null) => set({ error }),

    setProvider: (newProvider: string) => {
        console.log('🔧 setProvider called with:', newProvider)
        localStorage.setItem('stockinsight-provider', newProvider)
        set({ provider: newProvider, initialized: true })
        console.log('✅ Provider set to:', newProvider)
    },

    fetchReport: async (ticker: string) => {
        const state = get()
        let currentProvider = state.provider

        // If no provider selected, default to lmstudio
        if (!currentProvider) {
            currentProvider = 'lmstudio'
            console.log('⚠️ No provider set, defaulting to:', currentProvider)
        }

        console.log('========================================')
        console.log('🔍 fetchReport - Ticker:', ticker)
        console.log('🤖 fetchReport - Provider:', currentProvider)
        console.log('========================================')

        set({ loading: true, error: null, report: null })

        try {
            const report = await api.generateReport(ticker, currentProvider)
            set({ report, loading: false })
        } catch (err) {
            const errorMessage = err instanceof Error ? err.message : 'Failed to generate report'
            set({ error: errorMessage, loading: false })
        }
    },
}))

// Log initial state
const initialProvider = useReportStore.getState().provider
console.log('🏁 Store initialized. Provider:', initialProvider || '(not set)')
