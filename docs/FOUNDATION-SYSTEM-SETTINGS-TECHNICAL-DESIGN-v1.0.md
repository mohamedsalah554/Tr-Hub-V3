# Foundation Technical Design — Part 01: System Settings

**Version:** 1.0  
**Status:** Approved design baseline; implementation not authorized by this document  
**Repository:** TR Hub V3  
**Target branch:** `main`  
**Scope:** Technical design for the Foundation System Settings capability

---

## 1. Purpose and Design Boundary

This document translates the approved Foundation Logical Design — Part 01 (System Settings) into a technical design that fits the approved Foundation Technical Architecture.

It defines the Registry, setting definition contract, configuration resolution, read and management services, caching and revision consistency, update lifecycle, application policies, REST API behavior, IAM enforcement, Audit Log integration, failure handling, and testing requirements.

### 1.1 Authoritative boundaries

- Foundation owns the central System Settings infrastructure and configuration services.
- Each Module owns its business logic and the meaning/application of its own settings.
- Each Module contributes its setting definitions through the approved registration contract; Foundation validates and centrally registers those definitions.
- IAM remains the only authorization and permission-decision authority. Foundation must not introduce a parallel permission engine.
- Audit Log remains the owner of audit-event persistence. Foundation must not create a parallel audit store or write directly to Audit Log tables.
- System Settings are not a place for environment variables, secrets, credentials, or deployment-specific secret material.
- This is a design-only artifact. It does not authorize code changes, database schema changes, migrations, seed data, RLS, or deployment.

### 1.2 Related approved baselines

- `docs/FOUNDATION-LOGICAL-DESIGN-v1.0.md`
- `docs/FOUNDATION-TECHNICAL-ARCHITECTURE-v1.0.md`
- `docs/FOUNDATION-IAM-ACCEPTANCE-MATRIX-v1.0.md`
- `docs/TR-HUB-V3-MASTER-BASELINE-v1.0.md`
- `docs/DECISIONS-BASELINE.md`

If an implementation detail appears to conflict with IAM or the approved Foundation logical design, the approved baseline takes precedence and the conflict must be resolved before implementation.

---

## 2. Settings Architecture and Configuration Registry

### 2.1 Centralized static Registry

The Registry is a centralized, code-defined catalog of all supported platform and Module setting definitions.

- Definitions are part of the application Baseline and are maintained in project source files.
- Definitions are not dynamically created or edited through the administration UI.
- Definitions are not stored as mutable Registry records in PostgreSQL.
- PostgreSQL stores custom values as Setting Overrides only.
- Foundation owns Registry initialization, validation, aggregation, and exposure through the Configuration Service.
- Modules own the definitions they contribute, but cannot write directly to the central Registry or Foundation tables.

This is a **Centralized Static Registry with Module-Owned Definitions**.

### 2.2 Registration lifecycle

1. A Module declares its setting definitions using the agreed definition contract.
2. Foundation discovers and collects the declared definitions during application initialization.
3. Foundation validates each definition and the complete Registry.
4. Duplicate keys, invalid owners, incompatible defaults, invalid rules, and incomplete definitions cause Registry validation to fail.
5. A validated Registry is made available to the Configuration Service.
6. Modules consume effective values through the read-only Configuration Read Service.

A Module must not mutate the Registry at runtime or bypass Foundation registration.

### 2.3 Registry validation requirements

Registry validation must verify at least:

- Every setting has a unique key.
- Namespace and owner module are present and valid.
- The declared owner is the Module responsible for the setting.
- The default value is compatible with the declared data type.
- Validation rules are structurally valid and compatible with the data type.
- Enumerated settings have valid allowed values.
- Application policy is one of the approved policies.
- Required metadata is present.
- Read-only and overridable declarations are internally consistent.
- Sensitive settings are explicitly marked and handled under the additional security permission requirement.

A Registry validation failure is a configuration-integrity failure and must prevent the invalid definition from being used.

---

