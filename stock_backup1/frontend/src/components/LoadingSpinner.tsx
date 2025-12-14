import { motion } from 'framer-motion'
import { 
  Building2, 
  TrendingUp, 
  FileSearch, 
  BarChart3, 
  Shield, 
  Newspaper,
  Sparkles,
  Zap
} from 'lucide-react'

const loadingSteps = [
  { icon: Building2, text: 'Fetching company data...', color: 'from-blue-500 to-cyan-500' },
  { icon: TrendingUp, text: 'Analyzing financials...', color: 'from-green-500 to-emerald-500' },
  { icon: FileSearch, text: 'Scanning earnings reports...', color: 'from-purple-500 to-pink-500' },
  { icon: BarChart3, text: 'Comparing with peers...', color: 'from-orange-500 to-amber-500' },
  { icon: Shield, text: 'Running forensics check...', color: 'from-red-500 to-rose-500' },
  { icon: Newspaper, text: 'Gathering latest news...', color: 'from-indigo-500 to-violet-500' },
]

export default function LoadingSpinner() {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="flex flex-col items-center justify-center py-20 relative"
    >
      {/* Background glow */}
      <div className="absolute inset-0 flex items-center justify-center">
        <div className="w-96 h-96 rounded-full bg-indigo-500/10 blur-3xl animate-pulse"></div>
      </div>

      {/* Animated logo */}
      <div className="relative mb-10">
        {/* Outer ring */}
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ duration: 8, repeat: Infinity, ease: 'linear' }}
          className="w-32 h-32 rounded-full"
          style={{
            background: 'conic-gradient(from 0deg, #6366f1, #8b5cf6, #3b82f6, #6366f1)',
            padding: '3px',
          }}
        >
          <div className="w-full h-full rounded-full bg-[#050508] flex items-center justify-center">
            <motion.div
              animate={{ rotate: -360 }}
              transition={{ duration: 4, repeat: Infinity, ease: 'linear' }}
              className="w-24 h-24 rounded-full border-2 border-dashed border-indigo-500/30"
            />
          </div>
        </motion.div>
        
        {/* Center icon */}
        <div className="absolute inset-0 flex items-center justify-center">
          <motion.div
            animate={{ scale: [1, 1.1, 1] }}
            transition={{ duration: 2, repeat: Infinity }}
            className="w-16 h-16 rounded-2xl bg-gradient-to-br from-indigo-500 via-purple-500 to-pink-500 flex items-center justify-center shadow-xl shadow-indigo-500/30"
          >
            <Zap className="w-8 h-8 text-white" />
          </motion.div>
        </div>

        {/* Floating particles */}
        {[...Array(6)].map((_, i) => (
          <motion.div
            key={i}
            className="absolute w-2 h-2 rounded-full bg-indigo-400"
            initial={{ 
              x: 0, 
              y: 0,
              opacity: 0 
            }}
            animate={{ 
              x: [0, (Math.random() - 0.5) * 100],
              y: [0, (Math.random() - 0.5) * 100],
              opacity: [0, 1, 0]
            }}
            transition={{
              duration: 2,
              repeat: Infinity,
              delay: i * 0.3,
            }}
            style={{
              left: '50%',
              top: '50%',
            }}
          />
        ))}
      </div>

      {/* Loading text */}
      <motion.h3 
        className="text-2xl font-bold gradient-text mb-2"
        animate={{ opacity: [0.7, 1, 0.7] }}
        transition={{ duration: 2, repeat: Infinity }}
      >
        Generating Research Report
      </motion.h3>
      <p className="text-gray-500 mb-10">
        AI is analyzing the company...
      </p>

      {/* Loading steps */}
      <div className="space-y-3 w-full max-w-md">
        {loadingSteps.map((step, index) => (
          <motion.div
            key={index}
            initial={{ opacity: 0, x: -30 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: index * 0.4 }}
            className="flex items-center gap-4 p-4 rounded-xl bg-white/[0.02] border border-white/5"
          >
            <motion.div
              animate={{ 
                scale: [1, 1.2, 1],
                boxShadow: [
                  '0 0 0 rgba(99, 102, 241, 0)',
                  '0 0 20px rgba(99, 102, 241, 0.5)',
                  '0 0 0 rgba(99, 102, 241, 0)'
                ]
              }}
              transition={{ 
                duration: 1.5, 
                repeat: Infinity, 
                delay: index * 0.4 
              }}
              className={`w-10 h-10 rounded-xl bg-gradient-to-br ${step.color} flex items-center justify-center`}
            >
              <step.icon className="w-5 h-5 text-white" />
            </motion.div>
            <span className="text-gray-400">{step.text}</span>
            <motion.div
              animate={{ opacity: [0.3, 1, 0.3] }}
              transition={{ duration: 1, repeat: Infinity, delay: index * 0.4 }}
              className="ml-auto"
            >
              <Sparkles className="w-4 h-4 text-indigo-400" />
            </motion.div>
          </motion.div>
        ))}
      </div>
    </motion.div>
  )
}
