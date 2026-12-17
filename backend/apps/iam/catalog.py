"""Canonical IAM permission codes.

This registry is code-only and intentionally creates no database tables.
The approved catalog is the source of truth for identifiers and labels.
"""

PERMISSIONS = {
    # Foundation
    "foundation.settings.view": ("عرض إعدادات اللجنة", "View committee settings", False),
    "foundation.settings.manage": ("إدارة إعدادات اللجنة", "Manage committee settings", True),
    "foundation.references.view": ("عرض البيانات المرجعية", "View reference data", False),
    "foundation.references.manage": ("إدارة البيانات المرجعية", "Manage reference data", True),
    "foundation.security.manage": ("إدارة إعدادات الأمان", "Manage security settings", True),
    # IAM
    "iam.accounts.view": ("عرض حسابات الأعضاء", "View member accounts", False),
    "iam.accounts.create": ("إنشاء حساب عضو", "Create member account", True),
    "iam.accounts.update": ("تعديل بيانات الحساب", "Update account details", True),
    "iam.accounts.activate": ("تفعيل الحساب", "Activate account", True),
    "iam.accounts.deactivate": ("إيقاف الحساب", "Deactivate account", True),
    "iam.memberships.view": ("عرض عضويات اللجنة", "View committee memberships", False),
    "iam.memberships.manage": ("إدارة عضويات اللجنة", "Manage committee memberships", True),
    "iam.positions.view": ("عرض المناصب التنظيمية", "View organizational positions", False),
    "iam.positions.assign": ("تعيين المنصب التنظيمي", "Assign organizational position", True),
    "iam.roles.view": ("عرض الأدوار", "View system roles", False),
    "iam.roles.assign": ("تعيين أو سحب الأدوار", "Assign or revoke roles", True),
    "iam.permissions.view": ("عرض الصلاحيات", "View permissions", False),
    "iam.permissions.grant": ("منح أو سحب صلاحية فردية", "Grant or revoke individual permission", True),
    "iam.sessions.revoke_all": ("إلغاء كل جلسات المستخدم", "Revoke all user sessions", True),
    "iam.passwords.reset": ("إعادة تعيين كلمة المرور", "Reset password", True),
    "iam.access.view_own": ("عرض صلاحياتي", "View own access summary", False),
    "iam.passwords.change_own": ("تغيير كلمة مروري", "Change own password", False),
    # Members Management
    "members.records.view": ("عرض سجلات الأعضاء", "View member records", False),
    "members.records.create": ("إضافة سجل عضو", "Create member record", False),
    "members.records.update": ("تعديل سجل عضو", "Update member record", False),
    "members.records.archive": ("أرشفة سجل عضو", "Archive member record", True),
    "members.profile.view_own": ("عرض ملفي الشخصي", "View own profile", False),
    "members.profile.update_own": ("تعديل ملفي الشخصي", "Update own profile", False),
    # Planning & Projects
    "planning.annual_plans.view": ("عرض الخطة السنوية", "View annual plans", False),
    "planning.annual_plans.manage": ("إدارة الخطة السنوية", "Manage annual plans", False),
    "planning.period_plans.view": ("عرض الخطط الشهرية والربع سنوية", "View monthly and quarterly plans", False),
    "planning.period_plans.manage": ("إدارة الخطط الشهرية والربع سنوية", "Manage monthly and quarterly plans", False),
    "planning.projects.view": ("عرض المشروعات", "View projects", False),
    "planning.projects.manage": ("إدارة المشروعات", "Manage projects", False),
    "planning.tasks.view_assigned": ("عرض المهام المسندة", "View assigned tasks", False),
    "planning.tasks.manage_assigned": ("تحديث المهام المسندة", "Update assigned tasks", False),
    # Training Management
    "training.programs.view": ("عرض البرامج التدريبية", "View training programs", False),
    "training.programs.manage": ("إدارة البرامج التدريبية", "Manage training programs", False),
    "training.registrations.view": ("عرض تسجيلات المتدربين", "View trainee registrations", False),
    "training.registrations.manage": ("إدارة تسجيلات المتدربين", "Manage trainee registrations", False),
    "training.attendance.view": ("عرض الحضور", "View attendance", False),
    "training.attendance.manage": ("تسجيل وإدارة الحضور", "Manage attendance", False),
    "training.certificates.view": ("عرض الشهادات", "View certificates", False),
    "training.certificates.manage": ("إدارة إصدار الشهادات", "Manage certificate issuance", True),
    # Surveys Management
    "surveys.forms.view": ("عرض الاستبيانات", "View surveys", False),
    "surveys.forms.manage": ("إنشاء وإدارة الاستبيانات", "Create and manage surveys", False),
    "surveys.responses.submit": ("إرسال استجابة استبيان", "Submit survey response", False),
    "surveys.responses.view_own": ("عرض استجاباتي", "View own responses", False),
    "surveys.responses.view": ("عرض نتائج الاستبيانات", "View survey responses and results", True),
    "surveys.responses.export": ("تصدير نتائج الاستبيانات", "Export survey responses", True),
    # Trainers Management
    "trainers.records.view": ("عرض سجلات المدربين", "View trainer records", False),
    "trainers.records.create": ("إضافة مدرب", "Create trainer record", False),
    "trainers.records.update": ("تعديل بيانات المدرب", "Update trainer record", False),
    "trainers.records.archive": ("أرشفة سجل مدرب", "Archive trainer record", True),
    "trainers.assignments.manage": ("إسناد المدربين للبرامج", "Manage trainer assignments", False),
    "trainers.evaluations.view": ("عرض تقييمات المدربين", "View trainer evaluations", True),
    "trainers.evaluations.manage": ("إدارة تقييمات المدربين", "Manage trainer evaluations", True),
    # Evaluation & Performance
    "evaluation.forms.view": ("عرض نماذج التقييم", "View evaluation forms", False),
    "evaluation.forms.manage": ("إدارة نماذج التقييم", "Manage evaluation forms", True),
    "evaluation.assignments.view": ("عرض مهام التقييم المسندة", "View assigned evaluation tasks", False),
    "evaluation.assignments.manage": ("إدارة إسناد التقييمات", "Manage evaluation assignments", True),
    "evaluation.responses.submit_assigned": ("إرسال التقييم المسند", "Submit assigned evaluation", False),
    "evaluation.responses.view_assigned": ("عرض التقييمات المسموح بها", "View permitted evaluation responses", True),
    "evaluation.annual_review.view": ("عرض المراجعة السنوية", "View annual review", True),
    "evaluation.annual_review.finalize": ("اعتماد المراجعة السنوية", "Finalize annual review", True),
    "evaluation.annual_review.reopen": ("إعادة فتح المراجعة السنوية", "Reopen annual review", True),
    # Audit Log
    "auditlog.records.view": ("عرض سجل المراجعة", "View audit records", True),
    "auditlog.operational_events.view": ("عرض أحداث التشغيل المحدودة", "View limited operational events", True),
    "auditlog.configuration.manage": ("إدارة إعدادات سجل المراجعة", "Manage audit configuration", True),
    # Cross-module restricted
    "reports.export": ("تصدير التقارير", "Export reports", True),
}

ROLE_CODES = ("ADMIN", "DEPUTY_ADMIN", "MEMBER")
POSITION_CODES = (
    "CHAIR",
    "DEPUTY_CHAIR",
    "GOV_COORDINATOR",
    "DEPUTY_GOV_COORDINATOR",
    "MEMBER",
)

# Hard restrictions: no ordinary role or individual grant may bypass these.
NEVER_GRANTABLE = frozenset({"auditlog.records.delete"})
ADMIN_ONLY_RESTRICTED = frozenset({
    "reports.export",
    "iam.roles.assign",
    "iam.permissions.grant",
    "foundation.security.manage",
    "auditlog.configuration.manage",
    "evaluation.annual_review.finalize",
    "evaluation.annual_review.reopen",
})


def permission_codes():
    """Return the canonical permission codes in stable sorted order."""
    return tuple(sorted(PERMISSIONS))


def validate_permission_codes(codes):
    """Raise ValueError if a role/grant references an unknown code."""
    unknown = set(codes) - PERMISSIONS.keys()
    if unknown:
        raise ValueError(f"Unknown IAM permission code(s): {', '.join(sorted(unknown))}")
