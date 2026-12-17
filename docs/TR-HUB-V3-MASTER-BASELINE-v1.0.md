# TR Hub V3 — Master Project Baseline v1.0

**Status:** Approved project baseline; reconciled to merged implementation  
**Reconciliation date:** 2026-12-17  
**Repository:** `mohamedsalah554/Tr-Hub-V3`  
**Main baseline commit:** `0dbd52edf9dba91dcffa500cc79f8fe024503840`  
**Purpose:** Single source of truth for approved scope, decisions, verified implementation status, environment evidence, and the next delivery sequence.

> This document separates approved design, code merged into `main`, CI verification, and production database state. A passing CI run does not prove that a production migration or deployment occurred.

## 1. Project identity and scope

- Product: TR Hub V3 — Training & Development Management System.
- V3 is an independent implementation. V2 is reference-only; no automatic copying of code, schema, migrations, or data.
- The deployment serves one Training & Development Committee in Qalyubia.
- No multi-committee or multi-governorate tenancy is included in this phase.
- Only the nine approved modules below are in scope. No additional modules are authorized in this phase.
- Training Impact Measurement is not an active module.
- Development and CI use test/demo data unless a separately approved deployment decision says otherwise.

## 2. Approved module scope and current status

| # | Module | Current status on `main` | Evidence / boundary |
|---:|---|---|---|
| 1 | Foundation | Partially implemented | Django project foundation and frontend theme provider exist. The full shared application shell, localization experience, common UI standards, and complete settings experience still require acceptance verification. |
| 2 | Identity & Access Management (IAM) | Implemented in parts | Account, role, permission, membership, bootstrap, authorization, and lifecycle capabilities exist. End-to-end policy acceptance and remaining evaluator/security review must be completed before calling the whole IAM domain accepted. |
| 3 | Members Management | Implemented in parts | Dedicated member-management screen and API are merged, including account provisioning and administrator actions. Full business acceptance and integration with all membership workflows remain to be verified. |
| 4 | Planning & Projects | Not implemented | No completed domain implementation verified. |
| 5 | Training Management | Not implemented | No completed domain implementation verified. |
| 6 | Surveys Management | Not implemented | No completed domain implementation verified. |
| 7 | Trainers Management | Not implemented | No completed domain implementation verified. |
| 8 | Evaluation & Performance Management | Not implemented | No completed domain implementation verified. |
| 9 | Audit Log | Backend implemented in parts | Append-only audit models/services and account-related audit events are merged. A complete user-facing Audit Log experience and full cross-module coverage are not verified. |

**Status vocabulary**
- **Implemented and verified:** the defined acceptance criteria have been exercised and verified.
- **Implemented in parts:** code is merged, but the full domain acceptance criteria are not yet verified.
- **Approved — Not Implemented:** design is approved; implementation has not been verified.
- **Not Implemented:** no meaningful implementation has been verified on `main`.
- **Historical snapshot:** evidence was valid at the stated date but has not been rechecked against the current environment.

A directory, model, endpoint, or passing unit test alone does not establish that an entire module is complete.

## 3. Approved product and architecture decisions

### Product experience
- Backend: Django + Django REST Framework.
- Frontend: React + TypeScript + Vite.
- Database: PostgreSQL.
- Arabic and English are required, with RTL and LTR support.
- Light and dark themes are required, including Login and authenticated routes.
- Responsive behavior is required for mobile and desktop.
- The product is for board/committee members; surveys are the only planned public-facing capability.

### Accounts and authentication
- Login identifier is username + password.
- The custom User model has no email field. Email is not an optional login field and is not part of the account model.
- No public registration, OTP, invitations, verification codes, or email-based account activation.
- Exactly one platform Super Admin is provisioned internally and remains separate from committee membership and committee roles.
- Every committee member must have an account.
- Authorized administrators provision member accounts and issue a temporary password that is displayed once; only a password hash is stored.
- A temporary-password account must complete the forced password-change step before accessing normal application functionality.
- Password reset/change, account deactivation, and session revocation must enforce the approved session invalidation behavior.

### Committee roles and leadership positions
Technical roles and organizational positions are distinct.

