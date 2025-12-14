import { motion } from 'framer-motion'
import { useReportStore } from '../store/reportStore'
import Overview from './sections/Overview'
import ProsCons from './sections/ProsCons'
import Competitors from './sections/Competitors'
import Earnings from './sections/Earnings'
import Presentation from './sections/Presentation'
import Forensics from './sections/Forensics'
import { 
  Building2, 
  Clock, 
  Cpu, 
  ExternalLink,
  TrendingUp,
  TrendingDown,
  Sparkles
} from 'lucide-react'

const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.1,
      delayChildren: 0.1
    }
  }
}

const itemVariants = {
  hidden: { opacity: 0, y: 30 },
  visible: { 
    opacity: 1, 
    y: 0,
    transition: {
      type: "spring",
      stiffness: 100,
      damping: 15
    }
  }
}

export default function ReportView() {
  const { report } = useReportStore()

  if (!report) return null

  const { meta, company_info, financial_metrics, news } = report

  const formatNumber = (num: number | null, prefix = '') => {
    if (num === null) return 'N/A'
    if (Math.abs(num) >= 1e12) return `${prefix}${(num / 1e12).toFixed(2)}T`
    if (Math.abs(num) >= 1e9) return `${prefix}${(num / 1e9).toFixed(2)}B`
    if (Math.abs(num) >= 1e7) return `${prefix}${(num / 1e7).toFixed(2)}Cr`
    if (Math.abs(num) >= 1e6) return `${prefix}${(num / 1e6).toFixed(2)}M`
    return `${prefix}${num.toLocaleString()}`
  }

  const formatPercent = (num: number | null) => {
    if (num === null) return 'N/A'
    const val = Math.abs(num) < 5 ? num * 100 : num
    return `${val.toFixed(2)}%`
  }

  return (
    <motion.div
      variants={containerVariants}
      initial="hidden"
      animate="visible"
      className="space-y-8 relative z-10"
    >
      {/* Company Header */}
      <motion.div variants={itemVariants} className="card">
        <div className="flex flex-col lg:flex-row lg:items-start justify-between gap-6">
          {/* Company Info */}
          <div className="flex items-start gap-5">
            <div className="relative">
              <div className="w-20 h-20 rounded-2xl bg-gradient-to-br from-indigo-500 via-purple-500 to-pink-500 flex items-center justify-center animate-pulse-glow">
                <Building2 className="w-10 h-10 text-white" />
              </div>
              <div className="absolute -bottom-1 -right-1 w-6 h-6 rounded-full bg-green-500 border-2 border-[#111118] flex items-center justify-center">
                <Sparkles className="w-3 h-3 text-white" />
              </div>
            </div>
            <div>
              <div className="flex items-center gap-3 mb-2">
                <h1 className="text-3xl font-bold gradient-text">
                  {company_info.name || meta.ticker}
                </h1>
                <span className="badge badge-blue">{meta.ticker}</span>
              </div>
              <div className="flex flex-wrap items-center gap-3 text-sm text-gray-400">
                <span className="flex items-center gap-1.5">
                  <span className="w-2 h-2 rounded-full bg-indigo-500"></span>
                  {company_info.sector}
                </span>
                {company_info.industry && (
                  <>
                    <span className="text-gray-600">•</span>
                    <span>{company_info.industry}</span>
                  </>
                )}
                {company_info.website && (
                  <>
                    <span className="text-gray-600">•</span>
                    <a
                      href={company_info.website}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="flex items-center gap-1 text-indigo-400 hover:text-indigo-300 transition-colors"
                    >
                      Website <ExternalLink className="w-3 h-3" />
                    </a>
                  </>
                )}
              </div>
            </div>
          </div>

          {/* Meta Info */}
          <div className="flex flex-wrap items-center gap-3">
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-gray-800/50 text-sm text-gray-400">
              <Clock className="w-4 h-4 text-indigo-400" />
              <span>{new Date(meta.generated_at).toLocaleString()}</span>
            </div>
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-gray-800/50 text-sm text-gray-400">
              <Cpu className="w-4 h-4 text-purple-400" />
              <span className="capitalize">{meta.provider}</span>
            </div>
            {meta.from_cache && (
              <span className="badge badge-yellow">Cached</span>
            )}
          </div>
        </div>

        {/* Key Metrics Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-4 mt-8 pt-8 border-t border-white/5">
          <MetricCard
            label="Current Price"
            value={formatNumber(financial_metrics.current_price, '₹')}
            trend={financial_metrics.current_price && financial_metrics.previous_close 
              ? (financial_metrics.current_price > financial_metrics.previous_close ? 'up' : 'down')
              : undefined}
          />
          <MetricCard
            label="Market Cap"
            value={formatNumber(company_info.market_cap)}
          />
          <MetricCard
            label="P/E Ratio"
            value={financial_metrics.pe_ratio?.toFixed(2) || 'N/A'}
          />
          <MetricCard
            label="P/B Ratio"
            value={financial_metrics.pb_ratio?.toFixed(2) || 'N/A'}
          />
          <MetricCard
            label="ROE"
            value={formatPercent(financial_metrics.roe)}
            trend={financial_metrics.roe && financial_metrics.roe > 0.15 ? 'up' : undefined}
          />
          <MetricCard
            label="Debt/Equity"
            value={financial_metrics.debt_to_equity?.toFixed(2) || 'N/A'}
            trend={financial_metrics.debt_to_equity && financial_metrics.debt_to_equity > 1 ? 'down' : undefined}
          />
        </div>

        {/* News Sentiment */}
        {news?.sentiment && (
          <div className="mt-6 pt-6 border-t border-white/5">
            <div className="flex items-center gap-4">
              <span className="text-sm text-gray-400">Market Sentiment</span>
              <div className="flex items-center gap-2">
                <span className={`badge ${
                  news.sentiment.sentiment === 'positive' ? 'badge-green' :
                  news.sentiment.sentiment === 'negative' ? 'badge-red' :
                  'badge-yellow'
                }`}>
                  {news.sentiment.sentiment.charAt(0).toUpperCase() + news.sentiment.sentiment.slice(1)}
                </span>
                <div className="flex items-center gap-1">
                  <div className="h-1.5 w-24 rounded-full bg-gray-800 overflow-hidden">
                    <div 
                      className={`h-full rounded-full transition-all duration-500 ${
                        news.sentiment.sentiment === 'positive' ? 'bg-gradient-to-r from-green-500 to-emerald-400' :
                        news.sentiment.sentiment === 'negative' ? 'bg-gradient-to-r from-red-500 to-rose-400' :
                        'bg-gradient-to-r from-yellow-500 to-amber-400'
                      }`}
                      style={{ width: `${news.sentiment.confidence * 100}%` }}
                    />
                  </div>
                  <span className="text-xs text-gray-500">
                    {(news.sentiment.confidence * 100).toFixed(0)}%
                  </span>
                </div>
              </div>
            </div>
          </div>
        )}
      </motion.div>

      {/* Report Sections */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <motion.div variants={itemVariants}>
          <Overview />
        </motion.div>
        
        <motion.div variants={itemVariants}>
          <ProsCons />
        </motion.div>
      </div>

      <motion.div variants={itemVariants}>
        <Competitors />
      </motion.div>

      <motion.div variants={itemVariants}>
        <Earnings />
      </motion.div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <motion.div variants={itemVariants}>
          <Presentation />
        </motion.div>
        
        <motion.div variants={itemVariants}>
          <Forensics />
        </motion.div>
      </div>
    </motion.div>
  )
}

interface MetricCardProps {
  label: string
  value: string
  trend?: 'up' | 'down'
}

function MetricCard({ label, value, trend }: MetricCardProps) {
  return (
    <div className="metric-card text-center group">
      <div className="text-xs text-gray-500 mb-2 uppercase tracking-wider">{label}</div>
      <div className="flex items-center justify-center gap-2">
        <span className="text-xl font-bold text-white group-hover:gradient-text transition-all">
          {value}
        </span>
        {trend === 'up' && (
          <TrendingUp className="w-4 h-4 text-emerald-400 icon-glow" />
        )}
        {trend === 'down' && (
          <TrendingDown className="w-4 h-4 text-red-400 icon-glow" />
        )}
      </div>
    </div>
  )
}
