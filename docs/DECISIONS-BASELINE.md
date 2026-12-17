# TR Hub V3 — Approved Baseline

## Product boundary
- V3 is a new, independent codebase. V2 remains preserved and read-only for reference.
- The system serves one Training & Development Committee in Qalyubia.
- The approved nine-module scope and order are fixed for this phase; no additional modules are introduced without an explicit scope decision.
- No active Training Impact Measurement module.
- No automatic copying of V2 code, schema, migrations, or data.

## Identity and access
- Exactly one platform `SUPER_ADMIN`, created only through an internal bootstrap operation.
- The platform Super Admin is not a committee member and is outside committee role assignment.
- Four committee leadership accounts: Chair (`ADMIN`), Deputy Chair (`DEPUTY_ADMIN`), Governorate Coordinator (`ADMIN`), Deputy Governorate Coordinator (`ADMIN`).
- Other committee users receive `MEMBER` access with assigned permissions.
- Organizational positions and technical system roles are separate concepts.
- Login is username + password. The account model is username-only: there is no email field, and email is not an optional login or account attribute.
- No OTP, invitation code, verification code, or public registration.
- Display name mirrors username by default.
- Member + account + membership + role provisioning must be atomic.

## Technology and experience
- Backend: Django + Django REST Framework.
- Frontend: React + TypeScript + Vite.
- Database: PostgreSQL.
- Local development: Docker Compose and GitHub Codespaces.
- Arabic and English, RTL and LTR, light and dark themes.
- Zero-budget development baseline and demo data only.

## Approved decision — Foundation logical design v1.0

The project owner approved the consolidated logical design for Foundation Parts 00–07. The full behavior, ownership boundaries, service contracts, and deferred technical decisions are specified in [Foundation Logical Design v1.0](FOUNDATION-LOGICAL-DESIGN-v1.0.md). Its implementation and acceptance status are tracked separately in [Foundation & IAM Acceptance Matrix v1.0](FOUNDATION-IAM-ACCEPTANCE-MATRIX-v1.0.md).

The approved Foundation scope is:
1. Scope & Architecture.
2. System Settings Management.
3. Localization & User Preferences.
4. Theme Management.
5. Shared Application Shell.
6. Notifications & Error Handling.
7. Reference Data Management.
8. Accessibility & Responsive Experience.

Cross-cutting invariants:
- Foundation provides shared platform capabilities for the nine approved modules; each module retains ownership of its domain data, business rules, events, and module-specific translation resources.
- IAM remains the sole authority for identities, roles, permissions, and authorization decisions. Foundation must not implement a parallel authorization engine or alter approved IAM semantics.
- System-setting definitions are code-defined in the Baseline; only approved overrides are stored in the database. User preferences are separate from system settings.
- V3 supports Arabic and English only; Arabic is the default/fallback. The platform timezone is `Africa/Cairo`; timestamps are stored in UTC and displayed in Cairo time. Gregorian calendar, 12-hour time display, Western digits, and EGP default are retained.
- Theme modes are Light, Dark, and System; System is the default. User language and theme preferences are account-persisted, with localStorage serving only as a temporary cache.
- Foundation owns shared notification infrastructure and the general reference-data service; modules own notification events/content/recipients and domain-specific reference data.
- Foundation provides shared error/feedback and responsive/accessibility behavior; modules consume these contracts rather than duplicating them.
- Approval of logical design does not mean implementation or acceptance. Technical design, implementation, tests, and production operations remain separately gated.

This decision is recorded on the documentation branch `docs/foundation-logical-design-v1` pending the consolidated documentation pull request.

## Approved module sequence
1. Foundation
2. IAM
3. Members Management
4. Planning & Projects
5. Training Management
6. Surveys Management
7. Trainers Management
8. Evaluation & Performance Management
9. Audit Log

## Historical-data safeguards
- Preserve finalized annual performance review snapshots and historical records.
- Excluding a feature from active scope does not authorize dropping tables, deleting records, rewriting migrations, or mutating finalized snapshots.
- Trainer Evaluation is independent from Program Evaluation and Training Impact Measurement.
- Survey context links require server-side reference validation and authorization.

