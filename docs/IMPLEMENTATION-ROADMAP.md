# TR Hub V3 — Implementation Roadmap

**Status:** Approved delivery sequence  
**Last reconciled:** 2026-12-16  
**Authoritative status reference:** [Master Project Baseline v1.0](TR-HUB-V3-MASTER-BASELINE-v1.0.md)

This roadmap separates completed/verified milestones from work still outstanding. A PR branch is not treated as merged implementation.

## 1. Verified milestones

- [x] Independent V3 repository and project structure.
- [x] Django backend + React/TypeScript/Vite frontend.
- [x] Docker Compose development orchestration and environment template.
- [x] Custom username-only Django User model; no email field.
- [x] Internal Super Admin bootstrap command and single-Super-Admin constraint.
- [x] Accounts login/logout/current-user endpoints with CSRF protection.
- [x] Login session-key rotation and inactive-account rejection tests.
- [x] IAM organizational positions, committee membership, roles, permissions, and grant models.
- [x] Initial IAM role/position/permission catalog migrations applied.
- [x] Foundation app scaffold and basic endpoint/tests.
- [x] Codespaces verification: login, active session, Super Admin identity, and protected current-user endpoint.
- [x] Main CI Run #113 passed (68 tests at the recorded check).
- [x] PR #1 CI Run #115 passed (71 tests on the PR branch; separate from main).

## 2. In progress / incomplete

- [ ] Documentation reconciliation and a single authoritative project status baseline.
- [ ] Global Light/Dark Theme Provider from Login through every application route.
- [ ] Arabic/English language provider and global RTL/LTR behavior.
- [ ] Responsive application shell and shared UI foundations.
- [ ] Unify `backend/apps/iam/permissions.py` and `policy.py` while preserving approved outcomes.
- [ ] Complete member provisioning with one-time temporary password and mandatory first-login change.
- [ ] Enforce `session_version` and invalidate sessions after password/security/account changes.
- [ ] Complete IAM endpoint-level authorization and atomic member provisioning.
- [ ] Review and merge PR #1 only after its diff and CI are reviewed; it is currently open and unmerged.

## 3. Approved delivery sequence

### Phase A — Documentation baseline
- [x] Approve the Master Project Baseline v1.0.
- [ ] Reconcile README, roadmap, and IAM logical/physical/matrix/catalog documents.
- [ ] Open a documentation-only pull request for review.

### Phase B — Global UI foundations: theme first
- [ ] Add a shared Theme Provider that wraps the application before Login renders.
- [ ] Support Light and Dark modes across public/authenticated routes.
- [ ] Persist explicit user choice; use system preference when no saved choice exists.
- [ ] Verify color contrast, keyboard focus, forms, errors, dialogs, and mobile layouts.

### Phase C — Authorization consolidation
- [ ] Compare both current evaluators against the approved permission catalog and matrix.
- [ ] Define one canonical evaluator/API and route callers through it.
- [ ] Add regression tests for ADMIN, DEPUTY_ADMIN, MEMBER, Super Admin separation, explicit DENY, scoped ALLOW, restricted exports, and hard-denied actions.
- [ ] Remove the duplicate implementation only after parity is demonstrated.

### Phase D — Account and session lifecycle
- [ ] Securely generate temporary passwords for newly provisioned member accounts.
- [ ] Show the temporary password once to the authorized administrator; persist only its hash.
- [ ] Set `must_change_password=true` and enforce a restricted first-login state.
- [ ] Allow only the required identity/password/logout/CSRF operations before the password is changed.
- [ ] On successful change, clear the flag, rotate the current session, increment `session_version`, and invalidate other sessions.
- [ ] Compare the session's stored version with the current user version on every authenticated request.
- [ ] Add API-level tests for inactive users, password changes, resets, deactivation, and session revocation.

### Phase E — Shared foundations and approved modules
- [ ] Complete common bilingual labels, localization, RTL/LTR, responsive shell, notifications, and error handling.
- [ ] Build Members Management.
- [ ] Build Planning & Projects.
- [ ] Build Training Management.
- [ ] Build Surveys Management.
- [ ] Build Trainers Management.
- [ ] Build Evaluation & Performance Management.
- [ ] Build Audit Log and integrate security-sensitive events.

## 4. Database and production safety gate

- Initial migrations are already applied to the connected Supabase PostgreSQL database; do not describe the database as empty or migration-free.
- No new production migration, seed mutation, RLS policy change, or destructive SQL is authorized by this roadmap.
- Before exposing tables through Supabase Data API roles, design and test explicit RLS policies and grants.
- CI uses temporary PostgreSQL; passing CI is not evidence that production Supabase changed.

## 5. Scope guardrails

- Exactly the nine modules in the Master Project Baseline.
- One committee in Qalyubia; no multi-committee or multi-governorate tenancy.
- No Training Impact Measurement module in this phase.
- V2 remains unchanged and reference-only.
- Approved role/permission semantics are fixed; implementation consolidation must preserve them.
