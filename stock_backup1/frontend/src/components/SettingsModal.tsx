import { useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { X, Check, Cpu } from 'lucide-react'
import { useReportStore } from '../store/reportStore'
import { api } from '../services/api'

interface SettingsModalProps {
  isOpen: boolean
  onClose: () => void
}

const providers = [
  { 
    id: 'openai', 
    name: 'OpenAI GPT-4', 
    description: 'Most capable, best for detailed analysis',
    color: 'from-green-500 to-emerald-600'
  },
  { 
    id: 'gemini', 
    name: 'Google Gemini', 
    description: 'Fast and efficient, good balance',
    color: 'from-blue-500 to-cyan-600'
  },
  { 
    id: 'claude', 
    name: 'Anthropic Claude', 
    description: 'Excellent reasoning and analysis',
    color: 'from-orange-500 to-amber-600'
  },
  { 
    id: 'ollama', 
    name: 'Ollama (Local)', 
    description: 'Run locally with Ollama server',
    color: 'from-purple-500 to-violet-600'
  },
  { 
    id: 'lmstudio', 
    name: 'LM Studio (Local)', 
    description: 'Run locally with LM Studio, no API key needed',
    color: 'from-pink-500 to-rose-600'
  },
]

export default function SettingsModal({ isOpen, onClose }: SettingsModalProps) {
  const { provider, setProvider } = useReportStore()
  const [selectedProvider, setSelectedProvider] = useState(provider || 'lmstudio')
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    if (provider) {
      setSelectedProvider(provider)
    }
  }, [provider])

  const handleSave = async () => {
    setSaving(true)
    console.log('💾 Saving provider setting:', selectedProvider)
    try {
      await api.updateSettings({ provider: selectedProvider })
      setProvider(selectedProvider)
      console.log('✅ Provider updated to:', selectedProvider)
      onClose()
    } catch (err) {
      console.error('Failed to update settings:', err)
    } finally {
      setSaving(false)
    }
  }

  return (
    <AnimatePresence>
      {isOpen && (
        <>
          {/* Backdrop */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="fixed inset-0 bg-black/60 backdrop-blur-sm z-[100]"
          />

          {/* Modal Container - scrollable */}
          <div className="fixed inset-0 z-[101] overflow-y-auto">
            <div className="flex min-h-full items-center justify-center p-4">
              <motion.div
                initial={{ opacity: 0, scale: 0.95, y: 20 }}
                animate={{ opacity: 1, scale: 1, y: 0 }}
                exit={{ opacity: 0, scale: 0.95, y: 20 }}
                className="w-full max-w-lg"
              >
                <div className="glass-strong rounded-2xl p-6">
                  {/* Header */}
                  <div className="flex items-center justify-between mb-6">
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 rounded-xl bg-indigo-500/20 flex items-center justify-center">
                        <Cpu className="w-5 h-5 text-indigo-400" />
                      </div>
                      <div>
                        <h2 className="text-lg font-semibold text-white">Settings</h2>
                        <p className="text-sm text-gray-400">Choose your AI provider</p>
                      </div>
                    </div>
                    <button
                      onClick={onClose}
                      className="p-2 hover:bg-gray-800 rounded-lg transition-colors"
                    >
                      <X className="w-5 h-5 text-gray-400" />
                    </button>
                  </div>

                  {/* Provider Selection - scrollable area */}
                  <div className="space-y-3 mb-6 max-h-[50vh] overflow-y-auto pr-2">
                    {providers.map((p) => (
                      <button
                        key={p.id}
                        onClick={() => setSelectedProvider(p.id)}
                        className={`w-full p-4 rounded-xl border transition-all text-left ${
                          selectedProvider === p.id
                            ? 'border-indigo-500 bg-indigo-500/10'
                            : 'border-gray-700 hover:border-gray-600 bg-gray-800/50'
                        }`}
                      >
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-3">
                            <div className={`w-8 h-8 rounded-lg bg-gradient-to-br ${p.color} flex items-center justify-center`}>
                              <Cpu className="w-4 h-4 text-white" />
                            </div>
                            <div>
                              <div className="font-medium text-white">{p.name}</div>
                              <div className="text-sm text-gray-400">{p.description}</div>
                            </div>
                          </div>
                          {selectedProvider === p.id && (
                            <Check className="w-5 h-5 text-indigo-400 flex-shrink-0" />
                          )}
                        </div>
                      </button>
                    ))}
                  </div>

                  {/* Current Selection Info */}
                  <div className="mb-4 p-3 rounded-lg bg-gray-800/50 border border-gray-700">
                    <div className="text-xs text-gray-500 mb-1">Currently selected:</div>
                    <div className="text-sm text-indigo-400 font-medium">
                      {providers.find(p => p.id === selectedProvider)?.name || selectedProvider}
                    </div>
                  </div>

                  {/* Footer */}
                  <div className="flex gap-3">
                    <button
                      onClick={onClose}
                      className="flex-1 py-2.5 px-4 rounded-xl border border-gray-700 text-gray-300 hover:bg-gray-800 transition-colors"
                    >
                      Cancel
                    </button>
                    <button
                      onClick={handleSave}
                      disabled={saving}
                      className="flex-1 py-2.5 px-4 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white font-medium transition-colors disabled:opacity-50"
                    >
                      {saving ? 'Saving...' : 'Save Changes'}
                    </button>
                  </div>
                </div>
              </motion.div>
            </div>
          </div>
        </>
      )}
    </AnimatePresence>
  )
}