## 3. Setting Definition Schema

### 3.1 Definition fields

Each definition uses a consistent schema.

| Field | Requirement | Meaning |
|---|---|---|
| `key` | Required | Globally unique setting identifier |
| `category` | Required | User-facing grouping used by the settings categories API |
| `namespace` | Required | Logical grouping for the setting |
| `owner_module` | Required | Module responsible for the setting |
| `data_type` | Required | One of the approved setting data types |
| `default_value` | Required | Baseline default value |
| `description` | Optional metadata | Human-readable purpose of the setting |
| `validation_rules` | Required when applicable | Type-specific constraints |
| `allowed_values` | Conditional | Allowed values for enumerated settings |
| `is_sensitive` | Required | Whether additional sensitive-setting protection applies |
| `application_policy` | Required | `IMMEDIATE`, `REFRESH_REQUIRED`, or `RESTART_REQUIRED` |
| `is_overridable` | Required | Whether a database Override may exist |
| `is_read_only` | Required | Whether management UI/API may change the setting |

### 3.2 Supported data types

The Registry supports the logical data types already approved in the Foundation Logical Design:

- `STRING`
- `TEXT`
- `BOOLEAN`
- `INTEGER`
- `DECIMAL`
- `JSON`
- `ENUM`

Validation is type-aware. For example, numeric bounds apply only to compatible numeric types, and allowed-value constraints must match the declared type.

### 3.3 Read-only versus overridable

These fields represent different constraints and must not be conflated:

- `is_read_only` controls whether the setting can be changed through Settings Management.
- `is_overridable` controls whether a custom database Override is permitted at all.

An attempt to modify a read-only or non-overridable setting must be rejected by the backend, regardless of frontend visibility.

### 3.4 Sensitive settings

A sensitive setting is still a System Setting, not a Secret.

- Viewing a sensitive value requires both `foundation.settings.view` and `foundation.security.manage`.
- Creating, updating, or deleting a sensitive Override requires both `foundation.settings.manage` and `foundation.security.manage`.
- Sensitive values must be protected from accidental exposure in logs, error responses, and audit payloads.
- Environment secrets, passwords, API credentials, tokens, and similar secret material remain outside System Settings.

---

## 4. Configuration Resolution

### 4.1 Effective-value algorithm

For a requested setting:

1. Resolve the definition from the validated Registry.
2. If the definition does not exist, raise a Configuration Error.
3. Check whether an Override exists for the setting.
4. If no Override exists, return the Baseline `default_value`.
5. If an Override exists, validate it against the current definition.
6. If valid, return the Override as the effective value.
7. If invalid, reject it as a configuration-integrity error; do not silently fall back to the default.

### 4.2 Resolution rules

| Condition | Required behavior |
|---|---|
| No Override exists | Use Baseline default |
| Valid Override exists | Use Override |
| Override is invalid | Reject it; do not use it |
| Setting key is absent from Registry | Raise Configuration Error |
| Setting is not overridable | Reject Override creation/update |
| Setting is read-only | Reject management mutation |
| Override is deleted | Resolve to Baseline default |
| Existing Override becomes invalid after a Baseline change | Report configuration-integrity error; do not silently ignore it |

A missing Override is normal and is not an error. A database outage is not equivalent to a missing Override.

---

## 5. Configuration Services and Module Contracts

### 5.1 Separate read and management services

Foundation exposes two distinct service boundaries:

**Configuration Read Service**
- Read-only.
- Used by Modules to obtain configuration.
- Performs definition lookup, Override resolution, validation, and cache handling.
- Does not expose mutation operations.

**Settings Management Service**
- Used by the administration API.
- Owns Override creation, update, and deletion.
- Performs IAM authorization through the established IAM services.
- Coordinates revision updates, Audit Log delivery, and cache invalidation.

### 5.2 Read-service operations

The internal read contract supports:

