# TR Hub V3

Independent implementation of TR Hub for one Training & Development Committee in Qalyubia.

## Approved module scope

1. Foundation
2. IAM
3. Members Management
4. Planning & Projects
5. Training Management
6. Surveys Management
7. Trainers Management
8. Evaluation & Performance Management
9. Audit Log

No additional modules are in scope for this phase. Training Impact Measurement is not an active module.

## Technology stack

- Backend: Django + Django REST Framework
- Frontend: React + TypeScript + Vite
- Database: PostgreSQL
- Local orchestration: Docker Compose

## Identity and access baseline

- Username and password are the authentication credentials; the custom User model has no email field.
- Display name mirrors username.
- The platform Super Admin is separate from committee membership and committee roles, and is provisioned through the internal bootstrap flow.
- The four designated leadership positions are Chair (`ADMIN`), Deputy Chair (`DEPUTY_ADMIN`), Governorate Coordinator (`ADMIN`), and Deputy Governorate Coordinator (`ADMIN`).
- Ordinary committee members use `MEMBER`; individual permission grants are supported by the IAM data model.
- Each committee account is linked to a committee membership. Public self-registration is not part of the approved workflow.

## Product experience baseline

- Arabic and English interface copy with RTL/LTR direction.
- Light and dark themes.
- Authenticated committee workspace with a dedicated Members Management experience.
- Member account actions are permission-gated and integrated with the IAM API.

## Scope guardrails

- V3 is independent. Preserve V2 unchanged; do not copy its code, migrations, schema, or data automatically.
- One committee / one governorate only.
- No mandatory email, OTP, invitation code, verification code, or public registration.
- Zero-budget development baseline; use demo data for development and testing.
- Do not introduce modules beyond the approved scope above.

## Local development

1. Copy `.env.example` to `.env` and set local-only values.
2. Run `docker compose up --build`.
3. The local configuration exposes the backend on http://localhost:8000 and the frontend on http://localhost:5173.

## Implementation snapshot (2026-12-17)

**Verified main baseline:** `3cd4274ee50da770303e1906a57ad57bb547caa1` (merged PR #28).

This repository is under active development and is not yet a completed production system.

### Implemented in the current codebase

- Custom username-only Django User model, CSRF-protected login/logout, current-user endpoint, and platform Super Admin bootstrap flow.
- Password change flow, including the forced-change flag used for temporary credentials.
- IAM role, organizational position, permission, membership-role, and member-specific permission-grant models.
- Member account provisioning and account actions: activation, deactivation, temporary-password reset, and session revocation.
- Dedicated Members Management UI connected to the IAM API, with Arabic/English copy and permission-aware controls.
- Audit event recording for authentication and member-account security actions.
- Light/dark theme provider and language-direction handling in the application shell.
- Leadership-position occupancy constraints and safeguards around the active Admin population.

### Not yet represented as completed modules

The following approved areas still require implementation and/or dedicated acceptance verification; their presence in the approved scope must not be read as evidence that they are complete:

- Planning & Projects
- Training Management
- Surveys Management
- Trainers Management
- Evaluation & Performance Management

Foundation and IAM also require continued end-to-end acceptance review beyond the implemented flows listed above. Audit Log has backend event-recording foundations; its complete user-facing review experience is not claimed as finished here.

### Verification notes

- Main CI run [#49996303110](https://github.com/mohamedsalah554/Tr-Hub-V3/actions/runs/49996303110), on the verified baseline above, completed successfully; Backend and Frontend jobs both passed. The run validates the checks it executed, not production readiness or full end-to-end acceptance.
- CI success does not by itself establish production readiness or prove that every approved workflow has passed end-to-end acceptance testing.
- No production database migration is implied by this README.
- Session-version enforcement across every authenticated request and the full session-invalidation path remain subject to explicit security acceptance verification.

See [Master Project Baseline](docs/TR-HUB-V3-MASTER-BASELINE-v1.0.md), [Implementation Roadmap](docs/IMPLEMENTATION-ROADMAP.md), and [Decisions Baseline](docs/DECISIONS-BASELINE.md) for project decisions and the remaining delivery plan. These documents record the approved scope, current verified implementation state, and remaining acceptance work against the repository baseline stated above.
