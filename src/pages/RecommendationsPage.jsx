import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { motion, AnimatePresence } from 'framer-motion'
import { Sparkles, RefreshCw, X, Clock, TrendingUp, DollarSign, ChevronDown, ChevronUp, BookOpen } from 'lucide-react'
import api from '../utils/api'
import toast from 'react-hot-toast'

const PRIORITIES = ['all', 'critical', 'high', 'medium', 'low']
const PRIORITY_STYLE = {
  critical: 'bg-red-400/15 text-red-400 border-red-400/20',
  high: 'bg-orange-400/15 text-orange-400 border-orange-400/20',
  medium: 'bg-accent/15 text-accent-light border-accent/20',
  low: 'bg-gray-500/15 text-gray-400 border-gray-500/20',
}

function SkillCard({ rec, onDismiss }) {
  const [expanded, setExpanded] = useState(false)

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, x: -20, scale: 0.95 }}
      className="card p-5 hover:border-accent/20 transition-all duration-200"
    >
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap mb-1.5">
            <h3 className="font-semibold text-white">{rec.skill.name}</h3>
            <span className={`badge border ${PRIORITY_STYLE[rec.priority]}`}>{rec.priority}</span>
            {rec.skill.trending && (
              <span className="badge bg-emerald-400/10 text-emerald-400 border border-emerald-400/20 flex items-center gap-1">
                <TrendingUp size={10} /> Trending
              </span>
            )}
            <span className="badge bg-surface-2 text-gray-400">{rec.skill.category}</span>
          </div>
          <p className="text-sm text-gray-400 leading-relaxed">{rec.skill.description}</p>
        </div>

        {/* Score ring */}
        <div className="shrink-0 w-14 h-14 rounded-full border-2 border-accent/40 flex items-center justify-center bg-accent/5">
          <div className="text-center">
            <p className="text-base font-bold text-accent-light leading-none">{(rec.score * 100).toFixed(0)}</p>
            <p className="text-[9px] text-gray-600 uppercase tracking-wide">score</p>
          </div>
        </div>
      </div>

      {/* Meta info */}
      <div className="flex items-center gap-4 mt-3 text-xs text-gray-500">
        <span className="flex items-center gap-1">
          <Clock size={12} /> {rec.skill.avg_time_to_learn_hours}h to learn
        </span>
        <span className="flex items-center gap-1">
          <BookOpen size={12} /> {rec.skill.difficulty_level}
        </span>
        {rec.skill.salary_impact_pct > 0 && (
          <span className="flex items-center gap-1 text-emerald-400">
            <DollarSign size={12} /> +{rec.skill.salary_impact_pct}% salary impact
          </span>
        )}
        <span className="ml-auto text-gray-600">
          Market demand: <span className="text-accent-light font-medium">{(rec.skill.demand_score * 100).toFixed(0)}%</span>
        </span>
      </div>

      {/* Reason */}
      <div className="mt-3 bg-surface-2 rounded-xl px-4 py-3">
        <p className="text-xs text-gray-400 italic">{rec.reason}</p>
      </div>

      {/* Expandable resources */}
      {rec.skill.resources?.length > 0 && (
        <>
          <button
            onClick={() => setExpanded(!expanded)}
            className="flex items-center gap-1.5 text-xs text-accent-light mt-3 hover:underline"
          >
            {expanded ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
            {expanded ? 'Hide' : 'Show'} learning resources ({rec.skill.resources.length})
          </button>
          <AnimatePresence>
            {expanded && (
              <motion.div
                initial={{ height: 0, opacity: 0 }}
                animate={{ height: 'auto', opacity: 1 }}
                exit={{ height: 0, opacity: 0 }}
                className="overflow-hidden mt-2 space-y-1.5"
              >
                {rec.skill.resources.map((r, i) => (
                  <a
                    key={i}
                    href={r.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center gap-2 text-xs text-gray-400 hover:text-accent-light transition-colors p-2 bg-surface-2 rounded-lg"
                  >
                    <span className="badge bg-surface-3 text-gray-500 capitalize">{r.type}</span>
                    {r.name}
                  </a>
                ))}
              </motion.div>
            )}
          </AnimatePresence>
        </>
      )}

      {/* Dismiss */}
      <button
        onClick={() => onDismiss(rec.id)}
        className="absolute top-4 right-4 text-gray-600 hover:text-red-400 transition-colors p-1"
      >
        <X size={14} />
      </button>
    </motion.div>
  )
}

export default function RecommendationsPage() {
  const [priority, setPriority] = useState('all')
  const [category, setCategory] = useState('')
  const queryClient = useQueryClient()

  const { data: recommendations, isLoading, isFetching, refetch } = useQuery({
    queryKey: ['recommendations', priority, category],
    queryFn: () => {
      const params = {}
      if (priority !== 'all') params.priority = priority
      if (category) params.category = category
      return api.get('/recommendations/', { params }).then(r => r.data)
    },
  })

  const refreshMutation = useMutation({
    mutationFn: () => api.get('/recommendations/?refresh=true').then(r => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['recommendations'] })
      queryClient.invalidateQueries({ queryKey: ['rec-stats'] })
      toast.success('Recommendations refreshed!')
    }
  })

  const dismissMutation = useMutation({
    mutationFn: (id) => api.post(`/recommendations/${id}/dismiss`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['recommendations'] })
      toast.success('Dismissed')
    }
  })

  const categories = [...new Set(recommendations?.map(r => r.skill.category) || [])]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-display text-3xl text-white">Recommendations</h1>
          <p className="text-gray-400 mt-1 text-sm">
            {recommendations?.length || 0} personalized skill recommendations for your profile
          </p>
        </div>
        <button
          onClick={() => refreshMutation.mutate()}
          disabled={refreshMutation.isPending}
          className="btn-ghost"
        >
          <RefreshCw size={16} className={refreshMutation.isPending ? 'animate-spin' : ''} />
          Refresh
        </button>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-3 flex-wrap">
        <div className="flex bg-surface-1 border border-surface-3 rounded-xl p-1 gap-1">
          {PRIORITIES.map(p => (
            <button
              key={p}
              onClick={() => setPriority(p)}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium capitalize transition-all duration-150 ${
                priority === p ? 'bg-accent text-white' : 'text-gray-400 hover:text-white'
              }`}
            >
              {p}
            </button>
          ))}
        </div>

        {categories.length > 0 && (
          <select
            value={category}
            onChange={e => setCategory(e.target.value)}
            className="bg-surface-1 border border-surface-3 rounded-xl px-3 py-2 text-sm text-gray-300 outline-none"
          >
            <option value="">All Categories</option>
            {categories.map(c => <option key={c} value={c}>{c}</option>)}
          </select>
        )}
      </div>

      {/* List */}
      {isLoading ? (
        <div className="space-y-4">
          {[...Array(5)].map((_, i) => (
            <div key={i} className="card p-5 animate-pulse">
              <div className="h-4 bg-surface-3 rounded w-1/3 mb-2" />
              <div className="h-3 bg-surface-3 rounded w-3/4" />
            </div>
          ))}
        </div>
      ) : (
        <div className="space-y-4 relative">
          <AnimatePresence>
            {recommendations?.map(rec => (
              <div key={rec.id} className="relative">
                <SkillCard rec={rec} onDismiss={(id) => dismissMutation.mutate(id)} />
              </div>
            ))}
          </AnimatePresence>

          {recommendations?.length === 0 && (
            <div className="card p-12 text-center">
              <Sparkles size={40} className="mx-auto mb-3 text-gray-600" />
              <p className="text-gray-400">No recommendations match your current filters.</p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}