- Committee roles: `ADMIN`, `DEPUTY_ADMIN`, and `MEMBER`.
- The four designated leadership seats are:
  - Chair → `ADMIN`
  - Deputy Chair → `DEPUTY_ADMIN`
  - Governorate Coordinator → `ADMIN`
  - Deputy Governorate Coordinator → `ADMIN`
- The three `ADMIN` seats have the same approved ADMIN permissions.
- Each designated leadership seat has at most one active holder; ordinary `MEMBER` memberships are not limited to one holder.
- `DEPUTY_ADMIN` has broader operational permissions than `MEMBER`, but remains below `ADMIN`.
- Member access remains assigned/record-scoped according to the approved permission policy.
- General report export remains restricted.
- Platform Super Admin remains separate from committee roles.
- Permission policy changes require explicit approval; implementation refactoring must preserve approved outcomes.

### Scope and data safeguards
- One current committee membership per account in this single-committee deployment.
- Historical memberships and finalized historical review snapshots must be retained.
- No destructive schema/data cleanup is implied by scope decisions.
- Trainer Evaluation remains distinct from Program Evaluation. Training Impact Measurement is not in scope.

## 4. Repository and implementation baseline

**Main branch at reconciliation:** `0dbd52edf9dba91dcffa500cc79f8fe024503840`.

Merged implementation milestones include:
- Custom username-only account model and authentication foundations.
- Platform Super Admin bootstrap and account security/lifecycle capabilities.
- IAM roles, permissions, membership structures, and member-account management APIs.
- Temporary-password issuance/forced-change lifecycle and administrator account actions.
- Append-only Audit Log backend and account-related audit events.
- Leadership-position uniqueness safeguards and last-Admin concurrency protection.
- Dedicated Members Management UI integrated with the IAM access API.
- Frontend theme provider and member-management localization/direction support.

Relevant merged pull requests:
- PR #1 — leadership position constraints.
- PR #8 — member account management API, bootstrap, and audit capabilities.
- PR #12 and PR #16 — audit log and audit/session hardening; their changes are included in the merged history.
- PR #17 — last-Admin concurrency protection.
- PR #18 — Members Management UI.
- PR #19 — dedicated Members Management screen polish.
- PR #20 — README reconciliation.

All items above are merged to `main`; this does not imply production deployment or complete acceptance of the corresponding whole domain.

## 5. Backend implementation status

### Accounts and authentication
- Custom username-only Django User model exists; email is intentionally absent.
- Platform Super Admin bootstrap is implemented.
- Username/password login, logout, and current-user access are implemented.
- Account lifecycle includes temporary-password issuance, forced password change, administrator reset/deactivation actions, and session revocation capabilities.
- The exact end-to-end security behavior must continue to be covered by API-level tests and acceptance checks; do not infer production deployment from merged code.

### IAM and Members Management
- Organizational positions, committee memberships, technical roles, permission catalog, membership-role assignments, and member-level permission grants are represented in the implementation.
- Member account provisioning and administrator account-management APIs are merged.
- A dedicated Members Management screen is merged, with permission-aware access and Arabic/English presentation.
- Leadership-seat uniqueness and protection against concurrent removal of the last active Admin are implemented and tested in CI.
- The complete permission policy and all role/resource combinations still require a final acceptance pass. Preserve the approved role semantics when consolidating or changing authorization internals.

### Audit Log
- Append-only audit backend structures/services and account-related event coverage are merged.
- Do not describe the full Audit Log module as complete until cross-module event coverage, review workflows, and any required UI have been accepted.

### Foundation
- Backend project foundations and frontend theme infrastructure exist.
- Full shared shell, localization coverage, RTL/LTR behavior across every module, common notifications/error patterns, and settings experience still require end-to-end verification.

## 6. Frontend status

- React + TypeScript + Vite application is present.
- Login and authenticated identity/session experiences are implemented.
- A dedicated Members Management screen is merged and integrated with its APIs.
- Light/Dark theme infrastructure exists; application-wide visual acceptance across every route remains outstanding.
- Arabic/English and RTL/LTR support exists in the member-management experience; do not assume every future module is already localized.
- A complete dashboard and all nine module experiences are not yet implemented.
- Mobile and desktop behavior must be accepted for each module as it is delivered.

## 7. Database and migration status

