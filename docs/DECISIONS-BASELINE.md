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

## Approved decision — Committee membership lifecycle

The project owner approved the following lifecycle semantics on 2026-12-17. These are approved product decisions; they do not authorize implementation or database mutation by themselves.

### Statuses and transitions
- PENDING — awaiting activation.
- ACTIVE — current active committee membership.
- SUSPENDED — temporary suspension; the same membership record may be resumed.
- INACTIVE — ended membership; this record is terminal and is never reactivated.
- Allowed transitions: PENDING → ACTIVE, PENDING → INACTIVE, ACTIVE → SUSPENDED, ACTIVE → INACTIVE, SUSPENDED → ACTIVE, and SUSPENDED → INACTIVE.
- Returning from INACTIVE creates a new membership record linked to the same user account. A user may have multiple historical memberships but only one current membership at a time.

### End reasons and history
- Membership end records the end date, reason, optional administrative decision number, approving authority, notes, operation timestamp, and actor.
- End reasons support multiple values, including resignation, term end, administrative decision, removal, voluntary withdrawal, inactivity under committee rules, and other with explanation. The final controlled catalog may be refined without collapsing these into one generic reason.

### Suspension and resumption
- Every suspension/resumption cycle is retained as a separate historical event/period.
- A suspension records start date, reason, optional expected return date, and issuing authority.
- Resumption records actual return date and approving authority.
- Multiple suspension cycles are allowed for one membership.
- Resuming the same membership restores its previous position, roles, and permission grants unless an authorized change was recorded during suspension. A leadership position already occupied by another member is not reclaimed automatically; a new administrative appointment is required.

### Account access and organizational effects
- ACTIVE membership permits sign-in subject to normal account and permission checks.
- SUSPENDED and INACTIVE memberships deny system access and invalidate existing sessions.
- Platform Super Admin is outside committee membership lifecycle and is unaffected by it.
- Account identity and historical data are retained; membership suspension/end does not delete or rename the user account.
- Ending or suspending a membership releases its leadership seat where applicable. Seat reassignment is an explicit administrative action, not an automatic restoration.
- A new membership after INACTIVE inherits no previous position, role assignments, or permission grants. Each must be assigned afresh by an authorized administrator.

### Tasks and projects
- Completed tasks retain their historical owner.
- Open tasks become pending reassignment; no task is transferred automatically.
- An authorized administrator manually decides reassignment and the action is recorded in Audit Log, including previous owner, new owner, actor, time, and reason.
- Projects do not stop automatically because a member is suspended or leaves.

### Authorization
- Platform Super Admin has platform-wide and committee-wide authority, subject to structural protections such as immutable Audit Log records.
- Committee Admin manages the complete membership lifecycle.
- Deputy Admin performs only lifecycle actions allowed by its granted permissions.
- Member cannot perform administrative lifecycle actions on other members.

### Implementation boundary
- These semantics are approved for documentation and future design. They do not authorize code changes, migrations, SQL, seed changes, RLS changes, or production operations. Those require separate scoped approval.

## Approved decision — hybrid role-permission governance

The project owner approved the hybrid model on 2026-12-17.

- `ROLE_BASELINES` in `backend/apps/iam/policy.py` remains the immutable code-defined security baseline and guardrail for each committee role.
- `RolePermission` becomes the approved database-backed mechanism for controlled role-permission customization, subject to explicit policy validation and authorization.
- Database customization must remain within the role-specific permission envelope defined by code. It must never grant a permission outside that envelope, bypass a hard-coded restriction, or grant a never-grantable/structurally prohibited capability.
- Platform Super Admin remains separately resolved and retains its approved full-catalog authority, subject to structural prohibitions. Committee Admins cannot customize Platform Super Admin permissions or platform security boundaries.
- Every role-permission change must be authorized, validated, and recorded in Audit Log. Effective permissions must be resolved server-side; the frontend is not authoritative.
- The existing resolver still uses `ROLE_BASELINES` only. The approved hybrid behavior is a target design, not a claim that database customization is already active.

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


## Decision governance
- Approved decisions above remain the baseline unless changed through an explicit project-owner decision.
- Open decisions require explicit approval before implementation or schema changes.
- Documentation clarification does not authorize production database mutations, migrations, deployment, or changes to the approved permission policy.