| Operation | Purpose |
|---|---|
| `get(key)` | Resolve one effective setting value |
| `get_many(keys)` | Resolve a set of effective values |
| `get_definition(key)` | Read the validated definition metadata |
| `get_namespace(namespace)` | Resolve settings belonging to a namespace |
| `is_overridden(key)` | Determine whether a custom Override exists |

These operations are read-only. Modules must not access Foundation setting models or tables directly.

### 5.3 Ownership and dependency rules

- A Module reads settings through the Configuration Read Service.
- A Module does not write to Foundation tables.
- A Module cannot modify another Module's definitions or Overrides through its own service boundary.
- Foundation owns configuration infrastructure, not the business rules that consume a setting.
- The owning Module remains responsible for applying its setting to its own business behavior.

---

## 6. Configuration Caching and Revision Consistency

### 6.1 Cache strategy

Use an in-process Django cache for resolved configuration values in the current architecture.

- Do not introduce Redis or another cache infrastructure without a concrete approved use case.
- Cache is an optimization, not the source of truth.
- Cache entries are associated with the setting identity and relevant revision.
- Registry definitions remain sourced from the code Baseline.
- Override values remain sourced from PostgreSQL.

### 6.2 Two distinct revision scopes

The design uses two different revision concepts because they solve different problems.

**Global Configuration Revision**
- One central revision for the configuration state.
- Increments after every successful Override mutation.
- Allows each Django worker/process to detect that its local configuration cache may be stale.
- Is checked against the central PostgreSQL revision before a cached value is trusted.
- A mismatch invalidates the worker's local configuration cache before it serves the next configuration read.

**Per-Setting Revision**
- A revision associated with an individual setting's Override state.
- Supports optimistic concurrency for management operations.
- The client supplies the revision it previously read.
- If the current setting revision differs, the API rejects the stale write with `409 Conflict`.

These revisions are not interchangeable. The Global Configuration Revision protects cross-worker cache consistency; the Per-Setting Revision protects against lost updates to one setting.

### 6.3 Revision persistence and atomicity

- A successful Override create, update, or delete increments the Global Configuration Revision.
- The corresponding Per-Setting Revision advances for that setting.
- Both revision changes and the Override mutation occur within the same database transaction.
- A transaction rollback changes neither revision.
- The exact physical persistence layout for revision state is finalized during the Physical Database Design; this document establishes the behavior, not a migration or table implementation.

### 6.4 Cache invalidation

- After a successful mutation commits, the local cache of the process performing the update is invalidated.
- Other workers detect the new Global Configuration Revision and invalidate their own local caches before trusting cached values.
- A cache failure must not make stale cached data authoritative.
- If the central revision cannot be verified, a worker must not trust an unverified cached value.

---

## 7. Configuration Update Lifecycle

### 7.1 Management flow

1. Receive the management request.
2. Perform IAM authorization.
3. Resolve the setting definition from the validated Registry.
4. Verify that the setting is not read-only and is overridable.
5. Apply sensitive-setting permission requirements when applicable.
6. Validate the submitted value against the declared type and validation rules.
7. Check the client's Per-Setting Revision to detect stale updates.
8. Persist the Override mutation.
9. Increment the Global Configuration Revision and the Per-Setting Revision.
10. Commit the Override and revision changes atomically.
11. After commit, invalidate the local cache and initiate the approved Audit Log delivery path.
12. Report the configured value and its application state accurately.

### 7.2 Transaction boundary

The Override mutation and both revision changes must be performed in one `transaction.atomic` boundary.

Post-commit actions must be registered with `transaction.on_commit` or an equivalent reliable mechanism.

If the transaction rolls back:

- The Override mutation is not accepted.
- Neither revision advances.
- Cache invalidation is not performed as if the update had succeeded.
- The API must not report success.

### 7.3 Concurrent updates

Optimistic concurrency is mandatory.

