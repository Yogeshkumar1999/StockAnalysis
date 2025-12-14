import { Shield, AlertTriangle, CheckCircle2, XCircle, Activity } from 'lucide-react'
import { useReportStore } from '../../store/reportStore'
import { motion } from 'framer-motion'

export default function Forensics() {
  const { report } = useReportStore()

  if (!report) return null

  const { forensics } = report

  const getRiskConfig = (rating: string) => {
    const r = rating.toLowerCase()
    if (r === 'low') return {
      color: 'from-emerald-500 to-green-600',
      bg: 'bg-emerald-500/10',
      border: 'border-emerald-500/30',
      text: 'text-emerald-400',
      icon: CheckCircle2,
      glow: 'shadow-emerald-500/20'
    }
    if (r === 'low-moderate') return {
      color: 'from-green-500 to-teal-600',
      bg: 'bg-green-500/10',
      border: 'border-green-500/30',
      text: 'text-green-400',
      icon: CheckCircle2,
      glow: 'shadow-green-500/20'
    }
    if (r === 'moderate') return {
      color: 'from-amber-500 to-orange-600',
      bg: 'bg-amber-500/10',
      border: 'border-amber-500/30',
      text: 'text-amber-400',
      icon: AlertTriangle,
      glow: 'shadow-amber-500/20'
    }
    if (r === 'high') return {
      color: 'from-red-500 to-rose-600',
      bg: 'bg-red-500/10',
      border: 'border-red-500/30',
      text: 'text-red-400',
      icon: XCircle,
      glow: 'shadow-red-500/20'
    }
    return {
      color: 'from-gray-500 to-gray-600',
      bg: 'bg-gray-500/10',
      border: 'border-gray-500/30',
      text: 'text-gray-400',
      icon: Activity,
      glow: 'shadow-gray-500/20'
    }
  }

  const riskConfig = getRiskConfig(forensics.risk_rating)
  const RiskIcon = riskConfig.icon

  return (
    <div className="card h-full">
      <h2 className="section-title">
        <Shield className="w-5 h-5 text-indigo-400 icon-glow" />
        Forensics Analysis
      </h2>

      {/* Risk Rating Hero */}
      <motion.div
        initial={{ scale: 0.95, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        className={`relative overflow-hidden rounded-2xl ${riskConfig.bg} ${riskConfig.border} border p-6 mb-6`}
      >
        <div className="absolute inset-0 bg-gradient-to-br from-white/5 to-transparent"></div>
        <div className="relative flex items-center justify-between">
          <div>
            <div className="text-sm text-gray-400 mb-2 uppercase tracking-wider">Risk Assessment</div>
            <div className={`flex items-center gap-3 text-2xl font-bold ${riskConfig.text}`}>
              <RiskIcon className="w-8 h-8" />
              {forensics.risk_rating}
            </div>
          </div>
          <div className={`w-20 h-20 rounded-2xl bg-gradient-to-br ${riskConfig.color} flex items-center justify-center shadow-xl ${riskConfig.glow}`}>
            <RiskIcon className="w-10 h-10 text-white" />
          </div>
        </div>
      </motion.div>

      {/* Analysis Sections */}
      <div className="space-y-3 mb-6">
        {forensics.earnings_quality && (
          <ForensicItem
            title="Earnings Quality"
            content={forensics.earnings_quality}
          />
        )}
        {forensics.cash_conversion && (
          <ForensicItem
            title="Cash Conversion"
            content={forensics.cash_conversion}
          />
        )}
        {forensics.cash_flow_trends && (
          <ForensicItem
            title="Cash Flow Trends"
            content={forensics.cash_flow_trends}
          />
        )}
        {forensics.balance_sheet && (
          <ForensicItem
            title="Balance Sheet & Leverage"
            content={forensics.balance_sheet}
          />
        )}
      </div>

      {/* Red Flags */}
      {forensics.red_flags && forensics.red_flags.length > 0 && (
        <div className="mb-6">
          <div className="flex items-center gap-2 mb-3">
            <AlertTriangle className="w-4 h-4 text-red-400" />
            <span className="text-sm font-semibold text-red-400 uppercase tracking-wider">Red Flags</span>
          </div>
          <ul className="space-y-2">
            {forensics.red_flags.map((flag, index) => (
              <motion.li
                key={index}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.1 }}
                className="flex items-start gap-3 p-3 rounded-xl bg-red-500/5 border border-red-500/10"
              >
                <XCircle className="w-4 h-4 text-red-500 mt-0.5 flex-shrink-0" />
                <span className="text-sm text-gray-300">{flag}</span>
              </motion.li>
            ))}
          </ul>
        </div>
      )}

      {/* Summary */}
      {forensics.summary && (
        <div className="p-4 rounded-xl bg-white/[0.02] border border-white/5">
          <div className="text-xs text-gray-500 mb-2 uppercase tracking-wider">Summary</div>
          <p className="text-sm text-gray-300 leading-relaxed">{forensics.summary}</p>
        </div>
      )}
    </div>
  )
}

interface ForensicItemProps {
  title: string
  content: string
}

function ForensicItem({ title, content }: ForensicItemProps) {
  return (
    <div className="p-4 rounded-xl bg-white/[0.02] border border-white/5 hover:border-indigo-500/20 transition-all">
      <div className="text-sm font-medium text-indigo-300 mb-2">{title}</div>
      <p className="text-sm text-gray-400 leading-relaxed">{content}</p>
    </div>
  )
}
