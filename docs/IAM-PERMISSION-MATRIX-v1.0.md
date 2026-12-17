# IAM — Permission Matrix v1.0

Status: **Approved v1.0 — approved by the project owner. This approval authorizes implementation planning and tests, but not database migrations or Supabase schema changes.**

## 1. Purpose and scope

This matrix translates the approved IAM logical and physical designs into an initial role-to-permission policy for the nine approved TR Hub V3 modules only.

Roles are technical authorization roles. Organizational positions remain separate:
- Chair — `ADMIN`
- Governorate Coordinator — `ADMIN`
- Deputy Governorate Coordinator — `ADMIN`
- Deputy Chair — `DEPUTY_ADMIN`
- Other committee members — `MEMBER`

The three `ADMIN` positions have identical committee permissions. Each committee membership has exactly one active committee role at a time; a role change replaces the previous role and is audited. Platform Super Admin is a separate platform-level identity, not a committee role or membership; it receives every permission in the catalog, including committee and platform permissions, except structurally prohibited actions such as `auditlog.records.delete`.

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
| IAM | Full committee account, membership, role, and permission administration | View committee accounts, memberships, and organizational positions; no role/permission assignment or access-policy changes | View own account/access summary; change own password |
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
| `foundation.security.manage` | No — Platform Super Admin only | No | No |
| `auditlog.configuration.manage` | No — Platform Super Admin only | No | No |
| `evaluation.annual_review.finalize` | Yes | No by default | No |
| `evaluation.annual_review.reopen` | Yes | No | No |
| `auditlog.records.delete` | No — append-only policy | No | No |

Committee ADMIN and DEPUTY_ADMIN do not receive platform security configuration or Audit Log configuration permissions. Platform Super Admin receives both, as part of its full-catalog authority. No principal, including Platform Super Admin, receives `auditlog.records.delete`; audit records are append-only. Any exceptional retention/legal process must be handled outside ordinary application permissions and must not silently rewrite audit history.

## 5. Member-specific grants

The `MEMBER` baseline is intentionally limited. An administrator may assign an individual member a specific permission with:
- explicit permission code;
- `ALLOW` or `DENY` effect;
- mandatory reason;
- granting administrator and timestamp;
- optional expiry;
- revocation metadata.

Individual ALLOW/DENY grants take precedence over role customization in either direction, subject to the role envelope and absolute mandatory/hard restrictions. An individual ALLOW may override a role DENY only within the envelope; an individual DENY blocks role-derived access. Committee Admin cannot manage its own grants or grants for another ADMIN membership; Platform Super Admin manages those. Grants require a reason and audit metadata, may be permanent or time-limited, and only one active effect exists per membership/permission.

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

Use immutable codes in the form `<module>.<resource>.<action>`. Examples below are exact codes from the approved Permission Catalog v1.0 (not an exhaustive list):
- `foundation.settings.view`
- `foundation.settings.manage`
- `foundation.security.manage` (Platform Super Admin only)
- `iam.accounts.view`
- `iam.accounts.create`
- `iam.accounts.deactivate`
- `iam.roles.assign`
- `iam.permissions.grant`
- `members.profile.view_own`
- `planning.projects.manage`
- `training.programs.manage`
- `surveys.responses.view`
- `trainers.records.view`
- `trainers.records.create`
- `evaluation.annual_review.finalize`
- `auditlog.records.view`
- `auditlog.configuration.manage` (Platform Super Admin only)
- `reports.export`

The complete exact code set and bilingual labels are enumerated in the approved Permission Catalog v1.0. Do not use unlisted shorthand or legacy examples as permission codes.

## 10. Historical approval questions — superseded

These questions were resolved by the project owner. The decisions are reflected in this approved v1.0 matrix and the approved Permission Catalog v1.0. They are retained here only as historical context; they are not open decisions and must not be used to reopen the approved policy.


## 11. Approval record

The project owner approved this permission matrix as v1.0. The role baselines, sensitive permission restrictions, record-scope rules, member-specific grants, and audit requirements in this document are the approved baseline for IAM implementation.

The exact permission catalog and bilingual labels are approved in Permission Catalog v1.0. Endpoint-level enforcement and automated tests remain implementation/acceptance work before any database migration or Supabase schema operation. Any change to this approved policy must be documented as a reviewed revision.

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
These authorization semantics are implemented in merged Backend code: the server-side resolver applies `ROLE_BASELINES`, code-defined role envelopes, `RolePermission`, and membership-specific grants. Role-customization, individual-grant, and role-transition APIs are present with audit integration, and the dedicated role-customization and individual-grant management UI is merged in PR #38. Final acceptance regression coverage includes role-customization read authorization, inactive-membership grant history/revocation, and Audit Log immutability. Migrations are merged in repository history; production migration state is not verified or authorized by this document.
