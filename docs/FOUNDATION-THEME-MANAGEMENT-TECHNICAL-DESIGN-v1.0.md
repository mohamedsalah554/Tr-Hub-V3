# Foundation Theme Management — Technical Design v1.0

**Status:** Approved — coordinated v1.0  
**Scope:** Foundation Part 03 — Theme Management  
**Document type:** Technical design only  
**Baseline:** TR Hub V3 Foundation Logical Design v1.0, Foundation Technical Architecture v1.0, and Part 02 — Localization & User Preferences Technical Design v1.0

---

## 1. Purpose and Boundaries

This document defines the implementation-oriented technical contract for the platform theme system. It is coordinated with Part 02 and uses the same Foundation-owned UserPreference record, service, API, revision, cache, and account lifecycle.

It covers:
- Light, Dark, and System theme modes.
- Theme resolution and lifecycle.
- Semantic design tokens and ownership.
- ThemeProvider architecture and frontend integration.
- Persistence, cache, concurrency, and multi-tab behavior.
- Early theme bootstrap and flash-of-incorrect-theme prevention.
- Accessibility, CSS migration, testing, and CI.

Approval is limited to technical design. It does **not** authorize application code changes, dependency installation, database schema changes, migrations, seed data, RLS changes, deployment, or runtime configuration changes.

## 2. Approved Theme Decisions

| Concern | Approved decision |
|---|---|
| Supported modes | `light`, `dark`, `system` only |
| Default for new accounts | `system` |
| Guest initial mode | `system` |
| Guest selection | Temporary local choice; not persisted |
| Account persistence | Shared Foundation `UserPreference.theme_mode` |
| Theme owner | Foundation exclusively |
| Theme provider | One centralized Foundation ThemeProvider |
| Effective theme | Computed `resolved_theme`: `light` or `dark` |
| System mode | Follows current OS/device preference |
| Manual mode | Remains fixed until user selects System or another manual mode |
| Token model | Primitive + Semantic + Component + Elevation layers |
| Module consumption | Semantic tokens only |
| V3 custom themes | Not supported |
| Accessibility target | WCAG 2.2 AA design and test requirements; not a blanket certification claim |

## 3. Unified Preference Contract with Part 02

### 3.1 One record, one service, one API

Theme uses the same Foundation-owned `UserPreference` record defined in Part 02:

| Field | Meaning |
|---|---|
| `account_id` | Stable account identity |
| `language_code` | `ar` or `en`, default `ar` |
| `theme_mode` | `light`, `dark`, or `system`, default `system` |
| `preferences_revision` | Monotonically increasing backend-managed revision for the complete record |

There is no separate Theme preference entity, persistence table, service, API, cache, or revision.

Canonical endpoints:
- `GET /api/foundation/preferences/me/`
- `PATCH /api/foundation/preferences/me/`

A complete GET representation includes all fields:

```json
{
  "language_code": "ar",
  "theme_mode": "system",
  "preferences_revision": 1
}
```

PATCH accepts one or both mutable fields and requires `expected_revision`. Example:

```json
{
  "theme_mode": "dark",
  "expected_revision": 1
}
```

The API validates `theme_mode` against exactly `light`, `dark`, and `system`. It derives account identity from the authenticated request and rejects client-supplied ownership fields or unknown fields.

### 3.2 Revision and concurrent partial updates

- One `preferences_revision` covers the complete UserPreference record, including language and theme.
- A successful value-changing update increments it once; a no-op may leave it unchanged.
- Backend update is atomic and conditional on the expected revision.
- Stale revision returns HTTP `409 Conflict`.
- On conflict, the client refetches the authoritative record and reapplies only the field(s) the user intended to change, with bounded retries.
- A theme-only PATCH must not overwrite language, and a language-only PATCH must not overwrite theme.
- This revision is separate from the System Settings configuration revision in Part 01.

Part 02 is the canonical shared definition of the complete preference contract; this document must remain consistent with it.

## 4. Theme Modes and Resolution

### 4.1 Persisted mode versus resolved theme

Two concepts must remain separate:

- `theme_mode`: persisted user intent; one of `light`, `dark`, `system`.
- `resolved_theme`: runtime result; one of `light` or `dark`.

Resolution rules:
1. If `theme_mode = light`, `resolved_theme = light`.
2. If `theme_mode = dark`, `resolved_theme = dark`.
3. If `theme_mode = system`, resolve from the current OS/device color-scheme preference.

The resolved value is computed by the frontend and is not persisted as an account preference.

### 4.2 System listener lifecycle

