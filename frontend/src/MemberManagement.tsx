import './MemberManagement.css'
import AccessPolicyManagement from './AccessPolicyManagement'
import { FormEvent, useCallback, useEffect, useMemo, useState } from 'react'

type Language = 'ar' | 'en'
type Position = { code: string; name_ar: string; name_en: string }
type Account = {
  user_id: number
  username: string
  account_is_active: boolean
  must_change_password: boolean
}
type Membership = {
  membership_id: number
  user_id: number
  position: Position
  membership_status: 'ACTIVE' | 'INACTIVE' | 'SUSPENDED'
  role: string | null
  joined_at: string
  ended_at: string | null
}
type Member = {
  user_id: number
  account?: Account
  membership?: Membership
}
type Access = {
  user_id: number
  is_platform_super_admin: boolean
  membership: { status: string; position: Position; roles: string[] } | null
  permissions: string[]
}
type ApiError = { detail?: string | string[] }

const words = {
  ar: {
    title: 'إدارة الأعضاء والصلاحيات', subtitle: 'إدارة حسابات أعضاء لجنة التدريب والتطوير ومتابعة حالة الوصول.',
    total: 'إجمالي السجلات', activeAccounts: 'حسابات نشطة', inactiveAccounts: 'حسابات غير نشطة', activeMemberships: 'عضويات نشطة', inactiveMemberships: 'عضويات غير نشطة',
    search: 'ابحث باسم المستخدم أو الاسم الظاهر أو المنصب...', refresh: 'تحديث',
    create: 'إضافة عضو جديد', username: 'اسم المستخدم', position: 'المنصب التنظيمي',
    createSubmit: 'إنشاء الحساب', creating: 'جارٍ إنشاء الحساب...', cancel: 'إلغاء',
    account: 'العضو', accountStatus: 'حالة الحساب', membershipStatus: 'حالة العضوية', role: 'الدور', actions: 'الإجراءات',
    activeLabel: 'نشط', inactiveLabel: 'غير نشط', suspended: 'معلّق', notAvailable: '—',
    activate: 'تفعيل', deactivate: 'إيقاف', reset: 'إعادة تعيين كلمة المرور',
    revoke: 'إلغاء الجلسات', noMembers: 'لا توجد نتائج مطابقة.', loading: 'جارٍ تحميل الأعضاء...',
    noAccess: 'ليس لديك صلاحية عرض الحسابات أو العضويات.', loadError: 'تعذر تحميل البيانات. حاول مرة أخرى.',
    createError: 'تعذر إنشاء الحساب.', actionError: 'تعذر تنفيذ الإجراء.',
    confirmActivate: 'هل تريد تفعيل هذا الحساب؟', confirmReset: 'إعادة تعيين كلمة المرور وإنهاء الجلسات الحالية؟',
    endTitle: 'بيانات إنهاء العضوية', endReason: 'سبب انتهاء العضوية', endDecisionNumber: 'رقم القرار الإداري (اختياري)',
    endApprovedAuthority: 'جهة أو شخص اعتماد القرار (اختياري)', endNotes: 'ملاحظات وتوضيحات',
    endSubmit: 'تأكيد إنهاء العضوية', reason_RESIGNATION: 'استقالة', reason_TERM_END: 'انتهاء المدة',
    reason_ADMINISTRATIVE_DECISION: 'قرار إداري', reason_REMOVAL: 'استبعاد', reason_VOLUNTARY_WITHDRAWAL: 'انسحاب طوعي',
    reason_INACTIVITY: 'عدم نشاط', reason_OTHER: 'سبب آخر', otherReasonHint: 'اكتب توضيحاً للسبب الآخر.',
    endCancel: 'إلغاء',
    confirmRevoke: 'إلغاء جميع جلسات هذا العضو؟', temporary: 'كلمة المرور المؤقتة — تظهر مرة واحدة فقط',
    copy: 'نسخ كلمة المرور', copied: 'تم النسخ', close: 'إغلاق', createHint: 'سيُطلب من العضو تغيير كلمة المرور عند أول تسجيل دخول.',
    currentAccess: 'صلاحيات حسابك', permissionCount: 'صلاحية فعّالة', noPosition: 'بدون عضوية لجنة',
    role_ADMIN: 'مسؤول اللجنة', role_DEPUTY_ADMIN: 'نائب مسؤول', role_MEMBER: 'عضو',
    position_CHAIR: 'رئيس اللجنة', position_DEPUTY_CHAIR: 'نائب رئيس اللجنة',
    position_GOV_COORDINATOR: 'منسق المحافظة', position_DEPUTY_GOV_COORDINATOR: 'نائب منسق المحافظة', position_MEMBER: 'عضو',
    platform: 'Platform Super Admin', emptyPositions: 'لا توجد مناصب متاحة.',
    changeRole: 'تغيير الدور', changingRole: 'جارٍ تغيير الدور...', roleSelection: 'الدور الجديد',
    confirmRoleChange: 'هل تؤكد تغيير دور العضو؟', roleGrantWarning: 'سيتم إلغاء جميع الاستثناءات الفردية الفعّالة لهذا العضو مع الاحتفاظ بسجلها.',
  },
  en: {
    title: 'Member & Access Management', subtitle: 'Manage Training & Development Committee accounts and access status.',
    total: 'Total records', activeAccounts: 'Active accounts', inactiveAccounts: 'Inactive accounts', activeMemberships: 'Active memberships', inactiveMemberships: 'Inactive memberships',
    search: 'Search username, display name, or position...', refresh: 'Refresh',
    create: 'Add new member', username: 'Username', position: 'Organizational position',
    createSubmit: 'Create account', creating: 'Creating account...', cancel: 'Cancel',
    account: 'Member', accountStatus: 'Account status', membershipStatus: 'Membership status', role: 'Role', actions: 'Actions',
    activeLabel: 'Active', inactiveLabel: 'Inactive', suspended: 'Suspended', notAvailable: '—',
    activate: 'Activate', deactivate: 'Deactivate', reset: 'Reset password',
    revoke: 'Revoke sessions', noMembers: 'No matching members.', loading: 'Loading members...',
    noAccess: 'You do not have permission to view accounts or memberships.', loadError: 'Could not load the data. Try again.',
    createError: 'Could not create the account.', actionError: 'Could not complete the action.',
    confirmActivate: 'Activate this account?', confirmReset: 'Reset the password and end current sessions?',
    endTitle: 'Membership end details', endReason: 'Membership end reason', endDecisionNumber: 'Administrative decision number (optional)',
    endApprovedAuthority: 'Approving authority or person (optional)', endNotes: 'Notes and explanation',
    endSubmit: 'Confirm membership end', reason_RESIGNATION: 'Resignation', reason_TERM_END: 'Term end',
    reason_ADMINISTRATIVE_DECISION: 'Administrative decision', reason_REMOVAL: 'Removal', reason_VOLUNTARY_WITHDRAWAL: 'Voluntary withdrawal',
    reason_INACTIVITY: 'Inactivity', reason_OTHER: 'Other', otherReasonHint: 'Explain the other reason.',
    endCancel: 'Cancel',
    confirmRevoke: 'Revoke all sessions for this member?', temporary: 'Temporary password — shown once only',
    copy: 'Copy password', copied: 'Copied', close: 'Close', createHint: 'The member will be required to change this password at first sign-in.',
    currentAccess: 'Your account access', permissionCount: 'effective permissions', noPosition: 'No committee membership',
    role_ADMIN: 'Committee Admin', role_DEPUTY_ADMIN: 'Deputy Admin', role_MEMBER: 'Member',
    position_CHAIR: 'Committee Chair', position_DEPUTY_CHAIR: 'Vice Chair',
    position_GOV_COORDINATOR: 'Province Coordinator', position_DEPUTY_GOV_COORDINATOR: 'Deputy Province Coordinator', position_MEMBER: 'Member',
    platform: 'Platform Super Admin', emptyPositions: 'No positions available.',
    changeRole: 'Change role', changingRole: 'Changing role...', roleSelection: 'New role',
    confirmRoleChange: 'Confirm this member role change?', roleGrantWarning: 'All active individual permission exceptions for this member will be revoked, with their history retained.',
  },
}

