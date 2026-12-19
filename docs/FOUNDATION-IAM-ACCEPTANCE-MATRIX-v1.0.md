# Foundation & IAM Acceptance Matrix v1.0

**Status:** Current implementation assessment — not an acceptance sign-off  
**Assessment date:** 2026-12-18  
**Baseline branch:** `main`  
**Baseline commit:** `2ce3b9e7d5cbf6cc9967585ad4e75c29e950b310`  
**Scope:** Current Foundation, Accounts, IAM, and Audit Log implementation in TR Hub V3.

This document distinguishes approved design, repository implementation, automated test evidence, and acceptance status. A design decision being approved does not mean its capability is implemented or accepted. This matrix does not authorize production changes, database changes, or changes to approved authorization semantics.

## 1. Evidence reviewed

The implementation assessment is based on the repository's current `main` branch at `2ce3b9e7d5cbf6cc9967585ad4e75c29e950b310` and the following source:

- IAM: `backend/apps/iam/catalog.py`, policy and authorization modules, API views/routes, models, and IAM tests.
- Accounts: account models, views, security/middleware, authentication routes, and lifecycle tests.
- Audit Log: models, views, services, and API tests.
- Foundation backend: `backend/apps/foundation/apps.py`, `views.py`, `urls.py`, and `tests.py`.
- Backend configuration: `backend/config/settings.py`.
- Frontend: `frontend/src/App.tsx`, `frontend/src/theme/ThemeProvider.tsx`, `frontend/src/styles.css`, and `frontend/package.json`.
- Repository app inventory: `backend/apps/` currently contains `accounts`, `auditlog`, `foundation`, and `iam`; the nine business modules are not present in the backend app tree at this baseline.

### CI evidence

