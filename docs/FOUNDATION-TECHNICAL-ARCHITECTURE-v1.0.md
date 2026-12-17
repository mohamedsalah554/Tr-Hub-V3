# TR Hub V3 — Foundation Technical Architecture v1.0

**Status:** Approved architectural baseline  
**Scope:** Foundation Technical Design — Part 00  
**Repository:** `mohamedsalah554/Tr-Hub-V3`  
**Target branch:** `main`

---

## 1. Purpose and Scope

This document records the approved technical architecture baseline for TR Hub V3. It translates the approved logical design into implementation-level architectural constraints without implementing application code, database migrations, seed data, RLS policies, or deployment changes.

TR Hub V3 remains independent from V2. Foundation is a shared platform layer consumed by the nine in-scope modules. IAM remains the sole authority for authorization and access-control decisions.

This document does not replace the approved Foundation Logical Design, IAM baseline, master baseline, or module-specific logical designs. In case of conflict, the approved IAM and logical-design decisions remain authoritative; conflicts must be resolved explicitly rather than silently changing those decisions.

## 2. Approved Technology Baseline

- Backend: Django 5.2 and Django REST Framework.
- Frontend: React with TypeScript.
- Database: PostgreSQL.
- Development and local runtime: Docker and Docker Compose.
- CI: GitHub Actions.
- Current authentication starting point: Django session authentication with CSRF protection.

The repository's actual implementation must be checked before introducing or changing dependencies, frameworks, or infrastructure.

## 3. Architectural Style — Modular Monolith

**Decision: Approved.**

TR Hub V3 uses a Modular Monolith:

- One Django backend application, organized into independently bounded Django Apps.
- One React frontend application, organized by application features and modules.
- One PostgreSQL database initially.
- Explicit internal service contracts between backend apps.
- No microservices or inter-app HTTP calls within the Django process.

Modules remain logically separated and own their business rules and data responsibilities. This structure does not imply that modules may bypass Foundation or IAM contracts.

## 4. Backend Architecture — Layered Django Apps

**Decision: Approved.**

Backend apps follow a layered structure appropriate to their actual complexity:

```text
app_name/
├── api/
│   ├── views.py
│   ├── serializers.py
│   └── urls.py
├── services/
├── domain/
├── models/
├── integrations/
├── tests/
└── apps.py
```

Responsibilities:

- **api:** HTTP endpoints, request/response handling, and input validation.
- **services:** application use cases and orchestration.
- **domain:** module-owned business rules and policies.
- **models:** persistence models and relationships owned by the app.
- **integrations:** explicit adapters/contracts for approved interactions with other apps and shared services.
- **tests:** automated tests for the app.

Not every app must create every directory. The structure should remain proportionate; avoid empty abstraction layers. API views should not accumulate complex business logic. An app must not write directly to another app's tables or bypass that app's service boundary.

## 5. Frontend Architecture — Feature-Based

**Decision: Approved.**

The React application uses a feature-based structure with centralized Foundation services:

```text
frontend/src/
├── app/
│   ├── providers/
│   ├── router/
│   └── configuration/
├── foundation/
│   ├── localization/
│   ├── theme/
│   ├── preferences/
│   ├── notifications/
│   ├── settings/
│   ├── references/
│   └── shell/
├── shared/
│   ├── components/
│   ├── hooks/
│   ├── api/
│   ├── types/
│   └── utilities/
├── modules/
└── styles/
```

- **app:** application bootstrap, providers, routing, and app configuration.
- **foundation:** shared platform capabilities defined by the approved Foundation logical design.
- **shared:** reusable UI components and utilities without module-specific business ownership.
- **modules:** module-owned screens, components, and frontend workflows.
- **styles:** global styles and design-system integration.

The tree is a logical target, not a claim that these folders already exist in the repository. Existing code must be inspected and migrated incrementally. Modules must consume Foundation services rather than creating parallel implementations of localization, theme, preferences, notifications, or other shared capabilities. Cross-module dependencies must use explicit public contracts.

## 6. Integration Architecture

**Decision: Approved.**

| Interaction | Approved mechanism |
|---|---|
| React to Django | REST API |
| Django module to Foundation | Internal service contracts |
| Django module to IAM | IAM authorization services |
| Foundation to Audit Log | Central Audit Service |
| Module to notifications | Foundation Notification Service |
| Django to PostgreSQL | Django ORM |

