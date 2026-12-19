# Foundation Localization & User Preferences — Technical Design v1.0

**Status:** Approved — coordinated v1.0  
**Scope:** Foundation Part 02 — Localization and User Preferences  
**Document type:** Technical design only  
**Baseline:** TR Hub V3 Foundation Logical Design v1.0 and Foundation Technical Architecture v1.0

---

## 1. Purpose and Boundaries

This document translates the approved Part 02 logical design and subsequent technical decisions into an implementation-oriented technical contract.

It covers:
- Translation architecture and resource ownership.
- Language resolution, fallback, and direction.
- User preference ownership, lifecycle, and API.
- Language switching.
- Date, time, number, and currency formatting.
- Backend/frontend integration.
- Validation, CI, testing, failure handling, and acceptance criteria.

This approval is limited to technical design. It does **not** authorize application code changes, dependency installation, database schema changes, migrations, seed data, RLS changes, deployment, or implementation work.

### 1.1 Non-goals

- Adding languages beyond Arabic and English.
- Runtime or administrator-managed translation editing.
- A financial/accounting module or currency-conversion service.
- Per-user timezone or calendar preferences.
- Moving language preference fields into the Accounts User model.
- Creating a second authorization or audit subsystem.

## 2. Approved Platform Decisions

| Concern | Approved decision |
|---|---|
| Supported languages | Arabic (`ar`) and English (`en`) only |
| Platform default and fallback | Arabic (`ar`) |
| Guest behavior | Starts in Arabic; may temporarily switch to English before sign-in |
| Authenticated language | Persisted account preference is authoritative |
| Translation source | Source-controlled files |
| Translation ownership | Each module owns its resources; Foundation owns shared resources |
| Backend engine | Django Internationalization / gettext (`.po`, compiled `.mo`) |
| Frontend engine | i18next + react-i18next |
| Direction | Derived centrally from active language: Arabic RTL, English LTR |
| User preference owner | Foundation |
| Preference persistence | Dedicated Foundation-owned `UserPreference` entity, one-to-one with account |
| Timezone | `Africa/Cairo` |
| Timestamp storage | UTC |
| Calendar | Gregorian only |
| Time display | 12-hour |
| Digits | Western digits (`0–9`) in both languages |
| Default currency | EGP, available as a platform baseline but not mandatory for every module |
| Financial numeric representation | Decimal, never binary float for monetary calculations |

## 3. Translation Architecture & Engine

### 3.1 Backend

Use Django's built-in internationalization system:
- Translation source files use gettext `.po` resources.
- Compiled `.mo` resources are loaded by Django at runtime.
- Foundation provides the shared translation conventions and platform-level resolution contract.
- Each module owns the translation messages used by its backend domain and API responses.
- The backend language set is restricted to `ar` and `en`.

Django's existing `LANGUAGE_CODE`, `LANGUAGES`, `USE_I18N`, and `LocaleMiddleware` configuration is the starting point. The implementation must preserve the approved language set and default.

### 3.2 Frontend

Use `i18next` with `react-i18next`:
- A single Foundation-owned i18n initialization/provider is used by the application.
- Each module contributes its own translation namespace/resources.
- Foundation owns shared platform resources and common translation conventions.
- React components must use translation keys rather than embedding user-facing text literals.
- Modules must not instantiate independent i18n engines or independently change the global application language.

### 3.3 Translation engine responsibilities

Foundation provides the central contract for:
- Initializing and exposing the active language.
- Resolving available resources and namespaces.
- Applying Arabic fallback for missing English translations.
- Resolving text direction.
- Coordinating language changes across the application.

Module-owned resources remain module-owned. Foundation must not become the owner of every module's domain vocabulary.

## 4. Translation Resource Structure & Ownership

### 4.1 Backend resources

Backend resources are maintained through Django app-level locale directories so each module can own its translations. A representative layout is:

```text
backend/
  apps/
    foundation/
      locale/
        ar/LC_MESSAGES/
        en/LC_MESSAGES/
    iam/
      locale/
        ar/LC_MESSAGES/
        en/LC_MESSAGES/
    planning/
      locale/
        ar/LC_MESSAGES/
        en/LC_MESSAGES/
    training/
      locale/
        ar/LC_MESSAGES/
        en/LC_MESSAGES/
```

The exact directory placement must follow Django's app discovery and project build conventions during implementation; the ownership boundary must not change.

