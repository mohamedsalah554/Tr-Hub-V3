import { useEffect, useState } from 'react'

type SystemStatus = {
  application: string
  version: string
  stage: string
  default_language: string
  supported_languages: string[]
  timezone: string
  status: string
}
type Language = 'ar' | 'en'

const copy = {
  ar: {
    eyebrow: 'TR HUB · الإصدار الثالث', title: 'إدارة لجنة التدريب والتطوير',
    subtitle: 'مساحة عمل موحدة لتنظيم الأعضاء والخطط والبرامج التدريبية وقياس الأداء.',
    overview: 'نظرة عامة', foundation: 'المرحلة التأسيسية',
    foundationText: 'تجهيز البنية الأساسية، الهوية، وإعدادات التشغيل.',
    modules: 'الوحدات المعتمدة', modulesText: '9 وحدات أساسية — من Foundation إلى Audit Log.',
    language: 'اللغة', api: 'اتصال الخدمة', checking: 'جارٍ فحص الاتصال...',
    online: 'الخدمة متاحة', offline: 'تعذر الاتصال بالخدمة', retry: 'إعادة المحاولة',
    overviewText: 'المنظومة بتتأسس على مراحل مترابطة؛ كل شاشة هتكون متصلة بخدماتها وصلاحياتها من البداية.',
    footer: 'لجنة التدريب والتطوير · القليوبية',
  },
  en: {
    eyebrow: 'TR HUB · VERSION 3', title: 'Training & Development Committee',
    subtitle: 'A unified workspace for members, plans, training programs, and performance.',
    overview: 'Overview', foundation: 'Foundation stage',
    foundationText: 'Core infrastructure, identity, and application configuration.',
    modules: 'Approved modules', modulesText: '9 core modules — from Foundation to Audit Log.',
    language: 'Language', api: 'Service connection', checking: 'Checking connection...',
    online: 'Service available', offline: 'Could not reach the service', retry: 'Retry',
    overviewText: 'The platform is being built in connected stages, with each screen linked to its services and permissions.',
    footer: 'Training & Development Committee · Qalyubia',
  },
}

export default function App() {
  const [language, setLanguage] = useState<Language>('ar')
  const [system, setSystem] = useState<SystemStatus | null>(null)
  const [loading, setLoading] = useState(true)
  const [failed, setFailed] = useState(false)
  const t = copy[language]

  const loadStatus = async () => {
    setLoading(true)
    setFailed(false)
    try {
      const response = await fetch('/api/foundation/status/')
      if (!response.ok) throw new Error('API request failed')
      setSystem((await response.json()) as SystemStatus)
    } catch {
      setFailed(true)
      setSystem(null)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { void loadStatus() }, [])

  return (
    <main className="app-shell" dir={language === 'ar' ? 'rtl' : 'ltr'}>
      <header className="topbar">
        <a className="brand" href="/" aria-label="TR Hub home">
          <span className="brand-mark">TR</span>
          <span><strong>TR HUB</strong><small>TRAINING & DEVELOPMENT</small></span>
        </a>
        <button className="language-button" onClick={() => setLanguage(language === 'ar' ? 'en' : 'ar')}>
          ◎ {t.language}: {language === 'ar' ? 'English' : 'العربية'}
        </button>
      </header>

      <section className="hero">
        <div className="hero-copy">
          <p className="eyebrow">{t.eyebrow}</p>
          <h1>{t.title}</h1>
          <p className="hero-subtitle">{t.subtitle}</p>
          <div className="hero-meta"><span className="meta-dot" /><span>{t.foundation}</span><span className="meta-divider">·</span><span>V3.0.0</span></div>
        </div>
        <div className="hero-art" aria-hidden="true">
          <div className="art-orbit orbit-one" /><div className="art-orbit orbit-two" />
          <div className="art-core">TR<span>HUB</span></div><div className="art-node node-one">01</div><div className="art-node node-two">09</div>
        </div>
      </section>

      <section className="section-heading">
        <div><p className="eyebrow">{t.overview}</p><h2>{t.overview}</h2></div>
        <span className="section-tag">FOUNDATION</span>
      </section>

      <section className="info-grid">
        <article className="info-card"><div className="card-icon">✦</div><p className="card-kicker">01 / FOUNDATION</p><h3>{t.foundation}</h3><p>{t.foundationText}</p></article>
        <article className="info-card"><div className="card-icon">▦</div><p className="card-kicker">02 / ARCHITECTURE</p><h3>{t.modules}</h3><p>{t.modulesText}</p></article>
        <article className="info-card service-card">
          <div className="card-icon">⌁</div><p className="card-kicker">03 / BACKEND API</p><h3>{t.api}</h3>
          <p>{loading ? t.checking : failed ? t.offline : t.online}</p>
          <div className={`service-status ${loading ? 'is-loading' : failed ? 'is-offline' : 'is-online'}`}><span />{loading ? 'CONNECTING' : failed ? 'DISCONNECTED' : `CONNECTED · ${system?.version ?? ''}`}</div>
          {failed && <button className="retry-button" onClick={() => void loadStatus()}>{t.retry}</button>}
        </article>
      </section>

      <section className="note-panel"><div className="note-symbol">i</div><div><strong>{t.overview}</strong><p>{t.overviewText}</p></div></section>
      <footer className="footer"><span>{t.footer}</span><span>TR HUB V3 · {system?.timezone ?? 'Africa/Cairo'}</span></footer>
    </main>
  )
}