Post-merge Main workflow run [#309](https://github.com/mohamedsalah554/Tr-Hub-V3/actions/runs/50158311223), on commit `2ce3b9e7d5cbf6cc9967585ad4e75c29e950b310`, completed successfully on 2026-12-17:
- Backend job: Django system checks, migration consistency check, and backend test suite all passed.
- Frontend job: `npm run build` (TypeScript/Vite production build) passed.
- The frontend package scripts currently define `dev`, `build`, and `preview`; no dedicated frontend test or lint script is defined.

CI success verifies the commands that ran. It does not prove production deployment, production migration state, complete Foundation acceptance, or UI behavior not covered by automated tests.

## 2. Acceptance status summary

| Area | Current repository status | Acceptance decision |
|---|---|---|
| Permission catalog and pure policy resolution | Implemented; substantial unit/parity coverage exists | Partial pass; retain remaining IAM edge-case gates |
| Platform Super Admin separation | Implemented and API-tested | Pass for current behavior |
| Committee account creation/bootstrap | Implemented and API-tested | Pass for current behavior |
| Account activate/deactivate/reset/revoke actions | Implemented; meaningful API/security tests exist | Partial pass; retain account-action acceptance gates |
| Role assignment and revocation management | Role-change API replaces the active role, revokes prior individual grants, and audits the transition; Members Management UI exposes role change | Backend/API and current UI implemented; full role-by-role acceptance remains |
| Role customization management | GET/PUT/DELETE role-permission APIs enforce envelopes and manager boundaries; changes are audited | Backend/API and dedicated management UI implemented; see IAM test matrix |
| Individual permission grant/revoke management | Grant APIs enforce scope, reason, envelope, expiry validation, and audit events | Backend/API and dedicated management UI implemented; see IAM test matrix |
| Permission catalog read APIs | Role customization GET exposes baseline, envelope, and current customizations; membership grant GET exposes that member's grants | Sufficient for approved management UI; no separate full-catalog endpoint currently required |
| Membership end details | Structured end fields, reason validation, API/UI capture, audit metadata, and migration are merged in PR #34 | Implemented in source and covered by CI; production migration status is unverified and not authorized |
| Foundation app and public status | Django Foundation app is installed; public status endpoint and focused tests exist | Narrow status/configuration checks pass; this does not constitute full Foundation acceptance |
| System Settings | No Foundation setting registry/models, override persistence, or protected settings-management routes found | Not implemented; design approved, technical implementation pending |
| Localization and preferences | Arabic/English and Cairo timezone configured and tested server-side; frontend language is React state in `App.tsx` | Partial; account persistence, shared translation resolver, complete formatting service, and full UI acceptance are not evidenced |
| Theme Management | Frontend provider supports Light/Dark toggle, localStorage, and system-preference fallback | Partial; explicit System mode, account persistence, complete token coverage, and visual acceptance remain |
| Shared Application Shell | Initial login, top bar, dashboard and Members Management view exist | Partial; approved global sidebar/navigation, Modules hub, Command Center, My Tasks, profile/notification areas, and shared states are not complete |
| Notifications and Error Handling | No notification domain/app, Notification Center, retention process, or common error-response implementation found in reviewed Foundation tree | Not implemented / not accepted |
| Reference Data Management | Permission catalog entries exist; no Foundation reference-data models, service, or management routes found | Not implemented; design approved, technical implementation pending |
| Accessibility and Responsive | Responsive CSS exists, including a mobile breakpoint at 760px; no dedicated frontend test command exists | Partial; approved breakpoints and all 15 acceptance areas are not demonstrated |
| Cross-module Foundation integration | Backend app tree contains Accounts, Audit Log, Foundation, and IAM; business modules are not present | Not assessable yet; module integration acceptance is deferred until modules exist |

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

### 6.1 Status definitions

- **Verified (narrow):** source and an existing automated test/CI run demonstrate the specific behavior stated. This is not blanket acceptance of the broader capability.
- **Partial:** some implementation exists, but one or more approved behaviors, persistence rules, integrations, or acceptance tests are missing.
- **Not implemented:** no corresponding implementation was found in the reviewed repository paths.
- **Not assessable yet:** acceptance depends on business modules or integrations that are not present at this baseline.
- **Design approved:** the logical behavior is approved in `FOUNDATION-LOGICAL-DESIGN-v1.0.md`; this status does not imply implementation.

### 6.2 Part 00 — Scope and Architecture

| Acceptance area | Current evidence | Status | Required acceptance |
|---|---|---|---|
| Foundation application registration | `FoundationConfig` is installed in Django | Verified (narrow) | Retain app-registration regression test |
| Shared Foundation service architecture | Foundation currently exposes a basic status view; no shared service layer for the approved domains was found | Partial | Implement the approved layered architecture and service ownership boundaries |
| Module ownership boundaries | Business modules are not present in the backend app tree | Not assessable yet | Verify modules consume shared Foundation contracts without duplicating or directly mutating Foundation-owned data |
| IAM authority boundary | Foundation permission codes are present in IAM catalog; no separate Foundation authorization engine found | Partial | Verify all future Foundation protected routes delegate authorization to IAM and never duplicate policy evaluation |

### 6.3 Part 01 — System Settings Management

| Acceptance area | Current evidence | Status | Required acceptance |
|---|---|---|---|
| Code-defined SettingDefinition registry | No Foundation setting-definition registry was found | Not implemented | Definitions, defaults, types, validation, namespace and owner must be Baseline-defined |
| Database SettingOverride persistence | No Foundation settings models/override persistence found | Not implemented | Persist only approved overrides; absent override resolves to Baseline default |
| Central settings service and API | No protected settings management routes found | Not implemented | Implement approved list/category/detail/update/reset API surface and shared consumption service |
| Setting validation and application policy | No implementation found | Not implemented | Validate declared data type and constraints; enforce IMMEDIATE, REFRESH_REQUIRED, or RESTART_REQUIRED |
| Permissions | IAM catalog contains `foundation.settings.view`, `foundation.settings.manage`, and `foundation.security.manage` | Verified (catalog only) | Protected endpoints must enforce `settings.manage` and require `security.manage` additionally for security-sensitive settings |
| Audit and cache consistency | No settings override operation exists to exercise these controls | Not implemented | Use central Audit Log; prove cache refresh/invalidation after successful change |
| Environment secrets separation | Runtime configuration exists in Django settings/environment | Partial | Prove secrets and environment-only configuration cannot be read or changed through application settings UI |

### 6.4 Part 02 — Localization and User Preferences

| Acceptance area | Current evidence | Status | Required acceptance |
|---|---|---|---|
| Supported languages and defaults | Django config defines Arabic default and Arabic/English; Foundation tests assert these values | Verified (narrow) | Retain tests and verify every module supplies both language resources |
| Server locale middleware and timezone | `LocaleMiddleware`, `Africa/Cairo`, and `USE_TZ=True` are configured | Verified (narrow) | Test localized requests and UTC storage/Cairo display behavior |
| Central Translation Engine and fallback | Frontend strings are held in a `copy` object in `App.tsx`; no shared resolver/resource architecture was found | Partial | Implement shared resolver, Arabic fallback, module-owned source translation files, and duplicate/missing/empty-key CI checks |
| User language persistence | Frontend language is held in React state and toggled in the UI; no account preference persistence was found | Partial | Persist per-user preference in database, load on login, restore Arabic on logout, and test cross-device behavior |
| Immediate language and direction change | App applies `dir` based on current language state | Partial | Verify full RTL/LTR behavior across shell, forms, tables, dialogs, validation and all modules without reload |
| Date/time/number/currency formatting service | Django timezone is configured; no centralized frontend formatting service was found | Partial | Implement and test Gregorian dates, 12-hour time, Western digits, EGP default, and Cairo display |
| localStorage role | No authoritative account preference service was found | Not implemented | Keep localStorage as temporary cache only; database remains source of truth |

### 6.5 Part 03 — Theme Management

| Acceptance area | Current evidence | Status | Required acceptance |
|---|---|---|---|
| Light and Dark rendering | `ThemeProvider` sets `data-theme`; CSS includes dark-theme selectors | Partial | Verify all shared components and screens in both themes |
| System mode | Provider follows `prefers-color-scheme` when no saved local value exists, but its public mode type is only `light | dark` | Partial | Add explicit `system` preference mode and test live device preference changes |
| Theme preference persistence | Current preference is stored in localStorage | Partial | Persist signed-in preference in database; localStorage is cache only; logout returns to System |
| Centralized Design Tokens | CSS variables/theme selectors exist, but a complete approved token inventory and module-wide consumption were not evidenced | Partial | Define token specification and eliminate unjustified hardcoded colors |
| Theme state and visual quality | No dedicated frontend visual/component test suite found | Not accepted | Test contrast, focus/hover/disabled/loading states, no data loss, and no disruptive flash on theme change |

### 6.6 Part 04 — Shared Application Shell

| Acceptance area | Current evidence | Status | Required acceptance |
|---|---|---|---|
| Global header | Initial top bar and language control exist | Partial | Implement approved logo, sidebar toggle, title/breadcrumbs, notifications, language, theme, and profile controls |
| Global navigation and responsive behavior | No approved global sidebar/navigation implementation found in reviewed `App.tsx` | Not implemented | Implement Desktop expanded/collapsed Sidebar, Tablet expanded/icon-only Sidebar, and Mobile fixed bottom Navigation Bar with Command Center, Modules, My Tasks, and More. More must open a full navigation page; no Mobile Sidebar Drawer is permitted. |
| Modules page and internal navigation boundary | Current UI exposes dashboard and Members Management; nine-module hub is not present | Partial | Implement Modules landing page and keep module internal navigation owned by each module |
| Command Center and My Tasks | No approved aggregate views found | Not implemented | Implement Command Center and aggregate My Tasks without creating a separate domain module |
| Administration navigation and IAM visibility | Members Management view exists; complete approved Administration group and permission-filtered navigation not evidenced | Partial | Implement System Settings, User & Access Management, Audit Log, and Reference Data entries with IAM-controlled visibility |
| Shared application states | Auth loading and error feedback exist in the initial app; full reusable state components were not found | Partial | Provide shared Loading, Empty, Error, Access Denied, Page Not Found, and Session Expired states |
| Shell responsive and RTL/LTR behavior | App root direction follows language; responsive CSS exists | Partial | Verify all shell layouts at approved breakpoints and both directions |

### 6.7 Part 05 — Notifications and Error Handling

| Acceptance area | Current evidence | Status | Required acceptance |
|---|---|---|---|
| In-App Notification domain and persistence | No notification app/models found in current backend app tree | Not implemented | Implement Foundation-owned storage, recipient isolation, read state and delivery availability |
| Notification types, priority and lifecycle | No implementation found | Not implemented | Enforce approved types, priorities and CREATED → VALIDATED → STORED → DELIVERED → READ lifecycle |
| Notification Center | No notification center in reviewed frontend shell | Not implemented | Implement All/Unread, unread count, sorting, mark-read, filters and pagination |
| Retention and reliability | No 90-day retention process or idempotency mechanism found | Not implemented | Implement approved retention and duplicate-prevention behavior; prove stored notifications survive offline periods |
| Notification authorization | No notification endpoints exist to test | Not implemented | Enforce per-recipient ownership on every read/update and re-check IAM for linked destinations |
| Error classification and response envelope | No shared Foundation error contract with code/message/details/correlation_id/timestamp was found | Not implemented | Implement common response contract and HTTP status mapping; modules retain business error ownership |
| Toast and global feedback | Some local UI error/loading feedback exists; no complete shared feedback service was found | Partial | Implement shared localized Success/Error/Warning/Info feedback and page-level complex error handling |
| Logging and monitoring integration | Central Audit Log exists for audited business/admin actions; Foundation-wide technical logging/correlation integration was not established by inspected Foundation files | Partial | Integrate technical logs and Correlation ID without creating a parallel Audit Log or logging secrets |

### 6.8 Part 06 — Reference Data Management

| Acceptance area | Current evidence | Status | Required acceptance |
|---|---|---|---|
| General reference data models/groups | No Foundation reference-data models or group/item service found | Not implemented | Implement stable IDs, scoped codes, group ownership and approved fields |
| Classification and ownership | Logical design defines five shared categories and excludes IAM/module domain data | Design approved | Verify actual data ownership and prevent domain-data leakage into Foundation |
| Management operations | No reference-data management routes or UI found | Not implemented | Implement create/view/update/activate/deactivate/reorder/search/filter/usage; no physical delete |
| Permissions | IAM catalog contains `foundation.references.view` and `foundation.references.manage` | Verified (catalog only) | Enforce both permissions through IAM on all corresponding APIs |
| Validation and integrity | No implementation found | Not implemented | Test code normalization, uniqueness, names, images, active-state restrictions, relationships and historical retention |
| API, cache and audit | No reference-data API/service/cache integration found | Not implemented | Implement shared API, centralized cache invalidation and central Audit Log before/after records |
| Management UI and localization/theme | No Reference Data Management UI found | Not implemented | Implement overview, categories, groups, items, forms, details and history with responsive/RTL/LTR/theme support |

### 6.9 Part 07 — Accessibility and Responsive Experience

| Acceptance area | Current evidence | Status | Required acceptance |
|---|---|---|---|
| Approved breakpoints | Current stylesheet includes a mobile media query at 760px; no 768px/1024px shared breakpoint system was evidenced | Partial | Implement Mobile <768px, Tablet 768–1023px, Desktop ≥1024px consistently |
| Responsive components and data presentation | CSS adapts initial landing/login/member screens; full cross-module tables/cards/forms/charts behavior is not implemented | Partial | Verify approved component behavior and preserve all essential data/actions |
| Responsive forms and inputs | Login/member forms exist with mobile CSS; no complete Foundation form contract | Partial | Verify field order, labels, validation, data retention, file controls and mobile input behavior |
| Modals, drawers and overlays | No comprehensive shared overlay system evidenced | Not accepted | Verify viewport fit, RTL/LTR, Escape behavior, background interaction and state preservation |
| Navigation and touch | No complete shared navigation system evidenced | Not accepted | Verify touch targets, no Hover-only actions, menu placement, and mobile close behavior |
| Charts and visualization | No shared chart system or chart acceptance tests evidenced | Not assessable yet | When chart-bearing modules exist, verify responsive charts and tabular alternatives |
| Interaction and keyboard behavior | Some native controls and focus styling exist; no complete keyboard acceptance suite | Partial | Verify logical Tab order, visible Focus, labels, non-color-only states, and touch interaction |
| Loading and performance experience | Loading feedback exists in initial flows; no Foundation-wide performance budgets or UI tests found | Partial | Verify progressive loading, layout stability, error recovery and preservation of page state |
| Cross-module responsive/accessibility acceptance | Business modules are not present | Not assessable yet | Run shared acceptance suite against all nine modules as they are delivered |
| Automated frontend acceptance | `frontend/package.json` has no dedicated test/lint script; CI runs production build | Not accepted | Add an approved frontend test strategy and automate stable responsive/UI regression checks; retain manual usability checks where needed |

### 6.10 Foundation acceptance gates

Foundation must not be declared accepted as a whole until:
1. Every Foundation Part has implementation evidence mapped to its approved logical design.
2. Required backend APIs enforce IAM permissions server-side.
3. User language and theme preferences follow the approved persistence and fallback rules.
4. The shared application shell implements the approved navigation and common states.
5. Notification and reference-data capabilities meet their security, integrity, retention, and audit requirements.
6. RTL/LTR, Light/Dark, and responsive checks pass at the approved breakpoints.
7. Automated backend and frontend tests pass in CI; manual checks are recorded for usability cases that cannot be reliably automated.
8. Cross-module integration is verified as the nine modules become available.

A passing build or backend test suite alone does not satisfy these gates.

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
4. Implement the approved Foundation logical design in separately reviewed technical slices; begin with the technical design for System Settings and shared service contracts before writing code.
5. Implement and test the remaining Foundation domains in dependency order, then complete RTL/LTR, theme, responsive, keyboard, and accessibility acceptance. The Foundation matrix in Section 6 is the acceptance tracker.
6. Run full CI for this review branch and record the IAM implementation/test status separately from the still-open Foundation and cross-module acceptance items.

## 9. Scope and safety boundary

This matrix is an acceptance reference. IAM implementation milestones PR #32 (hybrid resolver and APIs), PR #33 (role transitions), and PR #34 (structured membership end details) are merged; subsequent IAM acceptance coverage is recorded through PR #39. Current Main CI run #309 passed Backend checks/tests and the Frontend production build on commit `2ce3b9e7d5cbf6cc9967585ad4e75c29e950b310`. CI success and migration-consistency checks do not prove production migrations have been applied. Production migration, deployment, seed, SQL, and RLS operations remain separately gated. Foundation design approval does not authorize code changes, production operations, or acceptance of unimplemented capabilities.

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
