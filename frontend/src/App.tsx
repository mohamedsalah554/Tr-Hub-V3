import { FormEvent, useEffect, useState } from 'react'
import { useTheme } from './theme/ThemeProvider'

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
      ) : (
        <section className="dashboard-view">
          <div className="dashboard-welcome"><div><p className="eyebrow">{t.eyebrow}</p><h1>{t.welcome}</h1><p>{t.description}</p></div><button className="language-button" onClick={() => void handleLogout()} disabled={signingOut}>{signingOut ? (language === 'ar' ? 'جارٍ تسجيل الخروج...' : 'Signing out...') : t.signout}</button></div>
          {error && <p className="login-error" role="alert">{error}</p>}
          <div className="signed-in-card"><span className="signed-avatar">{user.username.slice(0, 1).toUpperCase()}</span><div><strong>{user.display_name}</strong><small>{user.is_platform_super_admin ? 'Platform Super Admin' : 'Authenticated user'}</small></div><span className="signed-status">SESSION ACTIVE</span></div>
          <div className="coming-soon"><span>✦</span><h2>{language === 'ar' ? 'تم تسجيل الدخول بنجاح' : 'You are signed in'}</h2><p>{language === 'ar' ? 'سيتم استكمال وحدات لوحة التحكم وربطها بصلاحيات الحساب في المراحل التالية.' : 'The dashboard modules and account permissions will be connected in the next stages.'}</p></div>
        </section>
      )}
      <footer className="footer"><span>{t.tagline}</span><span>TR HUB V3 · AFRICA/CAIRO</span></footer>
    </main>
  )
}
