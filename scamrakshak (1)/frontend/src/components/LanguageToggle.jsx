import { useLanguage } from '../hooks/useLanguage'

const LANGUAGES = [
  { code: 'en', full: 'English', short: 'EN' },
  { code: 'hi', full: 'हिन्दी', short: 'हिं' },
  { code: 'gu', full: 'ગુજરાતી', short: 'ગુ' },
]

export default function LanguageToggle({ surface = 'light', compact = false }) {
  const { lang, setLang } = useLanguage()
  const isForest = surface === 'forest'

  return (
    <div
      role="group"
      aria-label="Language selector"
      className={`inline-flex rounded-md overflow-hidden border shrink-0 ${
        isForest ? 'border-[#EAF1EC]/30' : 'border-line bg-surface'
      }`}
    >
      {LANGUAGES.map((item) => {
        const active = lang === item.code
        return (
          <button
            key={item.code}
            type="button"
            lang={item.code}
            aria-label={item.full}
            aria-pressed={active}
            onClick={() => setLang(item.code)}
            className={`min-h-[44px] px-2.5 sm:px-3 text-[13px] font-semibold cursor-pointer transition-colors ${
              compact ? 'min-w-[44px]' : 'flex-1'
            } ${
              active
                ? isForest
                  ? 'bg-[#EAF1EC] text-forest'
                  : 'bg-forest text-white'
                : isForest
                  ? 'text-[#EAF1EC] hover:bg-[#EAF1EC]/10'
                  : 'text-ink hover:bg-paper'
            }`}
          >
            {compact ? item.short : item.full}
          </button>
        )
      })}
    </div>
  )
}