import { useEffect, useRef, useState } from 'react'
import { Link, NavLink, useLocation } from 'react-router-dom'
import { ArrowUpRight, Menu, X } from 'lucide-react'
import BrandLogo from './BrandLogo'
import LanguageToggle from './LanguageToggle'
import { useLanguage } from '../hooks/useLanguage'
import { UI_TEXT } from '../data/translations'

export default function Navbar() {
  const { lang } = useLanguage()
  const t = UI_TEXT[lang]
  const n = t.nav
  const { pathname } = useLocation()

  const [openedPathname, setOpenedPathname] = useState(null)
  const menuOpen = openedPathname === pathname
  const menuButtonRef = useRef(null)

  // Close drawer on Escape and return keyboard focus to the toggle button
  useEffect(() => {
    if (!menuOpen) return
    const handleKeyDown = (e) => {
      if (e.key === 'Escape') {
        setOpenedPathname(null)
        menuButtonRef.current?.focus()
      }
    }
    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [menuOpen])

  const closeMenu = () => setOpenedPathname(null)

  const isScanActive = pathname === '/dashboard' || pathname.startsWith('/scan')
  const isAwarenessActive = pathname.startsWith('/learn')
  const isEmergencyActive = pathname === '/help'

  const desktopLinks = [
    { to: '/', label: n.home, active: pathname === '/' },
    { to: '/dashboard', label: n.scan, active: isScanActive },
    { to: '/learn', label: n.awarenessNav, active: isAwarenessActive },
    { to: '/help', label: n.emergencyNav, active: isEmergencyActive, emergency: true },
  ]

  const mobileLinks = [
    { to: '/', label: n.home },
    { to: '/dashboard', label: n.dashboard },
    { to: '/scan/message', label: t.messageScanner.crumb },
    { to: '/scan/screenshot', label: t.screenshotScanner.crumb },
    { to: '/scan/url', label: t.urlScanner.crumb },
    { to: '/learn', label: n.awareness },
    { to: '/help', label: n.help, emergency: true },
  ]

  return (
    <header className="sticky top-0 z-40 bg-paper border-t-[3px] border-t-forest border-b border-b-line">
      <div className="max-w-[1280px] mx-auto px-4 sm:px-6 lg:px-8 h-[72px] flex items-center justify-between gap-3 md:gap-4">
        {/* Left: Distinctive Shield + Wordmark */}
        <BrandLogo variant="light" to="/" showTagline={false} onClick={closeMenu} />

        {/* Subtle editorial tagline separator on wide desktop */}
        <div className="hidden xl:flex items-center gap-4 min-w-0">
          <span className="h-5 w-px bg-line" aria-hidden="true" />
          <span className="font-sans text-[13px] font-medium text-muted whitespace-nowrap">
            {t.brandSub}
          </span>
        </div>

        {/* Center/Left Editorial Navigation (Tablet & Desktop) */}
        <nav
          aria-label="Primary navigation"
          className="hidden md:flex items-center gap-4 lg:gap-7 font-sans ml-2 lg:ml-6"
        >
          {desktopLinks.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={`relative inline-flex items-center gap-1.5 min-h-[44px] text-[14.5px] lg:text-[15.5px] font-semibold no-underline whitespace-nowrap transition-colors border-b-2 ${
                item.active
                  ? item.emergency
                    ? 'text-coral-text border-coral-text'
                    : 'text-forest border-forest'
                  : item.emergency
                    ? 'text-coral-text/90 border-transparent hover:text-coral-text hover:border-coral-text/50'
                    : 'text-ink/80 border-transparent hover:text-forest hover:border-teal'
              }`}
            >
              {item.emergency && (
                <span className="w-2 h-2 rounded-full bg-coral shrink-0" aria-hidden="true" />
              )}
              <span>{item.label}</span>
            </NavLink>
          ))}
        </nav>

        {/* Right: Language Selector + Primary Scan CTA (Tablet & Desktop) */}
        <div className="hidden md:flex items-center gap-3 ml-auto shrink-0">
          <LanguageToggle surface="light" compact />

          <Link
            to="/scan/message"
            className="inline-flex items-center gap-2 min-h-[44px] px-4 lg:px-5 rounded bg-forest text-white font-sans font-semibold text-[14px] lg:text-[14.5px] no-underline whitespace-nowrap hover:bg-forest/90 transition-colors"
          >
            <span className="w-2 h-2 bg-lime rounded-[1px] shrink-0" aria-hidden="true" />
            <span>{n.scanCta}</span>
            <ArrowUpRight className="w-4 h-4 text-lime shrink-0" aria-hidden="true" />
          </Link>
        </div>

        {/* Mobile Controls (< md): Compact Language Toggle (from 420px+) + Hamburger Button */}
        <div className="flex md:hidden items-center gap-2 shrink-0">
          <div className="hidden min-[440px]:block">
            <LanguageToggle surface="light" compact />
          </div>

          <button
            ref={menuButtonRef}
            type="button"
            aria-expanded={menuOpen}
            aria-controls="mobile-nav-drawer"
            aria-label={menuOpen ? n.menuClose : n.menuOpen}
            onClick={() =>
              setOpenedPathname((prev) => (prev === pathname ? null : pathname))
            }
            className="inline-flex items-center justify-center min-w-[44px] min-h-[44px] rounded border-2 border-ink bg-surface text-ink cursor-pointer hover:bg-paper"
          >
            {menuOpen ? (
              <X className="w-5 h-5" aria-hidden="true" />
            ) : (
              <Menu className="w-5 h-5" aria-hidden="true" />
            )}
          </button>
        </div>
      </div>

      {/* Mobile Navigation Drawer */}
      {menuOpen && (
        <div
          id="mobile-nav-drawer"
          className="md:hidden bg-forest text-[#EAF1EC] border-t border-[#EAF1EC]/15 px-4 py-5"
        >
          <nav aria-label="Mobile navigation" className="flex flex-col font-sans">
            {mobileLinks.map((item) => {
              const active =
                item.to === '/'
                  ? pathname === '/'
                  : pathname === item.to ||
                    (item.to === '/learn' && pathname.startsWith('/learn'))

              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  onClick={closeMenu}
                  className={`flex items-center justify-between min-h-[48px] px-2 py-2.5 border-b border-[#EAF1EC]/15 text-[16px] font-semibold no-underline ${
                    active
                      ? 'text-lime'
                      : item.emergency
                        ? 'text-[#FF9E97]'
                        : 'text-[#EAF1EC] hover:text-lime'
                  }`}
                >
                  <span>{item.label}</span>
                  {item.emergency && (
                    <span className="px-2 py-0.5 rounded bg-coral text-coral-ink text-[12.5px] font-bold">
                      1930
                    </span>
                  )}
                </NavLink>
              )
            })}
          </nav>

          <div className="mt-5 pt-4 border-t border-[#EAF1EC]/15 space-y-4">
            <div className="flex items-center justify-between gap-3 flex-wrap">
              <span className="font-sans text-[13.5px] font-semibold text-[#C9DAD5]">
                {n.languageLabel}
              </span>
              <LanguageToggle surface="forest" />
            </div>

            <Link
              to="/scan/message"
              onClick={closeMenu}
              className="w-full inline-flex items-center justify-center gap-2 min-h-[50px] px-5 rounded bg-lime text-forest font-sans font-bold text-[15.5px] no-underline"
            >
              <span>{n.scanCta}</span>
              <ArrowUpRight className="w-4 h-4" aria-hidden="true" />
            </Link>
          </div>
        </div>
      )}
    </header>
  )
}