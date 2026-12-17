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

## Open decisions — explicit project-owner approval required

The following items are intentionally unresolved. They are recorded here for visibility and must not be treated as approved behavior or implemented by inference.

### 1. Committee membership lifecycle and rejoining
- The current single-committee implementation models one `CommitteeMembership` row per user. This is an implementation constraint, not a final decision about the complete membership lifecycle.
- The exact distinction and transitions between temporary suspension, administrative deactivation, and permanently ended membership remain undecided.
- Whether a returning member reuses the existing membership or receives a new historical membership record remains undecided.
- Required historical retention, treatment of prior role assignments and permission grants, and reactivation/rejoining rules must be defined together.
- Until the project owner explicitly approves this lifecycle, do not add statuses, change the one-to-one relationship, introduce historical membership rows, alter constraints, or run migrations/data changes.

### 2. Effective role-permission source
- The current authorization implementation derives committee role permissions from static `ROLE_BASELINES` in `backend/apps/iam/policy.py`.
- The `RolePermission` model exists, but its rows are not currently the active source used by permission resolution.
- It remains undecided whether, and under what governance and validation rules, `RolePermission` should become the dynamic database-backed source of effective role permissions.
- Until that decision is explicitly approved, preserve the current `ROLE_BASELINES` behavior. Do not switch authorization to database-driven role permissions, seed or edit role-permission rows as effective policy, or change the approved permission outcomes.

## Decision governance
- Approved decisions above remain the baseline unless changed through an explicit project-owner decision.
- Open decisions require explicit approval before implementation or schema changes.
- Documentation clarification does not authorize production database mutations, migrations, deployment, or changes to the approved permission policy.
