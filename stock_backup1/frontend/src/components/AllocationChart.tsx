import { motion } from 'framer-motion'

interface AllocationChartProps {
    data: Record<string, { value: number; percent: number }>
}

export default function AllocationChart({ data }: AllocationChartProps) {
    const sectors = Object.entries(data).sort((a, b) => b[1].value - a[1].value)

    if (sectors.length === 0) {
        return (
            <div className="h-48 flex items-center justify-center text-gray-500 text-sm">
                No allocation data
            </div>
        )
    }

    // Predefined colors for sectors
    const COLORS = [
        'bg-indigo-500',
        'bg-purple-500',
        'bg-pink-500',
        'bg-blue-500',
        'bg-cyan-500',
        'bg-emerald-500',
        'bg-amber-500',
        'bg-orange-500',
        'bg-rose-500',
        'bg-violet-500',
    ]

    return (
        <div className="space-y-6">
            {/* Visual Bar */}
            <div className="h-4 w-full rounded-full bg-white/5 overflow-hidden flex">
                {sectors.map(([name, info], i) => (
                    <motion.div
                        key={name}
                        initial={{ width: 0 }}
                        animate={{ width: `${info.percent}%` }}
                        transition={{ duration: 1, ease: 'easeOut' }}
                        className={`${COLORS[i % COLORS.length]} h-full tooltip-trigger relative group`}
                    >
                        {/* Tooltip on hover */}
                        <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 px-2 py-1 rounded bg-black/90 text-[10px] text-white whitespace-nowrap opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none z-20">
                            {name}: {info.percent.toFixed(1)}%
                        </div>
                    </motion.div>
                ))}
            </div>

            {/* Legend */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {sectors.map(([name, info], i) => (
                    <div key={name} className="flex items-center justify-between text-xs">
                        <div className="flex items-center gap-2">
                            <div className={`w-2 h-2 rounded-full ${COLORS[i % COLORS.length]}`}></div>
                            <span className="text-gray-400 truncate max-w-[120px]">{name}</span>
                        </div>
                        <span className="text-gray-300 font-medium">{info.percent.toFixed(1)}%</span>
                    </div>
                ))}
            </div>
        </div>
    )
}