### 4.2 Frontend resources

Frontend resources use language directories and module namespaces:

```text
frontend/src/
  i18n/
    index.ts
  locales/
    ar/
      foundation.json
      iam.json
      planning.json
      training.json
    en/
      foundation.json
      iam.json
      planning.json
      training.json
```

This is a representative structure. New modules add their own namespace in both supported languages.

### 4.3 Key conventions and CI validation

- Keys must be stable, descriptive, and namespaced by module.
- A fully qualified key includes its namespace; ownership collisions are prohibited.
- Duplicate keys within a resource are invalid.
- Required keys must exist in both Arabic and English resources.
- No translation value may be empty.
- Used keys must have definitions.
- The shape/structure of corresponding language resources must be consistent.
- CI must fail for missing, duplicate, empty, unused-invalid, or structurally inconsistent resources according to the translation validation rules.
- Translation resources are source-controlled; no database translation store or translation administration UI is introduced.
- No automatic machine translation is performed at runtime.

### 4.4 Runtime fallback

- A missing English translation resolves to the Arabic translation for the same key.
- If the key is absent in both languages, the key itself may be displayed as a last-resort diagnostic fallback and the missing resource must be logged.
- Runtime fallback is a resilience mechanism, not an alternative to CI validation. A release must not pass CI with missing required translations.

## 5. Language Resolution, Fallback & Direction

### 5.1 Guest / anonymous visitor

- The initial guest language is Arabic.
- A guest may explicitly switch to English before signing in.
- A guest's selection is temporary and is not written to the database or treated as an account preference.
- The temporary guest selection is held only in the active application context; it must not become an authoritative persistent preference.
- When the guest session ends or the user signs out, the application returns to Arabic.

This preserves the Logical Design requirement that a visitor may switch language while retaining Arabic as the default.

### 5.2 Authenticated user

- The persisted `UserPreference.language_code` is the authoritative language for the signed-in account.
- On sign-in, the account preference is loaded and applied.
- The browser/device language must not override a valid saved account preference.
- If the preference record is absent, create the default Arabic preference through the Foundation preference lifecycle.
- If the stored language is unsupported or invalid, use Arabic as a runtime fallback, record the integrity issue, and do not silently rewrite the stored value.
- The preference persists across sessions and devices.

### 5.3 Sign-out

- Clear the authenticated account's active preference context.
- Reset the application language to Arabic.
- Do not carry the previous account's language into the next guest or account context.

### 5.4 Direction

Direction is derived from the active language and is not stored as a separate preference:
- `ar` → `rtl`
- `en` → `ltr`

Foundation owns the single direction resolver. The application root updates the document language and direction attributes (`lang` and `dir`) whenever the active language changes. Modules must not independently set the global direction.

Layouts should use CSS logical properties (for example, `margin-inline-start`, `padding-inline-end`, and `inset-inline-start`) rather than left/right-specific properties wherever directional layout is intended.

## 6. User Preference Ownership, Data & Lifecycle

### 6.1 Ownership

Introduce a Foundation-owned logical entity named `UserPreference`:
- One-to-one relationship with the authenticated account.
- Foundation owns the entity, its service, and its persistence contract.
- Accounts remains responsible for identity, authentication, and account lifecycle.
- The Accounts custom User model must not receive language or other platform preference fields.
- Other modules consume the Foundation preference service and must not directly mutate Foundation-owned persistence.

The entity initially contains `language_code`, defaulting to `ar`. It is intentionally extensible for the separately designed Theme preference in Part 03; this does not pre-approve Part 03 fields or behavior.

### 6.2 Creation and provisioning

- A newly created account receives a default Arabic preference automatically.
- Account creation and preference provisioning should be coordinated through explicit application/service contracts and an atomic lifecycle where supported.
- Foundation exposes the preference provisioning operation; Accounts must not write Foundation tables directly.
- For legacy accounts without a preference record, Foundation creates a default record on the first appropriate authenticated preference access.
- Concurrent first-access creation must be safe and must not produce duplicate preference records.
- The physical table, exact constraints, indexes, and migration design are deferred to Physical Database Design.

### 6.3 Update ownership and authorization

- A signed-in user may read and update only their own preferences through the self-service preference API.
- A user must not be able to submit another account identifier to update someone else's preference.
- The backend derives the account identity from the authenticated request, not from client-supplied ownership fields.
- Any future administrative operation affecting another user's preferences requires explicit IAM authorization and a separately defined administrative contract.
- IAM remains the sole authorization authority; Foundation must not duplicate IAM policy or infer authorization from UI visibility.

