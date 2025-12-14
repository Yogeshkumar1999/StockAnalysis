import { FileText, Info, Presentation as PresentationIcon, Lightbulb } from 'lucide-react'
import { useReportStore } from '../../store/reportStore'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { motion } from 'framer-motion'

export default function Presentation() {
  const { report } = useReportStore()
  
  if (!report) return null

  const { presentation } = report

  return (
    <div className="card h-full">
      <h2 className="section-title">
        <PresentationIcon className="w-5 h-5 text-indigo-400 icon-glow" />
        Investment Highlights
      </h2>

      {/* Note Banner */}
      {presentation.note && (
        <motion.div 
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="flex items-start gap-3 p-4 rounded-xl bg-gradient-to-r from-amber-500/10 to-orange-500/5 border border-amber-500/20 mb-6"
        >
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-amber-500 to-orange-500 flex items-center justify-center flex-shrink-0">
            <Lightbulb className="w-4 h-4 text-white" />
          </div>
          <div>
            <div className="text-sm font-medium text-amber-400 mb-1">Note</div>
            <p className="text-sm text-amber-200/80">{presentation.note}</p>
          </div>
        </motion.div>
      )}

      {/* Highlights Content */}
      <div className="p-5 rounded-xl bg-white/[0.02] border border-white/5">
        <div className="prose-dark">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>
            {presentation.highlights || 'No presentation highlights available.'}
          </ReactMarkdown>
        </div>
      </div>
    </div>
  )
}
