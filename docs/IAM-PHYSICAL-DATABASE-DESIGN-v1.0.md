# IAM — Physical Database Design v1.0

Status: **Approved physical design v1.0; implementation is partial and evolving.** This document records the approved target design and must not be read as proof that every listed object, constraint, index, seed, or behavior is implemented or deployed. The current merged Django models implement substantial portions of the identity and IAM schema. CI migration checks validate migration consistency in CI only. Historical records of migrations applied to Supabase are not a live verification of the current production schema. This document does not authorize production SQL, migrations, seed changes, or schema mutation. See the [Master Project Baseline](TR-HUB-V3-MASTER-BASELINE-v1.0.md) for the distinction between merged implementation, historical database evidence, and production state.

## 1. Physical design decisions

- PostgreSQL is the system of record; Django owns authentication and authorization.
- Keep the existing custom `accounts_user` table as the identity source. Do not create a second users table.
- Keep Platform Super Admin separate from committee roles and committee membership. The existing `is_platform_super_admin` field and its conditional unique constraint remain the sole platform-admin indicator; do not duplicate this as an ordinary committee role. Its authorization resolves to all catalog permissions except structurally prohibited actions such as `auditlog.records.delete`.
- This deployment has one committee only. Therefore no committee/tenant table or committee_id foreign key is introduced in this phase.
- Organizational position is a reference concept, separate from system roles.
- Committee roles and permissions use normalized tables to support multiple roles and explicitly assigned member permissions.
- The existing Django `django_session` store remains the session payload store. The merged custom User model includes a `session_version` field intended to support global revocation without storing raw session keys; enforcement remains subject to end-to-end verification.
- The names below are the approved logical/physical design names. Where a corresponding Django model is already merged, its actual model and migration are the implementation reference. Unimplemented constraints, indexes, fields, and operational behavior remain target requirements until separately implemented and tested.

## 2. Existing identity table extension

### `accounts_user` (existing custom Django user)

Retain Django's standard AbstractUser columns and existing fields:
- `id` (bigint primary key)
- `username` (unique, required)
- `password` (Django password hash)
- No email column: the custom User model intentionally removes Django's email field.
- `is_active`, `is_staff`, `is_superuser`
- `is_platform_super_admin` (boolean; existing conditional unique constraint permits at most one true row)
- standard Django timestamps/name fields as provided by AbstractUser

Merged custom User model fields:
- `session_version` — implemented in the merged custom User model as a positive integer with default 1; increment to revoke all active sessions for this account.
- `must_change_password` BOOLEAN NOT NULL DEFAULT FALSE — implemented in the merged custom User model; set to TRUE for administrator-issued temporary credentials and enforce a mandatory first-login password change.

Constraints/indexes:
- Preserve unique username and the existing partial unique constraint on `is_platform_super_admin = TRUE`.
- Never store plaintext passwords or recovery secrets.

## 3. Organizational positions

### `iam_organizationalposition`

| Column | Type | Rules |
|---|---|---|
| id | BIGINT | Primary key |
| code | VARCHAR(40) | Unique, immutable code |
| name_ar | VARCHAR(120) | Required |
| name_en | VARCHAR(120) | Required |
| sort_order | SMALLINT | Required |
| is_active | BOOLEAN | Default true |

Initial reference rows:
- `CHAIR` — رئيس اللجنة
- `DEPUTY_CHAIR` — نائب رئيس اللجنة
- `GOV_COORDINATOR` — منسق المحافظة
- `DEPUTY_GOV_COORDINATOR` — نائب منسق المحافظة
- `MEMBER` — عضو

The four leadership positions are distinct even where their technical system role is the same. Position rows should be deactivated rather than deleted once referenced.

## 4. Committee membership

### `iam_committeemembership`

