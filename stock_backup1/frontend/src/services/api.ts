import axios from 'axios'
import type { Report } from '../types/report'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 1200000,
})

// Log all requests
apiClient.interceptors.request.use((config) => {
  console.log('📡 API Request:', config.method?.toUpperCase(), config.url)
  console.log('📦 Request body:', JSON.stringify(config.data))
  return config
})

export const api = {
  async generateReport(ticker: string, provider: string): Promise<Report> {
    console.log('🚀 generateReport called with ticker:', ticker, 'provider:', provider)
    const response = await apiClient.post('/api/report', {
      ticker,
      provider,
    })
    return response.data
  },

  async getCachedReport(ticker: string): Promise<Report> {
    const response = await apiClient.get(`/api/report/${ticker}`)
    return response.data
  },

  async getProviders(): Promise<{ providers: string[]; current: string }> {
    const response = await apiClient.get('/api/providers')
    return response.data
  },

  async updateSettings(settings: { provider?: string }): Promise<void> {
    await apiClient.post('/api/settings', settings)
  },

  async healthCheck(): Promise<{ status: string; llm_provider: string }> {
    const response = await apiClient.get('/api/health')
    return response.data
  },

  async screenStocks(query: string, provider: string): Promise<unknown> {
    const response = await apiClient.post('/api/screener', {
      query,
      provider,
      limit: 20,
    })
    return response.data
  },

  async getScreenerFilters(): Promise<unknown> {
    const response = await apiClient.get('/api/screener/filters')
    return response.data
  },

  // Portfolio endpoints
  async getPortfolio(): Promise<{ holdings: any[] }> {
    const response = await apiClient.get('/api/portfolio')
    return response.data
  },

  async getPortfolioSummary(): Promise<any> {
    const response = await apiClient.get('/api/portfolio/summary')
    return response.data
  },

  async addHolding(input: { ticker: string; quantity: number; buy_price: number; buy_date: string }): Promise<any> {
    const response = await apiClient.post('/api/portfolio/holding', input)
    return response.data
  },

  async removeHolding(holdingId: string): Promise<void> {
    await apiClient.delete(`/api/portfolio/holding/${holdingId}`)
  },

  async updateHolding(holdingId: string, updates: any): Promise<any> {
    const response = await apiClient.put(`/api/portfolio/holding/${holdingId}`, updates)
    return response.data
  },
}
