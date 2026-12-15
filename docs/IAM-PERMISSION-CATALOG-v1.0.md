# IAM — Permission Catalog v1.0 (Review Draft)

Status: **Approved v1.0 — approved by the project owner. This approval authorizes IAM implementation and automated tests, but does not authorize database migrations or Supabase schema changes.** The role baseline is derived from the approved IAM Permission Matrix v1.0. Permission codes and their exact action boundaries require owner review. No migrations, seed data, or Supabase schema changes are authorized.

## 1. Catalog rules

- Codes are immutable and follow `<module>.<resource>.<action>`.
- Permission checks are enforced server-side by Django.
- All modules deny by default.
- A permission grants an action only within the caller's permitted record scope.
- `ADMIN` receives the committee-wide baseline, except prohibited actions and restricted permissions that require explicit assignment.
- `DEPUTY_ADMIN` receives operational permissions but no role/permission administration, security configuration, or report export by default.
- `MEMBER` receives only assigned permissions and records, plus the self-service permissions listed below.
- Explicit member `DENY` overrides role-derived `ALLOW`; an explicit `ALLOW` cannot bypass inactive status, resource scope, confidentiality, or immutable audit rules.
- The platform Super Admin is separate from committee roles. Platform setup/recovery capabilities are not represented by this committee permission catalog.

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
| Foundation security | `foundation.security.manage` | None | None |
| IAM account/membership administration | All committee account and membership actions | View accounts and memberships | Own account only |
| IAM role/permission administration | Role assignment and individual grants | None | None |
| IAM session/password administration | Reset/revoke for authorized accounts | No global reset/revoke | Change own password; logout |
| Members Management | All member record actions | Operational member record actions | Assigned records/actions; own profile |
| Planning & Projects | All planning/project actions | Operational planning/project actions | Assigned plans/projects/tasks |
| Training Management | All training actions | Operational training actions | Assigned programs, own registration/attendance, specifically assigned actions |
| Surveys Management | All survey actions | Operational survey lifecycle and permitted results | Submit intended surveys; own response; assigned result access only |
| Trainers Management | All trainer actions | Operational trainer actions | Assigned trainer records/actions only |
| Evaluation & Performance | All actions including privileged annual review controls | Operational actions; no finalization/reopening by default | Assigned evaluation tasks and own permitted feedback |
| Audit Log | Full permitted read and configuration | Limited operational event read | None |
| `reports.export` | Explicit per-account grant only | No | No |

Additional constraints:
- No role receives `auditlog.records.delete`; audit records are append-only.
- `reports.export` is never inherited automatically from ADMIN, DEPUTY_ADMIN, or MEMBER. It is granted explicitly to specifically approved ADMIN accounts only.
- `surveys.responses.export` is separately sensitive and does not automatically grant general report export.
- DEPUTY_ADMIN does not receive `iam.roles.assign`, `iam.permissions.grant`, `foundation.security.manage`, `auditlog.configuration.manage`, `evaluation.annual_review.finalize`, or `evaluation.annual_review.reopen` by default.
- The ADMIN role baseline may include `evaluation.annual_review.finalize` and `evaluation.annual_review.reopen`; report export remains individually restricted even for ADMIN.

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

## 6. Approval record

The project owner approved the complete permission catalog v1.0, including the exact action list and codes, DEPUTY_ADMIN operational baseline, separate survey-response export permission, restricted general report export, ADMIN-only annual review finalization/reopening, and record/action-assignment model for MEMBER.

**Implementation gate:** IAM permission definitions, endpoint enforcement, and automated tests may proceed against this approved catalog. Database migrations and Supabase schema changes remain blocked until the complete database design is approved.


## 7. Approval record

The project owner approved Permission Catalog v1.0, including the exact permission code set, bilingual labels, role baselines, sensitive permission restrictions, member-specific grant precedence, record-scope rules, and the listed security regression requirements.

Implementation may proceed against this approved catalog. Any permission additions, removals, renames, or role-baseline changes require a reviewed revision. Database migrations, permission seed execution against Supabase, and schema changes remain blocked until the complete database design is separately finalized and approved.


## 7. Approval record

The project owner approved Permission Catalog v1.0, including:
- the permission codes and bilingual labels listed in this catalog;
- the operational permission baseline for DEPUTY_ADMIN across business modules;
- separate sensitive permission handling for survey response export and general report export;
- ADMIN-only annual review finalization and reopening by default;
- record/action-assignment-based MEMBER access, subject to self-service and intended survey participation.

This catalog is the approved baseline for implementation. Any change to permission codes, role grants, sensitive restrictions, or access scope must be documented as a reviewed revision.

Database migrations, Supabase schema changes, and permission seed execution remain blocked until the full database design implementation gate is explicitly approved.


## 7. Approval record

The project owner approved this Permission Catalog v1.0, including:
- the listed permission codes and bilingual labels;
- the ADMIN, DEPUTY_ADMIN, and MEMBER baseline;
- DEPUTY_ADMIN operational access without role/permission administration, security configuration, or default report export;
- separate sensitive survey-response export and general report export restrictions;
- ADMIN-only annual review finalization and reopening by default;
- record/action assignment-based MEMBER access;
- explicit member ALLOW/DENY grant precedence and the security test requirements.

This approved catalog is the baseline for IAM implementation. Any policy change must be documented as a reviewed revision.

**Implementation boundary:** IAM application code, permission definitions, endpoint mapping, and automated tests may proceed. Do not create or apply database migrations, seed database rows, or alter Supabase until the complete physical database design is approved for implementation and the project owner explicitly authorizes that database step.
