import { AlertCircle, RefreshCw } from 'lucide-react'
import { useLanguage } from '../hooks/useLanguage'
import { UI_TEXT } from '../data/translations'

export default function ScanErrorBox({ error, onRetry }) {
  const { lang } = useLanguage()
  const t = UI_TEXT[lang].errorBox

  if (!error) return null

  const isNetwork = error.code === 'NETWORK_ERROR' || error.code === 'TIMEOUT_ERROR'

  let displayMessage = error.message || t.defaultMsg
  if (error.code === 'NETWORK_ERROR') {
    displayMessage = t.networkMsg
  } else if (error.code === 'TIMEOUT_ERROR') {
    displayMessage = t.timeoutMsg
  } else if (error.code === 'INVALID_RESPONSE') {
    displayMessage = t.invalidResponseMsg
  }

  return (
    <div
      role="alert"
      className="mt-6 border-2 border-coral bg-surface rounded-md p-5 sm:p-6"
    >
      <div className="flex items-start gap-3">
        <AlertCircle className="w-6 h-6 text-coral-text shrink-0 mt-0.5" aria-hidden="true" />
        <div className="min-w-0 flex-1">
          <h2 className="font-display font-bold text-[20px] text-ink">
            {isNetwork ? t.unavailableTitle : t.failedTitle}
          </h2>
          <p className="text-muted mt-1 text-[15.5px] break-words">
            {displayMessage}
          </p>
          {isNetwork && (
            <p className="text-[14px] text-muted mt-2">{t.noFakeNote}</p>
          )}
          {onRetry && (
            <button
              type="button"
              onClick={onRetry}
              className="mt-4 inline-flex items-center gap-2 min-h-[44px] px-4 rounded bg-forest text-white font-semibold text-[14.5px] cursor-pointer hover:opacity-95"
            >
              <RefreshCw className="w-4 h-4" aria-hidden="true" />
              {t.retry}
            </button>
          )}
        </div>
      </div>
    </div>
  )
}