| Column | Type | Rules |
|---|---|---|
| id | BIGINT | Primary key |
| user_id | BIGINT | Required FK to accounts_user; indexed, not globally unique |
| position_id | BIGINT | Required FK to iam_organizationalposition |
| status | VARCHAR(16) | `PENDING`, `ACTIVE`, `SUSPENDED`, `INACTIVE` |
| joined_at | TIMESTAMPTZ | Nullable |
| ended_at | TIMESTAMPTZ | Nullable; required when status is INACTIVE |
| end_reason | VARCHAR(40) | Nullable while current; required when status is INACTIVE |
| end_decision_number | VARCHAR(100) | Optional administrative decision reference |
| end_approved_by_id | BIGINT | Optional FK to accounts_user for approving authority |
| end_approved_authority | VARCHAR(200) | Optional authority name/description when not represented by a user account |
| end_notes | TEXT | Optional explanatory notes |
| ended_by_id | BIGINT | Optional FK to accounts_user who recorded the end |
| created_at / updated_at | TIMESTAMPTZ | Required |

Verified current implementation:
- `user_id` is a UNIQUE one-to-one relation; the current schema permits only one CommitteeMembership row per user.
- Status values are `ACTIVE`, `INACTIVE`, and `SUSPENDED`.
- The current check constraint requires `ended_at IS NULL` for `ACTIVE`, but permits either NULL or non-NULL `ended_at` for `INACTIVE` and `SUSPENDED`.
- Inactive and suspended memberships deny committee API access.
- The current one-to-one relation does not support multiple historical membership rows for the same account. Although `ended_at` exists, the current model does not by itself implement a complete historical-membership/rejoin lifecycle.

Approved lifecycle alignment (project-owner decision, 2026-12-17):
- A user may have multiple historical membership rows but at most one current membership. user_id must therefore not be globally unique; enforce a partial unique constraint for current memberships using the agreed definition of current states.
- Status values are PENDING, ACTIVE, SUSPENDED, and INACTIVE. INACTIVE is terminal; rejoining creates a new membership row linked to the same user.
- Allowed transitions are PENDING → ACTIVE, PENDING → INACTIVE, ACTIVE → SUSPENDED, ACTIVE → INACTIVE, SUSPENDED → ACTIVE, and SUSPENDED → INACTIVE.
- Add a separate suspension-history structure supporting repeated cycles, start/reason/expected-return/issuer and actual-resumption/approver data.
- End history must retain end date, multi-valued reason, optional decision number, approving authority, notes, actor, and timestamp.
- MembershipRole and MembershipPermissionGrant remain attached to the specific membership row. A new membership does not inherit prior assignments. Resuming the same suspended row restores its previous assignments unless an authorized change was made during suspension.
- Suspension/end releases leadership-seat occupancy. A seat already held by another person is not reclaimed automatically.
- PENDING → INACTIVE is the approved path for a pending membership that is not proceeding.
- Tasks/projects follow the approved manual-reassignment and audit rules in the Logical Design and Decisions Baseline.

These are approved target-design requirements, not evidence of implementation or production schema state.

### Required membership constraints and lifecycle history

Constraints and indexes for the approved target:
- Foreign key from membership user_id to accounts_user; do not make user_id globally unique.
- Partial unique index on user_id for current memberships, where status is one of PENDING, ACTIVE, or SUSPENDED. This allows multiple INACTIVE historical rows but prevents two simultaneous current memberships, including duplicate pending records.
- Check constraint: ACTIVE and PENDING require ended_at IS NULL and end_reason IS NULL; INACTIVE requires ended_at and end_reason; SUSPENDED keeps ended_at NULL. Validate the exact constraint against the final service transition model before migration authoring.
- Index membership user_id, status, position_id, and ended_at for history and operational lookup.
- Enforce allowed state transitions in a single transactional lifecycle service; model/database constraints must prevent invalid terminal reactivation.

### iam_membership_suspension — suspension/resumption periods

One row represents one suspension cycle. A membership may have multiple rows over time.

