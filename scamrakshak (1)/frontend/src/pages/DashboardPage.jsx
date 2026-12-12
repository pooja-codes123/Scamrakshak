import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { ArrowRight } from 'lucide-react'
import { useLanguage } from '../hooks/useLanguage'
import { UI_TEXT } from '../data/translations'

function getTimeGreetingIndex() {
  const hour = new Date().getHours()
  if (hour < 12) return 0
  if (hour < 17) return 1
  return 2
}

export default function DashboardPage() {
  const { lang } = useLanguage()
  const t = UI_TEXT[lang]
  const navigate = useNavigate()
  const [quickMessage, setQuickMessage] = useState('')

  const greeting = t.greetings[getTimeGreetingIndex()]

  const handleContinueToMessageScanner = (e) => {
    e.preventDefault()
    navigate('/scan/message', { state: { prefillText: quickMessage } })
  }

  return (
    <div className="grid lg:grid-cols-[minmax(0,8fr)_minmax(0,4fr)] gap-8 lg:gap-14 mt-2">
      {/* Left Main Column */}
      <div className="min-w-0">
        <h1 className="font-display font-medium text-[clamp(36px,6vw,84px)] leading-[1] tracking-[-0.05em]">
          {greeting}
        </h1>
        <p className="mt-2.5 text-[18px] sm:text-[19px] text-muted">
          {t.dashboard.subtitle}
        </p>

        {/* Primary Quick Message Box */}
        <form
          onSubmit={handleContinueToMessageScanner}
          className="mt-7 sm:mt-8 bg-forest text-[#EAF1EC] rounded-md p-5 sm:p-8"
        >
          <h2 className="font-display font-medium text-[24px] sm:text-[28px] tracking-[-0.03em]">
            {t.dashboard.quickHeading}
          </h2>
          <textarea
            value={quickMessage}
            onChange={(e) => setQuickMessage(e.target.value)}
            aria-label={t.dashboard.quickHeading}
            placeholder={t.dashboard.quickPlaceholder}
            rows={4}
            className="w-full mt-4 rounded-xs border-0 p-3.5 bg-[#EAF1EC] text-ink text-[16.5px] sm:text-[17px] leading-relaxed resize-y"
          />
          <div className="mt-4 flex flex-wrap items-center gap-3.5">
            <button
              type="submit"
              className="inline-flex items-center justify-center min-h-[52px] px-5 sm:px-6 rounded bg-lime text-forest font-semibold text-[15.5px] sm:text-[16px] cursor-pointer hover:brightness-95"
            >
              {t.dashboard.quickButton}
            </button>
            <small className="text-[14px] text-[#B7CEC8]">
              {t.dashboard.quickNote}
            </small>
          </div>
        </form>

        {/* Secondary Scanners */}
        <div className="mt-6 border-t-2 border-ink">
          <Link
            to="/scan/screenshot"
            className="grid grid-cols-[1fr_auto] gap-4 items-center py-5 border-b border-line no-underline group"
          >
            <div className="min-w-0">
              <b className="block font-display font-medium text-[22px] sm:text-[25px] tracking-[-0.03em] group-hover:underline underline-offset-6">
                {t.dashboard.screenshotTitle}
              </b>
              <span className="text-[15.5px] text-muted">
                {t.dashboard.screenshotDesc}
              </span>
            </div>
            <ArrowRight className="w-6 h-6 text-teal-link shrink-0" aria-hidden="true" />
          </Link>

          <Link
            to="/scan/url"
            className="grid grid-cols-[1fr_auto] gap-4 items-center py-5 border-b border-line no-underline group"
          >
            <div className="min-w-0">
              <b className="block font-display font-medium text-[22px] sm:text-[25px] tracking-[-0.03em] group-hover:underline underline-offset-6">
                {t.dashboard.urlTitle}
              </b>
              <span className="text-[15.5px] text-muted">
                {t.dashboard.urlDesc}
              </span>
            </div>
            <ArrowRight className="w-6 h-6 text-teal-link shrink-0" aria-hidden="true" />
          </Link>
        </div>
      </div>

      {/* Right Rail: Honest Empty State + Awareness Highlights */}
      <div className="space-y-10 min-w-0">
        <section>
          <h2 className="font-display font-bold text-[22px] mb-2">
            {t.dashboard.recentHeading}
          </h2>
          <div className="border-t-2 border-ink pt-4 pb-5 border-b border-line">
            <p className="font-semibold text-[16px] text-ink">
              {t.dashboard.recentEmptyTitle}
            </p>
            <p className="text-[14.5px] text-muted mt-1">
              {t.dashboard.recentEmptyDesc}
            </p>
          </div>
        </section>

        <section>
          <h2 className="font-display font-bold text-[22px] mb-2">
            {t.dashboard.worthKnowing}
          </h2>
          <div className="border-t-2 border-ink">
            <Link
              to="/learn/otp-theft"
              className="block py-4 border-b border-line no-underline group"
            >
              <b className="block font-display font-medium text-[21px] tracking-[-0.025em] group-hover:underline underline-offset-4">
                {t.dashboard.worth1Title}
              </b>
              <span className="text-[15px] text-muted">{t.dashboard.worth1Desc}</span>
            </Link>
            <Link
              to="/learn/digital-arrest"
              className="block py-4 border-b border-line no-underline group"
            >
              <b className="block font-display font-medium text-[21px] tracking-[-0.025em] group-hover:underline underline-offset-4">
                {t.dashboard.worth2Title}
              </b>
              <span className="text-[15px] text-muted">{t.dashboard.worth2Desc}</span>
            </Link>
          </div>
        </section>
      </div>
    </div>
  )
}