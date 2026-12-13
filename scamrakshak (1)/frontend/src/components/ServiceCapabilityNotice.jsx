import { AlertCircle, CheckCircle2, Info } from 'lucide-react'
import { useBackendHealth } from '../hooks/useBackendHealth'
import { useLanguage } from '../hooks/useLanguage'
import { UI_TEXT } from '../data/translations'

export default function ServiceCapabilityNotice({ scanner }) {
  const { lang } = useLanguage()
  const s = UI_TEXT[lang].serviceNotices
  const { connectivity, modelStatus, services } = useBackendHealth()

  if (connectivity === 'checking') return null

  let tone = 'info' // 'ok' | 'warn' | 'error' | 'info'
  let message = null

  if (connectivity === 'offline') {
    tone = 'error'
    message =
      scanner === 'screenshot'
        ? s.offlineScreenshot
        : scanner === 'url'
          ? s.offlineUrl
          : s.offlineMessage
  } else if (scanner === 'message') {
    if (modelStatus === 'not_loaded') {
      tone = 'warn'
      message = s.mlNotLoaded
    }
  } else if (scanner === 'screenshot') {
    if (services.screenshot_ocr === 'unavailable_tesseract_missing') {
      tone = 'warn'
      message = s.ocrUnavailable
    } else if (services.screenshot_ocr === 'available') {
      const rawPacks = services.ocr_languages_ready || 'eng'
      const packList = rawPacks === 'none' ? '' : rawPacks
      const hasAllThree =
        packList.includes('eng') && packList.includes('hin') && packList.includes('guj')
      if (hasAllThree) {
        tone = 'ok'
        message = s.ocrReady.replace('{packs}', 'English, Hindi, Gujarati')
      } else if (packList) {
        tone = 'warn'
        message = s.ocrPartial.replace('{packs}', packList)
      }
    }
  } else if (scanner === 'url') {
    if (services.url_threat_intel === 'disabled') {
      tone = 'warn'
      message = s.urlThreatIntelDisabled
    } else if (services.url_threat_intel === 'configured') {
      tone = 'info'
      message = s.urlThreatIntelConfigured
    }
  }

  if (!message) return null

  const styles =
    tone === 'error'
      ? 'border-coral bg-surface text-ink'
      : tone === 'warn'
        ? 'border-amber bg-amber/15 text-ink'
        : tone === 'ok'
          ? 'border-teal bg-surface text-ink'
          : 'border-line bg-surface text-muted'

  const Icon = tone === 'error' || tone === 'warn' ? AlertCircle : tone === 'ok' ? CheckCircle2 : Info
  const iconColor =
    tone === 'error'
      ? 'text-coral-text'
      : tone === 'warn'
        ? 'text-amber-text'
        : 'text-teal-link'

  return (
    <div
      role="status"
      aria-live="polite"
      className={`mt-4 border-l-4 rounded-r px-4 py-3 text-[14.5px] flex items-start gap-2.5 ${styles}`}
    >
      <Icon className={`w-4 h-4 shrink-0 mt-1 ${iconColor}`} aria-hidden="true" />
      <span>{message}</span>
    </div>
  )
}