# TR Hub V3 — Implementation Roadmap

**Status:** Approved delivery roadmap; repository status reconciled through merged PR #39 and the Master Project Baseline  
**Last reconciled:** 2026-12-18  
**Authoritative scope/status reference:** [Master Project Baseline v1.0](TR-HUB-V3-MASTER-BASELINE-v1.0.md)  
**Repository baseline:** `main` at `2ce3b9e7d5cbf6cc9967585ad4e75c29e950b310` (merged PR #39; Main CI run #309 passed)

This roadmap records merged milestones separately from work that remains incomplete or still requires acceptance verification. A passing CI run verifies the tested code in that run; it does not establish production deployment or full module acceptance. The repository baseline is the commit against which this reconciliation was checked; update it when a later verified main-branch change materially changes this roadmap.

## 1. Verified merged milestones

### Repository and foundations
- [x] Independent V3 repository and project structure.
- [x] Django backend and React/TypeScript/Vite frontend.
- [x] Docker Compose development orchestration and environment template.
- [x] Foundation backend app, public status endpoint, and focused configuration/status tests.
- [x] Backend Arabic/English defaults and Africa/Cairo timezone configuration are present and tested.
- [x] Frontend Light/Dark theme-provider infrastructure and system-preference fallback exist; full approved theme behavior remains open.
- [x] Login and authenticated identity/session experience exists.
- [ ] Complete Foundation services and APIs, account-persisted preferences, shared shell, notifications, reference data, and responsive/accessibility acceptance (tracked in the Foundation Acceptance Matrix).

### Accounts and IAM
- [x] Custom username-only Django User model; email field is intentionally absent.
- [x] Internal platform Super Admin bootstrap and separation from committee roles.
- [x] Username/password login, logout, and current-user endpoints.
- [x] IAM organizational positions, committee memberships, roles, permissions, and grants.
- [x] Member account-management APIs and administrator provisioning/actions.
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
- [x] PR #12 and PR #16 merged: Audit Log integration and audit/session hardening.
- [x] PR #17 merged: last-Admin concurrency protection.
- [x] PR #18 merged: Members Management UI.
- [x] PR #19 merged: Members Management screen polish.
- [x] PR #20 merged: README reconciliation.
- [x] PR #21 merged: initial Master Project Baseline reconciliation.
- [x] PR #22 merged: Implementation Roadmap reconciliation.
- [x] PR #23 merged: username-only identity baseline clarification.
- [x] PR #24 merged: IAM Physical Database Design reconciliation.
- [x] PR #25 merged: approved IAM policy and implementation-notes alignment.
- [x] PR #26 merged: Master Project Baseline reconciliation through PR #25.
- [x] PR #27 merged: Implementation Roadmap reconciliation through PR #26.
- [x] PR #28 merged: consolidated Decisions Baseline, Implementation Roadmap, and Master Project Baseline reconciliation through PR #27.
- [x] Main CI run [#50004948903](https://github.com/mohamedsalah554/Tr-Hub-V3/actions/runs/50004948903) passed on the PR #28 merge commit: backend and frontend jobs both completed successfully.

The PR history above records merged repository changes; it does not imply production deployment or full acceptance of the corresponding domain.

## 2. Implemented in parts / acceptance still required

- [ ] Implement and accept Foundation against the approved Parts 00–07 logical design. Current code contains only the Foundation app/status endpoint, backend locale/timezone configuration, initial frontend shell/theme pieces, and narrow tests; System Settings, persisted user preferences, complete shared shell, notifications, Reference Data Management, and full responsive/accessibility acceptance remain open.
- [ ] Complete end-to-end acceptance of IAM authorization across every approved role/resource/action combination.
- [ ] Review the canonical permission-evaluation path and verify parity with the approved permission matrix; do not change policy semantics.
- [ ] Verify account lifecycle security end to end: forced-change restrictions, password reset/change, deactivation, session-version enforcement, and global session invalidation.
- [ ] Verify temporary-password handling, including one-time display and non-persistence of plaintext.
- [ ] Complete cross-module Audit Log event coverage and determine/implement the required user-facing review experience.
- [ ] Implement the approved Arabic/English translation resolver, module-owned translation resources, account-persisted language preference, and centralized formatting service; verify RTL/LTR across the full application.
- [ ] Implement the approved Light/Dark/System preference model with account persistence and centralized design tokens; verify all authenticated routes.
- [ ] Implement the approved shared application shell, global navigation, shared states, Notification Center, error contract, and general Reference Data service/UI.
- [ ] Complete the 15-area Foundation responsive/accessibility acceptance matrix across delivered screens and all nine modules as they become available.
- [ ] Add a dedicated frontend test strategy; current CI runs the production build but no frontend test/lint command is configured.

## 3. Approved work not yet implemented

The following modules remain approved in scope but have no completed domain implementation verified on `main`:

- [ ] Planning & Projects.
- [ ] Training Management.
- [ ] Surveys Management.
- [ ] Trainers Management.
- [ ] Evaluation & Performance Management.

Members Management and Audit Log have partial merged implementations as described above; do not list them as wholly unimplemented or wholly complete.

## 4. Documentation reconciliation sequence

The current Foundation documentation reconciliation is being consolidated into one documentation-only PR on branch `docs/foundation-logical-design-v1`. The changes remain unmerged until the complete diff is reviewed and the project owner explicitly approves the PR. Future unrelated documentation changes should still use a bounded scope.

- [x] README — PR #20, merged.
- [x] Master Project Baseline v1.0 — PR #26, merged; reconciled through PR #25.
- [x] Implementation Roadmap — reconciled through PR #27; repository baseline and merged history updated.
- [x] Decisions Baseline — reconciled through PR #30 and the later membership end-details clarification; detailed hybrid IAM policy approved.
- [x] Master Project Baseline — PR #28 merged; verified main baseline through PR #27 and documentation status reconciled.
- [x] IAM Physical Database Design — PR #24, merged.
- [x] IAM Logical Design, Permission Matrix, and Permission Catalog — PR #25, merged; approved IAM policy and implementation notes aligned.
- [ ] Foundation Logical Design v1.0 — created on `docs/foundation-logical-design-v1`; pending documentation PR.
- [ ] Foundation & IAM Acceptance Matrix v1.0 — Foundation sections expanded against current code and CI evidence on `docs/foundation-logical-design-v1`; IAM policy sections retained; pending documentation PR.
- [ ] Master Project Baseline and Implementation Roadmap — Foundation status and current Main CI evidence reconciled on `docs/foundation-logical-design-v1`; pending documentation PR.
- [ ] Decisions Baseline — add a concise pointer to the approved Foundation logical design; pending documentation PR.

This register tracks documentation reconciliation, not implementation completion. The Master Project Baseline is authoritative for overall scope and high-level status; detailed IAM documents remain authoritative for IAM semantics and exact permission codes.

## 5. Approved delivery sequence

1. Preserve the approved IAM semantics and close any remaining IAM acceptance gates recorded in the IAM matrix.
2. Complete Foundation technical design for each implementation slice, beginning with shared service contracts and persistence boundaries; the approved logical design is the source of intended behavior, not a substitute for technical design.
3. Implement Foundation incrementally in dependency order: shared configuration/preferences and localization/theme foundations; application shell and shared states; notifications/error handling; general reference data; then cross-module responsive/accessibility acceptance. Keep each slice separately tested and reviewed.
4. Integrate each of the nine modules with Foundation services and IAM as that module is implemented; do not create duplicate cross-cutting services inside modules.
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
- Keep documentation PRs bounded; consolidate related baseline consistency updates when they can be reviewed safely together.
- Structured membership end details are approved for scoped implementation. Do not expand into historical memberships or a new suspension workflow. The hybrid `RolePermission` policy remains subject to its own approved implementation scope.

## 8. Approval and history

- **v1.0 — 2026-12-16:** Original project-owner-approved Implementation Roadmap.
- **v1.0 reconciliation — 2026-12-17 (PR #22):** Reconciled the roadmap with the merged implementation state at that time.
- **v1.0 reconciliation — 2026-12-17 (PR #27):** Aligns the repository baseline and merged PR history through PR #26, refreshes the documentation reconciliation register, and records the verified CI evidence while preserving the approved scope, delivery sequence, and production safety gates.
- **v1.0 reconciliation — 2026-12-17 (PR #28, merged):** Consolidated the remaining Decisions Baseline and Master Project Baseline consistency updates against merged PR #27.
- **v1.0 post-merge reconciliation — 2026-12-17 (PR #29, merged):** Records the PR #28 merge commit and successful post-merge CI.
- **v1.0 policy reconciliation — 2026-12-17 (PR #30, merged), later clarified:** Records the hybrid role-permission target model and the clarified membership end-details behavior; broader lifecycle changes are not in scope.
- **v1.0 Foundation documentation reconciliation — 2026-12-18 (branch `docs/foundation-logical-design-v1`, pending PR):** Adds the consolidated Foundation logical design, current implementation acceptance matrix, and reconciles roadmap milestones with Main commit `2ce3b9e7d5cbf6cc9967585ad4e75c29e950b310` and CI run #309.
- This reconciliation is documentation-only. It does not authorize production database mutations, deployment, or automatic PR merges.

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
