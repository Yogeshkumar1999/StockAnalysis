import { Scale, CheckCircle2, XCircle, TrendingUp, TrendingDown } from 'lucide-react'
import { useReportStore } from '../../store/reportStore'
import { motion } from 'framer-motion'

export default function ProsCons() {
  const { report } = useReportStore()
  
  if (!report) return null

  const { pros_cons } = report

  return (
    <div className="card h-full">
      <h2 className="section-title">
        <Scale className="w-5 h-5 text-indigo-400 icon-glow" />
        Investment Analysis
      </h2>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Pros */}
        <div className="space-y-3">
          <div className="flex items-center gap-2 mb-4">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-emerald-500 to-green-600 flex items-center justify-center">
              <TrendingUp className="w-4 h-4 text-white" />
            </div>
            <span className="text-sm font-semibold text-emerald-400 uppercase tracking-wider">Strengths</span>
          </div>
          <ul className="space-y-2">
            {pros_cons.pros.length > 0 ? (
              pros_cons.pros.map((pro, index) => (
                <motion.li 
                  key={index}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.1 }}
                  className="flex items-start gap-3 p-3 rounded-xl bg-emerald-500/5 border border-emerald-500/10 hover:border-emerald-500/30 transition-all group"
                >
                  <CheckCircle2 className="w-5 h-5 text-emerald-500 mt-0.5 flex-shrink-0 group-hover:scale-110 transition-transform" />
                  <span className="text-sm text-gray-300 leading-relaxed">{pro}</span>
                </motion.li>
              ))
            ) : (
              <li className="text-sm text-gray-500 italic">No pros available</li>
            )}
          </ul>
        </div>

        {/* Cons */}
        <div className="space-y-3">
          <div className="flex items-center gap-2 mb-4">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-red-500 to-rose-600 flex items-center justify-center">
              <TrendingDown className="w-4 h-4 text-white" />
            </div>
            <span className="text-sm font-semibold text-red-400 uppercase tracking-wider">Risks</span>
          </div>
          <ul className="space-y-2">
            {pros_cons.cons.length > 0 ? (
              pros_cons.cons.map((con, index) => (
                <motion.li 
                  key={index}
                  initial={{ opacity: 0, x: 20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.1 }}
                  className="flex items-start gap-3 p-3 rounded-xl bg-red-500/5 border border-red-500/10 hover:border-red-500/30 transition-all group"
                >
                  <XCircle className="w-5 h-5 text-red-500 mt-0.5 flex-shrink-0 group-hover:scale-110 transition-transform" />
                  <span className="text-sm text-gray-300 leading-relaxed">{con}</span>
                </motion.li>
              ))
            ) : (
              <li className="text-sm text-gray-500 italic">No cons available</li>
            )}
          </ul>
        </div>
      </div>
    </div>
  )
}