The previously recorded database inspection is a **historical snapshot dated 2026-12-16**, not a fresh verification of the database on the reconciliation date.

That snapshot recorded:
- Supabase PostgreSQL 17 in the Frankfurt region.
- 17 tables in the `public` schema.
- 24 rows in Django's migration history table.
- 5 organizational positions, 3 committee roles, and 69 permission rows seeded.
- One platform Super Admin user and no committee memberships at the time of that snapshot.
- RLS enabled on the inspected tables, with no RLS policies present at that time.

**Current-state boundary:** the database has not been re-inspected as part of this documentation update. Do not present those counts or RLS details as current facts until a fresh read-only inspection confirms them.

- Django's migration history is the record of application migrations applied by Django.
- CI migration checks validate model/migration consistency in the CI environment; they do not prove that production migrations were applied.
- No production migration, SQL mutation, seed operation, RLS change, or Supabase schema change is authorized by this document.

## 8. Testing, CI, and pull-request status

- Main CI run #229 completed successfully after the prior application merges.
- PR #20 CI run #230 completed successfully: frontend build, backend tests, Django system check, and migration consistency check all passed.
- PR #20 was merged into `main` on 2026-12-17. Its merge commit is `0dbd52edf9dba91dcffa500cc79f8fe024503840`.
- The repository's current code and documentation baseline is the `main` commit stated at the top of this file.
- CI uses an isolated test environment. A successful CI run is not evidence of a production deployment or production database mutation.
- No open PR is implied by the historical PR list above; consult GitHub for live PR status.

## 9. Documentation reconciliation register

The following documents require review and reconciliation in the agreed one-document-at-a-time workflow:

| Document | Reconciliation requirement |
|---|---|
| `README.md` | Reconciled in PR #20 and merged. |
| `docs/TR-HUB-V3-MASTER-BASELINE-v1.0.md` | This reconciliation: align scope, implementation status, PR history, and historical database caveat. |
| `docs/IMPLEMENTATION-ROADMAP.md` | Replace stale unchecked items and open-PR references with the verified current state and approved next sequence. |
| `docs/DECISIONS-BASELINE.md` | Replace “email optional” with the approved username-only/no-email-field decision. |
| `docs/IAM-PHYSICAL-DATABASE-DESIGN-v1.0.md` | Distinguish current merged implementation and historical applied migrations from approved future design; do not imply a production migration occurred during this work. |
| Other detailed IAM design/matrix/catalog documents | Preserve approved permission semantics and reconcile only stale approval/status wording when their turn is reached. |

This Master Baseline is authoritative for project scope and high-level implementation status. Detailed IAM matrices/catalogs remain authoritative for permission semantics and exact permission codes.

## 10. Approved delivery sequence

1. Reconcile repository documentation one document at a time. Finish, verify, and close each PR before opening the next documentation PR.
2. Complete acceptance of Foundation and IAM, including role/resource authorization coverage and the account lifecycle security checks.
3. Complete the shared application foundation: full Arabic/English and RTL/LTR coverage, theme acceptance across all routes, responsive shell, common notifications, error handling, and UI primitives.
4. Implement the nine approved modules in dependency order, with API authorization, tests, and acceptance checks included in each module.
5. Reassess deployment readiness separately, including a fresh read-only database/RLS review and an explicitly approved deployment/migration plan.

## 11. Change control and safety gates

- Review the full diff and required CI before merging any PR.
- Do not merge a PR without explicit project-owner approval.
- Do not treat PR-only code as merged implementation.
- Do not change approved role/permission policy under the guise of refactoring.
- Do not create/apply production migrations, seed production records, alter RLS, or run destructive SQL without separate explicit approval for that database operation.
- Keep V2 unchanged.
- Reconcile documentation one document at a time; do not accumulate multiple open documentation PRs.
- Update this file when a verified implementation milestone, approved decision, database state, or delivery sequence changes.

## 12. Approval and history

- **v1.0 — 2026-12-16:** Original project owner-approved Master Project Baseline.
- **v1.0 reconciliation — 2026-12-17:** Updated implementation and PR status through merged PR #20; clarified historical database evidence and the distinction between merged code, CI verification, and production state.
- This reconciliation is documentation-only. It does not authorize production database mutations, deployment, or automatic PR merges.