Because the backend is a Modular Monolith, Django apps communicate through in-process service interfaces, not HTTP calls to one another. No module may create an alternate authorization mechanism or a parallel audit/notification infrastructure.

## 7. Security Architecture

**Decision: Approved.**

1. IAM is the only authorization authority. No module or Foundation component may implement a competing permission engine.
2. Backend endpoints and services must enforce authorization. Frontend visibility or disabled controls are not security boundaries.
3. Access checks must include the relevant resource/object and its permitted scope, not merely a broad role or page-level permission.
4. Foundation must use IAM authorization services and must not independently decide access.
5. Administrative and security-relevant actions are recorded through the central Audit Log service, in accordance with the approved audit design.
6. Retain session authentication with CSRF protection as the current starting point. Replacing the authentication mechanism requires a separate explicit architecture decision.
7. Logs must not expose passwords, authentication tokens, secrets, or unnecessary sensitive personal data.

These rules preserve the approved IAM model and do not amend its roles, permissions, or policy semantics.

## 8. Data and Infrastructure Architecture

**Decision: Approved.**

- Use one PostgreSQL database and one database schema initially.
- Each Django app owns its models and writes to its own data.
- Cross-app data changes must go through the owning app's service contract; direct writes to another app's tables are prohibited.
- Use database transactions (including Django `transaction.atomic`) for operations requiring atomic multi-step persistence.
- Use `transaction.on_commit` for appropriate actions that must occur only after a successful commit.
- Do not introduce Redis, Celery, or a message broker without a concrete, documented use case and an explicit decision.
- Use Docker and Docker Compose for the current development/runtime baseline.
- Keep file-storage integration behind a replaceable interface; do not bind the architecture prematurely to a specific external provider.
- Reconcile the PostgreSQL major-version difference currently observed between local Compose configuration and CI before relying on environment parity.

No database migrations, schema changes, seed data, RLS policies, or infrastructure deployment are authorized by this architecture approval.

## 9. Quality and Testing Architecture

**Decision: Approved.**

The quality strategy includes five test levels:

1. **Unit tests:** isolated services, domain rules, and utilities.
2. **Integration tests:** interactions between apps and shared services.
3. **API tests:** endpoint behavior, validation, response contracts, and authorization.
4. **Frontend tests:** components, hooks, and user-visible behavior.
5. **Contract tests:** conformance to Foundation, IAM, and other approved service/API contracts.

### CI quality gates

Pull requests must pass the applicable automated checks:

- Backend linting and Django system checks.
- Backend automated tests.
- Frontend linting and TypeScript checks.
- Frontend automated tests.
- Frontend production build.
- Relevant integration and contract tests.

A pull request must not be merged when a required check fails. Each module owns tests for its behavior. Changes to Foundation require tests for affected consumers; IAM changes require authorization compatibility tests. Existing module acceptance criteria remain mandatory.

The current repository CI workflow must be assessed and expanded where required; this document does not claim that all these gates are already implemented.

## 10. Architecture Guardrails

- Preserve the approved nine-module scope.
- Preserve the separation between Foundation, IAM, Audit Log, and module-owned business logic.
- Do not introduce microservices, duplicate platform services, or unnecessary infrastructure.
- Do not let frontend checks substitute for backend authorization.
- Do not let modules directly mutate another module's data.
- Do not start migrations until the Custom User Model, IAM implementation dependencies, and foundational data relationships are settled.
- Inspect the current repository before every implementation decision; this document describes the target architecture, not the current state of every file.
- Implement incrementally on dedicated branches with reviewable pull requests.

## 11. Deferred Technical Designs

The following require their own detailed design and approval before implementation:

- Final database and relationship design, including the Custom User Model dependencies.
- Detailed IAM/security implementation and authorization integration.
- Migration sequencing and migration safety strategy.
- Detailed API contracts and service interfaces.
- Concrete frontend testing framework and test organization, if not already established.
- Background processing or external storage choices, if a real use case emerges.
- Deployment and production operations architecture.

## 12. Approval Record

Part 00 decisions approved during the design review:

1. Modular Monolith architecture.
2. Layered Django backend architecture.
3. Feature-Based React frontend architecture.
4. Internal service-contract integration architecture.
5. IAM-centered security architecture with session authentication and CSRF retained as the starting point.
6. Single-PostgreSQL data and infrastructure architecture.
7. Five-level testing strategy and CI quality gates.

**Approval boundary:** This document records architectural decisions only. It does not authorize application-code implementation, database changes, migrations, seed data, RLS changes, or deployment.