- The client submits the Per-Setting Revision it read as the expected per-setting revision.
- The server performs the revision comparison and Override write as one atomic compare-and-write operation within the update transaction (using an appropriate row lock or conditional update in the eventual implementation).
- Concurrent requests using the same prior revision cannot both succeed; after the first commits, the other receives `409 Conflict`.
- The client must reload the setting and let the administrator decide whether to submit a new change.
- The server must not silently overwrite a newer value with a stale request.

---

## 8. Application Policy Execution

### 8.1 Approved policies

| Policy | Technical behavior |
|---|---|
| `IMMEDIATE` | The new configuration is available to subsequent service reads after the successful update and revision/cache refresh. In-flight operations are not retroactively changed. |
| `REFRESH_REQUIRED` | The new value is saved, but the relevant application or user context must be refreshed before the change is considered applied there. |
| `RESTART_REQUIRED` | The new value is saved as configured, but is not considered effective until the relevant service is restarted through the operational process. The Settings UI must not restart services automatically. |

### 8.2 Configuration state distinctions

The system must distinguish:

- **Configured Value:** the value currently stored or resolved from the Baseline plus Override.
- **Effective Value:** the value currently applied in the relevant runtime context.
- **Application Status:** whether the configured change is applied, awaiting refresh/restart, or has encountered an application problem.

The API and UI must not imply that a value is effective merely because it has been saved.

The owning Module remains responsible for the application semantics of its settings. Foundation provides the policy metadata and shared configuration lifecycle; it does not take over Module business behavior.

---

## 9. Settings Management REST API

### 9.1 Approved endpoints

The endpoints from the approved Logical Design remain unchanged.

| Method | Endpoint | Responsibility |
|---|---|---|
| GET | `/api/foundation/settings/` | List settings |
| GET | `/api/foundation/settings/categories/` | List setting categories |
| GET | `/api/foundation/settings/{key}/` | Read one setting |
| PATCH | `/api/foundation/settings/{key}/` | Create or update the setting Override |
| DELETE | `/api/foundation/settings/{key}/override/` | Delete the Override only |

### 9.2 Read response contract

A setting response should distinguish definition metadata from mutable configuration state and expose, subject to authorization:

- `key`
- `category`
- `namespace`
- `owner_module`
- `data_type`
- `default_value`
- `configured_value`
- `effective_value`
- `is_overridden`
- `is_overridable`
- `is_read_only`
- `is_sensitive`
- `application_policy`
- `application_status`
- `per_setting_revision` — the concurrency token for this setting's Override state.

The Global Configuration Revision is an internal cache-consistency mechanism and is not interchangeable with the per-setting concurrency token. The exact serialization details and enum labels are finalized in the API implementation contract. Sensitive values must not be returned to callers who lack the additional security permission.

### 9.3 Mutation contract

- PATCH accepts only explicitly permitted Override input fields; it does not accept Registry-definition changes.
- DELETE removes the Override, not the setting definition.
- Requests use explicit serializers/allowlists to prevent mass assignment.
- PATCH must include the expected per-setting revision used for optimistic concurrency; the exact wire-field name is finalized in the API implementation contract.
- Every endpoint enforces backend IAM authorization.
- List endpoints support the approved search, filtering, and pagination behavior.
- Error responses use the shared Foundation error contract: `code`, `message`, `details`, `correlation_id`, and `timestamp`.
- A stale Per-Setting Revision returns `409 Conflict`.

---

## 10. IAM Authorization and Permission Enforcement

### 10.1 Permission matrix

| Operation | Required permission |
|---|---|
| View ordinary settings | `foundation.settings.view` |
| Create/update ordinary Override | `foundation.settings.manage` |
| Delete ordinary Override | `foundation.settings.manage` |
| View sensitive setting/value | `foundation.settings.view` + `foundation.security.manage` |
| Create/update sensitive Override | `foundation.settings.manage` + `foundation.security.manage` |
| Delete sensitive Override | `foundation.settings.manage` + `foundation.security.manage` |

### 10.2 Enforcement rules

