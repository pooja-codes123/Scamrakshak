import { RefreshCw } from 'lucide-react'
import { useBackendHealth } from '../hooks/useBackendHealth'
import { useLanguage } from '../hooks/useLanguage'
import { UI_TEXT } from '../data/translations'

export default function BackendStatusBadge({ surface = 'light' }) {
  const { lang } = useLanguage()
  const t = UI_TEXT[lang].backend
  const { connectivity, retry } = useBackendHealth()

  const isForest = surface === 'forest'
  const dotColor =
    connectivity === 'online'
      ? 'bg-lime'
      : connectivity === 'offline'
        ? 'bg-coral'
        : 'bg-amber'

  const label =
    connectivity === 'online'
      ? t.online
      : connectivity === 'offline'
        ? t.offline
        : t.checking

  return (
    <div
      className={`flex items-center justify-between gap-2 px-3 py-2 rounded text-[12.5px] ${
        isForest
          ? 'bg-[#EAF1EC]/10 text-[#C9DAD5]'
          : 'bg-surface border border-line text-muted'
      }`}
      role="status"
      aria-live="polite"
    >
      <span className="inline-flex items-center gap-2 min-w-0">
        <span className={`w-2.5 h-2.5 rounded-full shrink-0 ${dotColor}`} aria-hidden="true" />
        <span className="truncate">{label}</span>
      </span>
      {connectivity === 'offline' && (
        <button
          type="button"
          onClick={retry}
          className={`inline-flex items-center gap-1 min-h-[32px] font-semibold underline underline-offset-2 shrink-0 cursor-pointer ${
            isForest ? 'text-lime' : 'text-teal-link'
          }`}
        >
          <RefreshCw className="w-3 h-3" aria-hidden="true" />
          {t.retry}
        </button>
      )}
    </div>
  )
}