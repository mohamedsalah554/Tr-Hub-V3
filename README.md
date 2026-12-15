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

No additional modules are in scope for this phase.

## Stack
- Backend: Django + Django REST Framework
- Frontend: React + TypeScript + Vite
- Database: PostgreSQL
- Local orchestration: Docker Compose

## Identity baseline
- Custom Django user model is defined before the first migration.
- Username is the login identifier; email is optional.
- Display name mirrors username.
- Exactly one platform Super Admin is created through an internal management command, not public registration.
- The platform Super Admin is separate from committee membership and committee roles.

## Scope guardrails
- V3 is independent. Preserve V2 unchanged; do not copy its code, migrations, schema, or data automatically.
- One committee / one governorate only.
- Four committee leadership accounts: Chair (`ADMIN`), Deputy Chair (`DEPUTY_ADMIN`), Governorate Coordinator (`ADMIN`), Deputy Governorate Coordinator (`ADMIN`).
- Ordinary committee members use `MEMBER` and assigned permissions.
- No mandatory email, OTP, invitation code, verification code, or public registration.
- Arabic and English; RTL/LTR; light/dark.
- Zero-budget development baseline; demo data only.
- Training Impact Measurement is not an active module.

## Start
1. Copy `.env.example` to `.env` and set local-only values.
2. Run `docker compose up --build`.
3. Backend is exposed on http://localhost:8000 and frontend on http://localhost:5173.

## Current implementation status
This is an initial scaffold, not a completed production system. The custom user model and internal Super Admin bootstrap command are present. IAM permissions, committee membership, domain schemas, migrations, API endpoints, and production security controls remain to be implemented and tested.
