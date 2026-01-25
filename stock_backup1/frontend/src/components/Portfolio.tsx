import { useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
    Plus,
    Trash2,
    TrendingUp,
    TrendingDown,
    PieChart as PieChartIcon,
    DollarSign,
    Calendar,
    Hash,
    Loader2,
    X,
    AlertCircle
} from 'lucide-react'
import { usePortfolioStore } from '../store/portfolioStore'
import AllocationChart from './AllocationChart'

export default function Portfolio() {
    const {
        holdings,
        summary,
        loading,
        showAddModal,
        setShowAddModal,
        addHolding,
        removeHolding,
        refresh
    } = usePortfolioStore()

    useEffect(() => {
        refresh()
    }, [])

    const formatCurrency = (val: number | null) => {
        if (val === null || val === undefined) return 'N/A'
        return new Intl.NumberFormat('en-IN', {
            style: 'currency',
            currency: 'INR',
            maximumFractionDigits: 0,
        }).format(val)
    }



    if (loading && holdings.length === 0) {
        return (
            <div className="flex flex-col items-center justify-center py-20">
                <Loader2 className="w-10 h-10 text-indigo-500 animate-spin mb-4" />
                <p className="text-gray-400">Loading your portfolio...</p>
            </div>
        )
    }

    return (
        <div className="space-y-8">
            {/* Portfolio Summary Header */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                <SummaryCard
                    title="Total Current Value"
                    value={formatCurrency(summary?.total_current_value || 0)}
                    icon={<DollarSign className="w-5 h-5 text-indigo-400" />}
                />
                <SummaryCard
                    title="Total Invested"
                    value={formatCurrency(summary?.total_invested || 0)}
                    icon={<Hash className="w-5 h-5 text-gray-400" />}
                />
                <SummaryCard
                    title="Total P&L"
                    value={formatCurrency(summary?.total_pnl || 0)}
                    percent={summary?.total_pnl_percent}
                    isPnL
                />
                <SummaryCard
                    title="XIRR (Annualized)"
                    value={summary?.xirr ? `${summary.xirr.toFixed(2)}%` : 'N/A'}
                    icon={<TrendingUp className="w-5 h-5 text-emerald-400" />}
                    positive={summary?.xirr ? summary.xirr > 0 : null}
                />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                {/* Holdings Table */}
                <div className="lg:col-span-2 space-y-4">
                    <div className="flex items-center justify-between">
                        <h3 className="text-xl font-bold text-white flex items-center gap-2">
                            My Holdings
                            <span className="text-sm font-normal text-gray-500 bg-white/5 px-2 py-0.5 rounded-full">
                                {holdings.length}
                            </span>
                        </h3>
                        <button
                            onClick={() => setShowAddModal(true)}
                            className="flex items-center gap-2 px-4 py-2 rounded-xl bg-indigo-500 hover:bg-indigo-600 text-white text-sm font-medium transition-all shadow-lg shadow-indigo-500/20"
                        >
                            <Plus className="w-4 h-4" />
                            Add Stock
                        </button>
                    </div>

                    <div className="card overflow-hidden">
                        {holdings.length > 0 ? (
                            <div className="overflow-x-auto">
                                <table className="w-full text-left">
                                    <thead className="text-xs text-gray-500 uppercase border-b border-white/5">
                                        <tr>
                                            <th className="px-6 py-4 font-medium">Stock</th>
                                            <th className="px-6 py-4 font-medium text-right">Avg. Price</th>
                                            <th className="px-6 py-4 font-medium text-right">Current</th>
                                            <th className="px-6 py-4 font-medium text-right">Qty</th>
                                            <th className="px-6 py-4 font-medium text-right">Value</th>
                                            <th className="px-6 py-4 font-medium text-right">P&L</th>
                                            <th className="px-6 py-4 font-medium"></th>
                                        </tr>
                                    </thead>
                                    <tbody className="divide-y divide-white/5">
                                        {holdings.map((holding) => (
                                            <tr key={holding.id} className="group hover:bg-white/[0.02] transition-colors">
                                                <td className="px-6 py-4">
                                                    <div className="font-medium text-white">{holding.ticker}</div>
                                                    <div className="text-xs text-gray-500 truncate max-w-[150px]">{holding.name}</div>
                                                </td>
                                                <td className="px-6 py-4 text-right text-gray-300">
                                                    {formatCurrency(holding.buy_price)}
                                                </td>
                                                <td className="px-6 py-4 text-right text-white">
                                                    {formatCurrency(holding.current_price)}
                                                </td>
                                                <td className="px-6 py-4 text-right text-gray-300">
                                                    {holding.quantity}
                                                </td>
                                                <td className="px-6 py-4 text-right font-medium text-white">
                                                    {formatCurrency(holding.current_value)}
                                                </td>
                                                <td className="px-6 py-4 text-right">
                                                    <div className={`text-sm font-medium ${(holding.pnl || 0) >= 0 ? 'text-emerald-400' : 'text-rose-400'}`}>
                                                        {(holding.pnl || 0) >= 0 ? '+' : ''}{formatCurrency(holding.pnl)}
                                                    </div>
                                                    <div className={`text-[10px] ${(holding.pnl_percent || 0) >= 0 ? 'text-emerald-500/70' : 'text-rose-500/70'}`}>
                                                        {(holding.pnl_percent || 0).toFixed(2)}%
                                                    </div>
                                                </td>
                                                <td className="px-6 py-4 text-right">
                                                    <button
                                                        onClick={() => removeHolding(holding.id)}
                                                        className="p-2 rounded-lg text-gray-600 hover:text-rose-400 hover:bg-rose-400/10 transition-all opacity-0 group-hover:opacity-100"
                                                    >
                                                        <Trash2 className="w-4 h-4" />
                                                    </button>
                                                </td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        ) : (
                            <div className="py-20 text-center flex flex-col items-center">
                                <div className="w-16 h-16 rounded-2xl bg-white/5 flex items-center justify-center mb-4 text-gray-600">
                                    <TrendingUp className="w-8 h-8" />
                                </div>
                                <h4 className="text-lg font-medium text-white">No Holdings Yet</h4>
                                <p className="text-gray-500 max-w-xs mx-auto mt-2">
                                    Start tracking your portfolio by adding your first stock purchase.
                                </p>
                                <button
                                    onClick={() => setShowAddModal(true)}
                                    className="mt-6 text-indigo-400 hover:text-indigo-300 text-sm font-medium"
                                >
                                    + Add my first stock
                                </button>
                            </div>
                        )}
                    </div>
                </div>

                {/* Allocation Sidebar */}
                <div className="space-y-6">
                    <div className="card p-6">
                        <h3 className="text-lg font-bold text-white flex items-center gap-2 mb-6">
                            <PieChartIcon className="w-5 h-5 text-indigo-400" />
                            Sector Allocation
                        </h3>
                        {summary?.sector_allocation ? (
                            <AllocationChart data={summary.sector_allocation} />
                        ) : (
                            <div className="h-48 flex items-center justify-center text-gray-600 text-sm">
                                No data available
                            </div>
                        )}
                    </div>

                    <div className="card p-6 bg-indigo-500/5 border-indigo-500/20">
                        <h4 className="font-semibold text-white mb-2">Pro Tip</h4>
                        <p className="text-xs text-gray-400 leading-relaxed">
                            XIRR is the annualized return of your portfolio, accounting for timing of all your cash flows. Use research reports to keep track of your holdings' fundamentals.
                        </p>
                    </div>
                </div>
            </div>

            {/* Add Holding Modal */}
            <AnimatePresence>
                {showAddModal && (
                    <AddHoldingModal
                        onClose={() => setShowAddModal(false)}
                        onAdd={addHolding}
                    />
                )}
            </AnimatePresence>
        </div>
    )
}

function SummaryCard({ title, value, percent, icon, isPnL, positive }: any) {
    const isPositive = isPnL ? (percent || 0) >= 0 : positive

    return (
        <div className="card p-5 space-y-3 relative overflow-hidden group">
            <div className="flex items-center justify-between relative z-10">
                <span className="text-xs font-medium text-gray-500">{title}</span>
                {icon || (
                    <div className={`p-1.5 rounded-lg ${isPositive ? 'bg-emerald-500/10 text-emerald-400' : 'bg-rose-500/10 text-rose-400'}`}>
                        {isPositive ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
                    </div>
                )}
            </div>
            <div className="space-y-1 relative z-10">
                <div className="text-2xl font-bold text-white">{value}</div>
                {percent !== undefined && (
                    <div className={`text-xs font-medium ${isPositive ? 'text-emerald-400' : 'text-rose-400'}`}>
                        {isPositive ? '+' : ''}{percent.toFixed(2)}%
                    </div>
                )}
            </div>
            <div className="absolute top-0 right-0 -mr-4 -mt-4 w-24 h-24 bg-gradient-to-br from-indigo-500/5 to-transparent rounded-full blur-2xl group-hover:from-indigo-500/10 transition-all"></div>
        </div>
    )
}

function AddHoldingModal({ onClose, onAdd }: any) {
    const [ticker, setTicker] = useState('')
    const [qty, setQty] = useState('')
    const [price, setPrice] = useState('')
    const [date, setDate] = useState(new Date().toISOString().split('T')[0])
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault()
        if (!ticker || !qty || !price || !date) {
            setError('Please fill all fields')
            return
        }

        setLoading(true)
        setError('')

        try {
            const success = await onAdd({
                ticker: ticker.toUpperCase(),
                quantity: parseFloat(qty),
                buy_price: parseFloat(price),
                buy_date: date
            })

            if (!success) {
                setError('Failed to add holding. Please check the ticker.')
            }
        } catch (err) {
            setError('Something went wrong')
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="fixed inset-0 z-[100] flex items-center justify-center p-4 sm:p-6">
            <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                onClick={onClose}
                className="absolute inset-0 bg-black/60 backdrop-blur-sm"
            />

            <motion.div
                initial={{ opacity: 0, scale: 0.95, y: 20 }}
                animate={{ opacity: 1, scale: 1, y: 0 }}
                exit={{ opacity: 0, scale: 0.95, y: 20 }}
                className="card w-full max-w-md relative z-10 overflow-hidden"
            >
                <div className="p-6 border-b border-white/5 flex items-center justify-between">
                    <h3 className="text-xl font-bold text-white flex items-center gap-2">
                        <Plus className="w-5 h-5 text-indigo-400" />
                        Add New Holding
                    </h3>
                    <button onClick={onClose} className="text-gray-500 hover:text-white transition-all">
                        <X className="w-5 h-5" />
                    </button>
                </div>

                <form onSubmit={handleSubmit} className="p-6 space-y-4">
                    {error && (
                        <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/20 text-rose-400 text-sm flex items-center gap-2">
                            <AlertCircle className="w-4 h-4" />
                            {error}
                        </div>
                    )}

                    <div className="space-y-1.5">
                        <label className="text-xs font-medium text-gray-400">Ticker Symbol (e.g. RELIANCE.NS)</label>
                        <input
                            autoFocus
                            type="text"
                            value={ticker}
                            onChange={(e) => setTicker(e.target.value)}
                            placeholder="SYMBOL.NS"
                            className="w-full px-4 py-3 rounded-xl bg-white/5 border border-white/10 focus:border-indigo-500/50 focus:ring-1 focus:ring-indigo-500/20 text-white placeholder-gray-600 transition-all outline-none"
                        />
                    </div>

                    <div className="grid grid-cols-2 gap-4">
                        <div className="space-y-1.5">
                            <label className="text-xs font-medium text-gray-400">Quantity</label>
                            <input
                                type="number"
                                step="any"
                                value={qty}
                                onChange={(e) => setQty(e.target.value)}
                                placeholder="0.00"
                                className="w-full px-4 py-3 rounded-xl bg-white/5 border border-white/10 focus:border-indigo-500/50 focus:ring-1 focus:ring-indigo-500/20 text-white placeholder-gray-600 transition-all outline-none"
                            />
                        </div>
                        <div className="space-y-1.5">
                            <label className="text-xs font-medium text-gray-400">Buy Price</label>
                            <input
                                type="number"
                                step="any"
                                value={price}
                                onChange={(e) => setPrice(e.target.value)}
                                placeholder="0.00"
                                className="w-full px-4 py-3 rounded-xl bg-white/5 border border-white/10 focus:border-indigo-500/50 focus:ring-1 focus:ring-indigo-500/20 text-white placeholder-gray-600 transition-all outline-none"
                            />
                        </div>
                    </div>

                    <div className="space-y-1.5">
                        <label className="text-xs font-medium text-gray-400">Purchase Date</label>
                        <div className="relative">
                            <input
                                type="date"
                                value={date}
                                onChange={(e) => setDate(e.target.value)}
                                className="w-full px-4 py-3 rounded-xl bg-white/5 border border-white/10 focus:border-indigo-500/50 focus:ring-1 focus:ring-indigo-500/20 text-white placeholder-gray-600 transition-all outline-none"
                                style={{ colorScheme: 'dark' }}
                            />
                            <Calendar className="absolute right-4 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-500 pointer-events-none" />
                        </div>
                    </div>

                    <div className="pt-4">
                        <button
                            disabled={loading}
                            className="w-full py-3.5 rounded-xl bg-gradient-to-r from-indigo-500 to-purple-500 text-white font-bold hover:shadow-lg hover:shadow-indigo-500/25 transition-all text-sm flex items-center justify-center gap-2"
                        >
                            {loading ? (
                                <>
                                    <Loader2 className="w-4 h-4 animate-spin" />
                                    Processing...
                                </>
                            ) : (
                                'Add to Portfolio'
                            )}
                        </button>
                    </div>
                </form>
            </motion.div>
        </div>
    )
}
