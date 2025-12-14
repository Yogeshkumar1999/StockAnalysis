import { Users, Building2, Swords } from 'lucide-react'
import { useReportStore } from '../../store/reportStore'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { motion } from 'framer-motion'

export default function Competitors() {
  const { report } = useReportStore()
  
  if (!report) return null

  const { competitors } = report

  return (
    <div className="card">
      <h2 className="section-title">
        <Swords className="w-5 h-5 text-indigo-400 icon-glow" />
        Competitive Landscape
      </h2>

      {/* Peer Table */}
      {competitors.peers && competitors.peers.length > 0 && (
        <div className="overflow-x-auto mb-8">
          <table className="data-table">
            <thead>
              <tr>
                <th>Company</th>
                <th>Price</th>
                <th>P/E</th>
                <th>Market Cap</th>
              </tr>
            </thead>
            <tbody>
              {competitors.peers.map((peer, index) => (
                <motion.tr 
                  key={index}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.1 }}
                >
                  <td>
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-gray-700 to-gray-800 flex items-center justify-center border border-white/5">
                        <Building2 className="w-5 h-5 text-gray-400" />
                      </div>
                      <span className="text-white font-medium">{peer.name}</span>
                    </div>
                  </td>
                  <td>
                    <span className="text-gray-300 font-mono">{peer.cmp || 'N/A'}</span>
                  </td>
                  <td>
                    <span className="px-2 py-1 rounded-lg bg-indigo-500/10 text-indigo-300 text-sm font-mono">
                      {peer.pe || 'N/A'}
                    </span>
                  </td>
                  <td>
                    <span className="text-gray-300">{peer.market_cap || 'N/A'}</span>
                  </td>
                </motion.tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Analysis */}
      <div className="p-5 rounded-xl bg-white/[0.02] border border-white/5">
        <div className="flex items-center gap-2 mb-4">
          <Users className="w-4 h-4 text-purple-400" />
          <span className="text-sm font-semibold text-purple-400 uppercase tracking-wider">Analysis</span>
        </div>
        <div className="prose-dark">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>
            {competitors.analysis || 'No competitive analysis available.'}
          </ReactMarkdown>
        </div>
      </div>
    </div>
  )
}