- Subscribe to OS/device color-scheme changes only while the active mode is System.
- In System mode, device changes update `resolved_theme` immediately.
- Selecting Light or Dark fixes the resolved theme and disables the system listener.
- Returning to System reactivates the listener and immediately resolves the current device preference.
- Remove listeners when the provider is disposed or its active account/session context changes.
- Avoid duplicate listeners and ensure cleanup is deterministic.

### 4.3 Guest and account lifecycle

| Lifecycle | Theme behavior |
|---|---|
| Guest initial state | System |
| Guest selection | Temporary local Light/Dark/System |
| Successful login | Load the signed-in account's saved `theme_mode` |
| Logout | Reset to System and clear previous account active state |
| Account switch | Verify new identity, then load that account's preference |

Guest selections are not written to the database. Account-specific state must never leak across logout or account switching.

## 5. Theme Application and Persistence

### 5.1 Authenticated selection

When an authenticated user selects a mode:
1. Validate the requested mode locally against the exact enum.
2. Apply the requested mode immediately for responsive UI.
3. Resolve the effective theme and update the application root.
4. Submit a partial PATCH through the shared Foundation preference API with the last known `expected_revision`.
5. On success, accept the backend's complete authoritative representation and revision; update the shared cache and broadcast the confirmed change to other tabs.
6. On failure, keep the selected visual mode as a temporary UI choice and show a visible save error.
7. Do not claim the preference was saved, advance the revision, overwrite the last confirmed cache, or broadcast the temporary choice as confirmed.

The user may continue working with the temporary visual choice during the current runtime. On reload or authoritative recovery, backend state wins unless a new save succeeds.

### 5.2 Guest selection

Guest theme selection is local to the active guest application context. No authenticated preference mutation request or database write occurs. On login, guest theme state is replaced by the authenticated account preference.

### 5.3 Failure behavior

| Failure | Required behavior |
|---|---|
| Preference API load fails | Use trusted same-account cache temporarily if available; otherwise System |
| No trusted cache | Use System; do not imply it is saved |
| Theme save fails | Keep selected mode temporarily, show visible error, preserve last confirmed cache/revision |
| Stale revision | Refetch backend record; reapply intended field only with bounded retry |
| Invalid stored theme | Resolve to System at runtime, log integrity issue, do not silently mutate stored data |
| localStorage unavailable | Continue with System or live backend state; no crash |
| Corrupt/unsupported cache | Ignore it and fetch backend |
| Token stylesheet failure | Use last valid token set or safe default; report observable error |

No recovery path may report false success, silently mutate backend preference data, or log secrets.

## 6. Centralized Theme Architecture

### 6.1 Ownership

Foundation is the sole owner of:
- Theme mode validation and resolution.
- ThemeProvider and global theme lifecycle.
- Semantic token definitions and both theme value sets.
- Theme bootstrap and account-aware preference integration.
- Shared theme accessibility and visual regression gates.

Modules consume Foundation semantic tokens. Modules must not create independent theme providers, maintain their own global theme state, or directly mutate the global theme attribute.

### 6.2 Target directory structure

The approved logical target structure is:

```text
frontend/src/foundation/theme/
├── tokens/
│   ├── primitives.css
│   ├── semantic.css
│   ├── components.css
│   └── elevations.css
├── themes/
│   ├── light.css
│   └── dark.css
├── ThemeProvider.tsx
└── index.ts
```

This is a target architecture, not an instruction to move existing files immediately. The current repository location and styles must be migrated incrementally after a separate implementation authorization.

### 6.3 ThemeProvider responsibilities

The centralized ThemeProvider:
- Receives authenticated preference state from the Foundation preference bootstrap/service.
- Provides guest System defaults before authentication.
- Validates mode values.
- Computes `resolved_theme`.
- Manages the OS preference listener only in System mode.
- Applies the root theme attribute/class consistently.
- Coordinates immediate UI selection with backend persistence state.
- Exposes a stable module-consumption interface.
- Cleans up listeners and account-specific state on logout/account switch.
- Does not become a second persistence or authorization layer.

## 7. Design Token Architecture

### 7.1 Token layers

The token system has four layers:

1. **Primitive tokens** — raw palette and base values. Example: `--primitive-blue-600`.
2. **Semantic tokens** — purpose-based meanings consumed by modules. Example: `--color-background-primary`.
3. **Component tokens** — controlled component-level mappings. Example: `--component-input-border`.
4. **Elevation tokens** — shadows and overlays. Example: `--elevation-shadow-card`.

### 7.2 Semantic categories

Semantic tokens must cover at least:

