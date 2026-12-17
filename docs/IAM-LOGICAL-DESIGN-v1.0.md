# IAM — Logical Design v1.0

Status: **Approved v1.0 — project owner approved.** This is the logical design baseline. Implementation is partial; see the [Master Project Baseline](TR-HUB-V3-MASTER-BASELINE-v1.0.md) for current code/database status.

## 1. Purpose and boundaries

IAM is responsible for authentication, account lifecycle, committee membership access, role assignment, permission evaluation, and session security. It does not own member profile details or organizational planning records.

The V3 system serves exactly one Training & Development Committee in Qalyubia. There is no multi-committee or multi-governorate tenancy in this phase.

## 2. Identity model

Keep these concepts separate:

- **User account**: credentials and authentication identity. Username is required; the custom User model has no email field and email is not part of the account lifecycle.
- **Committee membership**: whether an account is an active member of the committee and its membership lifecycle.
- **Organizational position**: the person's real committee position (Chair, Deputy Chair, Governorate Coordinator, Deputy Governorate Coordinator, or ordinary member). This is descriptive organizational data, not an authorization role.
- **System role**: a technical role used to grant access.
- **Permission**: a specific action a system role or an explicitly assigned grant allows.

The platform Super Admin is a platform-level identity and is not a committee membership or committee organizational position.

## 3. System roles

| Role code | Assignment | Access baseline |
|---|---|---|
| Platform Super Admin | Exactly one platform account, provisioned internally through the platform bootstrap; not a committee role | Full access to every permission in the catalog, including committee and platform capabilities, except structurally prohibited actions such as audit-record deletion; outside committee membership |
| `ADMIN` | Chair, Governorate Coordinator, Deputy Governorate Coordinator | Same committee administration permission set |
| `DEPUTY_ADMIN` | Deputy Chair | Broad committee administration access, with higher authority than MEMBER |
| `MEMBER` | Other committee members | Assigned operational permissions only |

The three committee positions mapped to `ADMIN` receive the same technical permissions. Their organizational positions remain distinct fields and must not be inferred from the role code.

Exactly one active committee system role is allowed per membership at a time. A role change replaces the previous role and is audited; role permissions are not combined by union. Platform Super Admin is separate and is never represented as a committee membership role.

## 4. Permission rules

1. Deny by default. Every protected API endpoint must require authentication and an explicit permission check.
2. The frontend may hide unavailable actions for usability, but backend authorization is authoritative.
3. `ADMIN` has the committee-wide administrative permission set.
4. `DEPUTY_ADMIN` has broad committee operational and management access and outranks `MEMBER`; it does not become platform `SUPER_ADMIN`.
5. `MEMBER` receives only permissions explicitly assigned to that member or to the member role.
6. Report export is restricted. It must be granted explicitly and must not be assumed from ordinary membership or broad read access.
7. A user cannot grant permissions they do not hold. Role and permission assignment must be audited.
8. Inactive accounts or inactive committee memberships cannot access committee APIs, regardless of previously assigned roles.
9. Platform Super Admin is a separate platform-level identity, not a committee membership or committee role, but has full access to all permissions in the catalog, including committee operations, IAM, platform security, and Audit Log configuration. The only exception is any structurally prohibited action, including `auditlog.records.delete`. Every privileged action remains subject to authentication, backend enforcement, and Audit Log recording.

### 4.1 Hybrid role-permission model — approved 2026-12-17
- `ROLE_BASELINES` remains the immutable code-defined security baseline and guardrail for each committee role.
- `RolePermission` is the approved database-backed mechanism for controlled customization of role permissions; it does not replace or bypass the code-defined security boundary.
- Effective permissions are resolved server-side from the role baseline and only those database customizations that pass the role-specific permission envelope and policy checks.
- No database customization may grant permissions outside the role's code-defined envelope, override hard-coded restrictions, grant never-grantable capabilities, or alter Platform Super Admin authority.
- Every customization must be performed by an authorized principal and recorded in Audit Log.
- The detailed hybrid policy is approved in `docs/DECISIONS-BASELINE.md`: one role per membership; role-specific code-defined envelopes; ALLOW/DENY customization; four mandatory self-service permissions; manager authority; immediate effect; individual-grant precedence; and audit requirements. Quarterly review automation is explicitly excluded from current scope.
- Current runtime resolution implements the approved hybrid model: it resolves `ROLE_BASELINES`, applies code-defined role envelopes and persisted `RolePermission` customizations, then applies eligible membership-specific grants. Backend APIs and management UI are implemented; the final acceptance review adds targeted read/history/immutability regression coverage.

## 5. Provisioning and lifecycle

