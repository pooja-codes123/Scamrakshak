import { Link } from 'react-router-dom'
import { useLanguage } from '../hooks/useLanguage'
import { UI_TEXT } from '../data/translations'

const WORDMARKS = {
  en: 'ScamRakshak',
  hi: 'स्कैमरक्षक',
  gu: 'સ્કેમરક્ષક',
}

export default function BrandLogo({
  variant = 'light',
  to = '/',
  showTagline = false,
  onClick,
}) {
  const { lang } = useLanguage()
  const isDarkSurface = variant === 'forest'
  const tagline = UI_TEXT[lang].brandSub

  return (
    <Link
      to={to}
      onClick={onClick}
      className="inline-flex items-center gap-3 no-underline group min-w-0"
      aria-label={`ScamRakshak — ${tagline}`}
    >
      {/* Distinctive geometric shield + security scan beam */}
      <svg
        width="36"
        height="36"
        viewBox="0 0 40 40"
        aria-hidden="true"
        className="shrink-0"
      >
        <path
          d="M20 3L6 8.5V19.5C6 28.4 11.9 35.1 20 37.5C28.1 35.1 34 28.4 34 19.5V8.5L20 3Z"
          fill={isDarkSurface ? '#EAF1EC' : '#103B35'}
        />
        <path
          d="M20 6.5L9.5 10.7V19.4C9.5 26.3 14 31.6 20 33.8V6.5Z"
          fill="#287C70"
        />
        <rect
          x="11"
          y="17.5"
          width="18"
          height="3.5"
          rx="1"
          fill="#D7F36A"
          stroke={isDarkSurface ? '#103B35' : 'none'}
          strokeWidth={isDarkSurface ? '0.6' : '0'}
        />
      </svg>

      <span className="flex flex-col min-w-0">
        <span className="flex items-baseline gap-2 min-w-0">
          <span
            className={`font-display font-bold text-[19px] sm:text-[21px] tracking-[-0.025em] leading-none truncate ${
              isDarkSurface ? 'text-[#EAF1EC]' : 'text-ink'
            }`}
          >
            ScamRakshak
          </span>
          {lang !== 'en' && (
            <span
              className={`font-sans text-[12.5px] font-semibold truncate hidden sm:inline ${
                isDarkSurface ? 'text-[#C9DAD5]' : 'text-muted'
              }`}
            >
              {WORDMARKS[lang]}
            </span>
          )}
        </span>

        {showTagline && (
          <span
            className={`font-sans text-[11.5px] font-medium tracking-[0.02em] leading-tight mt-0.5 truncate ${
              isDarkSurface ? 'text-[#B7CEC8]' : 'text-muted'
            }`}
          >
            {tagline}
          </span>
        )}
      </span>
    </Link>
  )
}