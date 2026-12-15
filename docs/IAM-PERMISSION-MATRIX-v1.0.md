# IAM — Permission Matrix v1.0 (Review Draft)

Status: **Approved v1.0 — approved by the project owner. This approval authorizes implementation planning and tests, but not database migrations or Supabase schema changes.**

## 1. Purpose and scope

This matrix translates the approved IAM logical and physical designs into an initial role-to-permission policy for the nine approved TR Hub V3 modules only.

Roles are technical authorization roles. Organizational positions remain separate:
- Chair — `ADMIN`
- Governorate Coordinator — `ADMIN`
- Deputy Governorate Coordinator — `ADMIN`
- Deputy Chair — `DEPUTY_ADMIN`
- Other committee members — `MEMBER`

The three `ADMIN` positions have identical permissions. One user may hold multiple committee roles where explicitly assigned. The platform Super Admin remains separate from committee membership and is not an ordinary committee role.

## 2. Permission semantics

- **Full**: create, view, update, archive/deactivate, and manage records within the module, subject to lifecycle rules.
- **Operational**: manage ordinary module records and workflows, but not platform settings, access-control policy, or privileged security actions.
- **Assigned**: only the specific actions and records explicitly granted to the member; no implied module-wide access.
- **View**: read-only access to the specified information.
- **No**: denied unless a separately approved explicit member grant applies and no hard security restriction prohibits it.
- **Restricted**: requires a separate explicit permission; it is not inherited from general read or management access.

All authorization is enforced by Django on the backend. Hiding a button in React is not an authorization control. Deny by default.

## 3. Role baseline matrix

| Module | ADMIN | DEPUTY_ADMIN | MEMBER |
|---|---|---|---|
| Foundation | Full committee configuration and reference settings | View operational configuration; no platform/security configuration | No direct settings access |
| IAM | Full committee account, membership, role, and permission administration | View committee accounts and memberships; no role/permission assignment or access-policy changes | View own account/access summary; change own password |
| Members Management | Full | Operational | Assigned member records/actions only |
| Planning & Projects | Full | Operational | Assigned plans/projects/tasks only |
| Training Management | Full | Operational | Assigned programs, registrations, and attendance actions only |
| Surveys Management | Full, including survey administration and results | Operational survey lifecycle and results access | Participate in surveys; view only explicitly assigned/internal results |
| Trainers Management | Full | Operational | Assigned trainer records/actions only |
| Evaluation & Performance Management | Full | Operational, excluding final privileged review controls unless explicitly granted | Assigned evaluation tasks and own permitted feedback only |
| Audit Log | Read audit records and manage permitted audit views | View limited operational audit events; no audit configuration or deletion | No general audit-log access |

## 4. Sensitive and restricted permissions

The following permissions are not implied by broad module access and must be granted explicitly:

| Permission | ADMIN | DEPUTY_ADMIN | MEMBER |
|---|---|---|---|
| `reports.export` | Explicitly assigned to approved ADMIN accounts only | No by default | No by default |
| `iam.roles.assign` | Yes | No | No |
| `iam.permissions.grant` | Yes | No | No |
| `iam.accounts.deactivate` | Yes | No by default | No |
| `foundation.security.manage` | Yes | No | No |
| `auditlog.configuration.manage` | Yes | No | No |
| `evaluation.annual_review.finalize` | Yes | No by default | No |
| `evaluation.annual_review.reopen` | Yes | No | No |
| `auditlog.records.delete` | No — append-only policy | No | No |

Even an ADMIN cannot delete immutable audit records. Any exceptional retention/legal process must be handled outside ordinary application permissions and must not silently rewrite audit history.

## 5. Member-specific grants

The `MEMBER` baseline is intentionally limited. An administrator may assign an individual member a specific permission with:
- explicit permission code;
- `ALLOW` or `DENY` effect;
- mandatory reason;
- granting administrator and timestamp;
- optional expiry;
- revocation metadata.

An explicit `DENY` overrides role-derived `ALLOW`. An explicit `ALLOW` cannot override inactive account/membership status, authentication requirements, immutable audit rules, or resource ownership/scope checks. A member grant cannot confer role-administration or platform Super Admin powers.

## 6. Record scope and ownership

Permission checks must include both action and record scope:
- Members can access only records assigned to them or explicitly shared with them.
- Training participants can access their own registration and attendance information, plus other information explicitly assigned to their role.
- Evaluation access must respect evaluator/subject assignment and confidentiality.
- Survey participation is limited to the survey's intended audience and active period; private results require a separate permission.
- Operational access for DEPUTY_ADMIN does not automatically authorize report export or privileged access-control changes.

The backend must validate scope on every request; frontend filtering is supplementary only.

## 7. Self-service permissions

All authenticated users may:
- view their own basic account identity and effective access summary;
- change their own password through the authenticated password-change flow;
- end their own current session through logout.

Users may not:
- change their own system role or organizational position;
- grant themselves permissions;
- activate a suspended/inactive account or membership;
- view another user's private account/security data without an explicit permission.

## 8. Audit requirements

Write append-only audit events for:
- account and membership creation, activation, suspension, deactivation, and reactivation;
- organizational-position changes;
- role assignment/revocation;
- member permission grant/revoke/expiry;
- report export attempts and successful exports;
- privileged evaluation finalization/reopening;
- security configuration changes and global session revocation;
- denied attempts involving privileged actions, where safe to record.

Never log passwords, password hashes, raw session keys, CSRF tokens, or database credentials.

## 9. Permission code convention

Use immutable codes in the form `<module>.<resource>.<action>`. Initial examples:
- `foundation.settings.view`
- `foundation.settings.manage`
- `iam.accounts.view`
- `iam.accounts.create`
- `iam.accounts.deactivate`
- `iam.roles.assign`
- `iam.permissions.grant`
- `members.profile.view`
- `planning.projects.manage`
- `training.programs.manage`
- `surveys.responses.view`
- `trainers.records.manage`
- `evaluation.annual_review.finalize`
- `auditlog.records.view`
- `reports.export`

The final permission catalog will enumerate exact actions per module after this matrix is approved. These examples are not yet seed data.

## 10. Open decisions for approval

1. Confirm that DEPUTY_ADMIN may manage operational records across all business modules but cannot assign roles/permissions, change security settings, or export reports by default.
2. Confirm that Audit Log access is ADMIN-only for full records, with DEPUTY_ADMIN limited to operational audit events.
3. Confirm that report export is restricted to explicitly authorized ADMIN accounts and never inherited by DEPUTY_ADMIN or MEMBER.
4. Confirm that MEMBER access is record-assignment-based by default, with individual ALLOW/DENY grants for exceptions.
5. Confirm that annual review finalization and reopening remain privileged ADMIN-only actions.

**Implementation gate:** After approval, the exact permission catalog and tests may be implemented. No database migration or Supabase schema operation is permitted until the complete database design and permission catalog are approved.


## 11. Approval record

The project owner approved this permission matrix as v1.0. The role baselines, sensitive permission restrictions, record-scope rules, member-specific grants, and audit requirements in this document are the approved baseline for IAM implementation.

The exact permission catalog, endpoint-level enforcement, and automated tests must be completed before any database migration or Supabase schema operation. Any change to this approved policy must be documented as a reviewed revision.
