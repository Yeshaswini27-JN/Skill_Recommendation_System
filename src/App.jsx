import { useEffect } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import useAuthStore from './hooks/useAuthStore'
import AuthPage from './pages/AuthPage'
import DashboardPage from './pages/DashboardPage'
import RecommendationsPage from './pages/RecommendationsPage'
import SkillsPage from './pages/SkillsPage'
import ProfilePage from './pages/ProfilePage'
import QuizPage from './pages/QuizPage'
import Layout from './components/Layout'

function ProtectedRoute({ children }) {
  const token = useAuthStore(s => s.token)
  if (!token) return <Navigate to="/auth" replace />
  return children
}

export default function App() {
  const { token, refreshUser } = useAuthStore()

  useEffect(() => {
    if (token) refreshUser()
  }, [])

  return (
    <div className="noise mesh-bg min-h-screen">
      <Routes>
        <Route path="/auth" element={<AuthPage />} />
        <Route path="/" element={
          <ProtectedRoute>
            <Layout />
          </ProtectedRoute>
        }>
          <Route index element={<DashboardPage />} />
          <Route path="recommendations" element={<RecommendationsPage />} />
          <Route path="skills" element={<SkillsPage />} />
          <Route path="profile" element={<ProfilePage />} />
          <Route path="quiz" element={<QuizPage />} />
        </Route>
      </Routes>
    </div>
  )
}