async function csrf(): Promise<string> {
  const response = await fetch('/api/accounts/csrf/', { credentials: 'include' })
  if (!response.ok) throw new Error('CSRF initialization failed')
  const data = await response.json()
  return data.csrfToken as string
}

async function responseError(response: Response, fallback: string): Promise<Error> {
  try {
    const data = await response.json() as ApiError
    const detail = Array.isArray(data.detail) ? data.detail.join(' ') : data.detail
    return new Error(detail || fallback)
  } catch {
    return new Error(fallback)
  }
}

export default function MemberManagement({ language }: { language: Language }) {
  const t = words[language]
  const [access, setAccess] = useState<Access | null>(null)
  const [members, setMembers] = useState<Member[]>([])
  const [positions, setPositions] = useState<Position[]>([])
  const [query, setQuery] = useState('')
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState<number | 'create' | null>(null)
  const [error, setError] = useState('')
  const [showCreate, setShowCreate] = useState(false)
  const [newUsername, setNewUsername] = useState('')
  const [newPosition, setNewPosition] = useState('')
  const [temporaryPassword, setTemporaryPassword] = useState('')
  const [passwordCopied, setPasswordCopied] = useState(false)
  const [roleDrafts, setRoleDrafts] = useState<Record<number, string>>({})
  const [endingMember, setEndingMember] = useState<Member | null>(null)
  const [endReason, setEndReason] = useState('RESIGNATION')
  const [endDecisionNumber, setEndDecisionNumber] = useState('')
  const [endApprovedAuthority, setEndApprovedAuthority] = useState('')
  const [endNotes, setEndNotes] = useState('')

  const has = useCallback((code: string) => Boolean(access?.permissions.includes(code)), [access])
  const canViewAccounts = has('iam.accounts.view')
  const canViewMemberships = has('iam.memberships.view')
  const canView = canViewAccounts || canViewMemberships
  const canCreate = has('iam.accounts.create') && has('iam.positions.assign') && has('iam.positions.view')

  const load = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const accessResponse = await fetch('/api/iam/access/me/', { credentials: 'include' })
      if (!accessResponse.ok) throw await responseError(accessResponse, t.loadError)
      const currentAccess = await accessResponse.json() as Access
      setAccess(currentAccess)

      const accountRequest = currentAccess.permissions.includes('iam.accounts.view')
        ? fetch('/api/iam/accounts/', { credentials: 'include' }) : Promise.resolve(null)
      const membershipRequest = currentAccess.permissions.includes('iam.memberships.view')
        ? fetch('/api/iam/memberships/?page_size=100&page=1', { credentials: 'include' }) : Promise.resolve(null)
      const positionsRequest = currentAccess.permissions.includes('iam.positions.view')
        ? fetch('/api/iam/positions/', { credentials: 'include' }) : Promise.resolve(null)
      const [accountResponse, membershipResponse, positionsResponse] = await Promise.all([accountRequest, membershipRequest, positionsRequest])

      const accountRows: Account[] = []
      if (accountResponse) {
        if (!accountResponse.ok) throw await responseError(accountResponse, t.loadError)
        const data = await accountResponse.json() as { results: Account[] }
        accountRows.push(...data.results)
      }

      const membershipRows: Membership[] = []
      if (membershipResponse) {
        if (!membershipResponse.ok) throw await responseError(membershipResponse, t.loadError)
        const firstPage = await membershipResponse.json() as { count: number; results: Membership[] }
        membershipRows.push(...firstPage.results)
        const pageCount = Math.ceil(firstPage.count / 100)
        for (let page = 2; page <= pageCount; page += 1) {
          const response = await fetch('/api/iam/memberships/?page_size=100&page=' + page, { credentials: 'include' })
          if (!response.ok) throw await responseError(response, t.loadError)
          const data = await response.json() as { results: Membership[] }
          membershipRows.push(...data.results)
        }
      }

      const rows = new Map<number, Member>()
      for (const account of accountRows) rows.set(account.user_id, { user_id: account.user_id, account })
      for (const membership of membershipRows) {
        const row = rows.get(membership.user_id) ?? { user_id: membership.user_id }
        row.membership = membership
        rows.set(membership.user_id, row)
      }
      const mergedRows = [...rows.values()].sort((a, b) => a.user_id - b.user_id)
      setMembers(mergedRows)
      setRoleDrafts(Object.fromEntries(mergedRows.map(member => [member.user_id, member.membership?.role ?? ''])))

      if (positionsResponse) {
        if (!positionsResponse.ok) throw await responseError(positionsResponse, t.loadError)
        const data = await positionsResponse.json() as { results: Position[] }
        setPositions(data.results)
        setNewPosition(current => current || (currentAccess.is_platform_super_admin ? data.results[0]?.code : data.results.find(position => !['CHAIR', 'GOV_COORDINATOR', 'DEPUTY_GOV_COORDINATOR'].includes(position.code))?.code) || '')
      } else { setPositions([]) }
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : t.loadError)
    } finally { setLoading(false) }
  }, [t.loadError])
  useEffect(() => { void load() }, [load])

  const filteredMembers = useMemo(() => {
    const normalized = query.trim().toLocaleLowerCase()
    if (!normalized) return members
    return members.filter(member => [
      member.account?.username ?? '',
      member.membership?.position.name_ar ?? '',
      member.membership?.position.name_en ?? '',
      member.membership?.position.code ?? '',
      member.membership?.role ?? '',
      String(member.user_id),
    ].some(value => value.toLocaleLowerCase().includes(normalized)))
  }, [members, query])

  const activeCount = canViewAccounts
    ? members.filter(member => member.account?.account_is_active === true).length
    : members.filter(member => member.membership?.membership_status === 'ACTIVE').length
  const inactiveCount = canViewAccounts
    ? members.filter(member => member.account?.account_is_active === false).length
    : members.filter(member => member.membership && member.membership.membership_status !== 'ACTIVE').length
  const activeStatLabel = canViewAccounts ? t.activeAccounts : t.activeMemberships
  const inactiveStatLabel = canViewAccounts ? t.inactiveAccounts : t.inactiveMemberships

  const createMember = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setError('')
    setBusy('create')
    setTemporaryPassword('')
    setPasswordCopied(false)
    try {
      const token = await csrf()
      const response = await fetch('/api/iam/accounts/', {
        method: 'POST', credentials: 'include',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': token },
        body: JSON.stringify({ username: newUsername.trim(), position_code: newPosition }),
      })
      if (!response.ok) throw await responseError(response, t.createError)
      const data = await response.json() as { member: { user_id: number; membership_id: number }; temporary_password: string }
      await load()
      setTemporaryPassword(data.temporary_password)
      setPasswordCopied(false)
      setNewUsername('')
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : t.createError)
    } finally {
      setBusy(null)
    }
  }

  const runAction = async (member: Member, action: 'activate' | 'reset-password' | 'revoke-sessions') => {
    const confirmation = {
      activate: t.confirmActivate,
      'reset-password': t.confirmReset,
      'revoke-sessions': t.confirmRevoke,
    }[action]
    if (!window.confirm(confirmation)) return
    setBusy(member.user_id)
    setError('')
    setTemporaryPassword('')
    setPasswordCopied(false)
    try {
      const token = await csrf()
      const response = await fetch(`/api/iam/accounts/${member.user_id}/${action}/`, {
        method: 'POST', credentials: 'include',
        headers: { 'X-CSRFToken': token },
      })
      if (!response.ok) throw await responseError(response, t.actionError)
      if (action === 'reset-password') {
        const data = await response.json() as { temporary_password: string }
        setTemporaryPassword(data.temporary_password)
        setPasswordCopied(false)
      }
      await load()
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : t.actionError)
    } finally {
      setBusy(null)
    }
  }


  const submitMembershipEnd = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (!endingMember) return
    setBusy(endingMember.user_id)
    setError('')
    try {
      const token = await csrf()
      const response = await fetch(`/api/iam/accounts/${endingMember.user_id}/deactivate/`, {
        method: 'POST', credentials: 'include',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': token },
        body: JSON.stringify({
          end_reason: endReason,
          end_decision_number: endDecisionNumber.trim(),
          end_approved_authority: endApprovedAuthority.trim(),
          end_notes: endNotes.trim(),
        }),
      })
      if (!response.ok) throw await responseError(response, t.actionError)
      setEndingMember(null)
      setEndReason('RESIGNATION')
      setEndDecisionNumber('')
      setEndApprovedAuthority('')
      setEndNotes('')
      await load()
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : t.actionError)
    } finally {
      setBusy(null)
    }
  }

  const changeRole = async (member: Member) => {
    const nextRole = roleDrafts[member.user_id] ?? member.membership?.role ?? ''
    const currentRole = member.membership?.role ?? ''
    if (!nextRole || nextRole === currentRole) return
    const confirmation = [
      t.confirmRoleChange,
      `${t[`role_${currentRole}` as keyof typeof t] || currentRole} → ${t[`role_${nextRole}` as keyof typeof t] || nextRole}`,
      t.roleGrantWarning,
    ].join(' | ')
    if (!window.confirm(confirmation)) return
    setBusy(member.user_id)
    setError('')
    setTemporaryPassword('')
    setPasswordCopied(false)
    try {
      const token = await csrf()
      const response = await fetch(`/api/iam/accounts/${member.user_id}/change-role/`, {
        method: 'POST', credentials: 'include',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': token },
        body: JSON.stringify({ role_code: nextRole }),
      })
      if (!response.ok) throw await responseError(response, t.actionError)
      await load()
      setRoleDrafts(current => ({ ...current, [member.user_id]: nextRole }))
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : t.actionError)
    } finally {
      setBusy(null)
    }
  }

  const copyPassword = async () => {
    try {
      await navigator.clipboard.writeText(temporaryPassword)
      setPasswordCopied(true)
    } catch {
      setError(language === 'ar' ? 'تعذر النسخ تلقائياً؛ انسخ كلمة المرور يدوياً.' : 'Could not copy automatically; copy the password manually.')
    }
  }

  const roleName = (code: string) => t[`role_${code}` as keyof typeof t] || code
  const positionName = (position: Position) => {
    const key = `position_${position.code}` as keyof typeof t
    return t[key] || (language === 'ar' ? position.name_ar : position.name_en)
  }

  if (loading && !access) return <section className="member-management"><p className="mm-loading" role="status">{t.loading}</p></section>
  if (!access && error) return <section className="member-management"><h2>{t.title}</h2><p className="mm-error" role="alert">{error}</p><button type="button" className="mm-primary" onClick={() => void load()} disabled={loading}>{t.refresh}</button></section>
  if (access && !canView) return <section className="member-management"><h2>{t.title}</h2><p className="mm-error" role="alert">{t.noAccess}</p></section>

  return (
    <section className="member-management" dir={language === 'ar' ? 'rtl' : 'ltr'}>
      <div className="mm-heading">
        <div><p className="eyebrow">TR HUB · IAM</p><h2>{t.title}</h2><p>{t.subtitle}</p></div>
        <div className="mm-heading-actions">
          <button type="button" className="mm-secondary" onClick={() => void load()} disabled={loading}>{t.refresh}</button>
          {canCreate && <button type="button" className="mm-primary" onClick={() => { setShowCreate(value => !value); setTemporaryPassword('') }}>{showCreate ? t.cancel : t.create}</button>}
        </div>
      </div>

      <div className="mm-stats">
        <article><span>{t.total}</span><strong>{members.length}</strong></article>
        <article><span>{activeStatLabel}</span><strong>{activeCount}</strong></article>
        <article><span>{inactiveStatLabel}</span><strong>{inactiveCount}</strong></article>
      </div>

      {access && <div className="mm-access-summary">
        <div><strong>{t.currentAccess}</strong><span>{access.is_platform_super_admin ? t.platform : access.membership ? positionName(access.membership.position) : t.noPosition}</span></div>
        <small>{access.permissions.length} {t.permissionCount}</small>
        {access.membership?.roles.map(role => <span className="mm-role" key={role}>{roleName(role)}</span>)}
      </div>}

      {error && <p className="mm-error" role="alert">{error}</p>}

      {endingMember && <form className="mm-create-card mm-end-card" onSubmit={submitMembershipEnd}>
        <h3>{t.endTitle}: {endingMember.account?.username || ('#' + endingMember.user_id)}</h3>
        <div className="mm-create-fields">
          <label>{t.endReason}<select value={endReason} onChange={event => setEndReason(event.target.value)} required>
            {['RESIGNATION', 'TERM_END', 'ADMINISTRATIVE_DECISION', 'REMOVAL', 'VOLUNTARY_WITHDRAWAL', 'INACTIVITY', 'OTHER'].map(reason => (
              <option key={reason} value={reason}>{t[`reason_${reason}` as keyof typeof t]}</option>
            ))}
          </select></label>
          <label>{t.endDecisionNumber}<input value={endDecisionNumber} onChange={event => setEndDecisionNumber(event.target.value)} maxLength={100} /></label>
          <label>{t.endApprovedAuthority}<input value={endApprovedAuthority} onChange={event => setEndApprovedAuthority(event.target.value)} maxLength={200} /></label>
          <label>{t.endNotes}<textarea value={endNotes} onChange={event => setEndNotes(event.target.value)} rows={3} required={endReason === 'OTHER'} /></label>
        </div>
        {endReason === 'OTHER' && <p>{t.otherReasonHint}</p>}
        <div className="mm-heading-actions">
          <button type="submit" className="mm-primary" disabled={busy === endingMember.user_id || (endReason === 'OTHER' && !endNotes.trim())}>{t.endSubmit}</button>
          <button type="button" className="mm-secondary" onClick={() => setEndingMember(null)} disabled={busy === endingMember.user_id}>{t.endCancel}</button>
        </div>
      </form>}

      {showCreate && canCreate && <form className="mm-create-card" onSubmit={createMember}>
        <h3>{t.create}</h3>
        <div className="mm-create-fields">
          <label>{t.username}<input value={newUsername} onChange={event => setNewUsername(event.target.value)} autoComplete="off" required /></label>
          <label>{t.position}<select value={newPosition} onChange={event => setNewPosition(event.target.value)} required>
            {positions.filter(position => access?.is_platform_super_admin || !['CHAIR', 'GOV_COORDINATOR', 'DEPUTY_GOV_COORDINATOR'].includes(position.code)).map(position => <option key={position.code} value={position.code}>{positionName(position)}</option>)}
          </select></label>
        </div>
        <p>{t.createHint}</p>
        <button className="mm-primary" type="submit" disabled={busy === 'create' || !newPosition}>{busy === 'create' ? t.creating : t.createSubmit}</button>
        {positions.length === 0 && <p className="mm-error">{t.emptyPositions}</p>}
      </form>}

      {temporaryPassword && <div className="mm-secret" role="status">
        <div><strong>{t.temporary}</strong><code>{temporaryPassword}</code><p>{t.createHint}</p></div>
        <div className="mm-secret-actions"><button type="button" className="mm-secondary" onClick={() => void copyPassword()}>{passwordCopied ? t.copied : t.copy}</button><button type="button" className="mm-secondary" onClick={() => { setTemporaryPassword(''); setPasswordCopied(false) }}>{t.close}</button></div>
      </div>}

      <div className="mm-toolbar"><input aria-label={t.search} placeholder={t.search} value={query} onChange={event => setQuery(event.target.value)} /><span>{filteredMembers.length} / {members.length}</span></div>

      {loading ? <p className="mm-loading">{t.loading}</p> : filteredMembers.length === 0 ? <p className="mm-empty">{t.noMembers}</p> : (
        <div className="mm-table-wrap"><table className="mm-table">
          <thead><tr><th>{t.account}</th><th>{t.position}</th><th>{t.role}</th><th>{t.accountStatus}</th><th>{t.membershipStatus}</th><th>{t.actions}</th></tr></thead>
          <tbody>{filteredMembers.map(member => {
            const account = member.account
            const membership = member.membership
            const protectedAdmin = membership?.role === 'ADMIN' && !access?.is_platform_super_admin
            const isSelf = member.user_id === access?.user_id
            const protectedAccount = Boolean(protectedAdmin || isSelf)
            const isBusy = busy === member.user_id
            const membershipStatus = membership?.membership_status
            const displayName = account?.username ?? ('User #' + member.user_id)
            return <tr key={membership?.membership_id ?? member.user_id}>
              <td>{account ? <><strong>{displayName}</strong><small>@{account.username}</small></> : <strong>{displayName}</strong>}</td>
              <td>{membership ? positionName(membership.position) : '—'}</td>
              <td><div className="mm-role-list">{membership?.role ? <span className="mm-role">{roleName(membership.role)}</span> : '—'}</div></td>
              <td>{account ? <span className={`mm-status ${account.account_is_active ? 'is-active' : 'is-inactive'}`}>{account.account_is_active ? t.activeLabel : t.inactiveLabel}</span> : t.notAvailable}</td>
              <td>{membership ? <span className={`mm-status ${membershipStatus === 'ACTIVE' ? 'is-active' : 'is-inactive'}`}>{membershipStatus === 'ACTIVE' ? t.activeLabel : membershipStatus === 'SUSPENDED' ? t.suspended : t.inactiveLabel}</span> : t.notAvailable}</td>
              <td><div className="mm-row-actions">
                {account && membership && !protectedAccount && account.account_is_active && membershipStatus === 'ACTIVE' && has('iam.accounts.deactivate') && <button type="button" onClick={() => { setEndingMember(member); setEndReason('RESIGNATION'); setEndDecisionNumber(''); setEndApprovedAuthority(''); setEndNotes('') }} disabled={isBusy}>{t.deactivate}</button>}
                {account && membership && !protectedAccount && (!account.account_is_active || membershipStatus !== 'ACTIVE') && has('iam.accounts.activate') && <button type="button" onClick={() => void runAction(member, 'activate')} disabled={isBusy}>{t.activate}</button>}
                {account && !protectedAccount && has('iam.passwords.reset') && <button type="button" onClick={() => void runAction(member, 'reset-password')} disabled={isBusy}>{t.reset}</button>}
                {account && !protectedAccount && has('iam.sessions.revoke_all') && <button type="button" onClick={() => void runAction(member, 'revoke-sessions')} disabled={isBusy}>{t.revoke}</button>}
                {membership && has('iam.roles.assign') && membershipStatus !== 'INACTIVE' && !isSelf && (membership.role !== 'ADMIN' || access?.is_platform_super_admin) && <div className="mm-role-change">
                  <select aria-label={t.roleSelection} value={roleDrafts[member.user_id] ?? membership.role ?? ''} onChange={event => setRoleDrafts(current => ({ ...current, [member.user_id]: event.target.value }))} disabled={isBusy}>
                    {['MEMBER', 'DEPUTY_ADMIN', ...(access?.is_platform_super_admin ? ['ADMIN'] : [])].map(role => <option key={role} value={role}>{roleName(role)}</option>)}
                  </select>
                  <button type="button" onClick={() => void changeRole(member)} disabled={isBusy || !membership.role || (roleDrafts[member.user_id] ?? membership.role) === membership.role}>{isBusy ? t.changingRole : t.changeRole}</button>
                </div>}
                {isBusy && <span className="mm-busy">…</span>}
              </div></td>
            </tr>
          })}</tbody>
        </table></div>
      )}

      {access && <AccessPolicyManagement language={language} access={access} members={members} />}
    </section>
  )
}