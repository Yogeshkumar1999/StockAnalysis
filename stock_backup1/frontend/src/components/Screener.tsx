import { useState, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Search, Sparkles, TrendingUp, ArrowUpRight, Loader2, X, Filter } from 'lucide-react'
import { useScreenerStore, type ScreenerStock } from '../store/screenerStore'

const EXAMPLE_QUERIES = [
    "IT stocks with PE below 25",
    "Banks with ROE above 15%",
    "Large cap pharma companies",
    "Low debt technology stocks",
    "High dividend yield stocks"
]

interface ScreenerProps {
    onSelectStock?: (ticker: string) => void
}

export default function Screener({ onSelectStock }: ScreenerProps) {
    const [inputValue, setInputValue] = useState('')
    const { result, loading, error, searchStocks, clearResults } = useScreenerStore()

    const handleSearch = useCallback(() => {
        if (inputValue.trim()) {
            searchStocks(inputValue.trim())
        }
    }, [inputValue, searchStocks])

    const handleKeyDown = (e: React.KeyboardEvent) => {
        if (e.key === 'Enter') {
            handleSearch()
        }
    }

    const handleExampleClick = (query: string) => {
        setInputValue(query)
        searchStocks(query)
    }

    const formatMarketCap = (mcap: number | null) => {
        if (!mcap) return 'N/A'
        const cr = mcap / 10000000
        if (cr >= 100000) return `₹${(cr / 100000).toFixed(1)}L Cr`
        if (cr >= 1000) return `₹${(cr / 1000).toFixed(1)}K Cr`
        return `₹${cr.toFixed(0)} Cr`
    }

    const formatPercent = (val: number | null) => {
        if (val === null || val === undefined) return 'N/A'
        return `${(val * 100).toFixed(1)}%`
    }

    const formatNumber = (val: number | null, decimals: number = 1) => {
        if (val === null || val === undefined) return 'N/A'
        return val.toFixed(decimals)
    }

    return (
        <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="space-y-6"
        >
            {/* Header */}
            <div className="text-center space-y-2">
                <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-gradient-to-r from-indigo-500/10 to-purple-500/10 border border-indigo-500/20">
                    <Sparkles className="w-4 h-4 text-indigo-400" />
                    <span className="text-sm text-indigo-300">AI-Powered Stock Screener</span>
                </div>
                <h2 className="text-2xl font-bold text-white">Find Stocks with Natural Language</h2>
                <p className="text-gray-400">Describe what you're looking for, and AI will find matching stocks</p>
            </div>

            {/* Search Input */}
            <div className="card p-4">
                <div className="relative">
                    <input
                        type="text"
                        value={inputValue}
                        onChange={(e) => setInputValue(e.target.value)}
                        onKeyDown={handleKeyDown}
                        placeholder="e.g., 'Find IT stocks with PE below 25 and ROE above 15%'"
                        className="w-full px-4 py-3 pl-12 pr-24 rounded-xl bg-white/5 border border-white/10 focus:border-indigo-500/50 focus:ring-2 focus:ring-indigo-500/20 text-white placeholder-gray-500 transition-all"
                        disabled={loading}
                    />
                    <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-500" />
                    <button
                        onClick={handleSearch}
                        disabled={loading || !inputValue.trim()}
                        className="absolute right-2 top-1/2 -translate-y-1/2 px-4 py-2 rounded-lg bg-gradient-to-r from-indigo-500 to-purple-500 text-white font-medium hover:from-indigo-600 hover:to-purple-600 transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
                    >
                        {loading ? (
                            <>
                                <Loader2 className="w-4 h-4 animate-spin" />
                                <span>Searching...</span>
                            </>
                        ) : (
                            <span>Search</span>
                        )}
                    </button>
                </div>

                {/* Example Queries */}
                <div className="mt-4 flex flex-wrap gap-2">
                    <span className="text-xs text-gray-500">Try:</span>
                    {EXAMPLE_QUERIES.map((query, i) => (
                        <button
                            key={i}
                            onClick={() => handleExampleClick(query)}
                            disabled={loading}
                            className="text-xs px-3 py-1 rounded-full bg-white/5 border border-white/10 text-gray-400 hover:text-indigo-300 hover:border-indigo-500/30 transition-all disabled:opacity-50"
                        >
                            {query}
                        </button>
                    ))}
                </div>
            </div>

            {/* Error */}
            <AnimatePresence>
                {error && (
                    <motion.div
                        initial={{ opacity: 0, y: -10 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, y: -10 }}
                        className="p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400"
                    >
                        {error}
                    </motion.div>
                )}
            </AnimatePresence>

            {/* Results */}
            <AnimatePresence>
                {result && (
                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, y: -20 }}
                        className="card"
                    >
                        {/* Results Header */}
                        <div className="p-4 border-b border-white/5 flex items-center justify-between">
                            <div className="flex items-center gap-3">
                                <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-indigo-500 to-purple-500 flex items-center justify-center">
                                    <Filter className="w-5 h-5 text-white" />
                                </div>
                                <div>
                                    <h3 className="font-semibold text-white">
                                        {result.count} Stocks Found
                                    </h3>
                                    <p className="text-sm text-gray-400">
                                        {result.interpreted_query}
                                    </p>
                                </div>
                            </div>
                            <button
                                onClick={clearResults}
                                className="p-2 rounded-lg hover:bg-white/5 text-gray-400 hover:text-white transition-all"
                            >
                                <X className="w-5 h-5" />
                            </button>
                        </div>

                        {/* Results Table */}
                        {result.results.length > 0 ? (
                            <div className="overflow-x-auto">
                                <table className="w-full">
                                    <thead>
                                        <tr className="text-left text-xs text-gray-500 border-b border-white/5">
                                            <th className="px-4 py-3 font-medium">Stock</th>
                                            <th className="px-4 py-3 font-medium">Sector</th>
                                            <th className="px-4 py-3 font-medium text-right">Price</th>
                                            <th className="px-4 py-3 font-medium text-right">Market Cap</th>
                                            <th className="px-4 py-3 font-medium text-right">P/E</th>
                                            <th className="px-4 py-3 font-medium text-right">P/B</th>
                                            <th className="px-4 py-3 font-medium text-right">ROE</th>
                                            <th className="px-4 py-3 font-medium text-right">D/E</th>
                                            <th className="px-4 py-3 font-medium"></th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {result.results.map((stock: ScreenerStock, index: number) => (
                                            <motion.tr
                                                key={stock.symbol}
                                                initial={{ opacity: 0, y: 10 }}
                                                animate={{ opacity: 1, y: 0 }}
                                                transition={{ delay: index * 0.05 }}
                                                className="border-b border-white/5 hover:bg-white/[0.02] transition-colors"
                                            >
                                                <td className="px-4 py-4">
                                                    <div>
                                                        <div className="font-medium text-white">{stock.symbol.replace('.NS', '')}</div>
                                                        <div className="text-xs text-gray-500 truncate max-w-[150px]">{stock.name}</div>
                                                    </div>
                                                </td>
                                                <td className="px-4 py-4">
                                                    <span className="text-sm text-gray-400">{stock.sector}</span>
                                                </td>
                                                <td className="px-4 py-4 text-right">
                                                    <span className="text-white font-medium">
                                                        ₹{stock.current_price?.toLocaleString('en-IN') || 'N/A'}
                                                    </span>
                                                </td>
                                                <td className="px-4 py-4 text-right">
                                                    <span className="text-gray-300">{formatMarketCap(stock.market_cap)}</span>
                                                </td>
                                                <td className="px-4 py-4 text-right">
                                                    <span className="text-gray-300">{formatNumber(stock.pe_ratio)}</span>
                                                </td>
                                                <td className="px-4 py-4 text-right">
                                                    <span className="text-gray-300">{formatNumber(stock.pb_ratio)}</span>
                                                </td>
                                                <td className="px-4 py-4 text-right">
                                                    <span className={`${stock.roe && stock.roe > 0.15 ? 'text-green-400' : 'text-gray-300'}`}>
                                                        {formatPercent(stock.roe)}
                                                    </span>
                                                </td>
                                                <td className="px-4 py-4 text-right">
                                                    <span className={`${stock.debt_to_equity && stock.debt_to_equity > 1 ? 'text-amber-400' : 'text-gray-300'}`}>
                                                        {formatNumber(stock.debt_to_equity)}
                                                    </span>
                                                </td>
                                                <td className="px-4 py-4 text-right">
                                                    <button
                                                        onClick={() => onSelectStock?.(stock.symbol)}
                                                        className="p-2 rounded-lg bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 hover:bg-indigo-500/20 transition-all"
                                                        title="Generate Report"
                                                    >
                                                        <ArrowUpRight className="w-4 h-4" />
                                                    </button>
                                                </td>
                                            </motion.tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        ) : (
                            <div className="p-12 text-center">
                                <TrendingUp className="w-12 h-12 text-gray-600 mx-auto mb-4" />
                                <p className="text-gray-400">No stocks matched your criteria</p>
                                <p className="text-sm text-gray-500 mt-1">Try adjusting your search query</p>
                            </div>
                        )}
                    </motion.div>
                )}
            </AnimatePresence>

            {/* Empty State */}
            {!result && !loading && (
                <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    className="text-center py-12"
                >
                    <div className="w-20 h-20 mx-auto mb-6 rounded-2xl bg-gradient-to-br from-indigo-500/10 to-purple-500/10 border border-indigo-500/20 flex items-center justify-center">
                        <TrendingUp className="w-10 h-10 text-indigo-400" />
                    </div>
                    <h3 className="text-lg font-medium text-white mb-2">Start Screening</h3>
                    <p className="text-gray-400 max-w-md mx-auto">
                        Enter a natural language query above to find stocks matching your criteria.
                        The AI will interpret your query and filter from our stock universe.
                    </p>
                </motion.div>
            )}
        </motion.div>
    )
}
