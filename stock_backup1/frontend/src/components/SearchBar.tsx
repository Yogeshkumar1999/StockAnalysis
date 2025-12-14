import { useState, type FormEvent } from 'react'
import { Search, Loader2 } from 'lucide-react'
import { useReportStore } from '../store/reportStore'

interface SearchBarProps {
  onTickerChange?: (ticker: string) => void
}

export default function SearchBar({ onTickerChange }: SearchBarProps) {
  const [ticker, setTicker] = useState('')
  const { fetchReport, loading } = useReportStore()

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value
    setTicker(value)
    onTickerChange?.(value)
  }

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    console.log('Form submitted with ticker:', ticker)
    if (ticker.trim() && !loading) {
      await fetchReport(ticker.trim())
    }
  }

  const handleButtonClick = (e: React.MouseEvent) => {
    e.preventDefault()
    console.log('Button clicked with ticker:', ticker)
    if (ticker.trim() && !loading) {
      fetchReport(ticker.trim())
    }
  }

  return (
    <form onSubmit={handleSubmit} className="relative z-10">
      <div className="flex items-center gap-2">
        <div className="relative flex-1">
          <input
            type="text"
            value={ticker}
            onChange={handleInputChange}
            placeholder="Enter ticker (e.g., RELIANCE.NS, AAPL)"
            className="w-full pl-12 pr-4 py-3 bg-gray-900/50 border border-gray-700 rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition-all"
            disabled={loading}
          />
          <div className="absolute left-4 top-1/2 -translate-y-1/2 pointer-events-none">
            {loading ? (
              <Loader2 className="w-5 h-5 text-indigo-400 animate-spin" />
            ) : (
              <Search className="w-5 h-5 text-gray-500" />
            )}
          </div>
        </div>
        <button
          type="button"
          onClick={handleButtonClick}
          disabled={loading || !ticker.trim()}
          className="relative z-20 px-6 py-3 bg-indigo-600 hover:bg-indigo-500 disabled:bg-gray-700 disabled:cursor-not-allowed text-white font-medium rounded-xl transition-colors whitespace-nowrap cursor-pointer"
          style={{ pointerEvents: 'auto' }}
        >
          {loading ? 'Analyzing...' : 'Research'}
        </button>
      </div>
    </form>
  )
}

// Export a function to set ticker from outside
export const setSearchTicker = (ticker: string) => {
  const event = new CustomEvent('setTicker', { detail: ticker })
  window.dispatchEvent(event)
}
