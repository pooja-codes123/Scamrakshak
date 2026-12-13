import { useEffect } from 'react'
import { Routes, Route, Navigate, useLocation, useNavigationType } from 'react-router-dom'
import Navbar from './components/Navbar'
import AppLayout from './layouts/AppLayout'
import LandingPage from './pages/LandingPage'
import DashboardPage from './pages/DashboardPage'
import MessageScannerPage from './pages/MessageScannerPage'
import ScreenshotScannerPage from './pages/ScreenshotScannerPage'
import UrlScannerPage from './pages/UrlScannerPage'
import AwarenessPage from './pages/AwarenessPage'
import ScamDetailPage from './pages/ScamDetailPage'
import EmergencyHelpPage from './pages/EmergencyHelpPage'
import { useLanguage } from './hooks/useLanguage'
import { UI_TEXT } from './data/translations'

function ScrollToTop() {
  const { pathname, hash } = useLocation()
  const navigationType = useNavigationType()

  useEffect(() => {
    if (hash) {
      const target = document.getElementById(hash.slice(1))
      if (target && typeof target.scrollIntoView === 'function') {
        target.scrollIntoView()
        return
      }
    }
    if (navigationType !== 'POP') {
      try {
        window.scrollTo?.({ top: 0, left: 0, behavior: 'auto' })
      } catch {
        // Ignore in non-browser test environments
      }
    }
  }, [pathname, hash, navigationType])

  return null
}

export default function App() {
  const { lang } = useLanguage()
  const skipLabel = UI_TEXT[lang]?.skipToContent || UI_TEXT.en.skipToContent

  return (
    <div className="min-h-screen bg-paper text-ink flex flex-col">
      <ScrollToTop />
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 focus:px-4 focus:py-2 focus:rounded focus:bg-forest focus:text-white focus:font-semibold"
      >
        {skipLabel}
      </a>

      <Navbar />

      <main id="main-content" className="flex-1 min-w-0">
        <Routes>
          <Route path="/" element={<LandingPage />} />

          <Route element={<AppLayout />}>
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/scan/message" element={<MessageScannerPage />} />
            <Route path="/scan/screenshot" element={<ScreenshotScannerPage />} />
            <Route path="/scan/url" element={<UrlScannerPage />} />
            <Route path="/learn" element={<AwarenessPage />} />
            <Route path="/learn/:slug" element={<ScamDetailPage />} />
            <Route path="/help" element={<EmergencyHelpPage />} />
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </div>
  )
}