- IAM is the sole authority for permission evaluation.
- Backend authorization is mandatory for every protected read and mutation.
- Frontend visibility is not a security boundary.
- `foundation.security.manage` is an additional requirement for sensitive settings; it does not replace `foundation.settings.view` or `foundation.settings.manage`.
- Foundation must not create a second permission engine or bypass IAM policy services.
- Platform Super Admin and Committee Admin boundaries remain exactly as defined by the approved IAM baseline. Committee Admin must not gain Platform Security permissions implicitly.

---

## 11. Audit Log Integration Contract

### 11.1 Central ownership

Foundation sends audit events through the existing Central Audit Service. Audit Log owns event persistence and immutability.

- No duplicate AuditEvent model or parallel audit history is introduced in Foundation.
- Foundation does not write directly to Audit Log tables.
- The existing Audit Log contract and IAM boundaries remain authoritative.

### 11.2 Relevant event types

The settings capability must support recording events for:

- `SETTING_OVERRIDE_CREATED`
- `SETTING_OVERRIDE_UPDATED`
- `SETTING_OVERRIDE_DELETED`
- `SETTING_UPDATE_REJECTED`
- `SETTING_APPLICATION_PENDING`
- `SETTING_APPLICATION_COMPLETED`

### 11.3 Event context

Where applicable and permitted, the event context includes:

- Event type and outcome.
- Actor identifier.
- Setting key and owner Module.
- Previous and new values, subject to sensitive-data redaction.
- Per-Setting Revision and Global Configuration Revision.
- Application policy and application status.
- Correlation ID.
- Timestamp.

Sensitive values, secrets, credentials, tokens, and unnecessary personal data must not be written to audit payloads.

### 11.4 Delivery reliability

- Successful setting mutations are audited only after their database transaction commits.
- A successful mutation must not be represented as fully successful if the required audit event has been lost.
- The existing Audit Service delivery guarantees must be inspected before implementation.
- Use a Transactional Outbox only if the current Audit Service integration cannot reliably guarantee delivery after commit.
- Do not introduce an Outbox preemptively if the existing contract already provides the required guarantee.
- Rejected attempts are recorded according to the established Audit policy, without leaking sensitive information.

---

## 12. Failure Handling and Recovery

### 12.1 Failure behavior

| Failure | Required behavior |
|---|---|
| Invalid or unavailable Registry definition | Raise Configuration Error; do not use an invalid definition |
| Database unavailable during resolution | Do not treat the failure as “no Override”; do not silently fall back to default |
| Database unavailable during mutation | Reject the mutation; do not report success |
| Cache unavailable | Treat cache as unavailable and use authoritative sources when they can be verified |
| Global revision cannot be verified | Do not trust a potentially stale local cache |
| Invalid Override | Reject the value as a configuration-integrity error |
| Audit delivery failure | Preserve reliable delivery; do not silently lose a required event |
| Worker has stale local revision | Invalidate its local cache before trusting cached configuration |

### 12.2 Fail-closed configuration integrity

The system follows **Fail Closed for Configuration Integrity**:

- Never use a value known or suspected to be invalid.
- Never silently substitute a default because the database or revision source failed.
- Do not expose internal diagnostics to end users.
- Include correlation identifiers in operational logs and error responses.
- Do not log passwords, tokens, secrets, or unnecessary PII.

### 12.3 Critical and non-critical settings

A setting's owning Module must define safe behavior for the setting in its own business context.

- Critical settings may block the affected operation when their validity cannot be established.
- Non-critical settings may use a safe behavior only when that behavior is explicitly defined and validated for that setting.
- Foundation does not invent fallback business behavior for Modules.
- Failure of one setting must not automatically be treated as a reason to stop the entire platform unless the affected system behavior genuinely requires it.

---

## 13. Testing Strategy and Acceptance Criteria

### 13.1 Test layers

The implementation must provide coverage across:

1. Registry validation tests.
2. Configuration resolution tests.
3. Configuration Read Service contract tests.
4. Cache and revision consistency tests.
5. Settings Management API tests.
6. IAM authorization tests.
7. Audit integration and delivery tests.
8. Transaction and recovery tests.