### 6.4 Failure and integrity

- Failure to provision a preference must not be represented as successful provisioning.
- Missing legacy records may be created through the defined lazy-provisioning path.
- Database unavailability must not be interpreted as proof that a preference record is absent.
- Unsupported stored values trigger Arabic runtime fallback and an observable integrity error; no silent data rewrite is allowed.

## 7. User Preference Service & API Contract

### 7.1 Service boundary

Foundation exposes a User Preference Service. Other modules and Accounts workflows call the service contract; they do not access the Foundation preference model/table directly.

Logical operations:
- Read the current authenticated user's preferences.
- Update the current authenticated user's language preference.
- Ensure/provision a preference record for an account as part of approved lifecycle workflows.

The service validates language codes against the exact allowlist `ar` and `en`.

### 7.2 API surface

The implementation contract exposes a self-service endpoint for the current account:

- `GET /api/foundation/preferences/me/` — retrieve the current user's preferences.
- `PATCH /api/foundation/preferences/me/` — update the current user's supported preference fields.

The PATCH request accepts only explicitly supported preference fields, initially `language_code`. It must reject unknown fields, ownership fields, and mass assignment. The account identity is always taken from the authenticated session.

The exact response envelope follows the shared API response/error conventions. At minimum, the preference representation includes:
- `language_code`
- A stable representation of the supported language options where useful.

Login and current-user responses also include `language_code` so the frontend can initialize the authenticated application context without treating client-side state as authoritative. The preference API remains Foundation-owned; Accounts may expose the value in its identity response through the Foundation service contract.

### 7.3 Security

- The preference endpoints require an authenticated account.
- Anonymous visitors use temporary frontend language state and do not call the authenticated preference mutation API.
- Users can only access their own preference record.
- CSRF/session protections remain consistent with the existing authentication architecture.
- No new permission system is introduced.
- Administrative cross-account access is not implied by this self-service API.

## 8. Language Switching Lifecycle

### 8.1 Authenticated user

1. User selects `ar` or `en`.
2. Frontend submits the new `language_code` to the Foundation preference API.
3. Backend validates the allowlisted value and updates the current user's preference.
4. Only after successful persistence does the frontend activate the new i18next language.
5. Foundation direction resolution updates the global `lang` and `dir` attributes.
6. The change applies without a full page reload.
7. On API/database failure, the current active language remains unchanged and the user receives an error message in that current language.

The frontend must not report a durable language change before backend persistence succeeds.

### 8.2 Guest

A guest may switch between Arabic and English locally in the active application context. No account preference API call or database write occurs. Sign-in replaces the temporary guest language with the authenticated account's saved language.

### 8.3 Refresh and multi-device behavior

After refresh, sign-in, or use from another device, the authenticated preference is loaded from the backend and applied. Client-side memory or cache may improve responsiveness but is never the source of truth.

## 9. Date, Time, Number & Currency Formatting

### 9.1 Date and time

- Backend timestamps are timezone-aware and stored in UTC.
- Django uses `USE_TZ = True`.
- Display timezone is always `Africa/Cairo`, independent of the device timezone.
- Gregorian calendar only.
- 12-hour time display.
- Locale-sensitive month/day names and ordering follow the active language.
- Date/time values remain typed Date/DateTime values in storage and APIs; formatted display strings are not stored as domain data.
- Future appointments and scheduled times are interpreted in the `Africa/Cairo` timezone.

Frontend formatting is centralized in Foundation and must explicitly configure the locale, `timeZone: "Africa/Cairo"`, Gregorian calendar, Western digits, and 12-hour cycle rather than inheriting device defaults. Backend formatting must follow the same platform contract.

### 9.2 Numbers

- Western digits (`0–9`) are used in both languages.
- Number grouping and decimal separators follow the approved locale formatting convention while preserving Western digits.
- Foundation provides shared number-formatting behavior; modules must not independently define conflicting platform-wide formatting rules.

### 9.3 Currency

- `EGP` is the platform default currency baseline.
- Its presence does not require every module to handle money or introduce a financial subsystem.
- A module that needs monetary values owns its domain rules and uses Foundation's shared formatting conventions.
- No automatic currency conversion or exchange-rate service is included.
- Representative display:
  - Arabic: `1,500.00 ج.م`
  - English: `EGP 1,500.00`
