import { useEffect, useState } from 'react'
import {
  LANG_STORAGE_KEY,
  LanguageContext,
  readStoredLanguage,
  SUPPORTED_LANGS,
} from './languageStore'

export function LanguageProvider({ children }) {
  const [lang, setLangState] = useState(() => readStoredLanguage())

  const setLang = (nextLang) => {
    if (!SUPPORTED_LANGS.includes(nextLang)) return
    setLangState(nextLang)
    try {
      localStorage.setItem(LANG_STORAGE_KEY, nextLang)
    } catch {
      // Ignore storage write errors
    }
  }

  useEffect(() => {
    document.body.dataset.lang = lang
    document.documentElement.lang = lang
  }, [lang])

  return (
    <LanguageContext.Provider value={{ lang, setLang }}>
      {children}
    </LanguageContext.Provider>
  )
}