import { Building2, Globe, Users, MapPin, Zap } from 'lucide-react'
import { useReportStore } from '../../store/reportStore'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'

export default function Overview() {
  const { report } = useReportStore()
  
  if (!report) return null

  const { overview } = report

  const infoItems = [
    { icon: Globe, label: 'Industry', value: overview.industry, color: 'from-indigo-500 to-blue-500' },
    { icon: Users, label: 'Employees', value: overview.employees?.toLocaleString(), color: 'from-purple-500 to-pink-500' },
    { icon: MapPin, label: 'Country', value: overview.country, color: 'from-emerald-500 to-teal-500' },
    { icon: Building2, label: 'Sector', value: overview.sector, color: 'from-amber-500 to-orange-500' },
  ]

  return (
    <div className="card h-full">
      <h2 className="section-title">
        <Zap className="w-5 h-5 text-indigo-400 icon-glow" />
        Company Overview
      </h2>

      {/* Business Description */}
      <div className="prose-dark mb-8">
        <ReactMarkdown remarkPlugins={[remarkGfm]}>
          {overview.business_description || 'No description available.'}
        </ReactMarkdown>
      </div>

      {/* Quick Info Grid */}
      <div className="grid grid-cols-2 gap-4">
        {infoItems.map((item, index) => (
          <div 
            key={index}
            className="group flex items-center gap-3 p-3 rounded-xl bg-white/[0.02] border border-white/5 hover:border-indigo-500/30 transition-all hover:bg-white/[0.04]"
          >
            <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${item.color} flex items-center justify-center shadow-lg group-hover:scale-110 transition-transform`}>
              <item.icon className="w-5 h-5 text-white" />
            </div>
            <div>
              <div className="text-xs text-gray-500 uppercase tracking-wider">{item.label}</div>
              <div className="text-sm text-white font-medium">{item.value || 'N/A'}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
