import { useState, useCallback } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import html2canvas from 'html2canvas'
import { jsPDF } from 'jspdf'
import SearchBar from './components/SearchBar'
import ReportView from './components/ReportView'
import LoadingSpinner from './components/LoadingSpinner'
import SettingsModal from './components/SettingsModal'
import Screener from './components/Screener'
import Portfolio from './components/Portfolio'
import { useReportStore } from './store/reportStore'
import { Settings, TrendingUp, Download, Loader2, Sparkles, Zap, Search, LayoutGrid, Wallet } from 'lucide-react'

type TabType = 'research' | 'screener' | 'portfolio'

function App() {
  const [showSettings, setShowSettings] = useState(false)
  const [downloading, setDownloading] = useState(false)
  const [activeTab, setActiveTab] = useState<TabType>('research')
  const { report, loading, error, fetchReport } = useReportStore()

  const handleQuickSearch = useCallback((ticker: string) => {
    if (!loading) {
      fetchReport(ticker)
    }
  }, [loading, fetchReport])

  const handleDownloadPDF = async () => {
    if (!report) return

    setDownloading(true)

    try {
      const reportElement = document.getElementById('report-content')
      if (!reportElement) return

      const canvas = await html2canvas(reportElement, {
        backgroundColor: '#050508',
        scale: 2,
        useCORS: true,
        logging: false,
      })

      const imgWidth = 210
      const pageHeight = 297
      const imgHeight = (canvas.height * imgWidth) / canvas.width

      const pdf = new jsPDF('p', 'mm', 'a4')
      let heightLeft = imgHeight
      let position = 0

      pdf.addImage(canvas.toDataURL('image/png'), 'PNG', 0, position, imgWidth, imgHeight)
      heightLeft -= pageHeight

      while (heightLeft > 0) {
        position = heightLeft - imgHeight
        pdf.addPage()
        pdf.addImage(canvas.toDataURL('image/png'), 'PNG', 0, position, imgWidth, imgHeight)
        heightLeft -= pageHeight
      }

      const ticker = report.meta?.ticker || 'report'
      const date = new Date().toISOString().split('T')[0]
      pdf.save(`${ticker}-research-report-${date}.pdf`)
    } catch (err) {
      console.error('Failed to generate PDF:', err)
    } finally {
      setDownloading(false)
    }
  }

  return (
    <div className="min-h-screen bg-grid-pattern gradient-radial">
      {/* Header */}
      <header className="glass-strong sticky top-0 z-50 border-b border-white/5">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            {/* Logo */}
            <div className="flex items-center gap-3">
              <div className="relative">
                <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-indigo-500 via-purple-500 to-pink-500 flex items-center justify-center shadow-lg shadow-indigo-500/30">
                  <Zap className="w-5 h-5 text-white" />
                </div>
                <div className="absolute -top-1 -right-1 w-3 h-3 rounded-full bg-green-400 border-2 border-[#0a0a10] animate-pulse"></div>
              </div>
              <div>
                <h1 className="text-lg font-bold gradient-text">StockInsight</h1>
                <p className="text-xs text-gray-500">AI-Powered Research</p>
              </div>
            </div>

            {/* Tab Navigation */}
            <div className="flex items-center gap-1 p-1 rounded-xl bg-white/5 border border-white/10">
              <button
                onClick={() => setActiveTab('research')}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all ${activeTab === 'research'
                    ? 'bg-gradient-to-r from-indigo-500 to-purple-500 text-white shadow-lg'
                    : 'text-gray-400 hover:text-white hover:bg-white/5'
                  }`}
              >
                <Search className="w-4 h-4" />
                Research
              </button>
              <button
                onClick={() => setActiveTab('screener')}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all ${activeTab === 'screener'
                    ? 'bg-gradient-to-r from-indigo-500 to-purple-500 text-white shadow-lg'
                    : 'text-gray-400 hover:text-white hover:bg-white/5'
                  }`}
              >
                <LayoutGrid className="w-4 h-4" />
                Screener
              </button>
              <button
                onClick={() => setActiveTab('portfolio')}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all ${activeTab === 'portfolio'
                    ? 'bg-gradient-to-r from-indigo-500 to-purple-500 text-white shadow-lg'
                    : 'text-gray-400 hover:text-white hover:bg-white/5'
                  }`}
              >
                <Wallet className="w-4 h-4" />
                Portfolio
              </button>
            </div>

            {/* Search - only show for research tab */}
            {activeTab === 'research' && (
              <div className="flex-1 max-w-xl mx-8">
                <SearchBar />
              </div>
            )}

            {/* Spacer for other tabs */}
            {activeTab !== 'research' && <div className="flex-1" />}

            {/* Actions */}
            <div className="flex items-center gap-2">
              {report && activeTab === 'research' && (
                <motion.button
                  initial={{ scale: 0 }}
                  animate={{ scale: 1 }}
                  onClick={handleDownloadPDF}
                  disabled={downloading}
                  className="p-2.5 rounded-xl bg-white/5 hover:bg-white/10 border border-white/10 hover:border-indigo-500/30 transition-all disabled:opacity-50"
                  title="Download as PDF"
                >
                  {downloading ? (
                    <Loader2 className="w-5 h-5 text-indigo-400 animate-spin" />
                  ) : (
                    <Download className="w-5 h-5 text-gray-400 hover:text-indigo-400 transition-colors" />
                  )}
                </motion.button>
              )}

              <button
                onClick={() => setShowSettings(true)}
                className="p-2.5 rounded-xl bg-white/5 hover:bg-white/10 border border-white/10 hover:border-indigo-500/30 transition-all"
              >
                <Settings className="w-5 h-5 text-gray-400 hover:text-indigo-400 transition-colors" />
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 relative z-10">
        <AnimatePresence mode="wait">
          {activeTab === 'screener' ? (
            <Screener
              key="screener"
              onSelectStock={(ticker) => {
                setActiveTab('research')
                fetchReport(ticker)
              }}
            />
          ) : activeTab === 'portfolio' ? (
            <Portfolio key="portfolio" />
          ) : loading ? (
            <LoadingSpinner key="loading" />
          ) : error ? (
            <motion.div
              key="error"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className="card text-center py-16"
            >
              <div className="w-16 h-16 mx-auto mb-6 rounded-2xl bg-red-500/10 border border-red-500/20 flex items-center justify-center">
                <span className="text-3xl">⚠️</span>
              </div>
              <div className="text-xl font-semibold text-red-400 mb-2">Something went wrong</div>
              <p className="text-gray-400 max-w-md mx-auto">{error}</p>
            </motion.div>
          ) : report ? (
            <div id="report-content">
              <ReportView key="report" />
            </div>
          ) : (
            <WelcomeScreen key="welcome" onQuickSearch={handleQuickSearch} />
          )}
        </AnimatePresence>
      </main>

      <SettingsModal
        isOpen={showSettings}
        onClose={() => setShowSettings(false)}
      />
    </div>
  )
}

interface WelcomeScreenProps {
  onQuickSearch: (ticker: string) => void
}

function WelcomeScreen({ onQuickSearch }: WelcomeScreenProps) {
  const popularStocks = [
    { ticker: 'RELIANCE.NS', name: 'Reliance', color: 'from-blue-500 to-cyan-500' },
    { ticker: 'TCS.NS', name: 'TCS', color: 'from-purple-500 to-pink-500' },
    { ticker: 'INFY.NS', name: 'Infosys', color: 'from-green-500 to-emerald-500' },
    { ticker: 'AAPL', name: 'Apple', color: 'from-gray-400 to-gray-500' },
    { ticker: 'GOOGL', name: 'Google', color: 'from-red-500 to-yellow-500' },
  ]

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="text-center py-20 relative"
    >
      {/* Background decoration */}
      <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
        <div className="w-[600px] h-[600px] rounded-full bg-gradient-to-br from-indigo-500/5 via-purple-500/5 to-pink-500/5 blur-3xl"></div>
      </div>

      {/* Hero Icon */}
      <motion.div
        initial={{ scale: 0.8, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ type: "spring", stiffness: 100 }}
        className="relative inline-block mb-8"
      >
        <div className="w-28 h-28 rounded-3xl bg-gradient-to-br from-indigo-500 via-purple-500 to-pink-500 flex items-center justify-center shadow-2xl shadow-indigo-500/30 animate-float">
          <TrendingUp className="w-14 h-14 text-white" />
        </div>
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ duration: 20, repeat: Infinity, ease: "linear" }}
          className="absolute -inset-4 rounded-3xl border-2 border-dashed border-indigo-500/20"
        />
        <div className="absolute -top-2 -right-2 w-8 h-8 rounded-full bg-gradient-to-br from-amber-400 to-orange-500 flex items-center justify-center shadow-lg">
          <Sparkles className="w-4 h-4 text-white" />
        </div>
      </motion.div>

      <motion.h2
        initial={{ y: 20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ delay: 0.1 }}
        className="text-4xl md:text-5xl font-bold mb-4"
      >
        <span className="gradient-text">One-Click</span>
        <br />
        <span className="text-white">Company Research</span>
      </motion.h2>

      <motion.p
        initial={{ y: 20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ delay: 0.2 }}
        className="text-gray-400 max-w-lg mx-auto mb-12 text-lg"
      >
        Enter any stock ticker to generate a comprehensive research report with AI-powered fundamental analysis
      </motion.p>

      {/* Quick Search Cards */}
      <motion.div
        initial={{ y: 20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ delay: 0.3 }}
        className="flex flex-wrap justify-center gap-3"
      >
        {popularStocks.map((stock, index) => (
          <motion.button
            key={stock.ticker}
            initial={{ scale: 0.8, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            transition={{ delay: 0.4 + index * 0.1 }}
            whileHover={{ scale: 1.05, y: -2 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => onQuickSearch(stock.ticker)}
            className="group relative px-6 py-3 rounded-xl bg-white/[0.03] border border-white/10 hover:border-indigo-500/50 transition-all overflow-hidden"
          >
            <div className={`absolute inset-0 bg-gradient-to-r ${stock.color} opacity-0 group-hover:opacity-10 transition-opacity`}></div>
            <div className="relative flex items-center gap-2">
              <div className={`w-2 h-2 rounded-full bg-gradient-to-r ${stock.color}`}></div>
              <span className="text-gray-300 group-hover:text-white transition-colors font-medium">
                {stock.name}
              </span>
              <span className="text-gray-500 text-sm">
                {stock.ticker}
              </span>
            </div>
          </motion.button>
        ))}
      </motion.div>

      {/* Features hint */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.8 }}
        className="mt-16 flex flex-wrap justify-center gap-8 text-sm text-gray-500"
      >
        {['AI Analysis', 'Earnings Data', 'Competitor Analysis', 'Risk Assessment'].map((feature, i) => (
          <div key={i} className="flex items-center gap-2">
            <div className="w-1.5 h-1.5 rounded-full bg-indigo-500"></div>
            {feature}
          </div>
        ))}
      </motion.div>
    </motion.div>
  )
}

export default App