- Public registration, invitations, OTP, verification codes, and mandatory email are out of scope.
- Committee accounts are created by authorized administrators; public registration is prohibited.
- Every new member account receives a securely generated temporary password. The plaintext is disclosed to the authorized administrator once only; only the password hash is stored.
- The account is created with `must_change_password=true`. Until the member changes that password, the account is restricted to the identity, CSRF, password-change, and logout operations required to complete the first-login flow.
- Creating a member, user account, committee membership, organizational position, initial system role, and audit event must be one atomic transaction.
- If any part fails, none of the related records may be committed.
- Deactivation must revoke committee access and invalidate active sessions. The session's stored version must be checked against the current database value on every authenticated request.
- A successful forced password change clears `must_change_password`, rotates the current session, increments `session_version`, and invalidates other active sessions. Administrative credential resets and account deactivation also invalidate active sessions.
- The Super Admin is created only by the internal bootstrap command; the command must refuse to create a second platform Super Admin.

## 5A. Approved committee membership end details

The project owner clarified the intended behavior on 2026-12-17. This section supersedes the earlier lifecycle proposal wherever they conflict.

### Retained membership behavior
- Keep the existing one-to-one relationship: one user account has one CommitteeMembership record.
- Deactivation marks that same membership INACTIVE; later activation reactivates the same record.
- Reactivation clears the end fields from the membership record, matching current behavior. The prior deactivation remains traceable through its immutable Audit Log event and metadata.
- Do not introduce PENDING, multiple historical membership rows, a new-membership rejoin flow, or a terminal-INACTIVE rule.
- Keep existing SUSPENDED behavior as-is. A separate suspension/resumption history model and new suspension-cycle workflow are out of scope.

### Structured end details
- Administrative deactivation records end date/time, a supported end reason, the actor, and an Audit Log event.
- Supported reasons: RESIGNATION, TERM_END, ADMINISTRATIVE_DECISION, REMOVAL, VOLUNTARY_WITHDRAWAL, INACTIVITY, and OTHER.
- OTHER requires explanatory notes.
- Optional details: administrative decision number, approving user, approving authority/person description, and additional notes.
- The authenticated actor and operation timestamp are captured automatically.
- Audit metadata retains the structured end details even if later reactivation clears the current membership end fields.

### Unchanged behavior
Existing access checks, deactivation/reactivation permissions, session invalidation, last-ADMIN protection, and leadership-seat handling remain unchanged. This scope does not introduce automatic task reassignment or project changes.

Implementation is limited to the separately approved structured end-details change. Production database operations and deployment remain separately gated.

## 6. Authorization evaluation

For every request to a committee resource:

1. Authenticate the session.
2. Confirm the account is active.
3. Confirm the committee membership exists and is active.
4. Resolve the user's active system roles and effective permissions.
5. Check the required permission for the requested action and resource scope.
6. Deny if any required condition is missing.
7. Record security-sensitive and administrative changes in the central Audit Log.

The system must not trust role names, user IDs, membership IDs, or permission claims supplied by the browser without resolving them server-side.

## 7. Logical entities proposed for the physical schema

These are logical responsibilities, not a final table naming or migration commitment:

- User account (existing custom Django user)
- Committee membership
- Organizational position reference
- System role
- User-role assignment
- Permission
- Role-permission assignment, governed by the approved hybrid model: immutable code-defined role guardrails plus controlled database customizations
- Membership-specific ALLOW/DENY permission grant, with reason, actor, timestamp, optional expiry, replacement semantics, and audited history
- Session/security event references for revocation and audit correlation

The physical design and merged migrations define uniqueness, foreign keys, active-state behavior, indexes, transaction boundaries, and persisted semantics for controlled role customizations. Production migration state remains a separate verification item.

## 8. API capability boundaries

Expected IAM API capabilities (exact routes and serializers are part of implementation planning):

- Read current authenticated identity and effective access summary.
- List/search committee accounts and memberships for authorized administrators.
- Create a member account and membership atomically.
- Update account status and organizational position.
- Assign/revoke approved committee roles and explicitly granted permissions.
- Change/reset credentials through authorized flows.
- Revoke sessions when access or credentials change.

No public account-creation endpoint is permitted.

## 9. Security and audit requirements

Audit at minimum: account creation, activation/deactivation, role assignment/revocation, permission grant/revocation, password reset/change, session revocation, and Super Admin bootstrap attempts. Do not log raw passwords, session identifiers, CSRF tokens, or database credentials.

Permission checks must be tested at API level, including anonymous access, inactive accounts, inactive memberships, cross-user escalation attempts, restricted exports, and role changes.

## 10. Acceptance criteria before physical schema approval

- Account, membership, organizational position, system role, and permission are distinct concepts.
- Exactly one platform Super Admin is enforced as a platform-level identity, not as a committee role.
- Platform Super Admin receives all catalog permissions except structurally prohibited actions such as audit-record deletion.
- Committee `ADMIN` does not receive platform security or Audit Log configuration permissions.
- The three `ADMIN` committee positions have identical technical permissions.
- `DEPUTY_ADMIN` has broader authority than `MEMBER` but is not a platform Super Admin.
- `MEMBER` permissions are explicitly assigned.
- Report export is restricted and explicit.
- Member + account + membership + role provisioning is atomic.
- Deactivation and credential changes revoke relevant sessions.
- All authorization is enforced server-side and sensitive changes are auditable.
- The logical design is approved. Any future production schema change still requires its own explicit database-operation approval and a reviewed migration.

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
