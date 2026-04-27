import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Sparkles, BookOpen, Zap, TrendingUp, ArrowRight, Star, Clock, Target } from 'lucide-react'
import { RadarChart, PolarGrid, PolarAngleAxis, Radar, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Cell } from 'recharts'
import api from '../utils/api'
import useAuthStore from '../hooks/useAuthStore'

const PRIORITY_COLORS = { critical: '#ef4444', high: '#f97316', medium: '#7c6af7', low: '#6b7280' }
const DIFFICULTY_COLORS = { Beginner: '#34d399', Intermediate: '#7c6af7', Advanced: '#f97316', Expert: '#ef4444' }

export default function DashboardPage() {
  const { user } = useAuthStore()

  const { data: recStats } = useQuery({
    queryKey: ['rec-stats'],
    queryFn: () => api.get('/recommendations/stats/summary').then(r => r.data),
  })

  const { data: userSkills } = useQuery({
    queryKey: ['user-skills'],
    queryFn: () => api.get('/users/me/skills').then(r => r.data),
  })

  const { data: recommendations } = useQuery({
    queryKey: ['recommendations'],
    queryFn: () => api.get('/recommendations/').then(r => r.data),
  })

  const topRecs = recommendations?.slice(0, 3) || []

  const radarData = recStats?.by_category
    ? Object.entries(recStats.by_category).slice(0, 6).map(([name, value]) => ({ name: name.split('/')[0], value }))
    : []

  const priorityData = recStats?.by_priority
    ? Object.entries(recStats.by_priority).map(([name, count]) => ({ name, count }))
    : []

  const proficiencyData = userSkills
    ?.slice(0, 8)
    .map(us => ({ name: us.skill.name.split(' ')[0], proficiency: Math.round(us.proficiency * 100) })) || []

  const stats = [
    { icon: Sparkles, label: 'Recommendations', value: recStats?.total || 0, color: 'accent' },
    { icon: BookOpen, label: 'My Skills', value: userSkills?.length || 0, color: 'emerald' },
    { icon: Target, label: 'Critical Gaps', value: recStats?.by_priority?.critical || 0, color: 'red' },
    { icon: TrendingUp, label: 'Avg Score', value: recStats?.avg_score ? `${(recStats.avg_score * 100).toFixed(0)}%` : '—', color: 'amber' },
  ]

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <h1 className="font-display text-3xl text-white">
            Welcome back, {user?.full_name?.split(' ')[0] || user?.username} 👋
          </h1>
          <p className="text-gray-400 mt-1.5">
            {user?.career_goal
              ? `On track to become a ${user.career_goal}`
              : 'Complete the quiz to get personalized recommendations'}
          </p>
        </div>
        {!user?.career_goal && (
          <Link to="/quiz" className="btn-primary">
            <Zap size={16} /> Take the Quiz
          </Link>
        )}
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-4 gap-4">
        {stats.map(({ icon: Icon, label, value, color }, i) => (
          <motion.div
            key={label}
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.08 }}
            className="card p-5"
          >
            <div className={`w-10 h-10 rounded-xl flex items-center justify-center mb-3
              ${color === 'accent' ? 'bg-accent/15 text-accent-light' : ''}
              ${color === 'emerald' ? 'bg-emerald-400/10 text-emerald-400' : ''}
              ${color === 'red' ? 'bg-red-400/10 text-red-400' : ''}
              ${color === 'amber' ? 'bg-amber-400/10 text-amber-400' : ''}
            `}>
              <Icon size={20} />
            </div>
            <p className="text-2xl font-bold text-white">{value}</p>
            <p className="text-xs text-gray-500 mt-0.5">{label}</p>
          </motion.div>
        ))}
      </div>

      {/* Charts row */}
      <div className="grid grid-cols-2 gap-6">
        {/* Skill proficiency */}
        <div className="card p-6">
          <h3 className="font-medium text-white mb-4 flex items-center gap-2">
            <BookOpen size={16} className="text-accent-light" /> My Skill Proficiency
          </h3>
          {proficiencyData.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={proficiencyData} margin={{ top: 0, right: 0, left: -20, bottom: 0 }}>
                <XAxis dataKey="name" tick={{ fill: '#6b7280', fontSize: 11 }} />
                <YAxis tick={{ fill: '#6b7280', fontSize: 11 }} domain={[0, 100]} />
                <Tooltip
                  contentStyle={{ background: '#1e1e2a', border: '1px solid #26263a', borderRadius: '8px', color: '#e8e8f0' }}
                  formatter={(v) => [`${v}%`, 'Proficiency']}
                />
                <Bar dataKey="proficiency" radius={[6, 6, 0, 0]}>
                  {proficiencyData.map((_, i) => (
                    <Cell key={i} fill={i % 2 === 0 ? '#7c6af7' : '#a89df9'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-[200px] flex items-center justify-center text-gray-500 text-sm flex-col gap-2">
              <BookOpen size={32} className="opacity-30" />
              <p>Add skills to your profile</p>
              <Link to="/skills" className="text-accent-light hover:underline text-xs">Browse skills →</Link>
            </div>
          )}
        </div>

        {/* Radar chart */}
        <div className="card p-6">
          <h3 className="font-medium text-white mb-4 flex items-center gap-2">
            <Sparkles size={16} className="text-accent-light" /> Recommended by Category
          </h3>
          {radarData.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <RadarChart data={radarData}>
                <PolarGrid stroke="#26263a" />
                <PolarAngleAxis dataKey="name" tick={{ fill: '#6b7280', fontSize: 11 }} />
                <Radar name="Count" dataKey="value" stroke="#7c6af7" fill="#7c6af7" fillOpacity={0.2} />
              </RadarChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-[200px] flex items-center justify-center text-gray-500 text-sm flex-col gap-2">
              <Sparkles size={32} className="opacity-30" />
              <p>No data yet</p>
            </div>
          )}
        </div>
      </div>

      {/* Top recommendations */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-medium text-white flex items-center gap-2">
            <Star size={16} className="text-amber-400" /> Top Recommendations
          </h3>
          <Link to="/recommendations" className="text-sm text-accent-light hover:underline flex items-center gap-1">
            View all <ArrowRight size={14} />
          </Link>
        </div>

        <div className="space-y-3">
          {topRecs.length > 0 ? topRecs.map((rec, i) => (
            <motion.div
              key={rec.id}
              initial={{ opacity: 0, x: -16 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.1 }}
              className="card p-4 flex items-center gap-4 hover:border-accent/30 transition-colors"
            >
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                  <p className="font-medium text-white">{rec.skill.name}</p>
                  <span className={`badge ${
                    rec.priority === 'critical' ? 'bg-red-400/15 text-red-400' :
                    rec.priority === 'high' ? 'bg-orange-400/15 text-orange-400' :
                    'bg-accent/15 text-accent-light'
                  }`}>
                    {rec.priority}
                  </span>
                  {rec.skill.trending && <span className="badge bg-emerald-400/10 text-emerald-400">trending</span>}
                </div>
                <p className="text-xs text-gray-500 truncate">{rec.reason}</p>
              </div>
              <div className="text-right shrink-0">
                <p className="text-lg font-bold text-accent-light">{(rec.score * 100).toFixed(0)}</p>
                <p className="text-xs text-gray-600">score</p>
              </div>
              <div className="text-right shrink-0">
                <p className="text-sm text-gray-400 flex items-center gap-1">
                  <Clock size={12} /> {rec.skill.avg_time_to_learn_hours}h
                </p>
              </div>
            </motion.div>
          )) : (
            <div className="card p-8 text-center text-gray-500">
              <p className="mb-2">No recommendations yet</p>
              <Link to="/recommendations" className="text-accent-light hover:underline text-sm">
                Generate your recommendations →
              </Link>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}