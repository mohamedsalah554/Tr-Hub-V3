# TR Hub V3 — Master Project Baseline v1.0

**Status:** Approved project baseline  
**Snapshot date:** 2026-12-16  
**Repository baseline:** `main` at `cb37fdc1b5c7070eef4de1fee27858bac6a879fa`  
**Purpose:** Single source of truth for approved scope, decisions, implementation status, verified environment state, and the next delivery sequence.

> This document distinguishes approved design from implemented code, deployed database state, and work that exists only on an unmerged pull request. A checked design decision does not imply implementation.

## 1. Project identity and scope

- Product: TR Hub V3 — Training & Development Management System.
- Repository: `mohamedsalah554/Tr-Hub-V3`.
- V3 is an independent implementation. V2 is reference-only; no automatic copying of code, schema, migrations, or data.
- The deployment serves one Training & Development Committee in Qalyubia only.
- No multi-committee or multi-governorate tenancy in this phase.
- Only the nine approved modules below are in scope. No additional modules are authorized in this phase.
- Training Impact Measurement is not an active module.
- Development baseline is zero-budget and uses demo/test data unless a later approved deployment decision says otherwise.

## 2. Approved module scope

| # | Module | Current implementation status | Evidence / boundary |
|---:|---|---|---|
| 1 | Foundation | Partially implemented | Django project configuration, environment setup, base Foundation app and endpoint/tests exist. Global UI foundations, theme provider, language/direction infrastructure and complete settings experience remain outstanding. |
| 2 | Identity & Access Management (IAM) | Partially implemented | IAM models, role/permission catalog, static policy code and tests exist. The two permission evaluators are not yet unified; complete API enforcement and provisioning workflows are outstanding. |
| 3 | Members Management | Not started as a domain module | Committee membership structures exist under IAM; a dedicated Members Management workflow/API/UI is not complete. |
| 4 | Planning & Projects | Not started | No complete module app/API/UI. |
| 5 | Training Management | Not started | No complete module app/API/UI. |
| 6 | Surveys Management | Not started | No complete module app/API/UI. |
| 7 | Trainers Management | Not started | No complete module app/API/UI. |
| 8 | Evaluation & Performance Management | Not started | No complete module app/API/UI. |
| 9 | Audit Log | Not started | Central append-only audit module and integrations are outstanding. |

**Status vocabulary**
- **Approved & Implemented:** the approved requirement is implemented and verified.
- **Partially Implemented:** some code or infrastructure exists, but acceptance criteria are incomplete.
- **Approved — Not Implemented:** design is approved; implementation has not begun.
- **Not Started:** no meaningful module implementation is present.
- **Conflict / Reconciliation Required:** repository documentation, code, database, or an approved decision disagree.

## 3. Approved decisions register

### Product and architecture
- Backend: Django + Django REST Framework.
- Frontend: React + TypeScript + Vite.
- Database: PostgreSQL.
- Local orchestration: Docker Compose; GitHub Codespaces is an active development environment.
- V3 remains independent from V2.
- Arabic and English are required, with RTL and LTR support.
- Light and dark themes are required across the complete application, beginning at Login.
- Responsive behavior is required for mobile and desktop.

### Accounts and authentication
- Login identifier is username + password.
- The User model has no email field; email is not required or part of the login flow.
- No public registration, OTP, invitations, verification codes, or email-based account activation.
- Exactly one platform Super Admin exists. It is provisioned internally and remains separate from committee membership and committee roles.
- The default display name mirrors the username.
- Every committee member must have an account.
- Member accounts are provisioned by authorized administrators with a securely generated temporary password.
- The temporary password is shown to the authorized administrator once only; only a password hash is stored.
- A member account created with a temporary password must have `must_change_password=true` and must complete a forced password change before accessing normal application functionality.
- Password change/reset, account deactivation, and explicit global revocation must invalidate relevant existing sessions.
- The `session_version` field exists, but enforcement on authenticated requests is not yet implemented.

### Roles and authorization
- Committee roles remain exactly `ADMIN`, `DEPUTY_ADMIN`, and `MEMBER`.
- Organizational positions remain distinct from technical roles:
  - Chair → ADMIN
  - Deputy Chair → DEPUTY_ADMIN
  - Governorate Coordinator → ADMIN
  - Deputy Governorate Coordinator → ADMIN
  - Ordinary member → MEMBER