- Background: primary, secondary, elevated, subtle, inverse.
- Text: primary, secondary, muted, inverse, link.
- Border: default, subtle, strong, focus.
- Action: primary, secondary, destructive, hover/active states.
- Status: success, warning, error, info.
- Component: inputs, tables, cards, dialogs/modals, navigation, surfaces.
- Interaction: focus, hover, active, selected, disabled.
- Elevation: card/dialog/popover shadows and overlays.

Exact token inventory and values are defined centrally during implementation and reviewed as a Foundation-owned contract.

### 7.3 Consumption and naming rules

- Components and modules consume Semantic tokens only.
- Primitive tokens are used only when defining semantic/component mappings; modules must not reference primitives directly.
- Component tokens may be used only within the owning Foundation component styling contract; domain modules should prefer semantic tokens.
- Elevation tokens are centrally defined and consumed through approved component/semantic mappings.
- Semantic names describe purpose, not hue or theme. The same semantic token name must exist in Light and Dark.
- Names must be unique and non-conflicting.
- Renaming or deleting a token requires impact review across all modules.
- Direct literal colors are prohibited in application components except documented, reviewed, Foundation-approved exceptions.

## 8. Theme Styles and CSS Migration

### 8.1 Theme value sets

- Light and Dark themes provide values for the same semantic token contract.
- Switching theme changes token values, not module component logic.
- No module-specific independent palette is permitted.
- Brand identity must be preserved while ensuring contrast and semantic consistency.
- No user-defined custom colors or custom themes are supported in V3.

### 8.2 Migration approach

The existing repository contains theme-related styles and literal colors. Migration must be incremental:
1. Inventory current global and component styles.
2. Map backgrounds, text, borders, actions, statuses, inputs, tables, cards, dialogs, shadows, and overlays to semantic tokens.
3. Update shared components and module styles to consume tokens.
4. Preserve intended visual hierarchy and product identity.
5. Document each justified literal-color exception with owner, rationale, scope, and review status.
6. Verify both Light and Dark modes after each meaningful migration slice.
7. Remove obsolete duplicate variables only after references are migrated and verified.

This design does not authorize immediate CSS edits or a bulk rewrite.

## 9. Early Bootstrap and FOUC Prevention

The application must avoid a flash of the wrong theme during initial rendering.

- A minimal early bootstrap resolves the initial safe theme before the main application paints.
- For guests, the initial mode is System.
- For authenticated users, account identity must be verified before reading or applying any account-specific cached preference.
- A cached theme may be used only when it belongs to the verified account and passes schema/revision validation.
- Backend preference data is authoritative and replaces temporary bootstrap state when loaded.
- If identity is not yet verified, do not use an account cache; use System.
- If backend retrieval fails, use trusted same-account cache temporarily where available; otherwise System.
- Do not infer that a cached or temporary value is saved.

Bootstrap must not access credentials or expose sensitive account data.

## 10. Shared Cache and Multi-Tab Synchronization

### 10.1 Shared preference cache

Theme reuses the one account-specific cache defined in Part 02. It contains:
- `account_id`
- `language_code`
- `theme_mode`
- `preferences_revision`
- `schema_version`

Cache rules:
- Verify identity before access.
- Cache is created/refreshed only after successful backend response.
- A successful preference update replaces the cache with the complete authoritative record.
- A failed save does not advance revision or overwrite the last confirmed cache.
- Older revisions are ignored.
- Cache is isolated by stable account ID, never username.
- Logout/account switch clears active preference context.
- No passwords, access tokens, refresh tokens, or secrets are stored.
- localStorage failure must not block the application.

### 10.2 Multi-tab synchronization

Use `BroadcastChannel` where available, with a safe fallback mechanism where necessary.

A preference-change message includes:
- Stable account identity.
- Authoritative `preferences_revision`.
- Confirmed preference values needed by the receiving tab.

Rules:
- Broadcast a change as confirmed only after backend success.
- Receiving tabs validate that the message account matches their currently verified account.
- Ignore messages for another account or with an older/equal revision.
- Receiving tabs apply the authoritative values without issuing another save.
- A tab that detects a newer revision or conflict refetches the backend record.
- Logout/account switch invalidates prior account messages and active state.
- Messages must not contain secrets or unnecessary personal data.

### 10.3 Concurrent updates

When multiple tabs or clients update preferences concurrently:
1. Each update carries the last known `expected_revision`.
2. Backend performs an atomic revision check and partial update.
3. The first valid update succeeds and increments the record revision.
4. A stale update receives 409.
5. The stale client refetches the complete record and reapplies only its intended field(s), using bounded retries.
6. No stale client may overwrite an unrelated preference field.

## 11. Accessibility Requirements

The theme system must be designed and tested against WCAG 2.2 AA requirements relevant to the application:

