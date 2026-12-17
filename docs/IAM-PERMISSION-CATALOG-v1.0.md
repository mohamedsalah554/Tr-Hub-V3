# IAM — Permission Catalog v1.0

Status: **Approved v1.0 — approved by the project owner.** The permission codes, bilingual labels, and role-baseline boundaries in this document are the approved catalog for IAM implementation and automated tests. This approval does not authorize production database migrations, Supabase schema changes, or production seed operations.

## 1. Catalog rules

- Codes are immutable and follow `<module>.<resource>.<action>`.
- Permission checks are enforced server-side by Django.
- All modules deny by default.
- A permission grants an action only within the caller's permitted record scope.
- `ADMIN` receives the committee-wide baseline, except prohibited actions and restricted permissions that require explicit assignment.
- `DEPUTY_ADMIN` receives operational permissions but no role/permission administration, security configuration, or report export by default.
- `MEMBER` receives only assigned permissions and records, plus the self-service permissions listed below.
- Explicit member `DENY` overrides role-derived `ALLOW`; an explicit `ALLOW` cannot bypass inactive status, resource scope, confidentiality, or immutable audit rules.
- Platform Super Admin is a separate platform-level identity, not a committee role or membership. It receives every permission in this catalog, including all committee and platform capabilities, except structurally prohibited permissions such as `auditlog.records.delete`.

## 2. Permission catalog

### Foundation

| Code | Arabic name | English name | Sensitive |
|---|---|---|---|
| `foundation.settings.view` | عرض إعدادات اللجنة | View committee settings | No |
| `foundation.settings.manage` | إدارة إعدادات اللجنة | Manage committee settings | Yes |
| `foundation.references.view` | عرض البيانات المرجعية | View reference data | No |
| `foundation.references.manage` | إدارة البيانات المرجعية | Manage reference data | Yes |
| `foundation.security.manage` | إدارة إعدادات الأمان | Manage security settings | Yes |

### IAM

| Code | Arabic name | English name | Sensitive |
|---|---|---|---|
| `iam.accounts.view` | عرض حسابات الأعضاء | View member accounts | No |
| `iam.accounts.create` | إنشاء حساب عضو | Create member account | Yes |
| `iam.accounts.update` | تعديل بيانات الحساب | Update account details | Yes |
| `iam.accounts.activate` | تفعيل الحساب | Activate account | Yes |
| `iam.accounts.deactivate` | إيقاف الحساب | Deactivate account | Yes |
| `iam.memberships.view` | عرض عضويات اللجنة | View committee memberships | No |
| `iam.memberships.manage` | إدارة عضويات اللجنة | Manage committee memberships | Yes |
| `iam.positions.assign` | تعيين المنصب التنظيمي | Assign organizational position | Yes |
| `iam.roles.view` | عرض الأدوار | View system roles | No |
| `iam.roles.assign` | تعيين أو سحب الأدوار | Assign or revoke roles | Yes |
| `iam.permissions.view` | عرض الصلاحيات | View permissions | No |
| `iam.permissions.grant` | منح أو سحب صلاحية فردية | Grant or revoke individual permission | Yes |
| `iam.sessions.revoke_all` | إلغاء كل جلسات المستخدم | Revoke all user sessions | Yes |
| `iam.passwords.reset` | إعادة تعيين كلمة المرور | Reset password | Yes |
| `iam.access.view_own` | عرض صلاحياتي | View own access summary | No |
| `iam.passwords.change_own` | تغيير كلمة مروري | Change own password | No |

### Members Management

| Code | Arabic name | English name | Sensitive |
|---|---|---|---|
| `members.records.view` | عرض سجلات الأعضاء | View member records | No |
| `members.records.create` | إضافة سجل عضو | Create member record | No |
| `members.records.update` | تعديل سجل عضو | Update member record | No |
| `members.records.archive` | أرشفة سجل عضو | Archive member record | Yes |
| `members.profile.view_own` | عرض ملفي الشخصي | View own profile | No |
| `members.profile.update_own` | تعديل ملفي الشخصي | Update own profile | No |

### Planning & Projects

| Code | Arabic name | English name | Sensitive |
|---|---|---|---|
| `planning.annual_plans.view` | عرض الخطة السنوية | View annual plans | No |
| `planning.annual_plans.manage` | إدارة الخطة السنوية | Manage annual plans | No |
| `planning.period_plans.view` | عرض الخطط الشهرية والربع سنوية | View monthly and quarterly plans | No |
| `planning.period_plans.manage` | إدارة الخطط الشهرية والربع سنوية | Manage monthly and quarterly plans | No |
| `planning.projects.view` | عرض المشروعات | View projects | No |
| `planning.projects.manage` | إدارة المشروعات | Manage projects | No |
| `planning.tasks.view_assigned` | عرض المهام المسندة | View assigned tasks | No |
| `planning.tasks.manage_assigned` | تحديث المهام المسندة | Update assigned tasks | No |