- The three ADMIN positions have the same approved ADMIN permissions.
- Keep the approved Super Admin and ADMIN behavior unchanged. This baseline does not redesign the permission model.
- DEPUTY_ADMIN retains the approved operational access baseline.
- MEMBER access remains assigned/record-scoped with approved self-service and survey participation behavior.
- General report export remains restricted and explicitly granted.
- Explicit member DENY overrides ALLOW; resource scope and hard security restrictions remain authoritative.
- The two existing permission evaluators (`permissions.py` and `policy.py`) must be reconciled behind one canonical evaluation path without changing the approved policy outcomes. Any discrepancy must be covered by regression tests before removing the duplicate path.

### Scope and data safeguards
- One current committee membership per account in this single-committee deployment.
- Historical memberships and finalized historical review snapshots must be retained.
- No destructive schema/data cleanup is implied by scope decisions.
- Trainer Evaluation remains distinct from Program Evaluation and Training Impact Measurement.

## 4. Technology and environment baseline

| Area | Verified baseline |
|---|---|
| Repository | Public GitHub repository `mohamedsalah554/Tr-Hub-V3` |
| Main branch | `main`, snapshot commit `cb37fdc1b5c7070eef4de1fee27858bac6a879fa` |
| Backend | Django project; apps currently include `accounts`, `iam`, and `foundation` |
| Frontend | React + TypeScript + Vite; current UI is primarily Login and authenticated identity/session state |
| Database | Supabase PostgreSQL 17, project `TR-Hub-V3-DB`, region Frankfurt |
| Local development | Docker Compose and Codespaces |
| Runtime verified in Codespaces | Python 3.12 and Node 22 |
| Vite API proxy | `/api` forwards to the backend |
| Secrets | `.env.example` is a template; do not commit real secrets |

No production secret, service-role key, password, or session token belongs in this document.

## 5. Backend implementation status

### Accounts
- Custom username-only Django User model exists.
- `email` is intentionally absent.
- `is_platform_super_admin`, `session_version`, and `must_change_password` fields exist.
- Internal Super Admin bootstrap command exists; the single-Super-Admin constraint is represented in the model.
- CSRF-protected username/password login and logout endpoints exist.
- Current-user endpoint exists.
- Login rotates the session key.
- Inactive-account login is rejected.
- Temporary-password issuance, forced-change gating, and password-change endpoint are not complete.
- `session_version` is not yet compared against the database on every authenticated request.

### IAM
- Organizational-position, committee-membership, role, permission, membership-role and member-permission-grant structures exist in the current implementation.
- Five organizational positions and three committee roles are seeded by existing migrations.
- The permission catalog is represented in code and tests.
- `permissions.py` and `policy.py` are both present and contain divergent MEMBER baseline behavior. They must not both remain independent authorities.
- Full endpoint-level authorization wiring and atomic member provisioning are not complete.
- The existence of models/catalog does not mean the IAM workflows are complete.

### Foundation
- The Foundation Django app and basic project-level endpoint/tests exist.
- A complete shared settings experience, global theme system, language/direction provider, notifications and common error patterns remain outstanding.

## 6. Frontend and user experience status

- React + TypeScript + Vite scaffold is present.
- Login and authenticated identity/session UI are present and have been exercised successfully by the project owner.
- A protected current-user endpoint has been verified.
- A complete dashboard and module navigation experience are not yet implemented.
- No global Theme Provider or complete light/dark theme implementation is present in the baseline snapshot.
- Arabic/English switching and global RTL/LTR behavior are not yet complete.
- Responsive application-wide layouts are not yet complete.

## 7. Database and migration status

**Verified Supabase snapshot (2026-12-16):**
- 17 tables exist in the `public` schema.
- 24 Django migrations are recorded in `public.django_migrations`:
  - accounts: 4
  - admin: 3
  - auth: 12
  - contenttypes: 2
  - iam: 2
  - sessions: 1
