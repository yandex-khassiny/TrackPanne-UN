import { useEffect, useMemo, useState } from 'react'
import en from '../i18n/en.js'
import fr from '../i18n/fr.js'
import { LanguageContext } from './useLanguage.js'

const DICTIONARIES = { fr, en }
const STORAGE_KEY = 'trackpanne-lang'

function getInitialLanguage() {
  if (typeof window === 'undefined') {
    return 'fr'
  }
  const saved = window.localStorage.getItem(STORAGE_KEY)
  if (saved === 'fr' || saved === 'en') {
    return saved
  }
  const browserLang = window.navigator.language?.toLowerCase() ?? 'fr'
  return browserLang.startsWith('en') ? 'en' : 'fr'
}

export function LanguageProvider({ children }) {
  const [language, setLanguage] = useState(getInitialLanguage)

  const t = DICTIONARIES[language] ?? fr

  useEffect(() => {
    document.documentElement.setAttribute('lang', language)
    document.title = t.meta.title
    window.localStorage.setItem(STORAGE_KEY, language)
  }, [language, t])

  const value = useMemo(
    () => ({
      language,
      setLanguage,
      toggleLanguage: () => setLanguage((prev) => (prev === 'fr' ? 'en' : 'fr')),
      t,
    }),
    [language, t]
  )

  return (
    <LanguageContext.Provider value={value}>
      {children}
    </LanguageContext.Provider>
  )
}
