import { BarChart3, TrendingUp, TrendingDown, Calendar, Target, Mic, ExternalLink } from 'lucide-react'
import { useReportStore } from '../../store/reportStore'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { motion } from 'framer-motion'

export default function Earnings() {
  const { report } = useReportStore()
  
  if (!report) return null

  const { earnings, concall_summary } = report

  return (
    <div className="card">
      <h2 className="section-title">
        <BarChart3 className="w-5 h-5 text-indigo-400 icon-glow" />
        Earnings Performance
      </h2>

      {/* Quarterly Earnings Cards */}
      {earnings.quarterly_earnings && earnings.quarterly_earnings.length > 0 && (
        <div className="mb-8">
          <div className="flex items-center gap-2 mb-4">
            <Calendar className="w-4 h-4 text-blue-400" />
            <span className="text-sm font-semibold text-blue-400 uppercase tracking-wider">Recent Quarters</span>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {earnings.quarterly_earnings.map((q, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
                className="p-4 rounded-xl bg-gradient-to-br from-white/[0.03] to-transparent border border-white/5 hover:border-indigo-500/30 transition-all"
              >
                <div className="text-xs text-gray-500 mb-3 font-mono">{q.quarter}</div>
                <div className="space-y-2">
                  <div>
                    <div className="text-xs text-gray-500">Revenue</div>
                    <div className="text-lg font-bold text-white">
                      {q.revenue ? formatLargeNumber(q.revenue) : 'N/A'}
                    </div>
                  </div>
                  <div>
                    <div className="text-xs text-gray-500">Earnings</div>
                    <div className={`text-lg font-bold ${q.earnings && q.earnings > 0 ? 'text-emerald-400' : 'text-red-400'}`}>
                      {q.earnings ? formatLargeNumber(q.earnings) : 'N/A'}
                    </div>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      )}

      {/* Earnings Surprises */}
      {earnings.earnings_history && earnings.earnings_history.length > 0 && (
        <div className="mb-8">
          <div className="flex items-center gap-2 mb-4">
            <Target className="w-4 h-4 text-purple-400" />
            <span className="text-sm font-semibold text-purple-400 uppercase tracking-wider">EPS vs Estimates</span>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {earnings.earnings_history.slice(0, 4).map((e, index) => (
              <motion.div 
                key={index}
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: index * 0.1 }}
                className="relative p-4 rounded-xl bg-white/[0.02] border border-white/5 overflow-hidden"
              >
                {e.surprise_percent !== null && (
                  <div className={`absolute top-0 right-0 px-2 py-1 text-xs font-bold rounded-bl-lg ${
                    e.surprise_percent >= 0 
                      ? 'bg-emerald-500/20 text-emerald-400' 
                      : 'bg-red-500/20 text-red-400'
                  }`}>
                    {e.surprise_percent >= 0 ? '+' : ''}{e.surprise_percent.toFixed(1)}%
                  </div>
                )}
                <div className="text-xs text-gray-500 mb-2">{e.quarter}</div>
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-2xl font-bold text-white">
                    {e.eps_actual?.toFixed(2) || 'N/A'}
                  </span>
                  {e.surprise_percent !== null && (
                    e.surprise_percent >= 0 ? (
                      <TrendingUp className="w-5 h-5 text-emerald-400" />
                    ) : (
                      <TrendingDown className="w-5 h-5 text-red-400" />
                    )
                  )}
                </div>
                <div className="text-xs text-gray-500">
                  Est: {e.eps_estimate?.toFixed(2) || 'N/A'}
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      )}

      {/* Analyst Recommendations */}
      {earnings.recommendations && earnings.recommendations.length > 0 && (
        <div className="mb-8">
          <div className="text-sm font-semibold text-gray-400 mb-3 uppercase tracking-wider">
            Analyst Actions
          </div>
          <div className="flex flex-wrap gap-2">
            {earnings.recommendations.slice(0, 6).map((rec, index) => (
              <motion.div 
                key={index}
                initial={{ opacity: 0, scale: 0.8 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: index * 0.05 }}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium ${
                  rec.grade?.toLowerCase().includes('buy') 
                    ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' 
                    : rec.grade?.toLowerCase().includes('sell') 
                      ? 'bg-red-500/10 text-red-400 border border-red-500/20' 
                      : 'bg-amber-500/10 text-amber-400 border border-amber-500/20'
                }`}
              >
                {rec.firm}: {rec.grade}
              </motion.div>
            ))}
          </div>
        </div>
      )}

      {/* Concall Summary */}
      {concall_summary && concall_summary.available ? (
        <div className="p-5 rounded-xl bg-white/[0.02] border border-white/5">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <Mic className="w-4 h-4 text-indigo-400" />
              <span className="text-sm font-semibold text-indigo-400 uppercase tracking-wider">
                Earnings Call Analysis
              </span>
              {concall_summary.latest_quarter && (
                <span className="px-2 py-0.5 text-xs bg-indigo-500/20 text-indigo-300 rounded-full">
                  {concall_summary.latest_quarter}
                </span>
              )}
            </div>
            {concall_summary.source_urls && concall_summary.source_urls[0] && (
              <a 
                href={concall_summary.source_urls[0]} 
                target="_blank" 
                rel="noopener noreferrer"
                className="flex items-center gap-1 text-xs text-gray-500 hover:text-indigo-400 transition-colors"
              >
                <ExternalLink className="w-3 h-3" />
                Source
              </a>
            )}
          </div>
          
          {concall_summary.num_transcripts && concall_summary.num_transcripts > 1 && (
            <div className="mb-4 px-3 py-2 bg-amber-500/10 border border-amber-500/20 rounded-lg">
              <span className="text-xs text-amber-400">
                📊 Comparing {concall_summary.latest_quarter} vs {concall_summary.previous_quarter}
              </span>
            </div>
          )}
          
          <div className="prose-dark">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {concall_summary.comparison || concall_summary.summary || 'No concall analysis available.'}
            </ReactMarkdown>
          </div>
        </div>
      ) : (
        <div className="p-5 rounded-xl bg-white/[0.02] border border-white/5">
          <div className="flex items-center gap-2 mb-4">
            <Mic className="w-4 h-4 text-gray-500" />
            <span className="text-sm font-semibold text-gray-500 uppercase tracking-wider">
              Earnings Call Analysis
            </span>
          </div>
          <p className="text-sm text-gray-500">
            {concall_summary?.note || 'No earnings call transcripts available for this stock.'}
          </p>
        </div>
      )}
    </div>
  )
}

function formatLargeNumber(num: number): string {
  if (Math.abs(num) >= 1e12) return `${(num / 1e12).toFixed(2)}T`
  if (Math.abs(num) >= 1e9) return `${(num / 1e9).toFixed(2)}B`
  if (Math.abs(num) >= 1e7) return `${(num / 1e7).toFixed(2)}Cr`
  if (Math.abs(num) >= 1e6) return `${(num / 1e6).toFixed(2)}M`
  return num.toLocaleString()
}
