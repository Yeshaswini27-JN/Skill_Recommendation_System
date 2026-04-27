import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { Search, Plus, Check, TrendingUp, Clock, DollarSign, Loader2 } from 'lucide-react'
import api from '../utils/api'
import toast from 'react-hot-toast'

const DIFFICULTY_COLORS = {
  Beginner: 'bg-emerald-400/10 text-emerald-400',
  Intermediate: 'bg-accent/10 text-accent-light',
  Advanced: 'bg-orange-400/10 text-orange-400',
  Expert: 'bg-red-400/10 text-red-400',
}

export default function SkillsPage() {
  const [search, setSearch] = useState('')
  const [selectedCategory, setSelectedCategory] = useState('')
  const [selectedDifficulty, setSelectedDifficulty] = useState('')
  const [addingSkill, setAddingSkill] = useState(null)
  const [proficiency, setProficiency] = useState(0.5)
  const queryClient = useQueryClient()

  const { data: skills, isLoading } = useQuery({
    queryKey: ['skills', search, selectedCategory, selectedDifficulty],
    queryFn: () => api.get('/skills/', {
      params: {
        search: search || undefined,
        category: selectedCategory || undefined,
        difficulty: selectedDifficulty || undefined,
        limit: 50,
      }
    }).then(r => r.data),
  })

  const { data: categories } = useQuery({
    queryKey: ['skill-categories'],
    queryFn: () => api.get('/skills/categories').then(r => r.data),
  })

  const { data: userSkills } = useQuery({
    queryKey: ['user-skills'],
    queryFn: () => api.get('/users/me/skills').then(r => r.data),
  })

  const userSkillIds = new Set(userSkills?.map(us => us.skill_id) || [])

  const addMutation = useMutation({
    mutationFn: ({ skill_id, proficiency }) => api.post('/users/me/skills', { skill_id, proficiency }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['user-skills'] })
      queryClient.invalidateQueries({ queryKey: ['recommendations'] })
      toast.success('Skill added to your profile!')
      setAddingSkill(null)
    },
    onError: () => toast.error('Failed to add skill'),
  })

  const removeMutation = useMutation({
    mutationFn: (skill_id) => api.delete(`/users/me/skills/${skill_id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['user-skills'] })
      toast.success('Skill removed')
    },
  })

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-3xl text-white">Skills Library</h1>
        <p className="text-gray-400 mt-1 text-sm">Browse all skills and add them to your profile</p>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-3 flex-wrap">
        <div className="relative flex-1 min-w-[240px]">
          <Search size={16} className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-500" />
          <input
            type="text"
            placeholder="Search skills..."
            value={search}
            onChange={e => setSearch(e.target.value)}
            className="input pl-11"
          />
        </div>
        <select
          value={selectedCategory}
          onChange={e => setSelectedCategory(e.target.value)}
          className="input w-auto min-w-[160px]"
        >
          <option value="">All Categories</option>
          {categories?.map(c => <option key={c} value={c}>{c}</option>)}
        </select>
        <select
          value={selectedDifficulty}
          onChange={e => setSelectedDifficulty(e.target.value)}
          className="input w-auto"
        >
          <option value="">All Levels</option>
          {['Beginner', 'Intermediate', 'Advanced', 'Expert'].map(d => (
            <option key={d} value={d}>{d}</option>
          ))}
        </select>
      </div>

      {/* Skills grid */}
      {isLoading ? (
        <div className="grid grid-cols-2 gap-4">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="card p-5 animate-pulse">
              <div className="h-4 bg-surface-3 rounded w-1/3 mb-2" />
              <div className="h-3 bg-surface-3 rounded w-full mb-1" />
              <div className="h-3 bg-surface-3 rounded w-2/3" />
            </div>
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-2 gap-4">
          {skills?.map((skill, i) => {
            const owned = userSkillIds.has(skill.id)
            return (
              <motion.div
                key={skill.id}
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: Math.min(i * 0.03, 0.3) }}
                className={`card p-5 hover:border-accent/20 transition-colors relative ${
                  owned ? 'border-emerald-400/20 bg-emerald-400/3' : ''
                }`}
              >
                {/* Header */}
                <div className="flex items-start justify-between mb-2">
                  <div>
                    <div className="flex items-center gap-2 flex-wrap">
                      <h3 className="font-semibold text-white">{skill.name}</h3>
                      {skill.trending && (
                        <span className="badge bg-emerald-400/10 text-emerald-400 flex items-center gap-1">
                          <TrendingUp size={9} /> Trending
                        </span>
                      )}
                    </div>
                    <div className="flex items-center gap-2 mt-1">
                      <span className={`badge ${DIFFICULTY_COLORS[skill.difficulty_level]}`}>
                        {skill.difficulty_level}
                      </span>
                      <span className="text-xs text-gray-500">{skill.category}</span>
                    </div>
                  </div>
                  <div className="shrink-0 text-right">
                    <p className="text-xs text-gray-600">Demand</p>
                    <p className="text-sm font-semibold text-accent-light">{(skill.demand_score * 100).toFixed(0)}%</p>
                  </div>
                </div>

                <p className="text-xs text-gray-500 leading-relaxed mb-3 line-clamp-2">{skill.description}</p>

                {/* Meta */}
                <div className="flex items-center gap-3 text-xs text-gray-600 mb-4">
                  <span className="flex items-center gap-1"><Clock size={11} /> {skill.avg_time_to_learn_hours}h</span>
                  {skill.salary_impact_pct > 0 && (
                    <span className="flex items-center gap-1 text-emerald-400/70">
                      <DollarSign size={11} /> +{skill.salary_impact_pct}%
                    </span>
                  )}
                </div>

                {/* Add/Remove */}
                {addingSkill === skill.id ? (
                  <div className="space-y-2">
                    <label className="text-xs text-gray-400">
                      Proficiency: {Math.round(proficiency * 100)}%
                    </label>
                    <input
                      type="range" min="0" max="1" step="0.1"
                      value={proficiency}
                      onChange={e => setProficiency(parseFloat(e.target.value))}
                      className="w-full accent-[#7c6af7]"
                    />
                    <div className="flex gap-2">
                      <button
                        onClick={() => addMutation.mutate({ skill_id: skill.id, proficiency })}
                        disabled={addMutation.isPending}
                        className="btn-primary flex-1 justify-center text-xs py-2"
                      >
                        {addMutation.isPending ? <Loader2 size={14} className="animate-spin" /> : 'Confirm'}
                      </button>
                      <button
                        onClick={() => setAddingSkill(null)}
                        className="btn-ghost text-xs py-2 px-3"
                      >
                        Cancel
                      </button>
                    </div>
                  </div>
                ) : owned ? (
                  <button
                    onClick={() => removeMutation.mutate(skill.id)}
                    disabled={removeMutation.isPending}
                    className="w-full flex items-center justify-center gap-2 text-xs py-2 px-3 rounded-xl
                               bg-emerald-400/10 text-emerald-400 hover:bg-red-400/10 hover:text-red-400 transition-colors"
                  >
                    <Check size={14} /> In your profile
                  </button>
                ) : (
                  <button
                    onClick={() => { setAddingSkill(skill.id); setProficiency(0.3) }}
                    className="w-full flex items-center justify-center gap-2 text-xs py-2 px-3 rounded-xl
                               bg-surface-2 text-gray-400 hover:bg-accent/10 hover:text-accent-light border border-surface-3
                               hover:border-accent/20 transition-all"
                  >
                    <Plus size={14} /> Add to profile
                  </button>
                )}
              </motion.div>
            )
          })}
        </div>
      )}

      {skills?.length === 0 && !isLoading && (
        <div className="card p-12 text-center text-gray-500">
          No skills found matching your search.
        </div>
      )}
    </div>
  )
}