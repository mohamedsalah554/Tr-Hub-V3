# TR Hub V3 — Master Project Baseline v1.0

**Status:** Approved project baseline; reconciled through merged PR #28  
**Reconciliation date:** 2026-12-17  
**Repository:** `mohamedsalah554/Tr-Hub-V3`  
**Main baseline commit at reconciliation:** `3cd4274ee50da770303e1906a57ad57bb547caa1`  
**Purpose:** Single source of truth for approved scope, decisions, verified implementation status, repository evidence, database-state caveats, and the next delivery sequence.

> This document distinguishes approved design, code merged into `main`, CI verification, and production database state. Passing CI does not prove production deployment or production database changes.

## 1. Project identity and scope

- Product: TR Hub V3 — Training & Development Management System.
- V3 is an independent implementation. V2 is reference-only; no automatic copying of code, schema, migrations, or data.
- The system serves one Training & Development Committee in Qalyubia.
- No multi-committee or multi-governorate tenancy is included in this phase.
- Exactly the nine approved modules below are in scope. No additional modules are authorized in this phase.
- Training Impact Measurement is not an active module.
- Development and CI use test/demo data unless a separately approved deployment decision says otherwise.

## 2. Approved module scope and current status

| # | Module | Current status on `main` | Evidence / boundary |
|---:|---|---|---|
| 1 | Foundation | Partially implemented | Django project foundation, authentication shell, and frontend theme infrastructure exist. Complete shared application-shell, settings, localization, common UI, and responsive acceptance remain outstanding. |
| 2 | Identity & Access Management (IAM) | Implemented in parts | Username-only accounts, platform Super Admin bootstrap, roles, permission catalog, committee memberships, grants, authorization helpers, and account/session lifecycle capabilities exist. Full end-to-end authorization and security acceptance remain outstanding. |
| 3 | Members Management | Implemented in parts | Member account-management API and dedicated UI are merged, including provisioning and administrator account actions. Full workflow and integration acceptance remain outstanding. |
| 4 | Planning & Projects | Approved — not implemented | No completed domain implementation verified on `main`. |
| 5 | Training Management | Approved — not implemented | No completed domain implementation verified on `main`. |
| 6 | Surveys Management | Approved — not implemented | No completed domain implementation verified on `main`. |
| 7 | Trainers Management | Approved — not implemented | No completed domain implementation verified on `main`. |
| 8 | Evaluation & Performance Management | Approved — not implemented | No completed domain implementation verified on `main`. |
| 9 | Audit Log | Backend implemented in parts | Append-only backend structures and account/security-related events are merged. Complete cross-module event coverage and the user-facing review experience remain outstanding. |

**Status vocabulary**
- **Implemented and accepted:** the defined acceptance criteria have been exercised and accepted.
- **Implemented in parts:** code is merged, but full domain acceptance is not yet verified.
- **Approved — not implemented:** design is approved; implementation has not been verified on `main`.
- **Not implemented:** no meaningful implementation has been verified on `main`.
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
- The product is for committee/board members; surveys are the only planned public-facing capability.

### Accounts and authentication
- Login identifier is username + password.
- The custom User model has no email field. Email is not an optional login field and is not part of the account model.
- No public registration, OTP, invitations, verification codes, or email-based account activation.
- Exactly one Platform Super Admin is provisioned internally and remains separate from committee membership and committee roles.
- Every committee member must have an account.
- Authorized administrators provision member accounts and issue a temporary password displayed once; only a password hash is stored.
- A temporary-password account must complete the forced-password-change step before accessing normal application functionality.
- Password reset/change, account deactivation, and session revocation must enforce the approved session-invalidation behavior.

### Committee roles, platform authority, and leadership positions
Technical roles and organizational positions are distinct.

- Committee roles: `ADMIN`, `DEPUTY_ADMIN`, and `MEMBER`.
- The four designated leadership seats are:
  - Chair → `ADMIN`
  - Deputy Chair → `DEPUTY_ADMIN`
  - Governorate Coordinator → `ADMIN`
  - Deputy Governorate Coordinator → `ADMIN`
