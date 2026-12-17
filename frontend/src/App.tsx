import { FormEvent, useEffect, useState } from 'react'
import { useTheme } from './theme/ThemeProvider'
import MemberManagement from './MemberManagement'

type Language = 'ar' | 'en'
type User = { id: number; username: string; display_name: string; is_platform_super_admin: boolean; must_change_password: boolean }

const copy = {
  ar: {
    eyebrow: 'TR HUB · الإصدار الثالث', title: 'مرحباً بعودتك', subtitle: 'سجّل الدخول إلى مساحة عمل لجنة التدريب والتطوير.',
    username: 'اسم المستخدم', password: 'كلمة المرور', submit: 'تسجيل الدخول', submitting: 'جارٍ تسجيل الدخول...',
    required: 'من فضلك أدخل اسم المستخدم وكلمة المرور.', invalid: 'اسم المستخدم أو كلمة المرور غير صحيحة.',
    failed: 'تعذر الاتصال بالخدمة. تأكد من تشغيل الخدمتين ثم حاول مرة أخرى.', csrfFailed: 'تعذر تهيئة اتصال تسجيل الدخول الآمن. أعد تحميل الصفحة وحاول مرة أخرى.', loginFailed: 'تعذر إكمال طلب تسجيل الدخول. تحقق من اتصال الخدمة وحاول مرة أخرى.', welcome: 'إدارة لجنة التدريب والتطوير',
    description: 'مساحة عمل موحدة لتنظيم الأعضاء والخطط والبرامج التدريبية وقياس الأداء.',
    signout: 'تسجيل الخروج', language: 'English', tagline: 'لجنة التدريب والتطوير · القليوبية',
    secure: 'دخول آمن لأعضاء اللجنة والمسؤولين المعتمدين فقط.',
    forceTitle: 'تغيير كلمة المرور المؤقتة', forceSubtitle: 'يجب تعيين كلمة مرور جديدة قبل استخدام النظام لأول مرة.',
    currentPassword: 'كلمة المرور الحالية', newPassword: 'كلمة المرور الجديدة', confirmPassword: 'تأكيد كلمة المرور الجديدة',
    changePassword: 'حفظ كلمة المرور الجديدة', changingPassword: 'جارٍ حفظ كلمة المرور...',
    passwordMismatch: 'كلمتا المرور الجديدتان غير متطابقتين.', passwordMinLength: 'يجب ألا تقل كلمة المرور عن 12 حرفاً.',
    changePasswordFailed: 'تعذر تغيير كلمة المرور. راجع البيانات وحاول مرة أخرى.',
    passwordHint: 'استخدم 12 حرفاً على الأقل، ويفضل مزيجاً من الحروف والأرقام والرموز.',
    bootstrapTitle: 'تأسيس أول مسؤول للجنة', bootstrapSubtitle: 'أنشئ حساب أول Committee Admin وحدد منصبه. كلمة المرور المؤقتة ستظهر مرة واحدة فقط.', bootstrapUsername: 'اسم المستخدم', bootstrapPosition: 'المنصب القيادي', bootstrapSubmit: 'إنشاء أول مسؤول', bootstrapWorking: 'جارٍ إنشاء الحساب...', bootstrapDone: 'تم تأسيس أول مسؤول للجنة بالفعل.', bootstrapPassword: 'كلمة المرور المؤقتة — احفظها الآن', bootstrapError: 'تعذر تأسيس الحساب. راجع البيانات وحاول مرة أخرى.', bootstrapLoading: 'جارٍ التحقق من حالة التأسيس...', bootstrapCopy: 'انسخ كلمة المرور واحفظها في مكان آمن؛ لن تظهر مرة أخرى.',
  },
  en: {
    eyebrow: 'TR HUB · VERSION 3', title: 'Welcome back', subtitle: 'Sign in to the Training & Development workspace.',
    username: 'Username', password: 'Password', submit: 'Sign in', submitting: 'Signing in...',
    required: 'Enter your username and password.', invalid: 'Invalid username or password.',
    failed: 'Could not reach the service. Check that both services are running and try again.', csrfFailed: 'Could not initialize secure sign-in. Reload the page and try again.', loginFailed: 'Could not complete the sign-in request. Check the service connection and try again.', welcome: 'Training & Development Committee',
    description: 'A unified workspace for members, plans, training programs, and performance.',
    signout: 'Sign out', language: 'العربية', tagline: 'Training & Development Committee · Qalyubia',
    secure: 'Secure access for authorized committee members only.',
    forceTitle: 'Change your temporary password', forceSubtitle: 'Set a new password before using the system for the first time.',
    currentPassword: 'Current password', newPassword: 'New password', confirmPassword: 'Confirm new password',
    changePassword: 'Save new password', changingPassword: 'Saving password...',
    passwordMismatch: 'The new passwords do not match.', passwordMinLength: 'Password must be at least 12 characters.',
    changePasswordFailed: 'Could not change the password. Check the details and try again.',
    passwordHint: 'Use at least 12 characters, preferably a mix of letters, numbers, and symbols.',
    bootstrapTitle: 'Set up the first committee administrator', bootstrapSubtitle: 'Create the first Committee Admin account and assign its leadership position. The temporary password is shown once.', bootstrapUsername: 'Username', bootstrapPosition: 'Leadership position', bootstrapSubmit: 'Create first administrator', bootstrapWorking: 'Creating account...', bootstrapDone: 'The first Committee Admin has already been set up.', bootstrapPassword: 'Temporary password — save it now', bootstrapError: 'Could not create the account. Check the details and try again.', bootstrapLoading: 'Checking setup status...', bootstrapCopy: 'Copy and store this password securely. It will not be shown again.',
  },
}

