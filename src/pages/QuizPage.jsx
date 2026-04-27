import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { Zap, ArrowRight, ArrowLeft, CheckCircle } from 'lucide-react'
import api from '../utils/api'
import useAuthStore from '../hooks/useAuthStore'
import toast from 'react-hot-toast'

export default function QuizPage() {
  const [step, setStep] = useState(0)
  const [answers, setAnswers] = useState({})
  const [completed, setCompleted] = useState(false)
  const [result, setResult] = useState(null)
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const { refreshUser } = useAuthStore()

  const { data: questions } = useQuery({
    queryKey: ['quiz-questions'],
    queryFn: () => api.get('/quiz/questions').then(r => r.data),
  })

  const mutation = useMutation({
    mutationFn: (submittedAnswers) => api.post('/quiz/submit', { answers: submittedAnswers }).then(r => r.data),
    onSuccess: async (data) => {
      setResult(data)
      setCompleted(true)
      await refreshUser()
      queryClient.invalidateQueries({ queryKey: ['recommendations'] })
      queryClient.invalidateQueries({ queryKey: ['rec-stats'] })
      toast.success('Quiz completed! Refreshing your recommendations...')
    },
    onError: () => toast.error('Failed to submit quiz'),
  })

  if (!questions) return (
    <div className="flex items-center justify-center min-h-64">
      <div className="w-8 h-8 border-2 border-accent/30 border-t-accent rounded-full animate-spin" />
    </div>
  )

  const total = questions.length
  const progress = ((step + 1) / total) * 100
  const current = questions[step]

  const handleAnswer = (value) => {
    const isMulti = current.type === 'multi_choice'
    if (isMulti) {
      const existing = answers[current.id] || []
      if (existing.includes(value)) {
        setAnswers(a => ({ ...a, [current.id]: existing.filter(v => v !== value) }))
      } else {
        setAnswers(a => ({ ...a, [current.id]: [...existing, value] }))
      }
    } else {
      setAnswers(a => ({ ...a, [current.id]: value }))
    }
  }

  const isAnswered = current?.type === 'multi_choice'
    ? (answers[current?.id] || []).length > 0
    : !!answers[current?.id]

  const handleNext = () => {
    if (step < total - 1) setStep(s => s + 1)
    else {
      const formatted = Object.entries(answers).map(([question_id, answer]) => ({ question_id, answer }))
      mutation.mutate(formatted)
    }
  }

  if (completed && result) {
    return (
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        className="max-w-lg mx-auto text-center space-y-6 pt-12"
      >
        <div className="w-20 h-20 rounded-full bg-accent/15 flex items-center justify-center mx-auto">
          <CheckCircle size={40} className="text-accent-light" />
        </div>
        <div>
          <h2 className="font-display text-3xl text-white">Quiz Complete!</h2>
          <p className="text-gray-400 mt-2">We've updated your profile and refreshed your recommendations</p>
        </div>

        {result.career_profile && (
          <div className="card p-5">
            <p className="text-xs text-gray-500 uppercase tracking-widest mb-1">Detected Career Profile</p>
            <p className="text-xl font-semibold text-white">{result.career_profile}</p>
          </div>
        )}

        {result.detected_skills?.length > 0 && (
          <div className="card p-5">
            <p className="text-xs text-gray-500 uppercase tracking-widest mb-3">Detected Skills</p>
            <div className="flex flex-wrap gap-2 justify-center">
              {result.detected_skills.map(skill => (
                <span key={skill} className="badge bg-accent/10 text-accent-light border border-accent/20">
                  {skill}
                </span>
              ))}
            </div>
          </div>
        )}

        <button onClick={() => navigate('/recommendations')} className="btn-primary mx-auto">
          View Recommendations <ArrowRight size={16} />
        </button>
      </motion.div>
    )
  }

  return (
    <div className="max-w-2xl mx-auto space-y-8 pt-4">
      {/* Header */}
      <div>
        <h1 className="font-display text-3xl text-white flex items-center gap-3">
          <Zap className="text-accent-light" size={28} />
          Skill Assessment Quiz
        </h1>
        <p className="text-gray-400 mt-1 text-sm">
          Answer {total} questions to get personalized skill recommendations
        </p>
      </div>

      {/* Progress bar */}
      <div>
        <div className="flex justify-between text-xs text-gray-500 mb-2">
          <span>Question {step + 1} of {total}</span>
          <span>{Math.round(progress)}% complete</span>
        </div>
        <div className="h-2 bg-surface-2 rounded-full overflow-hidden">
          <motion.div
            className="h-full bg-gradient-to-r from-accent to-accent-light rounded-full"
            initial={{ width: 0 }}
            animate={{ width: `${progress}%` }}
            transition={{ duration: 0.4 }}
          />
        </div>
      </div>

      {/* Question card */}
      <AnimatePresence mode="wait">
        <motion.div
          key={step}
          initial={{ opacity: 0, x: 30 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: -30 }}
          transition={{ duration: 0.25 }}
          className="card p-8"
        >
          <p className="text-xs text-accent-light uppercase tracking-widest mb-3">
            {current.type === 'multi_choice' ? 'Select all that apply' : 'Select one'}
          </p>
          <h2 className="font-display text-xl text-white mb-6">{current.question}</h2>

          <div className="space-y-2.5">
            {current.options.map(option => {
              const isMulti = current.type === 'multi_choice'
              const selected = isMulti
                ? (answers[current.id] || []).includes(option)
                : answers[current.id] === option

              return (
                <button
                  key={option}
                  onClick={() => handleAnswer(option)}
                  className={`w-full text-left px-4 py-3.5 rounded-xl border text-sm transition-all duration-150
                    ${selected
                      ? 'bg-accent/15 border-accent/40 text-accent-light'
                      : 'bg-surface-2 border-surface-3 text-gray-300 hover:border-accent/20 hover:text-white'
                    }`}
                >
                  <div className="flex items-center gap-3">
                    <div className={`w-5 h-5 rounded-${isMulti ? 'md' : 'full'} border-2 flex items-center justify-center shrink-0 transition-all
                      ${selected ? 'bg-accent border-accent' : 'border-surface-3'}`}
                    >
                      {selected && (
                        <motion.div
                          initial={{ scale: 0 }}
                          animate={{ scale: 1 }}
                          className="w-2 h-2 bg-white rounded-full"
                        />
                      )}
                    </div>
                    {option}
                  </div>
                </button>
              )
            })}
          </div>
        </motion.div>
      </AnimatePresence>

      {/* Navigation */}
      <div className="flex items-center justify-between">
        <button
          onClick={() => setStep(s => s - 1)}
          disabled={step === 0}
          className="btn-ghost disabled:opacity-30"
        >
          <ArrowLeft size={16} /> Back
        </button>

        <button
          onClick={handleNext}
          disabled={!isAnswered || mutation.isPending}
          className="btn-primary disabled:opacity-40"
        >
          {mutation.isPending ? (
            <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
          ) : step === total - 1 ? (
            <>Submit <CheckCircle size={16} /></>
          ) : (
            <>Next <ArrowRight size={16} /></>
          )}
        </button>
      </div>
    </div>
  )
}