| Column | Type | Rules |
|---|---|---|
| id | BIGINT | Primary key |
| membership_id | BIGINT | Required FK to iam_committeemembership |
| started_at | TIMESTAMPTZ | Required |
| reason | TEXT | Required |
| expected_return_at | TIMESTAMPTZ | Nullable |
| issued_by_id | BIGINT | Required FK to accounts_user |
| resumed_at | TIMESTAMPTZ | Nullable until resumed |
| resumed_approved_by_id | BIGINT | Nullable FK to accounts_user; required when resumed |
| resume_notes | TEXT | Optional |
| created_at / updated_at | TIMESTAMPTZ | Required |

Constraints:
- A membership may have multiple suspension periods, but no more than one unclosed suspension period at a time.
- Resumption closes the current period and records the actual return and approving actor; prior periods remain retained.
- Suspension and resumption operations, including changes to position/roles/grants during suspension, are separately recorded in the append-only Audit Log.
- A suspended membership's previous position, role assignments, and grants remain associated with that membership. New assignments or changes during suspension must be explicit and audited.

End-reason values are controlled reference values or validated codes supporting RESIGNATION, TERM_END, ADMINISTRATIVE_DECISION, REMOVAL, VOLUNTARY_WITHDRAWAL, INACTIVITY, and OTHER. OTHER requires explanatory notes. The final catalog may evolve without losing the original reason recorded on each ended membership.

A user account can exist without a committee membership (required for the platform Super Admin).

## 5. Committee roles

### `iam_role`

| Column | Type | Rules |
|---|---|---|
| id | BIGINT | Primary key |
| code | VARCHAR(32) | Unique, immutable |
| name_ar | VARCHAR(100) | Required |
| name_en | VARCHAR(100) | Required |
| description | TEXT | Optional |
| is_system | BOOLEAN | Default true |
| is_active | BOOLEAN | Default true |
| created_at / updated_at | TIMESTAMPTZ | Required |

Seed roles (committee-scoped only):
- `ADMIN`
- `DEPUTY_ADMIN`
- `MEMBER`

Do not seed `SUPER_ADMIN` here; platform Super Admin remains separate.

### `iam_membershiprole`

| Column | Type | Rules |
|---|---|---|
| id | BIGINT | Primary key |
| membership_id | BIGINT | FK to iam_committeemembership |
| role_id | BIGINT | FK to iam_role |
| assigned_by_id | BIGINT | Nullable FK to accounts_user |
| assigned_at | TIMESTAMPTZ | Required |
| revoked_at | TIMESTAMPTZ | Nullable |
| revoked_by_id | BIGINT | Nullable FK to accounts_user |

Constraints:
- Unique active assignment for each membership + role pair (partial unique index where revoked_at IS NULL).
- Multiple active roles per membership are supported.
- A role change must be audited.
- Prevent assigning a role to an inactive membership in the service transaction.

## 6. Permissions and explicit grants

### `iam_permission`

| Column | Type | Rules |
|---|---|---|
| id | BIGINT | Primary key |
| code | VARCHAR(100) | Unique, immutable |
| module | VARCHAR(40) | Required |
| action | VARCHAR(40) | Required |
| name_ar / name_en | VARCHAR(120) | Required |
| description | TEXT | Optional |
| is_sensitive | BOOLEAN | Default false |
| is_active | BOOLEAN | Default true |

Permission code format: `<module>.<resource>.<action>`. Use only exact codes enumerated in the approved Permission Catalog v1.0, for example `members.profile.view_own`, `members.records.view`, and `reports.export`.

### `iam_rolepermission`

| Column | Type | Rules |
|---|---|---|
| id | BIGINT | Primary key |
| role_id | BIGINT | FK to iam_role |
| permission_id | BIGINT | FK to iam_permission |

Constraint: unique (`role_id`, `permission_id`).

Approved target-design note (2026-12-17): the project owner approved a hybrid role-permission model. `ROLE_BASELINES` in `backend/apps/iam/policy.py` remains the immutable code-defined security baseline and per-role guardrail; `RolePermission` is the approved database-backed mechanism for controlled customization within that guardrail. A database row must never grant a permission outside the role-specific code-defined envelope, bypass a hard-coded restriction, or grant a never-grantable/structurally prohibited capability. Platform Super Admin remains separately resolved and is not customizable through committee role rows.

