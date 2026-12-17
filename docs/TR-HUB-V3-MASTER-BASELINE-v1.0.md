# TR Hub V3 — Master Project Baseline v1.0

**Status:** Approved project baseline; reconciled through merged PR #34  
**Reconciliation date:** 2026-12-17  
**Repository:** `mohamedsalah554/Tr-Hub-V3`  
**Main baseline commit at reconciliation:** `f67f5a63305b2b0160c435a45df76a5854d3773d`  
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
- The one-to-one membership relationship and existing activate/deactivate behavior are intentional. Structured end details (reason, optional decision/approver information, notes, actor, timestamp, and audit metadata) are implemented and merged in PR #34. No historical-membership/rejoin or new suspension-history workflow is planned.
- Preserve finalized annual performance-review snapshots and historical records. No destructive schema/data cleanup is implied by scope decisions.
- Trainer Evaluation remains distinct from Program Evaluation. Training Impact Measurement is not in scope.

## 4. Repository and implementation baseline

**Verified `main` commit at this reconciliation:** `f67f5a63305b2b0160c435a45df76a5854d3773d` (squash merge of PR #34).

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
- [PR #32](https://github.com/mohamedsalah554/Tr-Hub-V3/pull/32) — hybrid role-permission resolver, role customization and individual grant APIs, audit integration, and migration.
- [PR #33](https://github.com/mohamedsalah554/Tr-Hub-V3/pull/33) — role transition API/UI and revocation of prior individual grants.
- [PR #34](https://github.com/mohamedsalah554/Tr-Hub-V3/pull/34) — structured membership end details, validation, API/UI, audit metadata, and migration.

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
- The permission resolver combines immutable code-defined `ROLE_BASELINES` and per-role envelopes with database-backed `RolePermission` customizations and membership-specific grants.
- Role-customization GET/PUT/DELETE APIs, individual-grant GET/POST/DELETE APIs, role-change API, authorization checks, and Audit Log integration are merged. The dedicated frontend for role-customization and individual-grant administration remains open.
- The approved policy excludes a quarterly review reminder/workflow. Existing optional `expires_at` values are evaluated by the resolver; no separate scheduled expiry workflow or expiry-specific audit event is included in the current scope.
- Member account provisioning and administrator account-management APIs are merged.
- A dedicated Members Management screen is merged and integrated with the IAM APIs.
- Leadership-seat uniqueness and protection against concurrent removal of the last active Admin are implemented and have corresponding tests.
- Hybrid role-permission resolution, role customization APIs, individual-grant APIs, and role transitions are merged through PRs #32 and #33.
- Structured membership end details and the corresponding API/UI/migration are merged in PR #34.
- The approved permission policy is documented in the IAM Logical Design, Permission Matrix, and Permission Catalog. Position-list read access is separated from assignment through `iam.positions.view` and `iam.positions.assign`. Full endpoint/resource/action acceptance remains outstanding.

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

- The verified `main` commit at this reconciliation is `f67f5a63305b2b0160c435a45df76a5854d3773d` (PR #34 squash merge).
- Main CI run [#50031589071](https://github.com/mohamedsalah554/Tr-Hub-V3/actions/runs/50031589071), after PR #34, completed successfully; Backend and Frontend jobs both passed.
- PRs #28–#34 are merged and closed. PR #32 delivered hybrid permission resolution and APIs; PR #33 delivered role transitions; PR #34 delivered structured membership end details. PR #34 is the current `main` baseline stated above.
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
| `docs/DECISIONS-BASELINE.md` | Reconciled with merged hybrid resolver/APIs, membership end-details, excluded quarterly review workflow, and position-list authorization issue. |
| `docs/IAM-PHYSICAL-DATABASE-DESIGN-v1.0.md` | Reconciled with merged IAM migrations and source implementation through PR #34. |
| IAM Logical Design, Permission Matrix, and Permission Catalog | Reconciled with merged hybrid resolver/APIs and current permission semantics through PR #34. |
| `docs/FOUNDATION-IAM-ACCEPTANCE-MATRIX-v1.0.md` | Updated to distinguish implemented APIs, remaining UI/acceptance work, and the open position-list permission issue. |

This Master Baseline is authoritative for project scope and high-level implementation status. Detailed IAM design, matrix, and catalog documents remain authoritative for IAM semantics and exact permission codes. Where an implementation or acceptance item remains open, no code or database change may be inferred from documentation approval.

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
- Complete the structured membership end-details change under its approved scope; do not expand into historical memberships or suspension-history workflow. Implement the hybrid `ROLE_BASELINES` + `RolePermission` policy only through its separately approved scope.
- Update this file when a verified implementation milestone, approved decision, database state, or delivery sequence changes.

## 12. Approval and history

- **v1.0 — 2026-12-16:** Original project-owner-approved Master Project Baseline.
- **v1.0 reconciliation — 2026-12-17 (PR #21):** Reconciled the initial baseline through PR #20 and documented historical database evidence.
- **v1.0 reconciliation — 2026-12-17 (PR #26):** Aligns the repository baseline and merged implementation history through PR #25, clarifies IAM implementation boundaries and the two open decisions, and updates the documentation reconciliation register.
- **v1.0 reconciliation — 2026-12-17 (PR #28, merged):** Updates the verified repository baseline through PR #27, records PR #26 and PR #27 in the merged history, and aligns the central decision register and documentation reconciliation status.
- **v1.0 post-merge reconciliation — 2026-12-17 (PR #29, merged):** Records the PR #28 squash merge commit and successful post-merge Main CI run, updates the documentation register, and advances the delivery sequence to Foundation and IAM acceptance.
- **v1.0 membership end-details and hybrid role-permission clarification — 2026-12-17:** Retains the one-to-one membership and current activation behavior, records the structured end-details scope, and keeps the hybrid `ROLE_BASELINES` + controlled `RolePermission` target model.
- **v1.0 IAM implementation reconciliation — 2026-12-17 (PR #32–#34):** Records merged hybrid resolver/APIs, role transitions, structured membership end details, and successful post-merge CI. This documentation reconciliation updates status only; it does not authorize production database mutations, deployment, or automatic PR merges.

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