- Monetary calculations and persistence use decimal-safe representations in the backend, never binary floating-point values for money.
- The currency code/value used by a domain record must not be inferred from a display string.

## 10. Backend–Frontend Integration

### 10.1 Source of truth

- Backend persistence is authoritative for authenticated account preferences.
- Frontend maintains the active rendering state through one Foundation-owned i18n provider.
- Guest language is temporary application state.
- localStorage, if ever used as an optimization, may only be a non-authoritative cache and must never override a successfully loaded backend preference.

### 10.2 Initialization order

- Anonymous application initialization starts in Arabic.
- Authenticated initialization loads the current account and its preference before treating the account language as active.
- If preference retrieval is temporarily unavailable, the frontend uses Arabic as a temporary fallback, displays/records the appropriate recoverable failure state, and retries when the application can safely do so.
- A temporary fallback is not represented as a persisted user preference.

### 10.3 Django middleware and request language

The current repository places Django `LocaleMiddleware` before `AuthenticationMiddleware`. The implementation must not assume that `request.user` is available to the existing LocaleMiddleware at that point.

For authenticated request localization, the implementation must use a deliberate post-authentication resolution mechanism or an equivalent service-level strategy. Any middleware ordering change must preserve Django middleware requirements and be reviewed against session, authentication, and locale behavior. This document does not authorize an immediate middleware edit.

### 10.4 API consistency

- Login and current-user identity payloads include `language_code` obtained through the Foundation service.
- Preference reads and writes remain Foundation-owned.
- Error responses follow the shared Foundation/API error contract.
- Language and direction changes are global application behavior, not module-local state.

## 11. Validation, CI & Testing

Translation and preference validation are mandatory CI gates. At minimum, automated tests cover:

1. Only `ar` and `en` are accepted as supported languages.
2. Arabic is the platform default and fallback.
3. Guest starts in Arabic and can temporarily switch to English without a database write.
4. Guest selection is discarded on sign-in in favor of the authenticated account preference.
5. Sign-out resets language to Arabic and clears the previous account context.
6. Every required translation key exists in both language resources.
7. Duplicate keys, empty values, undefined used keys, and inconsistent resource structures fail validation.
8. Missing English translation falls back to the corresponding Arabic translation.
9. Missing keys in both languages produce the defined diagnostic fallback and observable error.
10. New account provisioning creates a default Arabic preference.
11. Legacy account first-access provisioning creates exactly one preference record, including under concurrent access.
12. A user's preference persists across sessions and devices.
13. A user cannot read or update another user's preferences by manipulating request payloads or identifiers.
14. Unsupported stored language values fall back to Arabic without silent database mutation.
15. Successful language updates persist before frontend activation; failed updates do not change the active language or claim success.
16. RTL/LTR, document `lang`, and document `dir` update correctly for both languages.
17. Date/time formatting uses Cairo time, Gregorian calendar, and a 12-hour cycle regardless of device timezone.
18. Western digits are used in both languages.
19. Currency formatting follows the approved EGP examples and decimal-safe monetary behavior.
20. Preference API, database, and translation-resource failures follow the defined recovery behavior.
21. Login/current-user integration returns the persisted `language_code` without moving preference ownership to Accounts.
22. Foundation localization and preference tests run in CI; new modules must satisfy the same resource and integration gates.

Test implementation details and test file locations are deferred to the implementation plan. This document establishes required outcomes, not source-code changes.

## 12. Failure Handling & Recovery

### 12.1 Preference load failure

- Use Arabic temporarily.
- Do not claim Arabic is the user's saved preference.
- Do not treat database/API unavailability as an absent record.
- Retry loading when a safe retry point is available.
- Preserve the account's stored preference unless an explicit successful update occurs.

### 12.2 Preference update failure

- Keep the currently active language.
- Do not show a success state.
- Show a translated error using the current language.
- Do not update the persisted preference.
- Correlate the failure for diagnosis.

### 12.3 Unsupported stored language

- Resolve runtime language to Arabic.
- Record an integrity/validation event for diagnosis.
- Do not silently overwrite the stored invalid value.

### 12.4 Missing translation

- Missing English key: fall back to Arabic equivalent.
- Missing key in both languages: show the key as a last-resort diagnostic fallback and log the missing resource.
- CI must prevent required missing translations from reaching a production release.