### Training Management

| Code | Arabic name | English name | Sensitive |
|---|---|---|---|
| `training.programs.view` | عرض البرامج التدريبية | View training programs | No |
| `training.programs.manage` | إدارة البرامج التدريبية | Manage training programs | No |
| `training.registrations.view` | عرض تسجيلات المتدربين | View trainee registrations | No |
| `training.registrations.manage` | إدارة تسجيلات المتدربين | Manage trainee registrations | No |
| `training.attendance.view` | عرض الحضور | View attendance | No |
| `training.attendance.manage` | تسجيل وإدارة الحضور | Manage attendance | No |
| `training.certificates.view` | عرض الشهادات | View certificates | No |
| `training.certificates.manage` | إدارة إصدار الشهادات | Manage certificate issuance | Yes |

### Surveys Management

| Code | Arabic name | English name | Sensitive |
|---|---|---|---|
| `surveys.forms.view` | عرض الاستبيانات | View surveys | No |
| `surveys.forms.manage` | إنشاء وإدارة الاستبيانات | Create and manage surveys | No |
| `surveys.responses.submit` | إرسال استجابة استبيان | Submit survey response | No |
| `surveys.responses.view_own` | عرض استجاباتي | View own responses | No |
| `surveys.responses.view` | عرض نتائج الاستبيانات | View survey responses and results | Yes |
| `surveys.responses.export` | تصدير نتائج الاستبيانات | Export survey responses | Yes |

### Trainers Management

| Code | Arabic name | English name | Sensitive |
|---|---|---|---|
| `trainers.records.view` | عرض سجلات المدربين | View trainer records | No |
| `trainers.records.create` | إضافة مدرب | Create trainer record | No |
| `trainers.records.update` | تعديل بيانات المدرب | Update trainer record | No |
| `trainers.records.archive` | أرشفة سجل مدرب | Archive trainer record | Yes |
| `trainers.assignments.manage` | إسناد المدربين للبرامج | Manage trainer assignments | No |
| `trainers.evaluations.view` | عرض تقييمات المدربين | View trainer evaluations | Yes |
| `trainers.evaluations.manage` | إدارة تقييمات المدربين | Manage trainer evaluations | Yes |

### Evaluation & Performance Management

| Code | Arabic name | English name | Sensitive |
|---|---|---|---|
| `evaluation.forms.view` | عرض نماذج التقييم | View evaluation forms | No |
| `evaluation.forms.manage` | إدارة نماذج التقييم | Manage evaluation forms | Yes |
| `evaluation.assignments.view` | عرض مهام التقييم المسندة | View assigned evaluation tasks | No |
| `evaluation.assignments.manage` | إدارة إسناد التقييمات | Manage evaluation assignments | Yes |
| `evaluation.responses.submit_assigned` | إرسال التقييم المسند | Submit assigned evaluation | No |
| `evaluation.responses.view_assigned` | عرض التقييمات المسموح بها | View permitted evaluation responses | Yes |
| `evaluation.annual_review.view` | عرض المراجعة السنوية | View annual review | Yes |
| `evaluation.annual_review.finalize` | اعتماد المراجعة السنوية | Finalize annual review | Yes |
| `evaluation.annual_review.reopen` | إعادة فتح المراجعة السنوية | Reopen annual review | Yes |

### Audit Log

| Code | Arabic name | English name | Sensitive |
|---|---|---|---|
| `auditlog.records.view` | عرض سجل المراجعة | View audit records | Yes |
| `auditlog.operational_events.view` | عرض أحداث التشغيل المحدودة | View limited operational events | Yes |
| `auditlog.configuration.manage` | إدارة إعدادات سجل المراجعة | Manage audit configuration | Yes |

### Cross-module restricted permissions

| Code | Arabic name | English name | Sensitive |
|---|---|---|---|
| `reports.export` | تصدير التقارير | Export reports | Yes |

## 3. Role assignment baseline

This table defines the baseline role grants. "Assigned only" means the permission is not granted to every MEMBER; an administrator must assign it to a member and constrain it to specific records.

