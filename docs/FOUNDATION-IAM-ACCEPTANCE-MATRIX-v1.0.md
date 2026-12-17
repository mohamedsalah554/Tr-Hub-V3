# Foundation & IAM Acceptance Matrix v1.0

**Status:** Assessment baseline — not an acceptance sign-off  
**Baseline branch:** `main`  
**Baseline commit:** `f67f5a63305b2b0160c435a45df76a5854d3773d`  
**Scope:** Current Foundation, Accounts, IAM, and Audit Log implementation in TR Hub V3.

This document records what is present in the repository, what is covered by existing tests, and what remains before Foundation & IAM can be accepted. It does not authorize production changes, database changes, or a change to approved authorization semantics.

## 1. Evidence reviewed

The assessment inspected the current `main` versions of:

- `backend/apps/iam/catalog.py`, `policy.py`, `authorization.py`, `api_permissions.py`, `views.py`, `policy_views.py`, `access_views.py`, `bootstrap_views.py`, `models.py`, and `urls.py`.
- IAM tests: policy, catalog, legacy permission facade, models, current access, member-account API, bootstrap API/command, leadership positions, and last-admin concurrency.
- Accounts: models, views, security, middleware, URLs, authentication tests, and password lifecycle tests.
- Foundation: settings, status endpoint, and tests.
- Audit Log: models, views, services, and API tests.
- Frontend application shell, login/bootstrap flows, theme provider, and frontend package scripts.

