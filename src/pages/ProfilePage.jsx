import { useState, useEffect } from 'react'
import { useMutation } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { User, Briefcase, Target, Clock, BookOpen, Save, CheckCircle } from 'lucide-react'
import api from '../utils/api'
import useAuthStore from '../hooks/useAuthStore'
import toast from 'react-hot-toast'

const INDUSTRIES = ['Technology', 'Finance', 'Healthcare', 'Marketing', 'Education', 'Manufacturing', 'Other']
const CAREER_GOALS = ['Data Scientist', 'Full Stack Developer', 'Cloud Architect', 'Product Manager',
  'Cybersecurity Analyst', 'AI/ML Engineer', 'DevOps Engineer', 'Mobile Developer', 'Blockchain Developer', 'Data Engineer']
const LEARNING_STYLES = ['visual', 'reading', 'kinesthetic', 'immersive', 'mixed']

export default function ProfilePage() {
  const { user, updateUser } = useAuthStore()
  const [form, setForm] = useState({
    full_name: '', job_title: '', industry: '', experience_years: 0,
    career_goal: '', learning_style: '', available_hours_per_week: 5,
  })
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    if (user) setForm({
      full_name: user.full_name || '',
      job_title: user.job_title || '',
      industry: user.industry || '',
      experience_years: user.experience_years || 0,
      career_goal: user.career_goal || '',
      learning_style: user.learning_style || '',
      available_hours_per_week: user.available_hours_per_week || 5,
    })
  }, [user])

  const mutation = useMutation({
    mutationFn: (data) => api.put('/users/me', data).then(r => r.data),
    onSuccess: (data) => {
      updateUser(data)
      setSaved(true)
      toast.success('Profile updated!')
      setTimeout(() => setSaved(false), 3000)
    },
    onError: () => toast.error('Failed to save'),
  })

  const set = (key, value) => setForm(f => ({ ...f, [key]: value }))

  const sections = [
    {
      title: 'Personal Info', icon: User,
      fields: [
        { key: 'full_name', label: 'Full Name', type: 'text', placeholder: 'Your full name' },
        { key: 'job_title', label: 'Current Job Title', type: 'text', placeholder: 'e.g. Software Engineer' },
      ]
    },
    {
      title: 'Career Settings', icon: Target,
      custom: true
    },
    {
      title: 'Learning Preferences', icon: BookOpen,
      custom2: true
    }
  ]

  return (
    <div className="max-w-2xl space-y-6">
      <div>
        <h1 className="font-display text-3xl text-white">Profile</h1>
        <p className="text-gray-400 mt-1 text-sm">Your profile helps us give better skill recommendations</p>
      </div>

      {/* Avatar */}
      <div className="card p-6 flex items-center gap-5">
        <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-accent to-emerald-400 flex items-center justify-center text-2xl font-bold text-white">
          {user?.username?.[0]?.toUpperCase() || 'U'}
        </div>
        <div>
          <p className="font-semibold text-white">{user?.full_name || user?.username}</p>
          <p className="text-sm text-gray-400">{user?.email}</p>
          <p className="text-xs text-gray-600 mt-0.5">Member since {new Date(user?.created_at).toLocaleDateString()}</p>
        </div>
      </div>

      <form onSubmit={(e) => { e.preventDefault(); mutation.mutate(form) }} className="space-y-6">
        {/* Personal */}
        <div className="card p-6 space-y-4">
          <h2 className="font-medium text-white flex items-center gap-2">
            <User size={16} className="text-accent-light" /> Personal Info
          </h2>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs text-gray-500 mb-1.5">Full Name</label>
              <input className="input" placeholder="Your full name" value={form.full_name}
                onChange={e => set('full_name', e.target.value)} />
            </div>
            <div>
              <label className="block text-xs text-gray-500 mb-1.5">Job Title</label>
              <input className="input" placeholder="e.g. Software Engineer" value={form.job_title}
                onChange={e => set('job_title', e.target.value)} />
            </div>
          </div>
        </div>

        {/* Career */}
        <div className="card p-6 space-y-4">
          <h2 className="font-medium text-white flex items-center gap-2">
            <Briefcase size={16} className="text-accent-light" /> Career Settings
          </h2>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs text-gray-500 mb-1.5">Industry</label>
              <select className="input" value={form.industry} onChange={e => set('industry', e.target.value)}>
                <option value="">Select industry</option>
                {INDUSTRIES.map(i => <option key={i} value={i}>{i}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-xs text-gray-500 mb-1.5">Career Goal</label>
              <select className="input" value={form.career_goal} onChange={e => set('career_goal', e.target.value)}>
                <option value="">Select goal</option>
                {CAREER_GOALS.map(g => <option key={g} value={g}>{g}</option>)}
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs text-gray-500 mb-1.5">
              Years of Experience: <span className="text-accent-light">{form.experience_years}</span>
            </label>
            <input type="range" min="0" max="20" step="1" value={form.experience_years}
              onChange={e => set('experience_years', parseInt(e.target.value))}
              className="w-full accent-[#7c6af7]"
            />
            <div className="flex justify-between text-xs text-gray-600 mt-1">
              <span>0 years</span><span>20 years</span>
            </div>
          </div>
        </div>

        {/* Learning */}
        <div className="card p-6 space-y-4">
          <h2 className="font-medium text-white flex items-center gap-2">
            <Clock size={16} className="text-accent-light" /> Learning Preferences
          </h2>
          <div>
            <label className="block text-xs text-gray-500 mb-2">Learning Style</label>
            <div className="flex gap-2 flex-wrap">
              {LEARNING_STYLES.map(style => (
                <button
                  type="button"
                  key={style}
                  onClick={() => set('learning_style', style)}
                  className={`px-4 py-2 rounded-xl text-sm capitalize transition-all ${
                    form.learning_style === style
                      ? 'bg-accent text-white'
                      : 'bg-surface-2 text-gray-400 hover:text-white border border-surface-3'
                  }`}
                >
                  {style}
                </button>
              ))}
            </div>
          </div>
          <div>
            <label className="block text-xs text-gray-500 mb-1.5">
              Available Hours/Week: <span className="text-accent-light">{form.available_hours_per_week}h</span>
            </label>
            <input type="range" min="1" max="40" step="1" value={form.available_hours_per_week}
              onChange={e => set('available_hours_per_week', parseInt(e.target.value))}
              className="w-full accent-[#7c6af7]"
            />
            <div className="flex justify-between text-xs text-gray-600 mt-1">
              <span>1h</span><span>40h</span>
            </div>
          </div>
        </div>

        <motion.button
          type="submit"
          disabled={mutation.isPending}
          whileTap={{ scale: 0.97 }}
          className={`btn-primary ${saved ? 'bg-emerald-500 hover:bg-emerald-500' : ''}`}
        >
          {mutation.isPending ? (
            <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
          ) : saved ? (
            <><CheckCircle size={16} /> Saved!</>
          ) : (
            <><Save size={16} /> Save Profile</>
          )}
        </motion.button>
      </form>
    </div>
  )
}