### 13.2 Mandatory acceptance tests

1. Every Registry definition is valid before the application uses it, and duplicate keys are rejected.
2. Registry definitions cannot be modified through the management API.
3. An invalid Override is rejected and never becomes the effective value.
4. Deleting an Override returns resolution to the Baseline default.
5. A successful Override mutation increments the Global Configuration Revision and the relevant Per-Setting Revision exactly once.
6. A rolled-back mutation increments neither revision.
7. Workers detect a changed Global Configuration Revision and invalidate stale local cache before trusting it.
8. A stale Per-Setting Revision is rejected with `409 Conflict`.
9. `RESTART_REQUIRED` is not reported as applied before the required restart.
10. Users without the required IAM permissions cannot perform protected reads or mutations.
11. Sensitive settings require both the relevant settings permission and `foundation.security.manage`.
12. Audit events are not silently lost when delivery fails; delivery follows the verified Central Audit Service reliability contract.
13. Database failure is not treated as an absent Override and does not cause silent fallback to the default.
14. Sensitive values do not leak into logs or error responses.
15. Cache invalidation and application-success reporting do not occur as though an update succeeded when its transaction rolls back.

The acceptance suite is a minimum baseline. Additional tests are required for any edge cases introduced by the eventual physical schema or implementation.

### 13.3 CI gates

Changes affecting System Settings must run the relevant gates:

- Registry validation.
- Backend linting and Django checks.
- Backend unit and integration tests.
- API contract tests.
- IAM authorization tests.
- Cache and revision consistency tests.
- Audit integration tests.
- Frontend checks/build for affected Settings UI.
- Migration checks whenever a future implementation change introduces schema migrations.

A pull request must not merge while any required check is failing.

---

## 14. Deferred Implementation Decisions

The following are intentionally not fixed by this technical design and must be resolved in the appropriate implementation/design stage:

- Exact Python package/file layout for Module-contributed Registry definitions.
- Exact PostgreSQL persistence layout for Global Configuration Revision and Per-Setting Revision.
- Exact cache backend API/configuration within the approved in-process approach.
- Exact API enum labels and complete serializer field-level details.
- Exact operational mechanism for applying `RESTART_REQUIRED` settings.
- Verification of the current Central Audit Service delivery guarantees and whether an Outbox is necessary.
- Exact frontend presentation and interaction details for configured/effective/application states.

These deferred items must not be used to reopen already approved logical decisions without a concrete conflict or implementation constraint.

---

## 15. Approval Record and Implementation Boundary

### 15.1 Approved design decisions

Part 01 technical design was approved through the following decisions:

1. Centralized Static Registry with Module-Owned Definitions.
2. Standard Setting Definition Schema.
3. Override-first Configuration Resolution with strict validation.
4. Separate Configuration Read Service and Settings Management Service.
5. In-process cache with central Global Configuration Revision.
6. Atomic Override and revision update lifecycle.
7. Explicit execution semantics for the three application policies.
8. Existing Settings Management REST endpoints with optimistic concurrency.
9. IAM-only authorization with additional protection for sensitive settings.
10. Integration with the existing Central Audit Service.
11. Fail-closed configuration integrity and explicit recovery behavior.
12. Mandatory testing strategy and acceptance criteria.

The distinction between Global Configuration Revision and Per-Setting Revision is an approved technical clarification: the former protects cross-worker cache consistency; the latter protects against concurrent updates to an individual setting.

### 15.2 Implementation boundary

Approval of this document means approval of the technical design baseline only.

It does **not** authorize:

- Backend or frontend implementation.
- Database model/schema changes.
- Migrations or seed data.
- RLS changes.
- Deployment or infrastructure changes.
- Changes to IAM or Audit Log ownership/contracts.

Implementation requires a separate explicit approval after the design and repository implementation plan have been reviewed.
