import { FormEvent, useCallback, useEffect, useMemo, useState } from 'react'

type Language = 'ar' | 'en'
type MemberOption = { user_id: number; account?: { username: string; account_is_active?: boolean }; membership?: { membership_id: number; role: string | null; membership_status: string } }
type AccessOption = { user_id: number; is_platform_super_admin: boolean; membership: { status: string; roles: string[] } | null; permissions: string[] }
type RolePolicy = { role: string; baseline: string[]; envelope: string[]; customizations: { permission_code: string; effect: 'ALLOW' | 'DENY'; reason: string; created_at: string; updated_at: string }[] }
type Grant = { id: number; permission_code: string; effect: 'ALLOW' | 'DENY'; reason: string; granted_at: string; expires_at: string | null; revoked_at: string | null }
type GrantList = { membership_id: number; grants: Grant[] }
type ApiError = { detail?: string | string[] }

const labels = {
  ar: {
    title: 'إدارة سياسات الصلاحيات', subtitle: 'تخصيص صلاحيات الأدوار وإدارة الاستثناءات الفردية وفق صلاحيات حسابك.',
    rolePolicy: 'تخصيص صلاحيات الأدوار', individual: 'الاستثناءات الفردية',
    role: 'الدور', actions: 'الإجراءات', ADMIN: 'مسؤول اللجنة', DEPUTY_ADMIN: 'نائب مسؤول', MEMBER: 'عضو',
    baseline: 'ضمن الصلاحيات الأساسية', envelope: 'ضمن الحد المسموح للدور', customized: 'التخصيصات الحالية',
    permission: 'الصلاحية', effect: 'التأثير', allow: 'سماح (ALLOW)', deny: 'منع (DENY)',
    reason: 'سبب التعديل (إلزامي)', save: 'حفظ التخصيص', remove: 'إزالة وإعادة للوضع الأساسي',
    reset: 'إزالة التخصيص', noCustomizations: 'لا توجد تخصيصات لهذا الدور.', choosePermission: 'اختر الصلاحية',
    chooseRole: 'اختر الدور', member: 'العضو المستهدف', chooseMember: 'اختر عضوًا',
    noMemberships: 'لا توجد عضويات متاحة للعرض.', load: 'جارٍ التحميل...', refresh: 'تحديث',
    grant: 'إضافة استثناء فردي', grants: 'سجل الاستثناءات', active: 'فعّال', expired: 'منتهي', revoked: 'ملغي',
    expiry: 'تاريخ الانتهاء (اختياري)', noExpiry: 'بدون تاريخ انتهاء', saveGrant: 'حفظ الاستثناء',
    revokeGrant: 'إلغاء الاستثناء', noGrants: 'لا توجد استثناءات مسجلة لهذا العضو.',
    reasonRequired: 'اكتب سببًا واضحًا قبل الحفظ.', saved: 'تم الحفظ بنجاح.', failed: 'تعذر تنفيذ العملية.',
    roleReadOnly: 'يمكنك الاطلاع فقط على تخصيصات هذا الدور.', grantReadOnly: 'يمكنك الاطلاع فقط على استثناءات هذا العضو.',
    platform: 'Platform Super Admin', noAccess: 'لا تملك صلاحية عرض سياسات الصلاحيات.',
    current: 'الحالة الحالية', removeConfirm: 'إزالة التخصيص وإعادة الصلاحية إلى الوضع الأساسي؟',
    revokeConfirm: 'إلغاء هذا الاستثناء؟', selectedMember: 'العضو المحدد', activeOnly: 'الاستثناءات الفعّالة والمنتهية والملغاة',
    baselineAllow: 'سماح أساسي', baselineDeny: 'منع أساسي', optional: 'خارج الأساس',
    membershipInactive: 'العضوية غير نشطة', targetRole: 'دور العضو',
  },
  en: {
    title: 'Access Policy Management', subtitle: 'Customize role permissions and manage individual exceptions within your access level.',
    rolePolicy: 'Role Customizations', individual: 'Individual Grants',
    role: 'Role', actions: 'Actions', ADMIN: 'Committee Admin', DEPUTY_ADMIN: 'Deputy Admin', MEMBER: 'Member',
    baseline: 'In role baseline', envelope: 'Within role envelope', customized: 'Current customizations',
    permission: 'Permission', effect: 'Effect', allow: 'Allow (ALLOW)', deny: 'Deny (DENY)',
    reason: 'Reason (required)', save: 'Save customization', remove: 'Remove and restore baseline',
    reset: 'Remove customization', noCustomizations: 'No customizations for this role.', choosePermission: 'Choose permission',
    chooseRole: 'Choose role', member: 'Target member', chooseMember: 'Choose a member',
    noMemberships: 'No memberships available to display.', load: 'Loading...', refresh: 'Refresh',
    grant: 'Add individual exception', grants: 'Exception history', active: 'Active', expired: 'Expired', revoked: 'Revoked',
    expiry: 'Expiry date (optional)', noExpiry: 'No expiry', saveGrant: 'Save exception',
    revokeGrant: 'Revoke exception', noGrants: 'No exceptions recorded for this member.',
    reasonRequired: 'Enter a clear reason before saving.', saved: 'Saved successfully.', failed: 'The operation could not be completed.',
    roleReadOnly: 'You can view this role policy but cannot change it.', grantReadOnly: 'You can view this member grants but cannot change them.',
    platform: 'Platform Super Admin', noAccess: 'You do not have permission to view access policies.',
    current: 'Current state', removeConfirm: 'Remove this customization and restore the role baseline?',
    revokeConfirm: 'Revoke this exception?', selectedMember: 'Selected member', activeOnly: 'Active, expired, and revoked exceptions',
    baselineAllow: 'Baseline allow', baselineDeny: 'Baseline deny', optional: 'Outside baseline',
    membershipInactive: 'Membership is inactive', targetRole: 'Member role',
  },
}

