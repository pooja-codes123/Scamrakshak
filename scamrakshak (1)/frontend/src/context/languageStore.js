import { createContext } from 'react'

export const SUPPORTED_LANGS = ['en', 'hi', 'gu']
export const LANG_STORAGE_KEY = 'scamrakshak_lang'

export const LanguageContext = createContext(null)

export function readStoredLanguage() {
  try {
    const saved = localStorage.getItem(LANG_STORAGE_KEY)
    if (saved && SUPPORTED_LANGS.includes(saved)) {
      return saved
    }
  } catch {
    // Ignore storage access errors in restricted browser contexts
  }
  return 'en'
}