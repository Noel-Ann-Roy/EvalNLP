import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import { ThemeProvider } from './context/ThemeContext'
import ProtectedRoute from './components/ProtectedRoute'
import AppShell from './components/AppShell'
import Dashboard from './pages/Dashboard'
import Questions from './pages/Questions'
import QuestionDetail from './pages/QuestionDetail'
import CodingQuestion from './pages/CodingQuestion'
import History from './pages/History'
import HistoryDetail from './pages/HistoryDetail'
import Roadmap from './pages/Roadmap'
import Profile from './pages/Profile'
import Stats from './pages/Stats'
import InterviewSetup from './pages/InterviewSetup'
import InterviewSession from './pages/InterviewSession'
import InterviewReport from './pages/InterviewReport'
import Login from './pages/Login'
import Register from './pages/Register'
import PromptChallenge from './pages/PromptChallenge'

function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
            <Route element={<ProtectedRoute />}>
              <Route element={<AppShell />}>
                <Route path="/" element={<Dashboard />} />
                <Route path="/questions" element={<Questions />} />
                <Route path="/questions/:id" element={<QuestionDetail />} />
                <Route path="/questions/:id/code" element={<CodingQuestion />} />
                <Route path="/questions/:id/prompt" element={<PromptChallenge />} />
                <Route path="/history" element={<History />} />
                <Route path="/history/:id" element={<HistoryDetail />} />
                <Route path="/roadmap" element={<Roadmap />} />
                <Route path="/profile" element={<Profile />} />
                <Route path="/stats" element={<Stats />} />
                <Route path="/interview" element={<InterviewSetup />} />
              </Route>
              <Route path="/interview/:sessionId" element={<InterviewSession />} />
              <Route path="/interview/:sessionId/report" element={<InterviewReport />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  )
}

export default App