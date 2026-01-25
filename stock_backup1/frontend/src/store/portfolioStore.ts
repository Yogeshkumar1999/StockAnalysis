import { create } from 'zustand'
import { api } from '../services/api'
import type { Holding, PortfolioSummary, AddHoldingInput } from '../types/portfolio'

interface PortfolioState {
    holdings: Holding[]
    summary: PortfolioSummary | null
    loading: boolean
    error: string | null
    showAddModal: boolean

    fetchPortfolio: () => Promise<void>
    fetchSummary: () => Promise<void>
    addHolding: (input: AddHoldingInput) => Promise<boolean>
    removeHolding: (holdingId: string) => Promise<boolean>
    setShowAddModal: (show: boolean) => void
    refresh: () => Promise<void>
}

export const usePortfolioStore = create<PortfolioState>()((set, get) => ({
    holdings: [],
    summary: null,
    loading: false,
    error: null,
    showAddModal: false,

    setShowAddModal: (show: boolean) => set({ showAddModal: show }),

    fetchPortfolio: async () => {
        set({ loading: true, error: null })
        try {
            const data = await api.getPortfolio()
            set({ holdings: data.holdings, loading: false })
        } catch (err) {
            const errorMessage = err instanceof Error ? err.message : 'Failed to fetch portfolio'
            set({ error: errorMessage, loading: false })
        }
    },

    fetchSummary: async () => {
        try {
            const summary = await api.getPortfolioSummary()
            set({ summary })
        } catch (err) {
            console.error('Failed to fetch summary:', err)
        }
    },

    addHolding: async (input: AddHoldingInput) => {
        try {
            await api.addHolding(input)
            // Refresh portfolio after adding
            await get().refresh()
            set({ showAddModal: false })
            return true
        } catch (err) {
            const errorMessage = err instanceof Error ? err.message : 'Failed to add holding'
            set({ error: errorMessage })
            return false
        }
    },

    removeHolding: async (holdingId: string) => {
        try {
            await api.removeHolding(holdingId)
            // Refresh portfolio after removing
            await get().refresh()
            return true
        } catch (err) {
            const errorMessage = err instanceof Error ? err.message : 'Failed to remove holding'
            set({ error: errorMessage })
            return false
        }
    },

    refresh: async () => {
        const { fetchPortfolio, fetchSummary } = get()
        await Promise.all([fetchPortfolio(), fetchSummary()])
    },
}))
