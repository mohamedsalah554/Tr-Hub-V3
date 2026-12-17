# Foundation & IAM Acceptance Matrix v1.0

**Status:** Assessment baseline — not an acceptance sign-off  
**Baseline branch:** `main`  
**Baseline commit:** `f7fa20c5b67761a8d24c6e9301b5e69d54fe8969`  
**Scope:** Current Foundation, Accounts, IAM, and Audit Log implementation in TR Hub V3.

This document records what is present in the repository, what is covered by existing tests, and what remains before Foundation & IAM can be accepted. It does not authorize production changes, database changes, or a change to approved authorization semantics.

## 1. Evidence reviewed

The assessment inspected the current `main` versions of:

- `backend/apps/iam/catalog.py`, `policy.py`, `authorization.py`, `api_permissions.py`, `views.py`, `access_views.py`, `bootstrap_views.py`, `models.py`, and `urls.py`.
- IAM tests: policy, catalog, legacy permission facade, models, current access, member-account API, bootstrap API/command, leadership positions, and last-admin concurrency.
- Accounts: models, views, security, middleware, URLs, authentication tests, and password lifecycle tests.
- Foundation: settings, status endpoint, and tests.
- Audit Log: models, views, services, and API tests.
- Frontend application shell, login/bootstrap flows, theme provider, and frontend package scripts.