async function getCsrfToken(): Promise<string> {
  const response = await fetch('/api/accounts/csrf/', { credentials: 'include' })
  if (!response.ok) throw new Error('CSRF initialization failed')
  const data = await response.json()
  return data.csrfToken as string
}

export default function App() {
  const [language, setLanguage] = useState<Language>('ar')
  const [activeView, setActiveView] = useState<'home' | 'members'>('home')
  const [user, setUser] = useState<User | null>(null)
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [currentPassword, setCurrentPassword] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [passwordError, setPasswordError] = useState('')
  const [changingPassword, setChangingPassword] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [signingOut, setSigningOut] = useState(false)
  const [bootstrapStatus, setBootstrapStatus] = useState<{ bootstrapped: boolean; positions: { code: string; name_ar: string; name_en: string }[] } | null>(null)
  const [bootstrapUsername, setBootstrapUsername] = useState('')
  const [bootstrapPosition, setBootstrapPosition] = useState('CHAIR')
  const [bootstrapSubmitting, setBootstrapSubmitting] = useState(false)
  const [bootstrapError, setBootstrapError] = useState('')
  const [bootstrapPassword, setBootstrapPassword] = useState('')
  const { theme, toggleTheme } = useTheme()
  const t = copy[language]
  const themeLabel = theme === 'dark'
    ? (language === 'ar' ? 'الوضع الفاتح' : 'Light mode')
    : (language === 'ar' ? 'الوضع الداكن' : 'Dark mode')

  useEffect(() => {
    let active = true
    fetch('/api/accounts/me/', { credentials: 'include' })
      .then(async response => {
        if (!response.ok) return null
        const data = await response.json()
        return data.user as User
      })
      .then(current => { if (active) setUser(current) })
      .catch(() => { if (active) setError(t.failed) })
      .finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [])


  useEffect(() => {
    if (!user?.is_platform_super_admin) { setBootstrapStatus(null); return }
    let active = true
    fetch('/api/iam/committee-admin/bootstrap/', { credentials: 'include' })
      .then(async response => { if (!response.ok) throw new Error('Bootstrap status unavailable'); return response.json() })
      .then(data => { if (active) { setBootstrapStatus(data); if (data.positions?.length) setBootstrapPosition(data.positions[0].code) } })
      .catch(() => { if (active) setBootstrapError(t.bootstrapError) })
    return () => { active = false }
  }, [user?.is_platform_super_admin])

  const handleBootstrap = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setBootstrapError('')
    setBootstrapPassword('')
    if (!bootstrapUsername.trim() || !bootstrapPosition) { setBootstrapError(t.bootstrapError); return }
    setBootstrapSubmitting(true)
    try {
      const csrfToken = await getCsrfToken()
      const response = await fetch('/api/iam/committee-admin/bootstrap/', {
        method: 'POST', credentials: 'include',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken },
        body: JSON.stringify({ username: bootstrapUsername.trim(), position_code: bootstrapPosition }),
      })
      const data = await response.json()
      if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : t.bootstrapError)
      setBootstrapPassword(data.temporary_password as string)
      setBootstrapStatus(current => current ? { ...current, bootstrapped: true } : current)
      setBootstrapUsername('')
    } catch (cause) { setBootstrapError(cause instanceof Error ? cause.message : t.bootstrapError) }
    finally { setBootstrapSubmitting(false) }
  }

  const handleLogin = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setError('')
    if (!username.trim() || !password) { setError(t.required); return }
    setSubmitting(true)
    let stage: 'csrf' | 'login' = 'csrf'
    try {
      const csrfToken = await getCsrfToken()
      stage = 'login'
      const response = await fetch('/api/accounts/login/', {
        method: 'POST',
        credentials: 'include',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken },
        body: JSON.stringify({ username: username.trim(), password }),
      })
      const data = await response.json()
      if (!response.ok) throw new Error(response.status === 400 ? t.invalid : t.failed)
      setUser(data.user as User)
      setPassword('')
    } catch (cause) {
      console.error('TR Hub sign-in failed:', { stage, cause })
      setError(stage === 'csrf' ? t.csrfFailed : t.loginFailed)
    } finally {
      setSubmitting(false)
    }
  }

  const handlePasswordChange = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setPasswordError('')
    if (newPassword !== confirmPassword) { setPasswordError(t.passwordMismatch); return }
    if (newPassword.length < 12) { setPasswordError(t.passwordMinLength); return }
    setChangingPassword(true)
    try {
      const csrfToken = await getCsrfToken()
      const response = await fetch('/api/accounts/change-password/', {
        method: 'POST',
        credentials: 'include',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken },
        body: JSON.stringify({ current_password: currentPassword, new_password: newPassword }),
      })
      const data = await response.json()
      if (!response.ok) {
        const detail = Array.isArray(data.detail) ? data.detail.join(' ') : data.detail
        throw new Error(typeof detail === 'string' ? detail : t.changePasswordFailed)
      }
      setUser(data.user as User)
      setCurrentPassword('')
      setNewPassword('')
      setConfirmPassword('')
    } catch (cause) {
      setPasswordError(cause instanceof Error ? cause.message : t.changePasswordFailed)
    } finally {
      setChangingPassword(false)
    }
  }

  const handleLogout = async () => {
    setError('')
    setSigningOut(true)
    try {
      const csrfToken = await getCsrfToken()
      const response = await fetch('/api/accounts/logout/', {
        method: 'POST', credentials: 'include', headers: { 'X-CSRFToken': csrfToken },
      })
      if (!response.ok) throw new Error(t.failed)
      setUser(null)
      setPassword('')
    } catch {
      setError(t.failed)
    } finally {
      setSigningOut(false)
    }
  }

  return (
    <main className="app-shell" dir={language === 'ar' ? 'rtl' : 'ltr'}>
      <header className="topbar">
        <a className="brand" href="/" aria-label="TR Hub home">
          <span className="brand-mark">TR</span>
          <span><strong>TR HUB</strong><small>TRAINING & DEVELOPMENT</small></span>
        </a>
        <div className="topbar-actions">
          <button
            className="theme-button"
            type="button"
            onClick={toggleTheme}
            aria-label={themeLabel}
            aria-pressed={theme === 'dark'}
            title={themeLabel}
          >
            <span aria-hidden="true">{theme === 'dark' ? '☼' : '◐'}</span>
            {themeLabel}
          </button>
          <button className="language-button" type="button" onClick={() => setLanguage(language === 'ar' ? 'en' : 'ar')}>{t.language}</button>
        </div>
      </header>

      {loading ? <section className="auth-loading" aria-live="polite">{language === 'ar' ? 'جارٍ التحقق من جلسة الدخول...' : 'Checking your session...'}</section> : !user ? (
        <section className="auth-layout">
          <div className="auth-intro">
            <p className="eyebrow">{t.eyebrow}</p>
            <h1>{t.title}</h1>
            <p>{t.subtitle}</p>
            <div className="auth-emblem" aria-hidden="true"><span>TR</span><small>HUB</small></div>
            <div className="auth-secure"><span className="secure-dot" />{t.secure}</div>
          </div>
          <form className="login-card" onSubmit={handleLogin}>
            <div className="login-card-heading"><span className="login-icon">↗</span><div><h2>{t.submit}</h2><p>TR HUB · V3.0</p></div></div>
            <label htmlFor="username">{t.username}</label>
            <input id="username" name="username" autoComplete="username" value={username} onChange={event => setUsername(event.target.value)} placeholder={t.username} required />
            <label htmlFor="password">{t.password}</label>
            <input id="password" name="password" type="password" autoComplete="current-password" value={password} onChange={event => setPassword(event.target.value)} placeholder="••••••••••" required />
            {error && <p className="login-error" role="alert">{error}</p>}
            <button className="login-submit" type="submit" disabled={submitting}>{submitting ? t.submitting : t.submit}<span>←</span></button>
            <p className="login-footnote">{t.secure}</p>
          </form>
        </section>
      ) : user.must_change_password ? (
        <section className="dashboard-view password-change-view">
          <div className="dashboard-welcome"><div><p className="eyebrow">{t.eyebrow}</p><h1>{t.forceTitle}</h1><p>{t.forceSubtitle}</p></div></div>
          <form className="login-card password-change-card" onSubmit={handlePasswordChange}>
            <label htmlFor="current-password">{t.currentPassword}</label>
            <input id="current-password" type="password" autoComplete="current-password" value={currentPassword} onChange={event => setCurrentPassword(event.target.value)} required />
            <label htmlFor="new-password">{t.newPassword}</label>
            <input id="new-password" type="password" autoComplete="new-password" minLength={12} value={newPassword} onChange={event => setNewPassword(event.target.value)} required />
            <label htmlFor="confirm-password">{t.confirmPassword}</label>
            <input id="confirm-password" type="password" autoComplete="new-password" minLength={12} value={confirmPassword} onChange={event => setConfirmPassword(event.target.value)} required />
            <p className="password-hint">{t.passwordHint}</p>
            {passwordError && <p className="login-error" role="alert">{passwordError}</p>}
            <button className="login-submit" type="submit" disabled={changingPassword}>{changingPassword ? t.changingPassword : t.changePassword}<span>←</span></button>
            {error && <p className="login-error" role="alert">{error}</p>}
            <button className="password-logout" type="button" onClick={() => void handleLogout()} disabled={signingOut}>{t.signout}</button>
          </form>
        </section>
      ) : activeView === 'members' ? (
        <section className="dashboard-view member-management-page">
          <div className="dashboard-welcome"><div><p className="eyebrow">{t.eyebrow}</p><h1>{language === 'ar' ? 'إدارة الأعضاء والصلاحيات' : 'Member & Access Management'}</h1><p>{language === 'ar' ? 'إدارة مستقلة لحسابات أعضاء اللجنة وصلاحيات الوصول.' : 'A dedicated workspace for committee accounts and access.'}</p></div><div className="mm-heading-actions"><button className="language-button" type="button" onClick={() => setActiveView('home')}>{language === 'ar' ? 'العودة للرئيسية' : 'Back to dashboard'}</button><button className="language-button" type="button" onClick={() => void handleLogout()} disabled={signingOut}>{signingOut ? (language === 'ar' ? 'جارٍ تسجيل الخروج...' : 'Signing out...') : t.signout}</button></div></div>
          <MemberManagement language={language} />
        </section>
      ) : (
        <section className="dashboard-view">
          <div className="dashboard-welcome"><div><p className="eyebrow">{t.eyebrow}</p><h1>{t.welcome}</h1><p>{t.description}</p></div><div className="mm-heading-actions"><button className="language-button" type="button" onClick={() => setActiveView('members')}>{language === 'ar' ? 'إدارة الأعضاء والصلاحيات' : 'Member management'}</button><button className="language-button" onClick={() => void handleLogout()} disabled={signingOut}>{signingOut ? (language === 'ar' ? 'جارٍ تسجيل الخروج...' : 'Signing out...') : t.signout}</button></div></div>
          {error && <p className="login-error" role="alert">{error}</p>}
          <div className="signed-in-card"><span className="signed-avatar">{user.username.slice(0, 1).toUpperCase()}</span><div><strong>{user.display_name}</strong><small>{user.is_platform_super_admin ? 'Platform Super Admin' : 'Authenticated user'}</small></div><span className="signed-status">SESSION ACTIVE</span></div>
          {user.is_platform_super_admin && <section className="login-card bootstrap-card">
            <div className="login-card-heading"><span className="login-icon">✦</span><div><h2>{t.bootstrapTitle}</h2><p>{t.eyebrow}</p></div></div>
            <p className="bootstrap-subtitle">{t.bootstrapSubtitle}</p>
            {!bootstrapStatus ? <p className={bootstrapError ? 'login-error' : 'password-hint'} role={bootstrapError ? 'alert' : undefined}>{bootstrapError || t.bootstrapLoading}</p> : bootstrapStatus.bootstrapped ? <p className="bootstrap-complete">{t.bootstrapDone}</p> : <form onSubmit={handleBootstrap}>
              <label htmlFor="bootstrap-username">{t.bootstrapUsername}</label>
              <input id="bootstrap-username" value={bootstrapUsername} onChange={event => setBootstrapUsername(event.target.value)} autoComplete="off" required />
              <label htmlFor="bootstrap-position">{t.bootstrapPosition}</label>
              <select id="bootstrap-position" value={bootstrapPosition} onChange={event => setBootstrapPosition(event.target.value)} required>
                {bootstrapStatus.positions.map(position => <option key={position.code} value={position.code}>{language === 'ar' ? position.name_ar : position.name_en}</option>)}
              </select>
              {bootstrapError && <p className="login-error" role="alert">{bootstrapError}</p>}
              <button className="login-submit" type="submit" disabled={bootstrapSubmitting || !bootstrapStatus.positions.length}>{bootstrapSubmitting ? t.bootstrapWorking : t.bootstrapSubmit}<span>←</span></button>
            </form>}
            {bootstrapPassword && <div className="bootstrap-secret"><strong>{t.bootstrapPassword}</strong><code>{bootstrapPassword}</code><p>{t.bootstrapCopy}</p></div>}
          </section>}
        </section>
      )}
      <footer className="footer"><span>{t.tagline}</span><span>TR HUB V3 · AFRICA/CAIRO</span></footer>
    </main>
  )
}
