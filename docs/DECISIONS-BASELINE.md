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

### Remaining policy details — approval required before implementation
- Define the exact per-role customizable permission envelope and which baseline permissions are mandatory/non-removable.
- Define whether customization is additive only or supports disabling optional baseline permissions, and how conflicting role assignments are resolved.
- Define which committee role(s) may manage customizations, any approval workflow, and whether changes take effect immediately or require session refresh/revocation.
- Define any expiry/review requirements for customized role-permission rows.

Until these details are specified and implementation is separately approved, preserve current runtime behavior. Do not switch the resolver, seed effective role-permission rows, or change approved permission outcomes.

## Decision governance
- Approved decisions above remain the baseline unless changed through an explicit project-owner decision.
- Open decisions require explicit approval before implementation or schema changes.
- Documentation clarification does not authorize production database mutations, migrations, deployment, or changes to the approved permission policy.
