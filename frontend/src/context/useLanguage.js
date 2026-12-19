import { createContext, useContext } from 'react'

export const LanguageContext = createContext(null)

export function useLanguage() {
  const context = useContext(LanguageContext)
  if (!context) {
    throw new Error('useLanguage doit être utilisé à l’intérieur de LanguageProvider.')
  }
  return context
}
