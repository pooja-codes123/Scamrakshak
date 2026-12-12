import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, RotateCcw } from 'lucide-react'
import { getScamsData } from '../data/scamsData'
import { UI_TEXT } from '../data/translations'
import { useLanguage } from '../hooks/useLanguage'

export default function LandingPage() {
  const { lang } = useLanguage()
  const t = UI_TEXT[lang]
  const l = t.landing
  const scams = getScamsData(lang)

  const [scanSweeping, setScanSweeping] = useState(false)
  const [activeSegmentIdx, setActiveSegmentIdx] = useState(1)
  const sweepTimerRef = useRef(null)

  const activeNote = l.sampleSegments[activeSegmentIdx] || l.sampleSegments[1]

  useEffect(() => {
    return () => {
      if (sweepTimerRef.current) clearTimeout(sweepTimerRef.current)
    }
  }, [])

  const replayPreview = () => {
    if (sweepTimerRef.current) clearTimeout(sweepTimerRef.current)
    setScanSweeping(true)
    sweepTimerRef.current = setTimeout(() => {
      setScanSweeping(false)
      sweepTimerRef.current = null
    }, 1500)
  }

  return (
    <div className="bg-paper text-ink overflow-x-clip">
      {/* Hero + Interactive Product Preview */}
      <section id="top" className="max-w-[1280px] mx-auto px-4 sm:px-6 lg:px-8 pt-8 pb-14 lg:pt-14 lg:pb-24">
        <div className="grid lg:grid-cols-[minmax(0,6fr)_minmax(0,6fr)] gap-10 lg:gap-14 items-center">
          {/* Left Editorial Headline */}
          <div>
            <p className="font-sans text-[12.5px] sm:text-[13px] font-bold uppercase tracking-widest text-teal-link mb-4">
              {l.eyebrow}
            </p>
            <h1 className="font-display font-semibold text-[clamp(36px,6.2vw,78px)] leading-[0.99] tracking-[-0.035em] text-ink">
              {l.heroTitle}
            </h1>
            <p className="mt-5 sm:mt-6 font-sans text-[17.5px] sm:text-[18.5px] leading-relaxed text-muted max-w-[48ch]">
              {l.heroSub}
            </p>

            <div className="mt-7 sm:mt-8 flex flex-wrap gap-3 font-sans">
              <Link
                to="/scan/message"
                className="inline-flex items-center justify-center min-h-[52px] px-6 sm:px-7 rounded bg-forest border-2 border-forest text-white font-semibold text-[16px] no-underline hover:opacity-95"
              >
                {l.ctaPrimary}
              </Link>
              <Link
                to="/dashboard"
                className="inline-flex items-center justify-center min-h-[52px] px-6 sm:px-7 rounded bg-transparent border-2 border-ink text-ink font-semibold text-[16px] no-underline hover:bg-surface"
              >
                {l.ctaSecondary}
              </Link>
            </div>

            <p className="mt-4 font-sans text-[13.5px] text-muted max-w-[52ch]">
              {l.heroNote}
            </p>
          </div>

          {/* Right Offset Interactive Sample Preview */}
          <div className="relative min-w-0">
            <div className="flex flex-wrap items-center justify-between gap-2 mb-3 font-sans">
              <button
                type="button"
                onClick={replayPreview}
                className="inline-flex items-center gap-1.5 text-[14.5px] font-semibold text-teal-link underline underline-offset-4 cursor-pointer min-h-[44px]"
              >
                <RotateCcw className="w-4 h-4" aria-hidden="true" />
                {l.replayScan}
              </button>

              <div className="inline-flex items-center gap-2.5 bg-coral text-coral-ink px-3.5 py-2 rounded font-semibold">
                <span className="text-[13px] sm:text-[13.5px]">{l.sampleBadge}</span>
                <span className="font-display font-bold text-[26px] sm:text-[28px] leading-none tracking-[-0.04em]">
                  87
                </span>
              </div>
            </div>

            <div className="relative bg-forest text-[#EAF1EC] rounded-md p-5 sm:p-8 border-b-4 border-lime overflow-hidden">
              {scanSweeping && <span className="scan-sweep-line" aria-hidden="true" />}

              <p className="font-sans text-[13px] text-[#B7CEC8] mb-3">{l.sampleHint}</p>

              <p className="font-sans text-[17px] sm:text-[18px] leading-[1.95] break-words">
                {l.sampleSegments.map((seg, idx) =>
                  seg.flagged ? (
                    <button
                      key={idx}
                      type="button"
                      aria-pressed={activeSegmentIdx === idx}
                      onClick={() => setActiveSegmentIdx(idx)}
                      className={`inline text-left px-1.5 py-0.5 rounded-xs font-semibold cursor-pointer transition mx-0.5 ${
                        seg.level === 'high'
                          ? 'bg-coral text-coral-ink'
                          : 'bg-amber text-amber-ink'
                      } ${activeSegmentIdx === idx ? 'ring-2 ring-lime' : ''}`}
                    >
                      {seg.text}
                    </button>
                  ) : (
                    <span key={idx}>{seg.text}</span>
                  )
                )}
              </p>

              {activeNote && (
                <div
                  role="region"
                  aria-live="polite"
                  className="mt-6 pt-4 border-t border-[#EAF1EC]/20 flex items-start gap-3 font-sans"
                >
                  <span
                    className={`mt-1.5 w-3 h-3 rounded-full shrink-0 ${
                      activeNote.level === 'high' ? 'bg-coral' : 'bg-amber'
                    }`}
                    aria-hidden="true"
                  />
                  <div className="min-w-0">
                    <p className="font-semibold text-[15px] text-white break-words">
                      {l.flaggedPhraseLabel} “{activeNote.text}”
                    </p>
                    <p className="text-[14.5px] text-[#C9DAD5] mt-0.5">
                      {activeNote.reason}
                    </p>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </section>

      {/* Three Scanners (Dark Forest Section) */}
      <section className="bg-forest text-[#EAF1EC] py-14 lg:py-24">
        <div className="max-w-[1280px] mx-auto px-4 sm:px-6 lg:px-8">
          <h2 className="font-display font-medium text-[clamp(28px,4.5vw,52px)] tracking-[-0.03em] max-w-[18ch]">
            {l.scannersHeading}
          </h2>
          <p className="mt-3 font-sans text-[17px] sm:text-[17.5px] text-[#C9DAD5] max-w-[54ch]">
            {l.scannersSub}
          </p>

          <div className="mt-10 grid gap-6">
            {/* Message Scanner Showcase */}
            <Link
              to="/scan/message"
              className="block bg-surface text-ink rounded-md p-5 sm:p-8 no-underline group border border-transparent hover:border-lime transition"
            >
              <div className="flex items-start justify-between gap-4">
                <div className="min-w-0">
                  <h3 className="font-display font-medium text-[24px] sm:text-[28px]">
                    {l.msgCardTitle}
                  </h3>
                  <p className="font-sans text-muted mt-1 max-w-[52ch]">{l.msgCardDesc}</p>
                </div>
                <ArrowRight className="w-6 h-6 text-teal-link shrink-0 group-hover:translate-x-1 transition-transform" aria-hidden="true" />
              </div>
              <div className="mt-5 p-4 rounded border border-line bg-paper font-sans text-[15.5px] sm:text-[16px]">
                {l.msgCardSampleBefore}
                <mark className="bg-coral text-coral-ink px-1.5 py-0.5 rounded-xs font-semibold">
                  {l.msgCardSampleHighlight}
                </mark>
                {l.msgCardSampleAfter}
              </div>
            </Link>

            <div className="grid md:grid-cols-2 gap-6">
              {/* Screenshot Scanner Showcase */}
              <Link
                to="/scan/screenshot"
                className="block border border-[#EAF1EC]/25 rounded-md p-5 sm:p-8 no-underline text-[#EAF1EC] hover:border-lime transition group min-w-0"
              >
                <div className="flex items-start justify-between gap-4">
                  <h3 className="font-display font-medium text-[24px] sm:text-[26px]">
                    {l.shotCardTitle}
                  </h3>
                  <ArrowRight className="w-6 h-6 text-lime shrink-0 group-hover:translate-x-1 transition-transform" aria-hidden="true" />
                </div>
                <p className="font-sans text-[#C9DAD5] mt-2">{l.shotCardDesc}</p>
                <div className="mt-5 grid grid-cols-1 sm:grid-cols-2 gap-3 font-sans text-[13.5px]">
                  <div className="border border-dashed border-[#EAF1EC]/30 rounded p-3">
                    <span className="block font-semibold text-white">{l.shotCardStep1}</span>
                    <span className="text-[#B7CEC8]">{l.shotCardStep1Sub}</span>
                  </div>
                  <div className="border border-dashed border-[#EAF1EC]/30 rounded p-3">
                    <span className="block font-semibold text-white">{l.shotCardStep2}</span>
                    <span className="text-[#B7CEC8]">{l.shotCardStep2Sub}</span>
                  </div>
                </div>
              </Link>

              {/* Link Scanner Showcase */}
              <Link
                to="/scan/url"
                className="block border border-[#EAF1EC]/25 rounded-md p-5 sm:p-8 no-underline text-[#EAF1EC] hover:border-lime transition group min-w-0"
              >
                <div className="flex items-start justify-between gap-4">
                  <h3 className="font-display font-medium text-[24px] sm:text-[26px]">
                    {l.urlCardTitle}
                  </h3>
                  <ArrowRight className="w-6 h-6 text-lime shrink-0 group-hover:translate-x-1 transition-transform" aria-hidden="true" />
                </div>
                <p className="font-sans text-[#C9DAD5] mt-2">{l.urlCardDesc}</p>
                <div className="mt-5 font-sans font-semibold text-[17px] sm:text-[19px] break-all">
                  <span>https://sbi</span>
                  <span className="bg-amber text-amber-ink px-1.5 mx-0.5 rounded-xs">-kyc-update</span>
                  <span>.in</span>
                </div>
                <p className="mt-3 pl-3 border-l-2 border-lime font-sans text-[14px] text-[#C9DAD5]">
                  {l.urlCardNote}
                </p>
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* How AI Detection Works */}
      <section id="how-it-works" className="max-w-[1280px] mx-auto px-4 sm:px-6 lg:px-8 py-14 lg:py-24">
        <div className="max-w-[54ch]">
          <h2 className="font-display font-medium text-[clamp(28px,4.5vw,52px)] tracking-[-0.03em]">
            {l.aiHeading}
          </h2>
          <p className="mt-3 font-sans text-[17px] sm:text-[17.5px] text-muted">{l.aiSub}</p>
        </div>

        <ol className="mt-10 border-t-2 border-ink list-none p-0">
          {l.aiSteps.map(([num, title, desc]) => (
            <li
              key={num}
              className="grid grid-cols-[40px_minmax(0,1fr)] sm:grid-cols-[44px_minmax(0,1fr)] gap-4 py-6 sm:py-7 border-b border-line items-start"
            >
              <span className="font-display font-semibold text-[28px] text-teal-link leading-none">
                {num}
              </span>
              <div>
                <h3 className="font-display font-bold text-[21px] sm:text-[22px]">{title}</h3>
                <p className="font-sans text-muted mt-1 max-w-[60ch]">{desc}</p>
              </div>
            </li>
          ))}
        </ol>
      </section>

      {/* Common Indian Scams */}
      <section className="max-w-[1280px] mx-auto px-4 sm:px-6 lg:px-8 pb-14 lg:pb-24">
        <div className="flex flex-wrap items-end justify-between gap-4 mb-6">
          <h2 className="font-display font-medium text-[clamp(28px,4.5vw,52px)] tracking-[-0.03em] max-w-[16ch]">
            {l.scamsHeading}
          </h2>
          <Link to="/learn" className="font-sans font-bold text-teal-link underline underline-offset-4">
            {l.scamsAllLink}
          </Link>
        </div>

        <div className="border-t-2 border-ink">
          {scams.map((scam) => (
            <Link
              key={scam.slug}
              to={`/learn/${scam.slug}`}
              className="grid md:grid-cols-[minmax(0,5fr)_minmax(0,6fr)] gap-2 md:gap-8 py-5 border-b border-line no-underline group items-baseline"
            >
              <span className="font-display font-medium text-[22px] sm:text-[28px] tracking-[-0.025em] group-hover:underline underline-offset-6">
                {scam.title}
              </span>
              <span className="font-sans text-muted text-[16px]">{scam.shortDesc}</span>
            </Link>
          ))}
        </div>
      </section>

      {/* Multilingual Accessibility (Electric Lime Band with Dark Ink) */}
      <section className="bg-lime text-forest py-14 lg:py-24">
        <div className="max-w-[1280px] mx-auto px-4 sm:px-6 lg:px-8">
          <h2 className="font-display font-medium text-[clamp(28px,4.5vw,52px)] tracking-[-0.03em] max-w-[18ch]">
            {l.multiHeading}
          </h2>

          <div className="mt-8 border-t-2 border-forest">
            <p className="py-5 border-b border-forest/25 font-display text-[clamp(22px,3.2vw,38px)] font-medium">
              Never share your OTP.
            </p>
            <p lang="hi" className="py-5 border-b border-forest/25 text-[clamp(20px,3vw,34px)] font-semibold leading-[1.8]">
              अपना ओटीपी किसी को न बताएं।
            </p>
            <p lang="gu" className="py-5 border-b border-forest/25 text-[clamp(20px,3vw,34px)] font-semibold leading-[1.8]">
              તમારો ઓટીપી કોઈને ન જણાવો.
            </p>
          </div>

          <p className="mt-6 font-sans text-[16px] font-medium max-w-[56ch]">{l.multiCopy}</p>
        </div>
      </section>

      {/* Privacy and Security */}
      <section className="max-w-[1280px] mx-auto px-4 sm:px-6 lg:px-8 py-14 lg:py-24">
        <h2 className="font-display font-medium text-[clamp(28px,4.5vw,50px)] tracking-[-0.03em]">
          {l.privacyHeading}
        </h2>
        <p className="mt-2 font-sans text-muted text-[17px] sm:text-[17.5px]">{l.privacySub}</p>

        <ul className="mt-8 border-l-4 border-teal pl-5 sm:pl-6 list-none space-y-4 font-sans">
          {l.privacyItems.map((item, idx) => (
            <li key={idx} className="pb-4 border-b border-line font-medium text-[16.5px] sm:text-[17px]">
              {item}
            </li>
          ))}
        </ul>
      </section>

      {/* Emergency Help CTA */}
      <section className="bg-coral text-coral-ink py-14 lg:py-20">
        <div className="max-w-[1280px] mx-auto px-4 sm:px-6 lg:px-8">
          <div className="font-display font-semibold text-[clamp(72px,14vw,156px)] leading-[0.85] tracking-[-0.05em]">
            1930
          </div>
          <h2 className="mt-4 font-display font-medium text-[clamp(24px,3.5vw,40px)] tracking-[-0.025em]">
            {l.sosHeading}
          </h2>
          <p className="mt-2 font-sans max-w-[52ch] text-[16.5px] sm:text-[17px]">{l.sosSub}</p>
          <div className="mt-6 flex flex-wrap gap-3 sm:gap-4 items-center font-sans">
            <Link
              to="/help"
              className="inline-flex items-center justify-center min-h-[52px] px-6 sm:px-7 rounded bg-coral-ink text-white font-semibold no-underline hover:opacity-90"
            >
              {l.sosOpenHelp}
            </Link>
            <a
              href="tel:1930"
              className="inline-flex items-center justify-center min-h-[52px] px-6 sm:px-7 rounded border-2 border-coral-ink text-coral-ink font-bold no-underline"
            >
              {l.sosCall}
            </a>
          </div>
          <p className="mt-4 font-sans text-[13.5px] font-medium">{l.sosDisclaimer}</p>
        </div>
      </section>

      {/* Footer */}
      <footer className="max-w-[1280px] mx-auto px-4 sm:px-6 lg:px-8 py-10 border-t border-line flex flex-wrap justify-between gap-6 font-sans text-[14.5px] text-muted">
        <div>
          <strong className="text-ink font-bold">ScamRakshak</strong>
          <p className="mt-1 max-w-[58ch]">{l.footerNote}</p>
        </div>
        <div className="text-left sm:text-right">
          <p>
            {l.footerReport}{' '}
            <Link to="/help" className="font-bold text-teal-link">
              1930
            </Link>{' '}
            ·{' '}
            <a
              href="https://cybercrime.gov.in/"
              target="_blank"
              rel="noopener noreferrer"
              className="font-bold text-teal-link"
            >
              cybercrime.gov.in
            </a>
          </p>
          <p className="mt-1">{l.footerBuilt}</p>
        </div>
      </footer>
    </div>
  )
}