async function apiError(response: Response, fallback: string): Promise<Error> {
  try {
    const data = await response.json() as ApiError
    const detail = Array.isArray(data.detail) ? data.detail.join(' ') : data.detail
    return new Error(detail || fallback)
  } catch { return new Error(fallback) }
}

async function csrfToken(): Promise<string> {
  const response = await fetch('/api/accounts/csrf/', { credentials: 'include' })
  if (!response.ok) throw new Error('CSRF initialization failed')
  const data = await response.json() as { csrfToken: string }
  return data.csrfToken
}

function localDateToIso(value: string): string | null {
  if (!value) return null
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? null : date.toISOString()
}

export default function AccessPolicyManagement({ language, access, members }: {
  language: Language
  access: AccessOption
  members: MemberOption[]
}) {
  const t = labels[language]
  const has = (code: string) => access.permissions.includes(code)
  const canViewRoles = access.is_platform_super_admin || has('iam.roles.view')
  const canViewGrants = access.is_platform_super_admin || has('iam.permissions.view')
  const [roleCode, setRoleCode] = useState('DEPUTY_ADMIN')
  const [policy, setPolicy] = useState<RolePolicy | null>(null)
  const [policyLoading, setPolicyLoading] = useState(false)
  const [permissionCode, setPermissionCode] = useState('')
  const [roleEffect, setRoleEffect] = useState<'ALLOW' | 'DENY'>('ALLOW')
  const [roleReason, setRoleReason] = useState('')
  const [selectedMembershipId, setSelectedMembershipId] = useState('')
  const [grantList, setGrantList] = useState<GrantList | null>(null)
  const [grantEnvelope, setGrantEnvelope] = useState<string[]>([])
  const [grantLoading, setGrantLoading] = useState(false)
  const [grantPermission, setGrantPermission] = useState('')
  const [grantEffect, setGrantEffect] = useState<'ALLOW' | 'DENY'>('ALLOW')
  const [grantReason, setGrantReason] = useState('')
  const [grantExpiry, setGrantExpiry] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  const targetMembers = useMemo(() => members.filter(member => member.membership), [members])
  const selectedMember = targetMembers.find(member => String(member.membership?.membership_id) === selectedMembershipId)
  const selectedRole = selectedMember?.membership?.role ?? ''
  const isPlatform = access.is_platform_super_admin
  const isCommitteeAdmin = access.membership?.status === 'ACTIVE' && access.membership.roles.length === 1 && access.membership.roles[0] === 'ADMIN'
  const canManageRole = isPlatform || (isCommitteeAdmin && roleCode !== 'ADMIN' && has('iam.roles.assign'))
  const canManageGrant = Boolean(selectedMember && (
    isPlatform || (
      isCommitteeAdmin &&
      has('iam.permissions.grant') &&
      selectedMember.user_id !== access.user_id &&
      selectedRole !== 'ADMIN'
    )
  ))
  const canCreateGrant = canManageGrant &&
    selectedMember?.membership?.membership_status === 'ACTIVE' &&
    selectedMember?.account?.account_is_active === true
  const customizationMap = useMemo(() => new Map((policy?.customizations ?? []).map(item => [item.permission_code, item])), [policy])
  const customizablePermissions = useMemo(() => (policy?.envelope ?? []).filter(code => ![
    'iam.access.view_own', 'iam.passwords.change_own', 'members.profile.view_own', 'members.profile.update_own',
  ].includes(code)), [policy])

  const loadPolicy = useCallback(async () => {
    if (!canViewRoles) return
    setPolicyLoading(true)
    setError('')
    try {
      const response = await fetch('/api/iam/roles/' + roleCode + '/permissions/', { credentials: 'include' })
      if (!response.ok) throw await apiError(response, t.failed)
      const data = await response.json() as RolePolicy
      setPolicy(data)
      setPermissionCode(current => current && data.envelope.includes(current) ? current : '')
    } catch (cause) { setError(cause instanceof Error ? cause.message : t.failed) }
    finally { setPolicyLoading(false) }
  }, [canViewRoles, roleCode, t.failed])

  const loadGrants = useCallback(async () => {
    if (!canViewGrants || !selectedMembershipId) { setGrantList(null); return }
    setGrantLoading(true)
    setError('')
    try {
      const response = await fetch('/api/iam/memberships/' + selectedMembershipId + '/permission-grants/', { credentials: 'include' })
      if (!response.ok) throw await apiError(response, t.failed)
      setGrantList(await response.json() as GrantList)
    } catch (cause) { setError(cause instanceof Error ? cause.message : t.failed) }
    finally { setGrantLoading(false) }
  }, [canViewGrants, selectedMembershipId, t.failed])

  useEffect(() => { void loadPolicy() }, [loadPolicy])
  useEffect(() => { void loadGrants() }, [loadGrants])
  useEffect(() => {
    if (!permissionCode || !policy) return
    setRoleEffect(customizationMap.get(permissionCode)?.effect ?? (policy.baseline.includes(permissionCode) ? 'DENY' : 'ALLOW'))
  }, [permissionCode, policy, customizationMap])
  useEffect(() => {
    let active = true
    if (!selectedRole || !canViewRoles) { setGrantEnvelope([]); return }
    fetch('/api/iam/roles/' + selectedRole + '/permissions/', { credentials: 'include' })
      .then(async response => {
        if (!response.ok) throw await apiError(response, t.failed)
        return response.json() as Promise<RolePolicy>
      })
      .then(data => { if (active) setGrantEnvelope(data.envelope) })
      .catch(cause => { if (active) setError(cause instanceof Error ? cause.message : t.failed) })
    return () => { active = false }
  }, [selectedRole, canViewRoles, t.failed])

  const selectedPermission = customizablePermissions.includes(permissionCode) ? permissionCode : ''
  const baselineHasPermission = Boolean(policy?.baseline.includes(selectedPermission))
  const availableGrantPermissions = useMemo(() => {
    if (!selectedMember?.membership?.role) return []
    const roleEnvelope = grantEnvelope
    return [...roleEnvelope, ...(selectedRole === 'ADMIN' ? ['reports.export'] : [])]
      .filter((code, index, all) => all.indexOf(code) === index)
  }, [grantEnvelope, selectedMember, selectedRole])

  const saveRoleCustomization = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (!permissionCode || !roleReason.trim()) { setError(t.reasonRequired); return }
    setBusy(true); setError(''); setNotice('')
    try {
      const token = await csrfToken()
      const response = await fetch('/api/iam/roles/' + roleCode + '/permissions/' + permissionCode + '/', {
        method: 'PUT', credentials: 'include',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': token },
        body: JSON.stringify({ effect: roleEffect, reason: roleReason.trim() }),
      })
      if (!response.ok) throw await apiError(response, t.failed)
      setRoleReason('')
      setNotice(t.saved)
      await loadPolicy()
    } catch (cause) { setError(cause instanceof Error ? cause.message : t.failed) }
    finally { setBusy(false) }
  }

  const removeRoleCustomization = async (code: string) => {
    if (!window.confirm(t.removeConfirm)) return
    setBusy(true); setError(''); setNotice('')
    try {
      const token = await csrfToken()
      const response = await fetch('/api/iam/roles/' + roleCode + '/permissions/' + code + '/', {
        method: 'DELETE', credentials: 'include', headers: { 'X-CSRFToken': token },
      })
      if (!response.ok) throw await apiError(response, t.failed)
      setNotice(t.saved)
      await loadPolicy()
    } catch (cause) { setError(cause instanceof Error ? cause.message : t.failed) }
    finally { setBusy(false) }
  }

  const saveIndividualGrant = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (!selectedMembershipId || !grantPermission || !grantReason.trim()) { setError(t.reasonRequired); return }
    setBusy(true); setError(''); setNotice('')
    try {
      const token = await csrfToken()
      const response = await fetch('/api/iam/memberships/' + selectedMembershipId + '/permission-grants/', {
        method: 'POST', credentials: 'include',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': token },
        body: JSON.stringify({
          permission_code: grantPermission,
          effect: grantEffect,
          reason: grantReason.trim(),
          expires_at: localDateToIso(grantExpiry),
        }),
      })
      if (!response.ok) throw await apiError(response, t.failed)
      setGrantReason(''); setGrantExpiry('')
      setNotice(t.saved)
      await loadGrants()
    } catch (cause) { setError(cause instanceof Error ? cause.message : t.failed) }
    finally { setBusy(false) }
  }

  const revokeGrant = async (grantId: number) => {
    if (!window.confirm(t.revokeConfirm)) return
    setBusy(true); setError(''); setNotice('')
    try {
      const token = await csrfToken()
      const response = await fetch('/api/iam/memberships/' + selectedMembershipId + '/permission-grants/' + grantId + '/', {
        method: 'DELETE', credentials: 'include', headers: { 'X-CSRFToken': token },
      })
      if (!response.ok) throw await apiError(response, t.failed)
      setNotice(t.saved)
      await loadGrants()
    } catch (cause) { setError(cause instanceof Error ? cause.message : t.failed) }
    finally { setBusy(false) }
  }

  const grantState = (grant: Grant) => {
    if (grant.revoked_at) return t.revoked
    if (grant.expires_at && new Date(grant.expires_at).getTime() <= Date.now()) return t.expired
    return t.active
  }

  if (!canViewRoles && !canViewGrants) return null

  return (
    <section className="mm-policy">
      <div className="mm-policy-heading">
        <div><p className="eyebrow">TR HUB · IAM</p><h3>{t.title}</h3><p>{t.subtitle}</p></div>
      </div>
      {error && <p className="mm-error" role="alert">{error}</p>}
      {notice && <p className="mm-policy-notice" role="status">{notice}</p>}

      {canViewRoles && <section className="mm-policy-panel">
        <div className="mm-policy-panel-heading"><h4>{t.rolePolicy}</h4><select aria-label={t.chooseRole} value={roleCode} onChange={event => setRoleCode(event.target.value)}>
          {['ADMIN', 'DEPUTY_ADMIN', 'MEMBER'].map(code => <option key={code} value={code}>{t[code as keyof typeof t]}</option>)}
        </select></div>
        {policyLoading ? <p className="mm-loading">{t.load}</p> : policy && <>
          <div className="mm-policy-meta"><span>{t.baseline}: {policy.baseline.length}</span><span>{t.envelope}: {policy.envelope.length}</span></div>
          {!canManageRole && <p className="mm-policy-hint">{t.roleReadOnly}</p>}
          {canManageRole && <form className="mm-policy-form" onSubmit={saveRoleCustomization}>
            <label>{t.permission}<select value={permissionCode} onChange={event => {
              const code = event.target.value
              setPermissionCode(code)
              setRoleEffect(customizationMap.get(code)?.effect ?? (policy.baseline.includes(code) ? 'DENY' : 'ALLOW'))
            }} required>
              <option value="">{t.choosePermission}</option>
              {customizablePermissions.map(code => <option key={code} value={code}>{code} · {policy.baseline.includes(code) ? t.baselineAllow : t.optional}</option>)}
            </select></label>
            <label>{t.effect}<select value={roleEffect} onChange={event => setRoleEffect(event.target.value as 'ALLOW' | 'DENY')}>
              <option value="ALLOW">{t.allow}</option><option value="DENY" disabled={!baselineHasPermission}>{t.deny}</option>
            </select></label>
            <label>{t.reason}<textarea value={roleReason} onChange={event => setRoleReason(event.target.value)} rows={2} required /></label>
            <button className="mm-primary" type="submit" disabled={busy || !permissionCode || !roleReason.trim()}>{t.save}</button>
          </form>}
          <h5>{t.customized}</h5>
          {policy.customizations.length === 0 ? <p className="mm-empty">{t.noCustomizations}</p> : <div className="mm-policy-table-wrap"><table className="mm-table mm-policy-table">
            <thead><tr><th>{t.permission}</th><th>{t.effect}</th><th>{t.reason}</th><th>{t.current}</th><th>{t.actions}</th></tr></thead>
            <tbody>{policy.customizations.map(item => <tr key={item.permission_code}>
              <td><code>{item.permission_code}</code></td><td><span className={'mm-effect ' + item.effect.toLowerCase()}>{item.effect}</span></td>
              <td>{item.reason}</td><td>{policy.baseline.includes(item.permission_code) ? t.baselineAllow : t.optional}</td>
              <td>{canManageRole && <button type="button" className="mm-secondary" onClick={() => void removeRoleCustomization(item.permission_code)} disabled={busy}>{t.reset}</button>}</td>
            </tr>)}</tbody>
          </table></div>}
        </>}
      </section>}

      {canViewGrants && <section className="mm-policy-panel">
        <div className="mm-policy-panel-heading"><h4>{t.individual}</h4><label>{t.member}<select value={selectedMembershipId} onChange={event => { setSelectedMembershipId(event.target.value); setGrantPermission('') }}>
          <option value="">{t.chooseMember}</option>
          {targetMembers.map(member => <option key={member.membership!.membership_id} value={member.membership!.membership_id}>
            {member.account?.username ?? ('User #' + member.user_id)} · {member.membership!.role ?? '—'}
          </option>)}
        </select></label></div>
        {!selectedMembershipId ? <p className="mm-empty">{targetMembers.length ? t.chooseMember : t.noMemberships}</p> : <>
          <div className="mm-policy-meta"><span>{t.targetRole}: {selectedRole || '—'}</span><span>{selectedMember?.membership?.membership_status === 'ACTIVE' ? t.active : t.membershipInactive}</span></div>
          {!canManageGrant && <p className="mm-policy-hint">{t.grantReadOnly}</p>}
          {canCreateGrant && <form className="mm-policy-form" onSubmit={saveIndividualGrant}>
            <label>{t.permission}<select value={grantPermission} onChange={event => setGrantPermission(event.target.value)} required>
              <option value="">{t.choosePermission}</option>
              {availableGrantPermissions.map(code => <option key={code} value={code}>{code}</option>)}
            </select></label>
            <label>{t.effect}<select value={grantEffect} onChange={event => setGrantEffect(event.target.value as 'ALLOW' | 'DENY')}>
              <option value="ALLOW">{t.allow}</option><option value="DENY">{t.deny}</option>
            </select></label>
            <label>{t.reason}<textarea value={grantReason} onChange={event => setGrantReason(event.target.value)} rows={2} required /></label>
            <label>{t.expiry}<input type="datetime-local" value={grantExpiry} onChange={event => setGrantExpiry(event.target.value)} /></label>
            <button className="mm-primary" type="submit" disabled={busy || !grantPermission || !grantReason.trim()}>{t.saveGrant}</button>
          </form>}
          {grantLoading ? <p className="mm-loading">{t.load}</p> : grantList && <>
            <h5>{t.grants}</h5>
            {grantList.grants.length === 0 ? <p className="mm-empty">{t.noGrants}</p> : <div className="mm-policy-table-wrap"><table className="mm-table mm-policy-table">
              <thead><tr><th>{t.permission}</th><th>{t.effect}</th><th>{t.reason}</th><th>{t.expiry}</th><th>{t.current}</th><th>{t.actions}</th></tr></thead>
              <tbody>{grantList.grants.map(grant => <tr key={grant.id}>
                <td><code>{grant.permission_code}</code></td><td><span className={'mm-effect ' + grant.effect.toLowerCase()}>{grant.effect}</span></td>
                <td>{grant.reason}</td><td>{grant.expires_at ? new Date(grant.expires_at).toLocaleString(language === 'ar' ? 'ar-EG' : 'en-GB') : t.noExpiry}</td>
                <td>{grantState(grant)}</td><td>{canManageGrant && !grant.revoked_at && grantState(grant) === t.active && <button type="button" className="mm-secondary" onClick={() => void revokeGrant(grant.id)} disabled={busy}>{t.revokeGrant}</button>}</td>
              </tr>)}</tbody>
            </table></div>}
          </>}
        </>}
      </section>}
    </section>
  )
}
