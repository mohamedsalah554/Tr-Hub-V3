# TR Hub V3 — Implementation Roadmap

**Status:** Approved delivery roadmap; reconciled with merged implementation  
**Last reconciled:** 2026-12-17  
**Authoritative scope/status reference:** [Master Project Baseline v1.0](TR-HUB-V3-MASTER-BASELINE-v1.0.md)  
**Repository baseline:** `main` at `42868657cb5be26075b690120fd01400537acd7c`

This roadmap records merged milestones separately from work that remains incomplete or still requires acceptance verification. A passing CI run verifies the tested code in that run; it does not establish production deployment or full module acceptance.

## 1. Verified merged milestones

### Repository and foundations
- [x] Independent V3 repository and project structure.
- [x] Django backend and React/TypeScript/Vite frontend.
- [x] Docker Compose development orchestration and environment template.
- [x] Foundation backend app and basic endpoint/tests.
- [x] Frontend theme provider infrastructure exists in the merged application.
- [x] Login and authenticated identity/session experience exists.

### Accounts and IAM
- [x] Custom username-only Django User model; email field is intentionally absent.
- [x] Internal platform Super Admin bootstrap and separation from committee roles.
- [x] Username/password login, logout, and current-user endpoints.
- [x] IAM organizational positions, committee memberships, roles, permissions, and grants.
- [x] Member account management APIs and administrator provisioning/actions.
- [x] Temporary-password and forced-password-change lifecycle capabilities merged.
- [x] Audit-related account events and append-only backend foundations merged.
- [x] Leadership-seat uniqueness safeguards merged.
- [x] Last-active-Admin concurrency protection merged.

### Members Management and quality checks
- [x] Dedicated Members Management screen integrated with IAM access APIs.
- [x] Member-management Arabic/English presentation and direction handling.
- [x] Member screen polish: retry/error handling and temporary-password display-state handling.
- [x] PR #1 merged: leadership position constraints.
- [x] PR #8 merged: member account management API, bootstrap, and audit foundations.
- [x] PR #12 and PR #16 changes included in merged history: audit/session hardening.
- [x] PR #17 merged: last-Admin concurrency protection.
- [x] PR #18 merged: Members Management UI.
- [x] PR #19 merged: Members Management screen polish.
- [x] PR #20 merged: README reconciliation.
- [x] PR #21 merged: Master Project Baseline reconciliation.
- [x] Main CI run #229 passed after the application PR merges.
- [x] PR #20 CI run #230 passed.
- [x] PR #21 CI run #232 passed: frontend build, Django check, migration consistency check, and backend tests.

## 2. Implemented in parts / acceptance still required

- [ ] Complete end-to-end acceptance of Foundation, including the shared application shell, settings, notifications, common errors, and responsive behavior.
- [ ] Complete end-to-end acceptance of IAM authorization across every approved role/resource/action combination.
- [ ] Review the canonical permission-evaluation path and verify parity with the approved permission matrix; do not change policy semantics.
- [ ] Verify account lifecycle security end to end: forced-change restrictions, password reset/change, deactivation, session-version enforcement, and global session invalidation.
- [ ] Verify temporary-password handling, including one-time display and non-persistence of plaintext.
- [ ] Complete cross-module Audit Log event coverage and determine/implement the required user-facing review experience.
- [ ] Verify Arabic/English and RTL/LTR behavior across the full application, not only the Members Management experience.
- [ ] Verify Light/Dark theme behavior across Login and all authenticated routes.
- [ ] Complete responsive acceptance on mobile and desktop for every delivered screen.

## 3. Approved work not yet implemented

The following modules remain approved in scope but have no completed domain implementation verified on `main`:

- [ ] Planning & Projects.
- [ ] Training Management.
- [ ] Surveys Management.
- [ ] Trainers Management.
- [ ] Evaluation & Performance Management.

Members Management and Audit Log have partial merged implementations as described above; do not list them as wholly unimplemented or wholly complete.

## 4. Documentation reconciliation sequence

Documentation is being reconciled one document at a time. Each document must be reviewed, committed on its own branch, checked by CI where configured, and merged/closed before the next documentation PR is opened.

- [x] README — PR #20, merged.
- [x] Master Project Baseline v1.0 — PR #21, merged.
- [ ] Implementation Roadmap — this document.
- [ ] Decisions Baseline — correct any stale statement that email is optional; the approved account model is username-only with no email field.
- [ ] IAM Physical Database Design — distinguish merged implementation and historical migration evidence from future design and current production state.
- [ ] Remaining detailed IAM logical design, permission matrix, and permission catalog — preserve approved permission semantics and reconcile only verified stale status/approval wording.

## 5. Approved delivery sequence

1. Finish the documentation reconciliation sequence above, one document and one PR at a time.
2. Complete Foundation and IAM acceptance, including role/resource authorization coverage and account lifecycle security tests.
3. Complete shared application foundations: full Arabic/English and RTL/LTR coverage, theme acceptance across all routes, responsive shell, common notifications, error handling, and reusable UI primitives.
4. Implement the remaining approved modules in dependency order, with API authorization, automated tests, and user acceptance checks included in each module.
5. Reassess deployment readiness separately, including a fresh read-only database/RLS review and a separately approved deployment/migration plan.

The exact order of the remaining domain modules should follow their approved dependencies and be confirmed before implementation begins. This roadmap does not authorize new modules or change the approved scope.

## 6. Database and production safety gate

- Initial application migrations have previously been recorded as applied to the connected Supabase PostgreSQL database. Historical counts and RLS observations are not asserted as current without a fresh read-only inspection.
- CI migration checks validate model/migration consistency in the CI environment; they do not prove that production migrations were applied.
- No new production migration, seed mutation, RLS policy change, or destructive SQL is authorized by this roadmap.
- Before exposing tables through Supabase Data API roles, explicit RLS policies and grants must be designed and tested.
- Any production database operation requires separate, explicit approval for that operation.

## 7. Scope guardrails

- Exactly the nine modules in the Master Project Baseline are in scope.
- One committee in Qalyubia; no multi-committee or multi-governorate tenancy in this phase.
- No Training Impact Measurement module in this phase.
- V2 remains unchanged and reference-only.
- Approved role/permission semantics are fixed; implementation consolidation must preserve them.
- Do not merge a PR without reviewing its diff, required CI, and explicit project-owner approval.
- Do not accumulate multiple open documentation PRs; finish and close each one before starting the next.