- The Supabase CLI migration ledger is empty; Django's migration table is the record of migrations applied by this application.
- The initial schema migration and IAM catalog seed migrations have been applied.
- Seeded IAM reference data includes 5 organizational positions, 3 committee roles, and 69 permission rows.
- Snapshot row counts: `accounts_user=1`, `iam_organizationalposition=5`, `iam_role=3`, `iam_permission=69`, `iam_committeemembership=0`, `iam_membershiprole=0`, `iam_rolepermission=0`, `iam_membershippermissiongrant=0`, `django_session=1`.
- The one user is the active platform Super Admin account. There are no committee memberships yet.
- RLS is enabled on the 17 tables, but no RLS policies are present. No privileges are granted to `anon` or `authenticated`; application access currently relies on the Django backend/database connection.
- Before exposing tables through Supabase Data API roles, explicit RLS policies and grants must be designed and tested.
- No new production migration, SQL mutation, or Supabase schema change is authorized by this baseline.

## 8. Testing, CI, and pull-request status

- The project owner verified successful username/password login, an active session, the platform Super Admin identity, and the protected `/api/accounts/me/` endpoint.
- CSRF protection and session-key rotation are covered by authentication tests.
- Main CI Run #113 passed with 68 tests at the time of the recorded check.
- PR #1 CI Run #115 passed with 71 tests on the PR branch at the time of the recorded check. These are separate test counts and must not be combined.
- PR #1: `fix/iam-single-leadership-seats` → `main`, titled **Enforce one active holder per leadership position**. It is open and unmerged in this snapshot.
- PR #1 proposes one active holder per leadership position while allowing unlimited ordinary MEMBER positions. Its code and test results are not part of `main` until merged.
- CI uses a temporary PostgreSQL service; a passing CI run does not prove a production Supabase migration was applied.

## 9. Documentation reconciliation register

The following repository documents require alignment with this Master Baseline:

| Document | Required reconciliation |
|---|---|
| `README.md` | Replace the outdated “initial scaffold” status with the verified partial implementation state; clarify that email is absent, not optional. |
| `docs/IMPLEMENTATION-ROADMAP.md` | Replace the stale unchecked implementation list with current verified milestones and the approved next sequence. |
| `docs/IAM-LOGICAL-DESIGN-v1.0.md` | Mark the approved logical design accurately; align username-only identity, temporary-password lifecycle, and implementation status. |
| `docs/IAM-PHYSICAL-DATABASE-DESIGN-v1.0.md` | Reconcile already-applied migrations, mandatory forced password change, and the approved permission catalog. |
| `docs/IAM-PERMISSION-MATRIX-v1.0.md` | Preserve policy content; remove stale “open for approval” language and accurately label the approved status. |
| `docs/IAM-PERMISSION-CATALOG-v1.0.md` | Preserve the catalog and role baseline; consolidate repeated approval records into one canonical record. |

The Master Baseline is authoritative for project status. The detailed IAM matrix/catalog remain authoritative for permission semantics and exact codes.

## 10. Approved implementation sequence

1. **Documentation baseline:** maintain this file as the project status source; reconcile README, roadmap, and detailed IAM documents without changing approved permission semantics.
2. **Global theme system:** implement one shared Light/Dark Theme Provider covering Login and all application routes, with a persisted user choice and a system-preference default. Verify contrast, focus states, forms, overlays, and responsive behavior in both themes.
3. **Unified permission engine:** reconcile `permissions.py` and `policy.py` behind one canonical evaluator. Preserve approved ADMIN, DEPUTY_ADMIN, MEMBER, Super Admin, export, and hard-deny outcomes. Add regression tests for every discovered discrepancy before switching callers.
4. **Account lifecycle security:** implement one-time temporary password issuance, forced password change, restricted pre-change access, session-version enforcement, and global session invalidation. Add API-level tests.
5. **Shared application foundations:** complete Arabic/English, RTL/LTR, responsive shell, common notifications, error handling, and shared UI primitives.
6. **Nine approved modules:** build only the approved modules, in dependency order, with API authorization and tests included in each vertical slice.

## 11. Change control and safety gates

- Do not merge a PR without reviewing its diff and required CI.
- Do not treat PR-only code as merged implementation.
- Do not change the approved role/permission policy under the guise of consolidating the evaluator.
- Do not create or apply Supabase migrations, seed new production records, alter RLS, or run destructive SQL without a separate explicit approval for that database operation.
- Keep V2 unchanged.
- Update this file whenever a verified implementation milestone, approved decision, database state, or delivery sequence changes.

## 12. Approval and history

- **v1.0 — 2026-12-16:** Project owner approved this Master Project Baseline as the single status and reconciliation reference for TR Hub V3.
- This approval authorizes documentation reconciliation on a dedicated branch and the approved implementation sequence. It does not authorize production database mutations or automatic PR merges.