| Permission group | ADMIN | DEPUTY_ADMIN | MEMBER |
|---|---|---|---|
| Foundation settings/references | All except platform-only capabilities | View only | None |
| Foundation security | None — Platform Super Admin only | None | None |
| IAM account/membership administration | All committee account and membership actions | View accounts and memberships | Own account only |
| IAM role/permission administration | Role assignment and individual grants | None | None |
| IAM session/password administration | Reset/revoke for authorized accounts | No global reset/revoke | Change own password; logout |
| Members Management | All member record actions | Operational member record actions | Assigned records/actions; own profile |
| Planning & Projects | All planning/project actions | Operational planning/project actions | Assigned plans/projects/tasks |
| Training Management | All training actions | Operational training actions | Assigned programs, own registration/attendance, specifically assigned actions |
| Surveys Management | All survey actions | Operational survey lifecycle and permitted results | Submit intended surveys; own response; assigned result access only |
| Trainers Management | All trainer actions | Operational trainer actions | Assigned trainer records/actions only |
| Evaluation & Performance | All actions including privileged annual review controls | Operational actions; no finalization/reopening by default | Assigned evaluation tasks and own permitted feedback |
| Audit Log | Read permitted audit records/events; no configuration | Limited operational event read; no configuration | None |
| `reports.export` | Explicit per-account grant only | No | No |

Platform Super Admin authority is additional to the committee-role table above; it is not a fourth committee role. It receives all catalog permissions, including `foundation.security.manage` and `auditlog.configuration.manage`, without needing a committee membership or individual grant.

Additional constraints:
- No role or platform principal receives `auditlog.records.delete`; audit records are append-only.
- `reports.export` is never inherited automatically from ADMIN, DEPUTY_ADMIN, or MEMBER. It is granted explicitly to specifically approved ADMIN accounts only.
- `surveys.responses.export` is separately sensitive and does not automatically grant general report export.
- DEPUTY_ADMIN does not receive `iam.roles.assign`, `iam.permissions.grant`, `foundation.security.manage`, `auditlog.configuration.manage`, `evaluation.annual_review.finalize`, or `evaluation.annual_review.reopen` by default.
- The ADMIN role baseline includes `evaluation.annual_review.finalize` and `evaluation.annual_review.reopen`; report export remains individually restricted even for ADMIN.
- Committee ADMIN does not receive `foundation.security.manage` or `auditlog.configuration.manage`; those platform configuration permissions are reserved for Platform Super Admin.

## 4. Explicit member grants and precedence

Permission resolution order:
1. Reject unauthenticated users.
2. Reject inactive accounts.
3. Reject missing, inactive, or suspended committee membership for committee APIs.
4. Resolve current role permissions.
5. Apply current member-specific grants; explicit DENY overrides role ALLOW.
6. Enforce record ownership, assignment, audience, and confidentiality scope.
7. Enforce hard restrictions: no audit deletion, no privilege escalation, no report export without the explicit restricted grant.
8. Allow only if all checks pass.

Every individual grant requires a reason, granting actor, timestamp, optional expiry, and revocation history. A member grant cannot grant role/permission administration or platform Super Admin privileges.

## 5. API enforcement and test requirements

For each permission code, implementation must include:
- a backend permission definition;
- endpoint/action mapping;
- object-scope validation where applicable;
- tests for anonymous, authenticated-but-unassigned, assigned, denied, expired-grant, inactive-account, and inactive-membership cases as applicable.

Required security regression cases:
- MEMBER cannot access another member's private record by changing an ID.
- MEMBER cannot self-assign a role or permission.
- DEPUTY_ADMIN cannot assign/revoke roles or grants.
- DEPUTY_ADMIN cannot export reports by default.
- ADMIN without the explicit `reports.export` grant cannot export reports.
- An explicit DENY blocks role-derived permission.
- An expired or revoked grant does not authorize access.
- Inactive/suspended membership blocks all committee APIs.
- No user can delete or rewrite audit records.
- Annual review finalization/reopening is blocked for DEPUTY_ADMIN and MEMBER by default.
- Survey response access follows survey audience and privacy settings.
- Trainer evaluation data follows evaluator/subject assignment and confidentiality.


## 6. Canonical approval record

The project owner approved Permission Catalog v1.0, including:
- the complete permission codes and bilingual labels listed in this catalog;
- the ADMIN, DEPUTY_ADMIN, and MEMBER committee baselines, plus the separate Platform Super Admin full-catalog rule (excluding structurally prohibited audit deletion);
- the approved operational access of DEPUTY_ADMIN without role/permission administration, security configuration, or default general report export;
- separate sensitive handling for survey-response export and general report export;
- ADMIN-only annual review finalization and reopening by default;
- record/action-assignment-based MEMBER access, including approved self-service and intended survey participation;
- explicit member ALLOW/DENY grant precedence, expiry/revocation behavior, and the security regression requirements.

This catalog is the approved baseline for implementation. Any change to permission codes, role grants, sensitive restrictions, or access scope requires a reviewed revision and explicit project-owner approval.

**Implementation boundary:** IAM code, permission definitions, endpoint mapping, and automated tests may proceed against this approved catalog. This document does not authorize additional production migrations, Supabase schema changes, or production seed operations.