## Approved decision — Committee membership end details

The project owner clarified the intended behavior on 2026-12-17. This clarification supersedes the earlier lifecycle proposal wherever they conflict.

### Retained membership behavior
- Keep the existing one-to-one relationship: one user account has one CommitteeMembership record.
- Keep the existing activate/deactivate behavior: deactivation marks that same membership INACTIVE; a later activation reactivates the same record.
- Reactivation clears the end fields from the membership record, matching the current behavior. The previous deactivation remains represented by its immutable Audit Log event and captured metadata.
- Do not introduce PENDING, multiple historical membership rows, a new-membership rejoin flow, or a new database-enforced terminal-INACTIVE rule.
- Keep the existing SUSPENDED status behavior as-is. Do not introduce a separate suspension/resumption history model or new suspension-cycle workflow as part of this scope.

### Structured end details
- Every successful administrative deactivation must record an end date/time, a valid end reason, the actor who recorded the end, and an Audit Log event.
- Supported end reasons: RESIGNATION, TERM_END, ADMINISTRATIVE_DECISION, REMOVAL, VOLUNTARY_WITHDRAWAL, INACTIVITY, and OTHER.
- OTHER requires explanatory notes.
- Optional details include an administrative decision number, an approving user account, an approving authority/person description, and additional notes.
- The end actor and operation timestamp are recorded automatically from the authenticated request.
- Audit Log metadata retains the structured end details so the record remains traceable if the same membership is later reactivated and its current end fields are cleared.

### Access and authorization
- Existing account deactivation/reactivation permissions, last-ADMIN protection, session invalidation, and leadership-seat behavior remain unchanged.
- Platform Super Admin remains outside committee membership lifecycle.
- No automatic task reassignment, project changes, or new suspension workflow is introduced by this decision.

### Implementation boundary
The project owner separately approved implementation of the structured end fields, validation, API/UI handling, tests, and the corresponding migration on a dedicated branch. This does not authorize applying migrations to a production database, deploying, or merging the pull request.

## Approved decision — hybrid role-permission governance

The project owner approved the hybrid model on 2026-12-17.

- `ROLE_BASELINES` in `backend/apps/iam/policy.py` remains the immutable code-defined security baseline and guardrail for each committee role.
- `RolePermission` becomes the approved database-backed mechanism for controlled role-permission customization, subject to explicit policy validation and authorization.
- Database customization must remain within the role-specific permission envelope defined by code. It must never grant a permission outside that envelope, bypass a hard-coded restriction, or grant a never-grantable/structurally prohibited capability.
- Platform Super Admin remains separately resolved and retains its approved full-catalog authority, subject to structural prohibitions. Committee Admins cannot customize Platform Super Admin permissions or platform security boundaries.
- Every role-permission change must be authorized, validated, and recorded in Audit Log. Effective permissions must be resolved server-side; the frontend is not authoritative.
- The hybrid resolver now applies `ROLE_BASELINES`, code-defined role envelopes, and database-backed `RolePermission` customizations together with membership-specific grants. Backend implementation and management APIs were merged in PR #32. This is a source-code/CI status statement only; it does not claim that migrations have been applied to production.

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
The hybrid authorization resolver, role-customization APIs, individual-grant APIs, role-change API, audit integration, and related migrations are implemented in merged PRs #32 and #33 (with membership end details in PR #34). CI verifies repository code and migration consistency only. No production migration, SQL/seed mutation, RLS change, deployment, or production operation is authorized by this documentation.


## Position-list read authorization — resolved decision

The read/write distinction is approved and implemented. `GET /api/iam/positions/` requires `iam.positions.view`; account creation and organizational-position assignment continue to require `iam.positions.assign` (alongside `iam.accounts.create` where applicable). `DEPUTY_ADMIN` receives read-only position visibility by default, while `MEMBER` does not. The read permission does not confer any account-creation or position-assignment authority.

## Decision governance
- Approved decisions above remain the baseline unless changed through an explicit project-owner decision.
- Open decisions require explicit approval before implementation or schema changes.
- Documentation clarification does not authorize production database mutations, migrations, deployment, or changes to the approved permission policy.