### 12.5 Translation resource loading failure

- Do not disable the whole application solely because a non-critical translation resource failed.
- Use already bundled/last-known valid resources when available, otherwise the Arabic baseline resources.
- Never silently treat malformed or incompatible resources as valid.

### 12.6 Formatting failure

- Preserve the original typed value.
- Use a safe fallback representation where possible.
- Record the error without corrupting domain data or unnecessarily disabling unrelated functionality.

### 12.7 General reliability rules

- No false success reporting.
- No silent mutation of user preference data during recovery.
- No sensitive data in logs or error responses.
- Use the platform correlation identifier where available.
- Preserve the shared error-handling and audit conventions; do not introduce a parallel audit subsystem.

## 13. Acceptance Criteria

Part 02 technical design is considered satisfied when:
- The architecture and ownership boundaries in this document are implemented as specified.
- Authenticated language preference is persisted and resolved from Foundation-owned storage.
- Guest language behavior matches the approved temporary-selection policy.
- All nine modules can consume the shared localization, direction, preference, and formatting services without creating parallel systems.
- Translation resources are module-owned, complete, source-controlled, and CI-validated.
- Language switching, persistence, direction, and fallback behavior pass the required tests.
- Cairo/UTC, Gregorian, 12-hour, Western-digit, and EGP baseline formatting are consistent.
- Failure behavior preserves data integrity and never reports uncommitted changes as successful.

## 14. Deferred Decisions & Implementation Gates

The following remain outside this technical design or require their own approval:
- Physical database schema, exact columns, indexes, constraints, and migrations for `UserPreference`.
- Seed-data strategy.
- Exact internal service class/function signatures.
- Detailed API serializer and shared error-envelope implementation.
- Final middleware implementation and any middleware-order change.
- Translation extraction/compilation commands and CI script implementation.
- Dependency versions and lockfile changes for i18next/react-i18next.
- Part 03 Theme preference fields and behavior.
- Any code, database, migration, RLS, seed, deployment, or operational change.

These items must be addressed in their appropriate implementation/physical-design stages and must not be inferred as authorized by approval of this document.

---

## 15. Repository Impact

This change is documentation-only:
- Adds `docs/FOUNDATION-LOCALIZATION-USER-PREFERENCES-TECHNICAL-DESIGN-v1.0.md`.
- Does not modify application source code.
- Does not install or update dependencies.
- Does not modify database schema or migrations.
- Does not add seed data or RLS policies.
- Does not change IAM, audit, deployment, or runtime configuration.


---

## 16. Coordinated Preference Contract — Part 02 / Part 03 (Approved)

This section is the authoritative coordinated contract shared with Foundation Part 03 — Theme Management Technical Design v1.0. Where an earlier section in this document describes a language-only preference record or language-only API payload, this section supersedes that earlier wording. Part 02 and Part 03 must be implemented as one coherent Foundation preference capability.

### 16.1 Single UserPreference record

Foundation owns exactly one logical `UserPreference` record per account. The coordinated record contains:

| Field | Meaning |
|---|---|
| `account_id` | Stable account identity and one-to-one owner |
| `language_code` | `ar` or `en`; default `ar` |
| `theme_mode` | `light`, `dark`, or `system`; default `system` |
| `preferences_revision` | Backend-managed monotonically increasing revision for the complete preference record |

There is no separate Theme preference entity, Theme preference service, or Theme-specific revision. Foundation owns the complete record and the shared preference service. Accounts remains the identity/authentication owner and must not directly mutate Foundation preference persistence.

For a newly provisioned account, the logical defaults are `language_code = ar`, `theme_mode = system`, and initial `preferences_revision = 1`. Physical defaults, constraints, and migration details remain deferred to Physical Database Design.

### 16.2 One canonical API

The shared API is:

- `GET /api/foundation/preferences/me/`
- `PATCH /api/foundation/preferences/me/`

A successful GET returns the complete current preference representation, including:

```json
{
  "language_code": "ar",
  "theme_mode": "system",
  "preferences_revision": 1
}
```

PATCH accepts one or both mutable preference fields and requires the revision the client last read. Examples:

```json
{
  "language_code": "en",
  "expected_revision": 1
}
```

```json
{
  "theme_mode": "dark",
  "expected_revision": 2
}
```