- The three `ADMIN` seats have the same approved committee-administration permission baseline.
- Each designated leadership seat has at most one active holder; ordinary `MEMBER` memberships are not limited to one holder.
- `DEPUTY_ADMIN` has broader operational permissions than `MEMBER`, but remains below `ADMIN`.
- Member access is assigned and record-scoped according to the approved permission policy.
- General report export remains restricted and requires an explicit grant.
- Platform Super Admin is separate from committee roles and membership. It has all permissions in the approved catalog, including committee and platform capabilities, except structurally prohibited actions such as deleting immutable Audit Log records.
- Committee Admins manage committee operations; they do not receive platform security configuration or Audit Log configuration permissions.
- Permission policy changes require explicit approval; implementation refactoring must preserve approved outcomes.

### Scope and data safeguards
- The current implementation still models one committee membership per account and does not yet implement the approved historical membership lifecycle. The product decision is approved; schema, API, audit, session, and test implementation remain pending separate authorization.
- Preserve finalized annual performance-review snapshots and historical records. No destructive schema/data cleanup is implied by scope decisions.
- Trainer Evaluation remains distinct from Program Evaluation. Training Impact Measurement is not in scope.

## 4. Repository and implementation baseline

**Verified `main` commit at this reconciliation:** `3cd4274ee50da770303e1906a57ad57bb547caa1` (squash merge of PR #28).

The following implementation milestones are merged into `main`:

- Custom username-only account model and authentication foundations.
- Internal Platform Super Admin bootstrap, separate from committee membership.
- IAM roles, permissions, committee membership structures, authorization helpers, and member-level permission grants.
- Member account-management APIs, temporary-password issuance/forced-change capabilities, and administrator account actions.
- Append-only Audit Log backend foundations and account/security-related audit events.
- Leadership-position occupancy safeguards and last-active-Admin concurrency protection.
- Dedicated Members Management UI integrated with IAM access APIs, including Arabic/English presentation and direction handling.
- Frontend theme-provider infrastructure and authenticated application-shell foundations.

Relevant merged pull requests:
- [PR #1](https://github.com/mohamedsalah554/Tr-Hub-V3/pull/1) — one active holder per leadership position.
- [PR #8](https://github.com/mohamedsalah554/Tr-Hub-V3/pull/8) — database-backed member account-management API, bootstrap, and audit foundations.
- [PR #12](https://github.com/mohamedsalah554/Tr-Hub-V3/pull/12) and [PR #16](https://github.com/mohamedsalah554/Tr-Hub-V3/pull/16) — Audit Log integration and audit/session hardening.
- [PR #17](https://github.com/mohamedsalah554/Tr-Hub-V3/pull/17) — concurrent deactivation protection for the last active Admin.
- [PR #18](https://github.com/mohamedsalah554/Tr-Hub-V3/pull/18) — Members Management UI and IAM API integration.
- [PR #19](https://github.com/mohamedsalah554/Tr-Hub-V3/pull/19) — Members Management screen polish.
- [PR #20](https://github.com/mohamedsalah554/Tr-Hub-V3/pull/20) — README reconciliation.
- [PR #21](https://github.com/mohamedsalah554/Tr-Hub-V3/pull/21) — Master Project Baseline reconciliation.
- [PR #22](https://github.com/mohamedsalah554/Tr-Hub-V3/pull/22) — Implementation Roadmap reconciliation.
- [PR #23](https://github.com/mohamedsalah554/Tr-Hub-V3/pull/23) — username-only identity baseline clarification.
- [PR #24](https://github.com/mohamedsalah554/Tr-Hub-V3/pull/24) — IAM physical database design reconciliation.
- [PR #25](https://github.com/mohamedsalah554/Tr-Hub-V3/pull/25) — approved IAM policy and implementation-notes alignment.
- [PR #26](https://github.com/mohamedsalah554/Tr-Hub-V3/pull/26) — Master Project Baseline reconciliation through PR #25.
- [PR #27](https://github.com/mohamedsalah554/Tr-Hub-V3/pull/27) — Implementation Roadmap reconciliation through PR #26.
- [PR #28](https://github.com/mohamedsalah554/Tr-Hub-V3/pull/28) — consolidated Decisions Baseline, Implementation Roadmap, and Master Project Baseline reconciliation through PR #27.

All listed pull requests are merged. PR #26 and PR #27 are included in the verified repository history. This does not imply production deployment or full acceptance of the corresponding domain.

## 5. Backend implementation status

### Accounts and authentication
- Custom username-only Django User model exists; email is intentionally absent.
- Internal Platform Super Admin bootstrap is implemented.
- Username/password login, logout, and current-user access are implemented.
- Account lifecycle capabilities include temporary-password issuance, forced password change, administrator reset/deactivation actions, and session revocation.
- Session-version middleware is present. Its end-to-end behavior across authenticated requests and all invalidation paths remains subject to security acceptance.
- Do not infer production deployment from merged code or CI.

### IAM and Members Management
- Organizational positions, committee memberships, technical roles, permission catalog, membership-role assignments, and member-level permission grants are represented in the implementation.
- The current permission resolver uses code-defined `ROLE_BASELINES`; the `RolePermission` database model exists, but database customizations are not yet active.
- The project owner approved a hybrid target model: immutable code-defined `ROLE_BASELINES` guardrails plus controlled database-backed role-permission customization through `RolePermission`. The exact customization envelope, add/remove semantics, management authority, and activation rules remain to be specified before implementation.
- Member account provisioning and administrator account-management APIs are merged.
- A dedicated Members Management screen is merged and integrated with the IAM APIs.
- Leadership-seat uniqueness and protection against concurrent removal of the last active Admin are implemented and have corresponding tests.
- The approved permission policy is documented in the IAM Logical Design, Permission Matrix, and Permission Catalog. Full endpoint/resource/action acceptance remains outstanding.

### Audit Log
- Append-only audit backend structures and account/security-related event coverage are merged.
- Audit records are protected against ordinary update and deletion through the current model/queryset safeguards.
- Do not describe the full Audit Log module as complete until cross-module event coverage, review workflows, and required UI have been accepted.

### Foundation
- Backend project foundations, authentication foundations, frontend theme infrastructure, and application-shell elements exist.
- Full shared shell, localization coverage, RTL/LTR behavior across every module, common notifications/error patterns, settings experience, and responsive behavior still require end-to-end verification.

## 6. Frontend status

- React + TypeScript + Vite application is present.
- Login and authenticated identity/session experiences are implemented.
- A dedicated Members Management screen is merged and integrated with its APIs.
- Light/Dark theme infrastructure exists; application-wide visual acceptance across every route remains outstanding.
- Arabic/English and RTL/LTR support exists in the Members Management experience; do not assume every future module is already localized.
- A complete dashboard and all nine module experiences are not yet implemented.
- Mobile and desktop behavior must be accepted for each module as it is delivered.

## 7. Database and migration status

The previously recorded database inspection is a **historical snapshot dated 2026-12-16**, not a fresh verification of the database on the reconciliation date.

That snapshot recorded:
- Supabase PostgreSQL 17 in the Frankfurt region.
- 17 tables in the `public` schema.
- 24 rows in Django's migration history table.
- 5 organizational positions, 3 committee roles, and 69 permission rows seeded.
- One Platform Super Admin user and no committee memberships at the time of that snapshot.
- RLS enabled on the inspected tables, with no RLS policies present at that time.

**Current-state boundary:** the database has not been re-inspected as part of this reconciliation. Do not present those counts or RLS details as current facts until a fresh read-only inspection confirms them.

- Django's migration history is the record of application migrations applied by Django.
- CI migration checks validate model/migration consistency in the CI environment; they do not prove that production migrations were applied.
- No production migration, SQL mutation, seed operation, RLS change, or Supabase schema change is authorized by this document.

## 8. Testing, CI, and pull-request status

- The verified `main` commit at this reconciliation is `3cd4274ee50da770303e1906a57ad57bb547caa1`.
- Main CI run [#49996303110](https://github.com/mohamedsalah554/Tr-Hub-V3/actions/runs/49996303110), on that exact commit, completed successfully; Backend and Frontend jobs both passed.
- PR #28 is merged and closed. Its squash merge commit is the current `main` baseline stated above.
- The repository had no open pull requests when this reconciliation began; recheck GitHub for live status after this documentation PR.
- CI success confirms only the checks executed in that CI run. It does not establish full end-to-end acceptance, production deployment, or production database mutation.
- Recheck GitHub for live PR and CI status before relying on this historical repository snapshot for a later change.

## 9. Documentation reconciliation register

Related baseline documents are reconciled together when a single bounded review can establish consistency across them. Current register:

| Document | Status at this reconciliation |
|---|---|
| `README.md` | Reconciled and merged in PR #20. |
| `docs/TR-HUB-V3-MASTER-BASELINE-v1.0.md` | Reconciled through merged PR #28; verified main baseline, CI evidence, PR history, and delivery sequence updated. |
| `docs/IMPLEMENTATION-ROADMAP.md` | Reconciled through merged PR #28; repository baseline, merged PR history, and next delivery sequence updated. |
| `docs/DECISIONS-BASELINE.md` | Username-only identity correction from PR #23 retained; membership lifecycle approved and documented; hybrid `ROLE_BASELINES` + controlled `RolePermission` customization model approved; implementation policy details remain open. |
| `docs/IAM-PHYSICAL-DATABASE-DESIGN-v1.0.md` | Reconciled with implementation evidence in PR #24. |
| IAM Logical Design, Permission Matrix, and Permission Catalog | Reviewed and aligned with approved IAM policy and implementation notes in PR #25. |

This Master Baseline is authoritative for project scope and high-level implementation status. Detailed IAM design, matrix, and catalog documents remain authoritative for IAM semantics and exact permission codes. Where a product decision is explicitly marked open, no implementation or document may silently resolve it.

## 10. Approved delivery sequence

1. Complete Foundation and IAM acceptance, including role/resource authorization coverage and account-lifecycle security checks.
2. Complete the shared application foundation: full Arabic/English and RTL/LTR coverage, theme acceptance across all routes, responsive shell, common notifications, error handling, and reusable UI primitives.
3. Implement the remaining approved modules in dependency order, with API authorization, tests, and acceptance checks included in each module.
4. Reassess deployment readiness separately, including a fresh read-only database/RLS review and an explicitly approved deployment/migration plan.

The exact order of remaining domain modules must follow their approved dependencies and be confirmed before implementation begins. This roadmap does not authorize new modules or change the approved scope.

## 11. Change control and safety gates

- Review the full diff and required CI before merging any PR.
- Do not merge a PR without explicit project-owner approval.
- Do not treat PR-only code as merged implementation.
- Do not change approved role/permission policy under the guise of refactoring.
- Do not create/apply production migrations, seed production records, alter RLS, or run destructive SQL without separate explicit approval for that database operation.
- Keep V2 unchanged.
- Keep documentation PRs bounded and reviewable; consolidate related baseline consistency updates when appropriate.
- Implement the approved membership lifecycle only through a separately scoped and approved code/database change; implement the approved hybrid `ROLE_BASELINES` + `RolePermission` model only after its detailed policy and separate code/database approval.
- Update this file when a verified implementation milestone, approved decision, database state, or delivery sequence changes.

## 12. Approval and history

- **v1.0 — 2026-12-16:** Original project-owner-approved Master Project Baseline.
- **v1.0 reconciliation — 2026-12-17 (PR #21):** Reconciled the initial baseline through PR #20 and documented historical database evidence.
- **v1.0 reconciliation — 2026-12-17 (PR #26):** Aligns the repository baseline and merged implementation history through PR #25, clarifies IAM implementation boundaries and the two open decisions, and updates the documentation reconciliation register.
- **v1.0 reconciliation — 2026-12-17 (PR #28, merged):** Updates the verified repository baseline through PR #27, records PR #26 and PR #27 in the merged history, and aligns the central decision register and documentation reconciliation status.
- **v1.0 post-merge reconciliation — 2026-12-17 (PR #29, proposed):** Records the PR #28 squash merge commit and successful post-merge Main CI run, updates the documentation register, and advances the delivery sequence to Foundation and IAM acceptance.
- **v1.0 membership lifecycle and hybrid role-permission decision reconciliation — 2026-12-17 (PR #30, proposed):** Records the approved membership lifecycle/rejoining rules and hybrid `ROLE_BASELINES` + controlled `RolePermission` target model in the decision register, IAM logical/physical target designs, and Foundation & IAM acceptance matrix. The current implementation remains unchanged.
- This reconciliation is documentation-only. It does not authorize production database mutations, deployment, or automatic PR merges.
