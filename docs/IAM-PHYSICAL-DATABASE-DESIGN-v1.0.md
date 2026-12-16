# IAM — Physical Database Design v1.0

Status: **Approved v1.0 — project owner approved.** The initial Django/IAM migrations described by the current implementation have been applied to the connected Supabase PostgreSQL database. This document is the design reference; it is not authorization for any additional production migration or schema mutation. See the [Master Project Baseline](TR-HUB-V3-MASTER-BASELINE-v1.0.md) for the verified applied-migration snapshot.

## 1. Physical design decisions

- PostgreSQL is the system of record; Django owns authentication and authorization.
- Keep the existing custom `accounts_user` table as the identity source. Do not create a second users table.
- Keep platform Super Admin separate from committee roles. The existing `is_platform_super_admin` field and its conditional unique constraint remain the sole platform-admin indicator; do not duplicate this as an ordinary committee role.
- This deployment has one committee only. Therefore no committee/tenant table or committee_id foreign key is introduced in this phase.
- Organizational position is a reference concept, separate from system roles.
- Committee roles and permissions use normalized tables to support multiple roles and explicitly assigned member permissions.
- The existing Django `django_session` store remains the session payload store. A user-level session version is proposed to support reliable global revocation without storing raw session keys.
- All names below are proposed Django app/model table names. Final names must be confirmed before migration generation.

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

Proposed additions:
- `session_version` BIGINT NOT NULL DEFAULT 1 — increment to revoke all active sessions for this account.
- `must_change_password` BOOLEAN NOT NULL DEFAULT FALSE — set to TRUE for administrator-issued temporary credentials; a forced first-login password change is an approved mandatory account lifecycle requirement.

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
| user_id | BIGINT | Required FK to accounts_user; UNIQUE |
| position_id | BIGINT | Required FK to iam_organizationalposition |
| status | VARCHAR(16) | `ACTIVE`, `INACTIVE`, `SUSPENDED` |
| joined_at | TIMESTAMPTZ | Nullable |
| ended_at | TIMESTAMPTZ | Nullable |
| created_at / updated_at | TIMESTAMPTZ | Required |

Constraints:
- One current committee membership per user (unique user_id).
- `ended_at` must be null for active membership; non-null for ended membership (exact lifecycle rule to be encoded as a check constraint).
- Inactive/suspended membership denies all committee API access.
- Historical membership should be retained; do not hard-delete it.
- A user account can exist without a committee membership (required for the platform Super Admin).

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

Permission code format: `<module>.<resource>.<action>`, for example `members.profile.view`, `members.account.manage`, `reports.export`. Exact catalog is maintained in a separately reviewed permission matrix.

### `iam_rolepermission`

| Column | Type | Rules |
|---|---|---|
| id | BIGINT | Primary key |
| role_id | BIGINT | FK to iam_role |
| permission_id | BIGINT | FK to iam_permission |

Constraint: unique (`role_id`, `permission_id`).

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
- Report export remains denied unless an explicit role permission or explicit member grant allows it.

## 7. Session revocation

### Proposed `accounts_user.session_version`

On login, store the current `session_version` in the Django session. On each authenticated request, compare the session value with the user's current database value. If they differ, flush the session and treat the request as anonymous.

Increment `session_version` in the same transaction when:
- account is deactivated or suspended;
- committee membership is deactivated or suspended;
- password is changed/reset;
- administrator explicitly revokes all sessions;
- a security incident requires forced logout.

Role/permission changes should also increment the version if policy requires immediate re-authentication; otherwise the permission resolver must always load current grants and never cache stale authorization decisions.

This requires a small custom session-version middleware/authentication integration. It is not implemented by adding a new session table.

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

Roles:
- `ADMIN`
- `DEPUTY_ADMIN`
- `MEMBER`

Position codes:
- `CHAIR`
- `DEPUTY_CHAIR`
- `GOV_COORDINATOR`
- `DEPUTY_GOV_COORDINATOR`
- `MEMBER`

Permissions must be approved as a complete matrix before seeding. `reports.export` is explicitly restricted and must not be included in a broad default role without an explicit decision.

## 12. Approval checklist

- [x] Approve extending `accounts_user` with `session_version`.
- [x] Approve mandatory `must_change_password` enforcement for temporary member credentials.
- [x] Approve one membership per user for this single-committee deployment.
- [x] Approve the five organizational position reference values.
- [x] Approve the three committee roles and separation from platform Super Admin.
- [x] Approve direct member-specific ALLOW/DENY grants with reason and expiry.
- [x] Approve global session revocation via `session_version`.
- [x] Approve restrictive deletion and historical retention rules.
- [x] Approve the detailed permission catalog v1.0 as the policy baseline for implementation.

**Implementation status:** The initial IAM migrations and catalog seed are already applied in the current Supabase snapshot. This approval record does not authorize additional migrations, SQL execution, Supabase schema changes, or production seed operations.
