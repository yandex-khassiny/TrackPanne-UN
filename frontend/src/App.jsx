import { useEffect, useState } from 'react'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import AppLayout from './components/AppLayout.jsx'
import ProtectedRoute from './components/ProtectedRoute.jsx'
import HomePage from './pages/public/HomePage.jsx'
import AccountCreatePage from './pages/utilisateurs/AccountCreatePage.jsx'
import AffectationsPage from './pages/utilisateurs/AffectationsPage.jsx'
import ComingSoonPage from './pages/utilisateurs/ComingSoonPage.jsx'
import Dashboard from './pages/utilisateurs/Dashboard.jsx'
import LoginPage from './pages/utilisateurs/LoginPage.jsx'

function getThemeInitial() {
  if (typeof window === 'undefined') {
    return 'light'
  }
  const saved = window.localStorage.getItem('trackpanne-theme')
  if (saved === 'light' || saved === 'dark') {
    return saved
  }
  return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
}

function App() {
  const [theme, setTheme] = useState(getThemeInitial)

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme)
    window.localStorage.setItem('trackpanne-theme', theme)
  }, [theme])

  const basculerTheme = () => {
    setTheme((prev) => (prev === 'dark' ? 'light' : 'dark'))
  }

  return (
    <BrowserRouter>
      <Routes>
        <Route
          path="/"
          element={<HomePage theme={theme} onToggleTheme={basculerTheme} />}
        />
        <Route path="/login" element={<LoginPage />} />
        <Route
          path="/dashboard"
          element={
            <ProtectedRoute>
              <AppLayout theme={theme} onToggleTheme={basculerTheme}>
                <Dashboard />
              </AppLayout>
            </ProtectedRoute>
          }
        />
        <Route
          path="/utilisateurs/nouveau"
          element={
            <ProtectedRoute>
              <AppLayout theme={theme} onToggleTheme={basculerTheme}>
                <AccountCreatePage />
              </AppLayout>
            </ProtectedRoute>
          }
        />
        <Route
          path="/affectations"
          element={
            <ProtectedRoute>
              <AppLayout theme={theme} onToggleTheme={basculerTheme}>
                <AffectationsPage />
              </AppLayout>
            </ProtectedRoute>
          }
        />
        <Route
          path="/profil"
          element={
            <ProtectedRoute>
              <AppLayout theme={theme} onToggleTheme={basculerTheme}>
                <ComingSoonPage titleFr="Profil" titleEn="Profile" />
              </AppLayout>
            </ProtectedRoute>
          }
        />
        <Route
          path="/mes-signalements"
          element={
            <ProtectedRoute>
              <AppLayout theme={theme} onToggleTheme={basculerTheme}>
                <ComingSoonPage titleFr="Mes signalements" titleEn="My reports" />
              </AppLayout>
            </ProtectedRoute>
          }
        />
        <Route
          path="/signaler"
          element={
            <ProtectedRoute>
              <AppLayout theme={theme} onToggleTheme={basculerTheme}>
                <ComingSoonPage titleFr="Signaler" titleEn="Report" />
              </AppLayout>
            </ProtectedRoute>
          }
        />
        <Route
          path="/locaux"
          element={
            <ProtectedRoute>
              <AppLayout theme={theme} onToggleTheme={basculerTheme}>
                <ComingSoonPage titleFr="Locaux" titleEn="Rooms & facilities" />
              </AppLayout>
            </ProtectedRoute>
          }
        />
        <Route
          path="/notifications"
          element={
            <ProtectedRoute>
              <AppLayout theme={theme} onToggleTheme={basculerTheme}>
                <ComingSoonPage titleFr="Notifications" titleEn="Notifications" />
              </AppLayout>
            </ProtectedRoute>
          }
        />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App