Current implementation note: the model and unique constraint exist, but the current resolver still uses `ROLE_BASELINES` and does not read `RolePermission` rows. The approved hybrid behavior is not yet implemented. Before migrations or resolver changes, the design must specify the exact customizable permission envelope, mandatory/non-removable baseline permissions, add/remove semantics, authorized managers, audit requirements, and activation/session-refresh behavior.

### `iam_membershippermissiongrant`

Use this table for explicit member-specific assigned permissions where the MEMBER baseline is insufficient.

| Column | Type | Rules |
|---|---|---|
| id | BIGINT | Primary key |
| membership_id | BIGINT | FK to iam_committeemembership |
| permission_id | BIGINT | FK to iam_permission |
| effect | VARCHAR(8) | `ALLOW` or `DENY` |
| reason | TEXT | Required |
| granted_by_id | BIGINT | FK to accounts_user |
| granted_at | TIMESTAMPTZ | Required |
| expires_at | TIMESTAMPTZ | Nullable |
| revoked_at | TIMESTAMPTZ | Nullable |
| revoked_by_id | BIGINT | Nullable FK to accounts_user |

Constraints:
- Only one active, unexpired grant per membership + permission (partial unique index on non-revoked rows; service additionally checks expiry).
- Explicit `DENY` overrides role-derived `ALLOW`.
- `ALLOW` grants cannot override platform safety rules or endpoint-specific ownership constraints.
- Grant/revoke operations require a reason and are audited.
- General report export (`reports.export`) remains denied to committee accounts unless explicitly granted to an approved ADMIN account; Platform Super Admin receives it through its full-catalog authority.

## 7. Session revocation

### Implemented field: `accounts_user.session_version` (enforcement status must be verified separately)

On login, store the current `session_version` in the Django session. On each authenticated request, compare the session value with the user's current database value. If they differ, flush the session and treat the request as anonymous.

Increment `session_version` in the same transaction when:
- account is deactivated or suspended;
- committee membership is deactivated or suspended;
- password is changed/reset;
- administrator explicitly revokes all sessions;
- a security incident requires forced logout.

Role/permission changes should also increment the version if policy requires immediate re-authentication; otherwise the permission resolver must always load current grants and never cache stale authorization decisions.

The field is present in the merged User model. The complete per-request comparison and invalidation behavior must be verified against the current middleware/authentication path and its tests; field presence alone does not prove full global session revocation. This is not implemented by adding a new session table.

## 8. Indexes and integrity

Required indexes:
- `iam_committeemembership(status)`
- `iam_membershiprole(membership_id, role_id)` plus partial unique active-assignment index
- `iam_rolepermission(role_id, permission_id)` unique
- `iam_membershippermissiongrant(membership_id, permission_id)` plus active-grant lookup index
- `iam_permission(module, action)`
- foreign-key indexes for all frequently joined relations

Use database foreign keys with `PROTECT`/restrictive deletion semantics for referenced roles, permissions, positions, and memberships. Prefer deactivation/revocation over hard deletion.

## 9. Atomic account provisioning transaction

The service operation for adding a committee member must execute as one Django `transaction.atomic()` unit:

1. Validate the acting administrator's server-side permission.
2. Create the user account with a securely generated temporary password. Return the plaintext to the authorized administrator once only; never persist plaintext and store only the Django password hash.
3. Create committee membership and organizational position.
4. Assign the initial system role.
5. Write the corresponding audit event in the same transaction or via a transactional outbox.
6. Commit only if every step succeeds; otherwise roll back all records.

No public registration endpoint is allowed.

## 10. Audit integration boundary

IAM does not create a second audit subsystem. It emits structured events to the central Audit Log module for:
- account create/activate/deactivate;
- membership create/suspend/reactivate/end;
- role assignment/revocation;
- permission grant/revoke;
- password reset/change;
- session-version increment / global revocation;
- Super Admin bootstrap success/failure.

