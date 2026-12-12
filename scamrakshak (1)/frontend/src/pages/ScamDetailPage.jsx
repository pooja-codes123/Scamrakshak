import { Link, Navigate, useParams } from 'react-router-dom'
import { getScamsData } from '../data/scamsData'
import { UI_TEXT } from '../data/translations'
import { useLanguage } from '../hooks/useLanguage'

export default function ScamDetailPage() {
  const { slug } = useParams()
  const { lang } = useLanguage()
  const t = UI_TEXT[lang]
  const a = t.awareness
  const scams = getScamsData(lang)

  const index = scams.findIndex((item) => item.slug === slug)
  if (index === -1) {
    return <Navigate to="/learn" replace />
  }

  const scam = scams[index]
  const prevScam = scams[(index - 1 + scams.length) % scams.length]
  const nextScam = scams[(index + 1) % scams.length]
  const flaggedNotes = scam.exampleSegments.filter((seg) => seg.flagged)

  return (
    <div>
      <p className="text-[14.5px] text-muted">
        <Link to="/dashboard" className="underline underline-offset-4 hover:text-ink">
          {t.nav.home}
        </Link>{' '}
        /{' '}
        <Link to="/learn" className="underline underline-offset-4 hover:text-ink">
          {a.crumb}
        </Link>{' '}
        / {scam.title}
      </p>

      <h1 className="font-display font-medium text-[clamp(30px,4.6vw,60px)] tracking-[-0.04em] mt-2">
        {scam.title}
      </h1>
      <p className="mt-3 text-[17.5px] sm:text-[18.5px] text-muted max-w-[58ch]">
        {scam.howItWorks}
      </p>

      <div className="grid lg:grid-cols-[minmax(0,7fr)_minmax(0,4fr)] gap-8 lg:gap-14 mt-8">
        {/* Left Main Educational Column */}
        <div className="min-w-0">
          <h2 className="font-display font-bold text-[22px]">{a.msgLooksLike}</h2>
          <div className="mt-3 mb-9 bg-forest text-[#EAF1EC] rounded-md p-5 sm:p-8">
            <small className="block text-[13.5px] text-[#A9C4BD] mb-2.5">
              {a.illustrativeLabel}
            </small>
            <p className="text-[17.5px] sm:text-[19px] leading-[2] break-words">
              {scam.exampleSegments.map((seg, i) =>
                seg.flagged ? (
                  <mark
                    key={i}
                    className="bg-coral text-coral-ink px-1.5 py-0.5 rounded-xs font-semibold mx-0.5"
                  >
                    {seg.text}
                  </mark>
                ) : (
                  <span key={i}>{seg.text}</span>
                )
              )}
            </p>
            {flaggedNotes.length > 0 && (
              <ul className="mt-5 pt-4 border-t border-[#EAF1EC]/20 space-y-2 list-none p-0 text-[14.5px] text-[#C9DAD5]">
                {flaggedNotes.map((note, idx) => (
                  <li key={idx} className="flex items-start gap-2.5">
                    <span className="w-2.5 h-2.5 rounded-full bg-coral mt-1.5 shrink-0" aria-hidden="true" />
                    <span>
                      <strong className="text-white">“{note.text}”:</strong> {note.reason}
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </div>

          <h2 className="font-display font-bold text-[22px]">{a.warningSigns}</h2>
          <ul className="mt-2.5 mb-9 border-t-2 border-ink list-none p-0">
            {scam.signs.map((sign, i) => (
              <li key={i} className="relative py-3.5 pl-7 border-b border-line">
                <span
                  className="absolute left-1 top-5 w-2.5 h-2.5 rounded-full bg-coral"
                  aria-hidden="true"
                />
                {sign}
              </li>
            ))}
          </ul>

          <h2 className="font-display font-bold text-[22px]">{a.howProtect}</h2>
          <ul className="mt-2.5 mb-9 border-t-2 border-ink list-none p-0">
            {scam.prevention.map((step, i) => (
              <li key={i} className="relative py-3.5 pl-7 border-b border-line">
                <span
                  className="absolute left-1 top-5 w-2.5 h-2.5 rounded-full bg-teal"
                  aria-hidden="true"
                />
                {step}
              </li>
            ))}
          </ul>

          <Link
            to="/scan/message"
            className="inline-flex items-center justify-center min-h-[52px] px-6 rounded bg-forest border-2 border-forest text-white font-semibold no-underline hover:opacity-95"
          >
            {a.checkMsgBtn}
          </Link>

          <div className="mt-10 pt-5 border-t border-line flex flex-wrap justify-between gap-4">
            <Link
              to={`/learn/${prevScam.slug}`}
              className="font-bold text-teal-link underline underline-offset-4"
            >
              {a.previous} {prevScam.title}
            </Link>
            <Link
              to={`/learn/${nextScam.slug}`}
              className="font-bold text-teal-link underline underline-offset-4"
            >
              {a.next} {nextScam.title}
            </Link>
          </div>
        </div>

        {/* Right Sticky Action Box */}
        <aside className="border-2 border-coral rounded-md p-5 sm:p-6 self-start lg:sticky lg:top-6 bg-surface">
          <h2 className="font-display font-bold text-[22px] mb-1">{a.ifTargeted}</h2>
          <ul className="mt-3 mb-5 border-t-2 border-ink list-none p-0">
            {scam.ifTargeted.map((action, i) => (
              <li
                key={i}
                className="relative py-3 pl-7 border-b border-line text-[15.5px]"
              >
                <span
                  className="absolute left-1 top-4.5 w-2.5 h-2.5 rounded-full bg-coral"
                  aria-hidden="true"
                />
                {action}
              </li>
            ))}
          </ul>

          <div className="font-display font-medium text-[56px] sm:text-[60px] leading-none tracking-[-0.05em] text-ink">
            1930
          </div>
          <p className="text-[13.5px] text-muted mt-1">{a.helplineLabel}</p>
          <div className="mt-3 flex flex-col gap-2">
            <Link
              to="/help"
              className="font-bold text-coral-text underline underline-offset-4"
            >
              {a.openChecklist}
            </Link>
            <a
              href="https://cybercrime.gov.in/"
              target="_blank"
              rel="noopener noreferrer"
              className="font-bold text-teal-link underline underline-offset-4"
            >
              cybercrime.gov.in
            </a>
          </div>
        </aside>
      </div>
    </div>
  )
}