import { Link } from 'react-router-dom'
import { ArrowRight, Image, Link2, MessageSquareText } from 'lucide-react'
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
  const d = t.dashboard

  const greeting = t.greetings[getTimeGreetingIndex()]

  return (
    <div className="grid lg:grid-cols-[minmax(0,8fr)_minmax(0,4fr)] gap-8 lg:gap-14 mt-2">
      {/* Left Main Column: Three Clear Scanner Choices */}
      <div className="min-w-0">
        <h1 className="font-display font-medium text-[clamp(36px,6vw,78px)] leading-[1] tracking-[-0.04em]">
          {greeting}
        </h1>
        <p className="mt-2.5 text-[18px] sm:text-[19px] font-semibold text-ink">
          {d.subtitle}
        </p>
        <p className="mt-1.5 text-[15.5px] text-muted max-w-[58ch]">
          {d.intro}
        </p>

        <div className="mt-7 space-y-5">
          {/* 1. Message Scanner (Primary Forest Authority Block) */}
          <Link
            to="/scan/message"
            className="block bg-forest text-[#EAF1EC] rounded-md p-6 sm:p-7 no-underline group border-2 border-forest hover:border-teal transition"
          >
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div className="min-w-0 flex-1">
                <div className="inline-flex items-center gap-2 text-lime text-[13px] font-bold uppercase tracking-wider">
                  <MessageSquareText className="w-4 h-4 shrink-0" aria-hidden="true" />
                  <span>01</span>
                </div>
                <h2 className="mt-2 font-display font-medium text-[26px] sm:text-[30px] tracking-[-0.03em] text-white">
                  {d.msgTitle}
                </h2>
                <p className="mt-2 text-[15.5px] text-[#C9DAD5] max-w-[54ch]">
                  {d.msgDesc}
                </p>
              </div>

              <span className="inline-flex items-center gap-2 min-h-[48px] px-5 rounded bg-lime text-forest font-semibold text-[15.5px] shrink-0 self-end sm:self-center">
                <span>{d.msgAction}</span>
                <ArrowRight className="w-4 h-4 group-hover:translate-x-0.5 transition-transform" aria-hidden="true" />
              </span>
            </div>
          </Link>

          {/* 2 & 3. Screenshot & URL Scanners */}
          <div className="grid sm:grid-cols-2 gap-5">
            <Link
              to="/scan/screenshot"
              className="flex flex-col justify-between bg-surface text-ink rounded-md p-6 border-2 border-ink no-underline group hover:border-teal transition"
            >
              <div>
                <div className="inline-flex items-center gap-2 text-teal-link text-[13px] font-bold uppercase tracking-wider">
                  <Image className="w-4 h-4 shrink-0" aria-hidden="true" />
                  <span>02</span>
                </div>
                <h2 className="mt-2 font-display font-medium text-[23px] sm:text-[25px] tracking-[-0.025em]">
                  {d.screenshotTitle}
                </h2>
                <p className="mt-2 text-[15px] text-muted">
                  {d.screenshotDesc}
                </p>
              </div>

              <span className="mt-5 inline-flex items-center gap-2 font-semibold text-[15.5px] text-forest group-hover:underline underline-offset-4">
                <span>{d.screenshotAction}</span>
                <ArrowRight className="w-4 h-4 text-teal-link group-hover:translate-x-0.5 transition-transform" aria-hidden="true" />
              </span>
            </Link>

            <Link
              to="/scan/url"
              className="flex flex-col justify-between bg-surface text-ink rounded-md p-6 border-2 border-ink no-underline group hover:border-teal transition"
            >
              <div>
                <div className="inline-flex items-center gap-2 text-teal-link text-[13px] font-bold uppercase tracking-wider">
                  <Link2 className="w-4 h-4 shrink-0" aria-hidden="true" />
                  <span>03</span>
                </div>
                <h2 className="mt-2 font-display font-medium text-[23px] sm:text-[25px] tracking-[-0.025em]">
                  {d.urlTitle}
                </h2>
                <p className="mt-2 text-[15px] text-muted">
                  {d.urlDesc}
                </p>
              </div>

              <span className="mt-5 inline-flex items-center gap-2 font-semibold text-[15.5px] text-forest group-hover:underline underline-offset-4">
                <span>{d.urlAction}</span>
                <ArrowRight className="w-4 h-4 text-teal-link group-hover:translate-x-0.5 transition-transform" aria-hidden="true" />
              </span>
            </Link>
          </div>
        </div>
      </div>

      {/* Right Rail: Honest Empty State + Awareness Highlights + Emergency Help */}
      <div className="space-y-9 min-w-0">
        <section>
          <h2 className="font-display font-bold text-[22px] mb-2">
            {d.recentHeading}
          </h2>
          <div className="border-t-2 border-ink pt-4 pb-5 border-b border-line">
            <p className="font-semibold text-[16px] text-ink">
              {d.recentEmptyTitle}
            </p>
            <p className="text-[14.5px] text-muted mt-1">
              {d.recentEmptyDesc}
            </p>
          </div>
        </section>

        <section>
          <h2 className="font-display font-bold text-[22px] mb-2">
            {d.worthKnowing}
          </h2>
          <div className="border-t-2 border-ink">
            <Link
              to="/learn/otp-theft"
              className="block py-4 border-b border-line no-underline group"
            >
              <b className="block font-display font-medium text-[21px] tracking-[-0.025em] group-hover:underline underline-offset-4">
                {d.worth1Title}
              </b>
              <span className="text-[15px] text-muted">{d.worth1Desc}</span>
            </Link>
            <Link
              to="/learn/digital-arrest"
              className="block py-4 border-b border-line no-underline group"
            >
              <b className="block font-display font-medium text-[21px] tracking-[-0.025em] group-hover:underline underline-offset-4">
                {d.worth2Title}
              </b>
              <span className="text-[15px] text-muted">{d.worth2Desc}</span>
            </Link>
          </div>
        </section>

        <section className="bg-coral text-coral-ink rounded-md p-5">
          <p className="font-semibold text-[15px]">{d.sosTitle}</p>
          <Link
            to="/help"
            className="mt-2 inline-flex items-center gap-2 font-bold text-coral-ink underline underline-offset-4"
          >
            <span>{d.sosAction}</span>
            <ArrowRight className="w-4 h-4" aria-hidden="true" />
          </Link>
        </section>
      </div>
    </div>
  )
}