A request may update both `language_code` and `theme_mode` together. The backend rejects unsupported values, unknown fields, ownership fields, and requests missing a valid `expected_revision`. The account identity is derived exclusively from the authenticated request.

### 16.3 One revision and atomic partial updates

- `preferences_revision` applies to the entire UserPreference record, not separately to language and theme.
- Every successful value-changing update increments the revision exactly once.
- A no-op update may return the current representation without incrementing the revision.
- The backend validates the expected revision and applies the requested field changes atomically.
- A stale expected revision returns HTTP `409 Conflict` with the current revision/context according to the shared API error contract.
- On conflict, the client refetches the complete authoritative record and reapplies only the field(s) the user intended to change, using a bounded retry policy.
- A partial PATCH must never overwrite an unrelated field with a stale client value.
- Concurrent language and theme changes therefore cannot silently erase each other.
- This revision is independent of the System Settings configuration revision defined in Part 01.

### 16.4 Authentication lifecycle and defaults

| Lifecycle | Language | Theme |
|---|---|---|
| Guest initial state | Arabic | System |
| Guest temporary selection | Local temporary choice | Local temporary choice |
| Successful login | Saved account preference | Saved account preference |
| Logout | Arabic | System |
| Account switch | New account preference after identity verification | New account preference after identity verification |
| New account | Arabic | System |

Guest choices are not persisted to the account. On login, the authenticated account's values replace guest state. On logout, the previous account's active preference context is cleared and the guest baseline is restored. Account switching must not reuse the previous account's cache or active state.

### 16.5 Shared account-specific cache

A single optional frontend cache may be used to reduce visual delay or support temporary recovery. It is a performance/recovery aid only; the backend remains the source of truth.

The cache representation includes:
- `account_id` — stable internal account identifier, never username as the key.
- `language_code`
- `theme_mode`
- `preferences_revision`
- `schema_version`

Trust and lifecycle rules:
1. Verify the authenticated identity before reading or applying any account cache.
2. Accept a cache only when its account ID and schema version match the verified account and supported client schema.
3. Create or refresh the cache only after a successful authoritative backend response.
4. After a successful PATCH, replace the cache with the complete authoritative preference representation and returned revision.
5. Ignore stale revisions; a newer backend revision supersedes older cache state.
6. A failed save must not advance the cached revision or overwrite the last confirmed cache.
7. Logout/account switch isolates or clears the active account cache context.
8. Cache migration is frontend-only and must never mutate backend preferences. Unsupported/corrupt cache is discarded.
9. localStorage failure must not block the application; use safe guest defaults (Arabic/System) until backend preferences are available.
10. Never store passwords, session tokens, or other secrets in this cache.

### 16.6 Language and theme activation semantics

Language:
- For an authenticated user, persist the requested language successfully before activating it as the account's durable active language.
- If persistence fails, keep the currently active language and show an error in that language.
- Guest language switching is local and temporary.

Theme:
- Apply the selected visual mode immediately for responsiveness, then persist it through the shared API.
- If persistence fails, keep the selected theme as a temporary UI choice, visibly report the save failure, and retain the last confirmed backend/cache value and revision.
- The temporary visual choice must not be represented as saved.
- On reload/session recovery, the backend's authoritative value wins.

### 16.7 Login/current-user integration

Login and current-user identity responses may expose a preference snapshot obtained through the Foundation preference service to support bootstrap. The canonical preference representation and mutation contract remain owned by Foundation and the canonical GET/PATCH endpoints remain authoritative. Accounts must not create or own a parallel preference model.

### 16.8 Coordinated acceptance requirements

The combined Part 02/03 implementation must prove:
- Exactly one Foundation-owned preference record per account.
- One canonical API and one shared service for language and theme.
- Correct defaults and guest/login/logout/account-switch lifecycle.
- Identity verification before cache access.
- One monotonically increasing record revision and atomic updates.
- HTTP 409 handling with bounded refetch/reapply of intended fields only.
- No lost update when language and theme are changed concurrently.
- Language activation only after successful persistence.
- Immediate temporary theme activation with explicit failure feedback and no false save claim.
- Backend authority after reload and recovery.
- No separate theme preference table/service/revision and no duplicate authorization system.

### 16.9 Scope reminder

This coordinated contract is approved as technical documentation only. It does not authorize source-code changes, dependency changes, database schema changes, migrations, seed data, RLS changes, deployment, or runtime configuration changes.