- Normal text contrast ratio: at least 4.5:1.
- Large text contrast ratio: at least 3:1.
- Important non-text UI boundaries, states, and focus indicators: at least 3:1 where the relevant WCAG criterion applies.
- Focus must be clearly visible and not obscured.
- Hover, active, selected, and disabled states must remain distinguishable.
- Color must never be the only means of communicating status or meaning.
- Reduced-motion preferences must be respected; theme transitions must not force motion against user preference.
- Both themes must be tested across RTL and LTR layouts and supported responsive breakpoints.
- Accessibility checks must include representative forms, tables, dialogs, navigation, notifications, and status indicators.

These are design and verification requirements. Their presence in this document does not claim that the whole product is already WCAG-compliant or certified.

## 12. Validation, Testing & CI

### 12.1 Validation

Only the exact values `light`, `dark`, and `system` are valid.
- Invalid API input returns HTTP 400.
- Missing preference for a new account defaults to System.
- Invalid legacy database value resolves to System at runtime and is logged; do not silently mutate the stored value.
- Backend and frontend use the same enum contract.
- CI validates enum parity and rejects unsupported values.

### 12.2 Required test categories

1. **Unit tests:** mode validation, system resolution, token mapping, fallback.
2. **Integration tests:** ThemeProvider with the shared preference service/API.
3. **Persistence tests:** successful updates persist and return authoritative revision.
4. **Lifecycle tests:** guest, login, logout, account switch, refresh, and device preference changes.
5. **Failure tests:** API unavailable, failed save, invalid stored value, localStorage unavailable, corrupt cache, token failure.
6. **Concurrency tests:** stale revision, concurrent language/theme updates, bounded retry, no lost partial update.
7. **Multi-tab tests:** account identity checks, revision ordering, no duplicate saves, logout isolation.
8. **Visual regression:** Light/Dark, RTL/LTR, desktop/tablet/mobile.
9. **Accessibility tests:** contrast, focus, non-color-only status, reduced motion, keyboard behavior.

### 12.3 CI gates

CI must:
- Verify all required semantic tokens exist in both Light and Dark themes.
- Detect undefined token references.
- Prohibit primitive-token usage in module/component styles.
- Detect unapproved literal colors.
- Detect duplicate/conflicting token names.
- Run automated contrast checks for defined token pairs and representative components.
- Validate frontend/backend theme enum parity.
- Run critical unit, integration, lifecycle, concurrency, visual, and accessibility tests.
- Fail the build on violations; exceptions require documented approval and must not silently bypass gates.

### 12.4 Visual regression baseline

Maintain representative screenshots for:
- Light and Dark.
- Arabic RTL and English LTR.
- Desktop, tablet, and mobile.

Visual changes must be reviewed. Updating a baseline requires an intentional change explanation and approval; snapshots must not be blindly refreshed to hide regressions.

## 13. Acceptance Criteria

Part 03 is satisfied when:
- One centralized Foundation ThemeProvider controls the application theme.
- Only Light, Dark, and System modes are supported.
- Guest/account lifecycle and device-listener behavior match this document.
- Persisted `theme_mode` is distinct from computed `resolved_theme`.
- Theme uses the shared Part 02 UserPreference entity, API, revision, cache, and service.
- Partial updates and concurrent changes cannot silently lose language or theme values.
- Both themes implement the same complete semantic token names.
- Modules consume semantic tokens rather than direct colors/primitives.
- CSS migration is complete and justified exceptions are documented.
- FOUC prevention respects verified account identity and backend authority.
- Multi-tab messages are account- and revision-safe.
- Accessibility, visual regression, and CI gates pass.
- Failure recovery never claims unsaved changes as persisted.

## 14. Deferred Decisions & Implementation Gates

The following remain for their appropriate implementation/physical-design stages:
- Physical database schema and migrations for the shared UserPreference record.
- Exact service class/function signatures and serializer implementation.
- Final token inventory and exact color values.
- Theme transition duration and motion details, subject to reduced-motion requirements.
- Final bootstrap implementation and exact cache storage adapter.
- Final multi-tab fallback mechanism if BroadcastChannel is unavailable.
- Detailed CSS migration work and approved exception register.
- Exact automated contrast/visual-regression tooling.
- Any code, dependency, database, migration, seed, RLS, deployment, or runtime change.

No such work is authorized merely by approval of this technical design.

## 15. Repository Impact

This document is documentation-only:
- Adds `docs/FOUNDATION-THEME-MANAGEMENT-TECHNICAL-DESIGN-v1.0.md`.
- Does not modify application source code.
- Does not install or update dependencies.
- Does not modify database schema or migrations.
- Does not add seed data or RLS policies.
- Does not change IAM, audit, deployment, or runtime configuration.
