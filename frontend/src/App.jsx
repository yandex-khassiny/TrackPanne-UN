import { useEffect, useState } from 'react'
import HomePage from './pages/public/HomePage.jsx'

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

  return <HomePage theme={theme} onToggleTheme={basculerTheme} />
}

export default App
