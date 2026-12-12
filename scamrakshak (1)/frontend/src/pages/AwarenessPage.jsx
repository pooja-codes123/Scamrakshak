import { Link } from 'react-router-dom'
import { getScamsData } from '../data/scamsData'
import { UI_TEXT } from '../data/translations'
import { useLanguage } from '../hooks/useLanguage'

export default function AwarenessPage() {
  const { lang } = useLanguage()
  const t = UI_TEXT[lang]
  const a = t.awareness
  const scams = getScamsData(lang)

  return (
    <div>
      <p className="text-[14.5px] text-muted">
        <Link to="/dashboard" className="underline underline-offset-4 hover:text-ink">
          {t.nav.home}
        </Link>{' '}
        / {a.crumb}
      </p>

      <h1 className="font-display font-medium text-[clamp(30px,4.6vw,60px)] tracking-[-0.04em] mt-2 max-w-[18ch]">
        {a.title}
      </h1>
      <p className="mt-3 text-[17.5px] sm:text-[18.5px] text-muted max-w-[54ch]">
        {a.sub}
      </p>

      <div className="mt-9 border-t-2 border-ink">
        {scams.map((scam) => {
          const previewText = scam.exampleSegments.map((s) => s.text).join('')
          return (
            <Link
              key={scam.slug}
              to={`/learn/${scam.slug}`}
              className="grid md:grid-cols-[minmax(0,6fr)_minmax(0,5fr)] gap-3 md:gap-8 py-6 border-b border-line no-underline group items-start"
            >
              <b className="block font-display font-medium text-[clamp(24px,3.6vw,44px)] leading-[1.08] tracking-[-0.04em] text-ink group-hover:underline underline-offset-8 decoration-2">
                {scam.title}
              </b>
              <div className="min-w-0">
                <span className="block text-muted text-[16px]">{scam.shortDesc}</span>
                <q className="block mt-2.5 text-[15px] text-ink border-l-[3px] border-teal pl-3 not-italic break-words">
                  {previewText.slice(0, 78)}…
                </q>
              </div>
            </Link>
          )
        })}
      </div>

      <p className="mt-6 text-[13.5px] text-muted">{a.note}</p>
    </div>
  )
}