CI evidence at this baseline: Main workflow run [#49998804343](https://github.com/mohamedsalah554/Tr-Hub-V3/actions/runs/49998804343) completed successfully for Backend and Frontend. The frontend workflow currently verifies a TypeScript/Vite production build; the package scripts do not define a dedicated frontend test command.

## 2. Acceptance status summary

| Area | Current status | Acceptance decision |
|---|---|---|
| Permission catalog and pure policy resolution | Implemented; substantial unit/parity coverage exists | Partial pass; add missing edge-case tests |
| Platform Super Admin separation | Implemented and API-tested | Pass for current behavior |
| Committee account creation/bootstrap | Implemented and API-tested | Pass for current behavior |
| Account activate/deactivate/reset/revoke actions | Implemented; meaningful API/security tests exist | Partial pass; complete action/permission matrix |
| Role assignment and revocation management | Data model exists; no dedicated management API route found | Not implemented for UI/API acceptance |
| Individual permission grant/revoke management | Data model and resolver support exist; no dedicated management API route found | Not implemented for UI/API acceptance |
| Role/permission catalog read APIs | No dedicated IAM route found | Not implemented |
| Membership lifecycle management | Current model has only ACTIVE/INACTIVE/SUSPENDED and one-to-one membership; approved target includes PENDING, historical memberships, suspension history, rejoining, session revocation, and audited task reassignment | Product decision approved; implementation and API acceptance pending |
| Foundation configuration | Environment/settings and public status endpoint exist; no protected settings management API found | Partial |
| Audit Log | Append-only model, scoped read API, and tests exist | Partial pass; expand invariants and access matrix |
| Frontend shell, localization, themes | Login/bootstrap and light/dark provider exist | Partial; needs screen-level responsive/RTL/LTR acceptance |
| Full cross-module permission enforcement | Business modules are not yet implemented in the backend app tree | Not testable yet |

## 3. Current API surface and permission mapping

| Endpoint | Current behavior / permission | Existing evidence | Gap / acceptance check |
|---|---|---|---|
| `GET /api/iam/access/me/` | Authenticated user receives own effective access context | `test_current_access_api.py` | Test anonymous, inactive account, inactive membership, Super Admin, and no-membership cases |
| `GET /api/iam/accounts/` | `iam.accounts.view` | `test_member_account_api.py` | Verify all role combinations and inactive memberships |
| `POST /api/iam/accounts/` | `iam.accounts.create` plus `iam.positions.assign`; role derives from position | `test_member_account_api.py` | Add a complete matrix for Admin, Deputy, Member, Super Admin and all position codes |
| `GET /api/iam/positions/` | Currently requires `iam.positions.assign` | `test_member_account_api.py` | **Permission semantics mismatch to resolve:** read/list operation is gated by an assignment permission; decide whether a distinct view permission is needed |
| `POST /api/iam/accounts/{id}/activate/` | `iam.accounts.activate` | Account API / leadership tests | Add explicit role-by-role API cases, seat collision, and audit failure rollback |
| `POST /api/iam/accounts/{id}/deactivate/` | `iam.accounts.deactivate` | Account API / last-admin concurrency tests | Add explicit Deputy/Member denials, leadership-seat release, and full rollback assertions |
| `POST /api/iam/accounts/{id}/reset-password/` | `iam.passwords.reset` | Account API and password lifecycle tests | Add unauthorized role matrix, target inactive account, and audit failure rollback |
| `POST /api/iam/accounts/{id}/revoke-sessions/` | `iam.sessions.revoke_all` | Account API and password lifecycle tests | Add role matrix and verify all active sessions are rejected |
| `POST /api/iam/committee-admin/bootstrap/` | Platform Super Admin only | `test_bootstrap_api.py`, command tests | Verify bootstrap one-time behavior under concurrent requests |
| `GET /api/auditlog/events/` | Full audit or limited operational events based on effective permissions | `auditlog/test_api.py` | Expand filters, malformed pagination, inactive principals, and immutable-write tests |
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
| `iam.positions.assign` | Used by account creation and positions list | API-enforced; list/read semantics need review |
| `iam.roles.view` | Policy/catalog tests; no role catalog route | No API yet |
| `iam.roles.assign` | Policy tests and role model; no assignment-management route | No API yet |
| `iam.permissions.view` | Policy/catalog tests; no permission catalog route | No API yet |
| `iam.permissions.grant` | Resolver/model support; no grant-management route | No API yet |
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
| Committee Admin | Allow | Allow | Deny | Allow non-Admin targets | Allow when management APIs are implemented | Allow |
| Deputy Admin | Allow | Deny | Deny | Deny | Deny | Deny; operational audit only |
| Member | Deny | Deny | Deny | Deny | Deny | Deny |

The matrix describes the approved role model and the current implementation intent. Any unimplemented cell is a required test/API item, not a claim that the endpoint currently exists.

### 5.2 Policy-engine cases

- Unauthenticated and inactive principals resolve to no permissions.
- Missing, PENDING, SUSPENDED, or INACTIVE membership does not retain committee operational access; only ACTIVE membership may authorize committee access.
- An account may have multiple historical memberships but no more than one current membership.
- INACTIVE membership is terminal; rejoining creates a new membership for the same account with no inherited position, roles, or grants.
- SUSPENDED → ACTIVE resumes the same membership and restores prior position/roles/grants unless changed by an authorized action during suspension.
- A leadership seat occupied by another person is never reclaimed automatically.
- Multiple roles combine by union; adding MEMBER must not cancel ADMIN.
- Explicit DENY overrides role baseline and explicit ALLOW.
- Expired and revoked grants are ignored.
- Unknown roles, unknown permission codes, invalid grant effects, and never-grantable permissions fail closed.
- Member-specific ALLOW cannot escalate privileged permissions.
- `reports.export` requires explicit grant for committee Admin; DENY overrides it; Deputy and Member cannot obtain it.
- Platform Super Admin is resolved independently of committee membership and receives the catalog except immutable/never-grantable operations.
- Record/object ownership, assignment, audience, and confidentiality checks remain additional mandatory gates; permission presence alone is insufficient.

### 5.3 Account lifecycle and transaction cases

- Create account + membership + position-derived role + audit event are atomic.
- Temporary password is returned once, never included in list/detail responses or audit metadata, and forces first-login change.
- Duplicate username, invalid position, arbitrary role injection, and Super Admin flag injection are rejected.
- Activate/deactivate update account, membership status, ended timestamp, leadership seat, session version, and audit event consistently.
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
- Event rows cannot be updated or deleted through model instance, queryset, or bulk operations.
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

## 7. Decisions and policy gates before final acceptance

The following policy and implementation gates must remain explicit; do not silently decide them during implementation:

1. **Membership lifecycle — approved 2026-12-17:** implementation must follow the approved state/transition matrix (PENDING → ACTIVE/INACTIVE, ACTIVE → SUSPENDED/INACTIVE, SUSPENDED → ACTIVE/INACTIVE), preserve historical memberships and repeated suspension cycles, create a new membership on rejoining after INACTIVE, revoke sessions for SUSPENDED/INACTIVE, and avoid automatic inheritance of position/roles/grants on rejoining. The implementation remains pending.
2. **Hybrid role-permission model — approved 2026-12-17:** `ROLE_BASELINES` remains the immutable code-defined security baseline and per-role guardrail; `RolePermission` is the approved database-backed mechanism for controlled customization within that guardrail. The current resolver still uses `ROLE_BASELINES` only; the hybrid behavior is not implemented. Before implementation, define the exact per-role customizable permission envelope, mandatory/non-removable permissions, add/remove semantics, authorized managers, audit requirements, and activation/session-refresh behavior. Database customization must never bypass hard-coded restrictions, grant outside the role envelope, or alter Platform Super Admin authority.
3. **Position list authorization:** decide whether viewing active positions should use a read permission separate from `iam.positions.assign`.
4. **Permission grant policy:** define which committee roles may grant/revoke individual member permissions, the approval/audit requirements, and whether a grant may be time-bounded. Existing resolver restrictions remain unchanged until the policy is approved.

## 8. Recommended implementation order

1. Close the permission-to-endpoint mapping gaps for the existing IAM APIs, beginning with the position-list permission semantics.
2. Add missing role-by-role API tests for account actions, including failure/rollback and session revocation.
3. Implement the now-approved membership lifecycle after design review and separate implementation/database authorization; define the approved hybrid role-permission customization policy, then implement it only after separate code/database approval.
4. Implement role/grant management APIs only after their policy and audit requirements are approved.
5. Complete Foundation settings/reference/security APIs and their authorization only after their product scope is approved.
6. Add frontend automated tests and complete RTL/LTR, theme, responsive, and accessibility acceptance.
7. Run the full CI suite and record an explicit acceptance decision; do not label the modules accepted before all blocking items are closed.

## 9. Scope and safety boundary

This assessment and matrix are documentation-only. No application code, database schema, migrations, seed data, RLS, production database, deployment configuration, or production data was changed. The membership lifecycle product decision is approved, but this matrix does not authorize implementation, schema changes, migrations, seed data, RLS, production database operations, or deployment. The hybrid RolePermission target model is approved; its detailed customization policy and implementation remain pending.