CI evidence at this baseline: post-merge Main workflow run [#50031589071](https://github.com/mohamedsalah554/Tr-Hub-V3/actions/runs/50031589071), after PR #34, completed successfully for Backend and Frontend. Backend checks include Django checks, migration consistency, and backend tests; Frontend verifies the TypeScript/Vite production build. The frontend package scripts do not define a dedicated frontend test command.

## 2. Acceptance status summary

| Area | Current status | Acceptance decision |
|---|---|---|
| Permission catalog and pure policy resolution | Implemented; substantial unit/parity coverage exists | Partial pass; add missing edge-case tests |
| Platform Super Admin separation | Implemented and API-tested | Pass for current behavior |
| Committee account creation/bootstrap | Implemented and API-tested | Pass for current behavior |
| Account activate/deactivate/reset/revoke actions | Implemented; meaningful API/security tests exist | Partial pass; complete action/permission matrix |
| Role assignment and revocation management | `POST /api/iam/accounts/{id}/change-role/` replaces the active role, revokes prior individual grants, and audits the transition; Members Management UI exposes role change | Backend/API and current UI implemented; full role-by-role acceptance remains |
| Role customization management | GET/PUT/DELETE role-permission APIs enforce envelopes and manager boundaries; changes are audited | Backend/API and dedicated management UI implemented (PR #38); final review adds explicit GET authorization coverage |
| Individual permission grant/revoke management | GET/POST/DELETE membership-grant APIs enforce scope, reason, envelope, expiry validation, and audit events | Backend/API and dedicated management UI implemented (PR #38); final review covers inactive-membership history and revocation |
| Permission catalog read APIs | Role customization GET exposes baseline, envelope, and current customizations; membership grant GET exposes that member's grants; no standalone full permission-catalog endpoint exists | Sufficient for the approved role-customization and grant-management UI; no separate full-catalog endpoint is currently required |
| Membership end details | Structured end fields, reason validation, API/UI capture, audit metadata, and migration are merged in PR #34 | Implemented in source and covered by CI; production migration status is unverified and not authorized |
| Foundation configuration | Environment/settings and public status endpoint exist; no protected settings management API found | Partial |
| Audit Log | Append-only model, scoped read API, and tests exist | Partial pass; expand invariants and access matrix |
| Frontend shell, localization, themes | Login/bootstrap and light/dark provider exist | Partial; needs screen-level responsive/RTL/LTR acceptance |
| Full cross-module permission enforcement | Business modules are not yet implemented in the backend app tree | Not testable yet |

## 3. Current API surface and permission mapping

| Endpoint | Current behavior / permission | Existing evidence | Gap / acceptance check |
|---|---|---|---|
| `GET /api/iam/access/me/` | Authenticated user receives own effective access context resolved server-side, including hybrid role customizations and individual grants | `test_current_access_api.py`, `test_policy.py` | Expand end-to-end cases for inactive account/membership and all permission sources |
| `GET /api/iam/accounts/` | `iam.accounts.view` | `test_member_account_api.py` | Verify all role combinations and inactive memberships |
| `POST /api/iam/accounts/` | `iam.accounts.create` plus `iam.positions.assign`; role derives from position | `test_member_account_api.py` | Add a complete matrix for Admin, Deputy, Member, Super Admin and all position codes |
| `GET /api/iam/positions/` | `iam.positions.view` | `test_member_account_api.py` | Read-only list access is separate from `iam.positions.assign`; Deputy can view but cannot create accounts or assign positions. |
| `POST /api/iam/accounts/{id}/activate/` | `iam.accounts.activate` | Account API / leadership tests | Add explicit role-by-role API cases, seat collision, and audit failure rollback |
| `POST /api/iam/accounts/{id}/deactivate/` | `iam.accounts.deactivate`; requires `end_reason`, accepts optional decision/approver/authority/notes | Account API tests | Validate reason catalog, require notes for OTHER, persist actor/time, and audit all end details atomically |
| `POST /api/iam/accounts/{id}/reset-password/` | `iam.passwords.reset` | Account API and password lifecycle tests | Add unauthorized role matrix, target inactive account, and audit failure rollback |
| `POST /api/iam/accounts/{id}/revoke-sessions/` | `iam.sessions.revoke_all` | Account API and password lifecycle tests | Add role matrix and verify all active sessions are rejected |
| `POST /api/iam/accounts/{id}/change-role/` | `iam.roles.assign`; replaces the active role, revokes active individual grants, and audits atomically | `test_member_account_api.py` | Complete role/position matrix and UI acceptance |
| `GET/PUT/DELETE /api/iam/roles/{role}/permissions/` | `iam.roles.view` for read; controlled manager checks for write/delete | `test_policy_management_api.py` | UI merged in PR #38; final review adds explicit Admin/Deputy/Platform Super Admin read and Member-denial tests |
| `GET/POST /api/iam/memberships/{id}/permission-grants/` and `DELETE .../{grant_id}/` | `iam.permissions.view` for read; `iam.permissions.grant` plus target restrictions for write/delete | `test_policy_management_api.py` | UI merged in PR #38; final review adds inactive-membership history-read and existing-grant revoke tests |
| `POST /api/iam/committee-admin/bootstrap/` | Platform Super Admin only | `test_bootstrap_api.py`, command tests | Verify bootstrap one-time behavior under concurrent requests |
| `GET /api/auditlog/events/` | Full audit or limited operational events based on effective permissions | `auditlog/test_api.py` | Existing access/filter/pagination and append-only tests retained; final review adds explicit queryset `bulk_update` immutability coverage |
| `GET /api/foundation/status/` | Public, non-sensitive application metadata | `foundation/tests.py` | Confirm intended public exposure; add response schema regression test |
| `POST /api/accounts/login/`, `/change-password/`, `/logout/`; `GET /me/` | Session authentication and self-service security flow | Accounts authentication/password tests | Add CSRF, throttling, inactive-account, session fixation, and logout revocation assertions |

## 4. IAM permission coverage register

Status meanings:
- **Policy-tested:** current resolver/facade tests exercise the decision, but this does not prove a protected business API exists.
- **API-enforced:** a current API endpoint invokes the permission.
- **No API yet:** catalog/policy code exists, but no matching protected application endpoint was found in the reviewed route tree.
- **Decision needed:** semantics or source-of-truth needs an explicit product decision.

| Permission code / group | Current evidence | Acceptance status |
|---|---|---|
| `iam.accounts.view` | Account list API and role-denial tests | API-enforced |
| `iam.accounts.create` | Account creation API, position-derived role, atomic audit | API-enforced |
| `iam.accounts.update` | Catalog entry only; no account-update route | No API yet |
| `iam.accounts.activate` | Account action route | API-enforced; expand matrix |
| `iam.accounts.deactivate` | Account action route; last-admin protection | API-enforced; expand matrix |
| `iam.memberships.view` | Catalog entry; account list includes membership data | No dedicated membership API |
| `iam.memberships.manage` | Catalog entry only | No API yet; lifecycle decision needed |
| `iam.positions.view` | Positions list endpoint; read-only access | API-enforced; separate from assignment |
| `iam.positions.assign` | Account creation and organizational-position assignment | API-enforced; write authority only |
| `iam.roles.view` | Role customization GET endpoint returns baseline, envelope, and saved customizations | API-enforced |
| `iam.roles.assign` | Role-change endpoint and role customization write/delete APIs enforce this authority with target-role restrictions | API-enforced; complete role matrix remains |
| `iam.permissions.view` | Membership grant GET endpoint | API-enforced |
| `iam.permissions.grant` | Membership grant create/replace/revoke endpoints enforce target restrictions and audit changes | API-enforced; UI remains open |
| `iam.sessions.revoke_all` | Account action route and security tests | API-enforced |
| `iam.passwords.reset` | Account action route and lifecycle tests | API-enforced |
| `iam.access.view_own` | Current access route requires authentication and returns only own context | API exists; align explicit permission semantics |
| `iam.passwords.change_own` | Self-service change-password route | API exists; permission is enforced by authenticated self-service flow, not `HasIAMPermission` |
| `foundation.settings.view/manage` | Catalog and policy only | No settings API yet |
| `foundation.references.view/manage` | Catalog and policy only | No reference-data API yet |
| `foundation.security.manage` | Hard restricted from committee Admin baseline; platform-only resolver path | Policy-tested; no settings API yet |
| `auditlog.records.view` | Full audit API and Super Admin test | API-enforced |
| `auditlog.operational_events.view` | Deputy-scoped audit API | API-enforced |
| `auditlog.configuration.manage` | Catalog and policy restriction | No configuration API yet |
| `reports.export` | Explicit Admin grant requirement and Super Admin override tested in policy | Policy-tested; no report-export endpoint yet |
| Members, Planning, Training, Surveys, Trainers, Evaluation permissions | Present in catalog and role policy; corresponding backend business apps/routes not present in reviewed app tree | Policy-tested only; defer API acceptance until modules exist |

## 5. Required IAM test matrix

The following cases should be added or explicitly confirmed before IAM acceptance. Tests must exercise the real API wherever an endpoint exists, not only the pure resolver.

### 5.1 Principal and role matrix

| Principal | Read accounts | Create member | Create Admin position | Reset/revoke other account | Manage roles/grants | Full audit |
|---|---:|---:|---:|---:|---:|---:|
| Anonymous | Deny | Deny | Deny | Deny | Deny | Deny |
| Platform Super Admin | Allow | Allow | Allow, subject to seat limits | Allow, subject to last-Admin invariant | Full platform/committee authority when endpoints exist | Allow |
| Committee Admin | Allow | Allow | Deny | Allow non-Admin targets | Role customization: DEPUTY_ADMIN/MEMBER only; individual grants for non-ADMIN targets except self | Allow |
| Deputy Admin | Allow | Deny | Deny | Deny | Deny | Deny; operational audit only |
| Member | Deny | Deny | Deny | Deny | Deny | Deny |

The matrix describes the approved role model and the current implementation intent. Any unimplemented cell is a required test/API item, not a claim that the endpoint currently exists.

### 5.2 Policy-engine cases

- Unauthenticated and inactive principals resolve to no permissions.
- Missing, SUSPENDED, or INACTIVE membership does not retain committee operational access; only ACTIVE membership may authorize committee access.
- Keep one CommitteeMembership row per account; deactivation marks it INACTIVE and activation reactivates that same row.
- Reactivation clears current end fields; the immutable deactivation Audit Log event retains the prior end details.
- Do not add PENDING, multiple historical memberships, a new rejoin flow, or a separate suspension-history workflow under the clarified decision.
- Preserve existing leadership-seat collision protections.
- Exactly one active role exists per membership; role changes replace the previous role and are audited.
- Apply role customizations (ALLOW/DENY) within the role envelope; mandatory permissions and hard restrictions are absolute.
- Individual grants take precedence over role customizations in either direction, within the role envelope and subject to absolute guardrails.
- Expired and revoked grants are ignored.
- Unknown roles, unknown permission codes, invalid grant effects, and never-grantable permissions fail closed.
- Member-specific ALLOW cannot escalate beyond the role envelope or bypass mandatory/hard restrictions.
- Committee Admin cannot manage its own individual grants or individual grants for an ADMIN membership; Platform Super Admin only may manage grants for ADMIN memberships.
- `reports.export` requires explicit grant for committee Admin; DENY overrides it; Deputy and Member cannot obtain it.
- Platform Super Admin is resolved independently of committee membership and receives the catalog except immutable/never-grantable operations.
- Record/object ownership, assignment, audience, and confidentiality checks remain additional mandatory gates; permission presence alone is insufficient.

### 5.3 Account lifecycle and transaction cases

- Create account + membership + position-derived role + audit event are atomic.
- Temporary password is returned once, never included in list/detail responses or audit metadata, and forces first-login change.
- Duplicate username, invalid position, arbitrary role injection, and Super Admin flag injection are rejected.
- Deactivation requires a supported end reason; OTHER requires explanatory notes.
- Deactivation stores optional decision number, approving user, approving authority/person description, notes, actor, and timestamp on the membership and in Audit Log metadata.
- Reactivation reuses the same membership row and clears current end fields; the immutable Audit Log event retains the prior end details.
- Last active Admin cannot be deactivated; concurrent deactivation requests cannot remove all Admins.
- Admin cannot manage another Admin; Platform Super Admin can manage Admin targets subject to the last-Admin guard.
- Password reset and revoke-all-sessions invalidate previous sessions.
- Audit persistence failure rolls back the corresponding security mutation.
- Deactivated accounts cannot authenticate or use existing sessions.

### 5.4 Audit Log cases

- Anonymous and Member are denied.
- Deputy sees only approved operational prefixes and no authentication/account/IAM security events.
- Admin and Platform Super Admin see full events and security telemetry.
- Operational readers do not receive IP address, user agent, or request ID.
- Pagination is bounded; malformed values return controlled 400 responses.
- Event rows cannot be updated or deleted through model instance, queryset, `bulk_update`, or raw SQL database-trigger paths.
- Sensitive credentials and temporary passwords never enter event metadata.

## 6. Foundation acceptance matrix

| Capability | Current evidence | Required acceptance |
|---|---|---|
| Runtime configuration | Django settings, required production secret, DB URL/local configuration | Validate missing secrets, invalid config, and safe production defaults |
| Locale/timezone | Arabic default, English available, Africa/Cairo timezone | Verify language switching and date/number formatting in rendered screens |
| Public status | `/api/foundation/status/` returns non-sensitive metadata | Confirm no secrets, environment details, or private configuration leak |
| Protected settings | Permission catalog only; no management route found | Implement later with explicit read/manage authorization and audit trail |
| Reference data | Permission catalog only; no reference-data route found | Implement later with CRUD validation and authorization |
| Security settings | Platform-only permission exists; no settings route found | Keep separate from Committee Admin; test Platform Super Admin only |
| Shared application shell | Initial app/login/bootstrap UI exists | Complete authenticated navigation, loading, empty, error, and forbidden states |
| Localization direction | Arabic/English configuration exists | Verify full RTL and LTR layout, controls, tables, dialogs, and validation messages |
| Theme | Light/dark ThemeProvider exists | Verify persistence, system fallback, contrast, and all component states |
| Responsive behavior | Build succeeds; no dedicated frontend test script | Test mobile and desktop breakpoints and keyboard/accessibility basics |
| Frontend automated tests | Build only in current package scripts | Add a test strategy and automated coverage before UI acceptance |

## 7. Approved policy and remaining implementation gates

1. **Membership end details — implemented in PR #34:** the existing one-to-one membership and activate/deactivate behavior remain; structured end fields, validation, API/UI capture, audit metadata, and migration are merged. Production migration state remains unverified.
2. **Hybrid role-permission model — implemented in PR #32:** the resolver applies code-defined baselines/envelopes and database-backed role customizations, with membership grants and approved precedence. APIs and backend tests are merged.
3. **Position list authorization — implemented:** `GET /api/iam/positions/` requires `iam.positions.view`; account creation and position assignment continue to require `iam.positions.assign`. Deputy Admin has read-only visibility; Member does not.
4. **IAM frontend — implemented:** dedicated role-customization and individual-grant management screens are merged in PR #38 and use the existing server-authoritative APIs. Production build is verified in CI; a separate React component-test framework is not currently configured.
5. **IAM final review — backend coverage expanded:** explicit role-customization read authorization, inactive-membership grant history/revocation, and audit `bulk_update` immutability tests are included in this review. The remaining responsive/RTL/LTR/theme/accessibility UI checks and Foundation settings APIs remain separate Foundation/UI acceptance work; they are not represented as completed by this IAM review.

## 8. Recommended implementation order

1. Position-list read-versus-assign behavior is implemented and covered; preserve the separate `iam.positions.view` and `iam.positions.assign` permissions.
2. Continue account-action role/rollback/session test expansion as part of the account-lifecycle acceptance work; this IAM review adds the identified hybrid-policy read and inactive-history cases.
3. Role-customization and individual-grant management UI is implemented in PR #38; retain backend authorization as the authority.
4. Complete Foundation settings/reference/security APIs only after their product scope is approved.
5. Add a frontend test strategy and complete RTL/LTR, theme, responsive, keyboard, and accessibility acceptance.
6. Run full CI for this review branch and record the IAM implementation/test status separately from the still-open Foundation and cross-module acceptance items.

## 9. Scope and safety boundary

This matrix is an acceptance reference. PR #32 (hybrid resolver and APIs), PR #33 (role transitions), and PR #34 (structured membership end details) are merged. CI success and migration-consistency checks do not prove production migrations have been applied. Production migration, deployment, seed, SQL, and RLS operations remain separately gated.

## Approved hybrid IAM policy — consolidated decision 2026-12-17

This section records the project owner's completed policy decisions. It supersedes earlier statements in this document that these details remain open.

### Role model and customization
- Each committee membership has exactly one active committee role at a time: `ADMIN`, `DEPUTY_ADMIN`, or `MEMBER`. A role change replaces the previous role and is audited; roles are never combined by union.
- `ROLE_BASELINES` is the immutable code-defined default and security guardrail. A separate code-defined Permission Envelope defines the maximum customizable permissions for each role.
- `RolePermission` stores one active `ALLOW` or `DENY` customization per role/permission pair. `ALLOW` adds an optional permission within the role envelope, including one not present in the baseline. `DENY` disables an optional baseline permission. Removing a customization restores the original baseline behavior.
- Mandatory permissions for every active committee role are: `iam.access.view_own`, `iam.passwords.change_own`, `members.profile.view_own`, and `members.profile.update_own`. They cannot be denied by role or individual customization.
- Role envelopes are code-defined: ADMIN includes committee administration except platform-security and structural prohibitions; DEPUTY_ADMIN includes defined operational/management capabilities but excludes security administration and role/permission control; MEMBER is limited to member-level operational and self-service capabilities. No customization may exceed its envelope or bypass a hard restriction.
- One active customization exists per role/permission. A change replaces the prior effect; history is retained in Audit Log. A deleted customization restores baseline behavior and does not erase audit history.

### Authority to manage customizations and individual grants
- Platform Super Admin manages customizations for all three committee roles and individual grants for any membership, subject to hard restrictions.
- Committee Admin manages role customizations for `DEPUTY_ADMIN` and `MEMBER` only. Customization of `ADMIN` is reserved to Platform Super Admin.
- Committee Admin may grant/revoke individual permissions for other members, but cannot manage its own individual grants and cannot grant/revoke individual permissions for a member whose role is `ADMIN`. Those ADMIN-member grants are reserved to Platform Super Admin.
- Deputy Admin and Member cannot manage role customizations or individual grants.
- Individual grants require a mandatory reason and are audited when created, changed, or revoked. The API accepts optional timezone-aware `expires_at`; expired grants are ignored by authorization. No separate scheduled expiry workflow or expiry-specific audit event is included in the current scope. Only one active individual effect (`ALLOW` or `DENY`) may exist per membership/permission pair; a new effect replaces the previous one.
- Role customizations and individual grants take effect immediately for new authorization decisions after successful validation and save. No second approval is required. Permission evaluation is server-side; frontend state is never authoritative.
- Role customizations do not expire automatically. A quarterly review reminder, review workflow, and review-outcome audit process are not part of the currently approved scope.

### Effective-permission precedence
1. Authentication, account status, active membership, and other access prerequisites must pass.
2. Mandatory permissions and hard/structural restrictions are absolute guardrails and cannot be overridden.
3. Resolve the single role's `ROLE_BASELINES` and apply its `RolePermission` customization (`ALLOW` adds within envelope; `DENY` removes optional baseline access).
4. Apply the membership's individual grant, which takes precedence over role customization in either direction: individual `ALLOW` may override a role `DENY` only when the permission is inside the role envelope and is not mandatory-prohibited; individual `DENY` blocks role-derived access.
5. Apply record ownership, assignment, audience, confidentiality, and resource-scope checks.
- No ALLOW at any layer bypasses mandatory restrictions, hard restrictions, inactive status, or object-level authorization.
- Platform Super Admin remains a separate platform identity, not a committee role or membership, and retains its approved authority subject to structural prohibitions.

### Implementation boundary
These authorization semantics are implemented in merged Backend code: the server-side resolver applies `ROLE_BASELINES`, code-defined role envelopes, `RolePermission`, and membership-specific grants. Role-customization, individual-grant, and role-transition APIs are present with audit integration. Migrations are merged in repository history; production migration state is not verified or authorized by this document.
