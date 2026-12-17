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
| Membership end details | Existing one-to-one membership and activate/deactivate behavior are retained; structured end fields, reason validation, API/UI capture, and migration are being added | Partial until migration consistency, API tests, audit rollback, and frontend build pass |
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
| `POST /api/iam/accounts/{id}/deactivate/` | `iam.accounts.deactivate`; requires `end_reason`, accepts optional decision/approver/authority/notes | Account API tests | Validate reason catalog, require notes for OTHER, persist actor/time, and audit all end details atomically |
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
| Committee Admin | Allow | Allow | Deny | Allow non-Admin targets | Role customization: DEPUTY_ADMIN/MEMBER only; individual grants for non-ADMIN targets except self | Allow |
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

## 7. Approved policy and remaining implementation gates

1. **Membership end details — clarified 2026-12-17:** retain one membership row per account and the existing activate/deactivate behavior. Add structured end details, reason validation, API/UI capture, audit metadata, and migration. Do not add PENDING, historical membership rows, a new rejoin flow, or a suspension-history workflow.
2. **Hybrid role-permission policy — approved 2026-12-17:** detailed semantics are recorded in `docs/DECISIONS-BASELINE.md`. The policy is no longer open. The current resolver still uses `ROLE_BASELINES` and does not yet apply `RolePermission`; implementation remains pending separate approval.
3. **Position list authorization:** the read permission for viewing active positions versus `iam.positions.assign` remains an implementation/design issue to resolve without granting write authority through a read endpoint.
4. **API and schema delivery:** role assignment, role customization, individual grant APIs, database constraints, resolver changes, tests, and UI are not claimed complete and require a separate scoped implementation/database approval.

## 8. Recommended implementation order

1. Close the permission-to-endpoint mapping gaps for the existing IAM APIs, beginning with the position-list permission semantics.
2. Add missing role-by-role API tests for account actions, including failure/rollback and session revocation.
3. Complete structured membership end details and acceptance tests under the separately approved scope; do not expand into a different membership lifecycle. Continue other IAM work only after this change is accepted.
4. Implement role/grant management APIs only after their policy and audit requirements are approved.
5. Complete Foundation settings/reference/security APIs and their authorization only after their product scope is approved.
6. Add frontend automated tests and complete RTL/LTR, theme, responsive, and accessibility acceptance.
7. Run the full CI suite and record an explicit acceptance decision; do not label the modules accepted before all blocking items are closed.

## 9. Scope and safety boundary

This matrix is an acceptance reference. The structured membership end-details change is authorized on a dedicated branch, including code and a migration. Applying that migration to a production database, deployment, and PR merge remain separately gated. The hybrid RolePermission target model is approved; its detailed customization policy and implementation remain pending.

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
- Individual grants require a mandatory reason and are audited with old/new effect, actor, and timestamp. A grant may be permanent or time-limited; a temporary grant must have an expiry and expires automatically. Only one active individual effect (`ALLOW` or `DENY`) may exist per membership/permission pair; a new effect replaces the previous one.
- Role customizations and individual grants take effect immediately for new authorization decisions after successful validation and save. No second approval is required. Permission evaluation is server-side; frontend state is never authoritative.
- Role customizations do not expire automatically. Management receives a review reminder every three months; delayed review does not disable permissions. Creation/last-modification metadata and review outcome are retained, with the review recorded in Audit Log.

### Effective-permission precedence
1. Authentication, account status, active membership, and other access prerequisites must pass.
2. Mandatory permissions and hard/structural restrictions are absolute guardrails and cannot be overridden.
3. Resolve the single role's `ROLE_BASELINES` and apply its `RolePermission` customization (`ALLOW` adds within envelope; `DENY` removes optional baseline access).
4. Apply the membership's individual grant, which takes precedence over role customization in either direction: individual `ALLOW` may override a role `DENY` only when the permission is inside the role envelope and is not mandatory-prohibited; individual `DENY` blocks role-derived access.
5. Apply record ownership, assignment, audience, confidentiality, and resource-scope checks.
- No ALLOW at any layer bypasses mandatory restrictions, hard restrictions, inactive status, or object-level authorization.
- Platform Super Admin remains a separate platform identity, not a committee role or membership, and retains its approved authority subject to structural prohibitions.

### Implementation boundary
These are approved target semantics, not a claim that the current resolver or schema already implements them. The current resolver uses `ROLE_BASELINES` and membership grants; `RolePermission` is not yet applied by the resolver. Implementation, migrations, SQL, seed changes, RLS changes, deployment, and production operations require separate scoped approval.