Never write passwords, password hashes, raw session keys, CSRF tokens, or database connection strings into audit records.

## 11. Suggested initial seed catalog (provisional)

Roles (committee roles only):
- `ADMIN`
- `DEPUTY_ADMIN`
- `MEMBER`

Platform Super Admin is not a seeded committee role; it is represented by `is_platform_super_admin` and receives full-catalog authority except structurally prohibited actions.

Position codes:
- `CHAIR`
- `DEPUTY_CHAIR`
- `GOV_COORDINATOR`
- `DEPUTY_GOV_COORDINATOR`
- `MEMBER`

Permissions must be approved as a complete matrix before seeding. `reports.export` is explicitly restricted and must not be included in a broad default role without an explicit decision.

## 12. Approval and implementation status

The checklist below records design approval, not production deployment or complete implementation. Current merged source confirms the following schema elements: `accounts_user` username-only identity with `is_platform_super_admin`, `session_version`, and `must_change_password`; the organizational position, membership, role, membership-role, permission, role-permission, and membership-permission-grant models; one-to-one membership per user; and a nullable unique leadership-position slot enforcing one active holder per leadership seat. The central Audit Log model is implemented in its own app. These source-level facts do not independently verify the live Supabase schema.

| Area | Verified in merged source | Remaining verification / work |
|---|---|---|
| Custom user fields | `session_version` (positive integer) and `must_change_password` are present; email field is removed. | Verify production migration state independently; verify complete session-version enforcement and forced-change restrictions end to end. |
| Membership | One-to-one user relation, status, position, and membership lifecycle fields are modeled. | Verify all lifecycle transitions, integrity constraints, and production schema state. |
| Leadership seats | Nullable unique leadership-position slot is modeled for the four leadership positions; ordinary members do not occupy a slot. | Verify backfill/migration behavior and concurrency handling in the deployed database. |
| Roles and permissions | Role, membership-role, permission, role-permission, and member-specific grant models are present. | Verify full permission catalog, authorization semantics, expiry handling, and all required indexes/constraints. |
| Audit integration | Append-only AuditEvent model and service foundations are merged. | Verify complete event coverage, transactional behavior, and operational review requirements. |


- [x] Approve extending `accounts_user` with `session_version`.
- [x] Approve mandatory `must_change_password` enforcement for temporary member credentials.
- [x] Approve historical membership rows with at most one current membership per user.
- [x] Approve PENDING, ACTIVE, SUSPENDED, and terminal INACTIVE states and the explicit transition matrix.
- [x] Approve repeated suspension/resumption history, multi-reason membership ending, manual audited task reassignment, and fresh role/position assignment on rejoining.
- [x] Approve the five organizational position reference values.
- [x] Approve the three committee roles and separation from platform Super Admin.
- [x] Approve direct member-specific ALLOW/DENY grants with reason and expiry.
- [x] Approve global session revocation via `session_version`.
- [x] Approve restrictive deletion and historical retention rules.
- [x] Approve the detailed permission catalog v1.0 as the policy baseline for implementation.
- [x] Approve Platform Super Admin full-catalog authority, including committee and platform permissions, except structurally prohibited audit-record deletion.
- [ ] Implement the approved membership-history schema, constraints, lifecycle services/APIs, session revocation, audit events, and tests after separate implementation/database approval.
- [x] Approve the hybrid role-permission model: immutable code-defined `ROLE_BASELINES` guardrails with controlled database customization through `RolePermission`.
- [ ] Define the detailed customization policy and implement the hybrid resolver/API/UI only after separate scoped code/database approval; current authorization still uses static role baselines.

**Production status:** No production migration or schema change is authorized by this document. Do not infer current production state from source files, CI, or historical snapshots. Any read-only production inspection must be separately scoped; any migration, SQL write, seed mutation, RLS change, or destructive operation requires explicit approval for that specific operation.
