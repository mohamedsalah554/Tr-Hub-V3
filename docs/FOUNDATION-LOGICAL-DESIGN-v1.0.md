# TR Hub V3 — Foundation Logical Design v1.0

**Status:** Project-owner-approved logical design  
**Scope:** Foundation Parts 00–07  
**Target branch:** `main` (proposed through a documentation-only pull request)  
**Product:** TR Hub V3 — Training & Development Management System  
**Repository:** `mohamedsalah554/Tr-Hub-V3`

> This document consolidates approved Foundation decisions. It describes intended logical behavior and ownership; it is not evidence that every capability is implemented or accepted in the current codebase. Implementation status and test evidence belong in the Foundation Acceptance Matrix.

---

## 1. Purpose and authority

Foundation is the shared application layer for the nine approved TR Hub V3 modules. It provides common platform capabilities through stable services and contracts so that modules do not independently reimplement cross-cutting behavior.

This document is the consolidated logical-design reference for Foundation. It must be read alongside:
- The Master Project Baseline for overall product scope and verified project status.
- The IAM Logical Design, Permission Matrix, and Permission Catalog for all identity, role, permission, and authorization semantics.
- The Foundation Acceptance Matrix for implementation evidence, test coverage, and outstanding acceptance work.

If a Foundation concern touches authorization, IAM remains the sole authority. This document does not amend, reinterpret, or supersede approved IAM decisions.

## 2. Scope and architectural principles

### 2.1 In scope

Foundation consists of the following eight parts:

1. Scope & Architecture.
2. System Settings Management.
3. Localization & User Preferences.
4. Theme Management.
5. Shared Application Shell.
6. Notifications & Error Handling.
7. Reference Data Management.
8. Accessibility & Responsive Experience.

Foundation serves all nine approved modules through shared services and reusable components.

### 2.2 Out of scope

Foundation does not own or implement:
- Committee membership, member profiles, accounts, organizational positions, committee roles, or permissions.
- Module-specific business rules, workflows, records, or domain events.
- Training, projects, surveys, trainers, evaluation, or certificates as domain capabilities.
- A parallel authorization, audit, or identity system.
- External notification channels (email, SMS, WhatsApp) in V3.
- Additional languages beyond Arabic and English.
- Production deployment, production database changes, or migrations by virtue of this design approval.

### 2.3 Architectural principles

- **Shared capability, single owner:** each cross-cutting capability has one Foundation owner and one reusable contract.
- **Module domain ownership:** each module owns its business logic, domain data, domain events, notification content, and recipient rules.
- **IAM authority:** IAM is the only source of truth for access decisions.
- **Hybrid configuration:** definitions and safe defaults are code-defined; approved runtime overrides are persisted in the database.
- **Consistency:** common services and components behave consistently across modules.
- **Explicit contracts:** modules consume Foundation through documented service/API contracts, not direct writes to Foundation-owned tables.
- **Security and auditability:** protected operations are authorized through IAM and sensitive administrative actions use the central Audit Log.
- **Design is not implementation evidence:** acceptance is based on repository evidence and tests, not on approval of this document.

## 3. Logical architecture

Foundation follows a hybrid layered architecture:

| Layer | Responsibility |
|---|---|
| Presentation | Shared shell, navigation, common components, settings/reference-data screens, notifications, feedback and responsive behavior. |
| Application Services | Orchestration and stable service interfaces consumed by modules and presentation. |
| Domain | Foundation-owned policies and rules for settings, preferences, localization, themes, notifications, errors, and general reference data. |
| Infrastructure | Persistence, cache, translation resources, logging/monitoring adapters, file-storage integration, and framework-specific implementations. |

The logical domains are:
- System Settings.
- Localization and User Preferences.
- Theme Management.
- Shared Application Shell.
- Notifications and Error Handling.
- Reference Data.
- Accessibility and Responsive Experience.

Foundation may provide a technical registry or shared infrastructure without taking ownership of a module's business meaning. Every module-specific setting must retain an explicit namespace and owning module.

## 4. Cross-cutting ownership and integration contracts

### 4.1 Ownership boundaries

| Concern | Foundation owns | Module / IAM owns |
|---|---|---|
| System settings | Registry, validation framework, persistence of approved overrides, management interface and configuration service | Setting proposal, namespace/owner declaration, business meaning, and application of module rules |
| User preferences | Shared persistence and preference services | User-specific business behavior that consumes preferences |
| Localization | Translation engine, resolver, fallback and direction services | All module-specific translation resources |
| Theme | Design-token system and shared theme application | Module-specific component composition using shared tokens |
| Application shell | Global header, sidebar, global navigation framework and common states | Module routes, internal navigation, pages and domain actions |
| Notifications | Storage, delivery, read state, center and shared APIs | Event source, content, recipients, business rules and destination semantics |
| Errors | Common error envelope, presentation primitives and central logging integration | Domain error classification and business-specific details |
| Reference data | General shared reference groups and items | Domain-specific lookup data and its lifecycle |
| Authorization | No authorization policy ownership | IAM owns principals, roles, permission catalog, policy evaluation and access decisions |

### 4.2 Module integration rules

- All nine modules consume the shared Foundation services where relevant.
- Modules must not create independent engines for localization, theme, settings, notification center, or general reference data.
- Modules must not directly mutate Foundation-owned persistence.
- Modules retain ownership of their domain logic and data.
- Any module request to introduce or change a system-setting definition is submitted to Foundation for review and inclusion in the code-defined Baseline. Modules do not mutate the setting registry directly.
- Foundation checks access through IAM; it must not duplicate IAM policy or infer authorization from UI visibility.

## 5. Part 01 — System Settings Management

### 5.1 Configuration model

Use a hybrid configuration model:
- Setting definitions, metadata, types, validation rules, ownership, defaults, and application policies are code-defined in the Baseline.
- Only approved customized values are stored as database overrides.
- An absent override means the Baseline default applies.
- Removing an override restores the Baseline default.
- Administrators cannot create arbitrary setting keys through the management UI.

Each setting definition includes a unique key, category, namespace, owning module, data type, default value, validation constraints, sensitivity classification, and application policy.

Supported logical data types:
- `STRING`
- `TEXT`
- `BOOLEAN`
- `INTEGER`
- `DECIMAL`
- `JSON`
- `ENUM`

### 5.2 Ownership and change governance

Foundation is the central technical authority for registering, validating, storing, and managing platform and module setting definitions and overrides. A module remains the owner of its setting's business meaning and runtime application.

A module submits a proposed definition or change to Foundation. Foundation reviews it and incorporates approved definition changes into the code Baseline. No arbitrary registry editing is exposed to administrators.

Environment variables, deployment secrets, credentials, and infrastructure secrets are outside System Settings and must not be managed through the application UI.

### 5.3 Access and security

The approved Foundation permissions are:
- `foundation.settings.view` — view settings.
- `foundation.settings.manage` — manage approved settings and overrides.
- `foundation.security.manage` — an additional requirement for security-sensitive settings only.

`foundation.settings.manage` is the unified management permission for platform and module settings. Security-sensitive settings require both the applicable management permission and the additional security permission. IAM remains the sole authority for evaluating these permissions.

### 5.4 Runtime application and consistency

A centralized Configuration Service is the consumption interface for modules. A centralized cache is used with a defined consistency policy. Successful changes update or invalidate cached values so subsequent reads do not continue to use stale configuration.

Each setting declares one application policy:
- `IMMEDIATE`
- `REFRESH_REQUIRED`
- `RESTART_REQUIRED`

Administrative changes are recorded through the central Audit Log. Foundation does not create a parallel settings-history or audit subsystem.

### 5.5 Logical entities and API surface

Logical entities:
- **SettingDefinition:** code-defined metadata and Baseline default.
- **SettingOverride:** persisted customized value for a defined setting.

Approved logical API surface:
- `GET /api/foundation/settings/`
- `GET /api/foundation/settings/categories/`
- `GET /api/foundation/settings/{key}/`
- `PATCH /api/foundation/settings/{key}/`
- `DELETE /api/foundation/settings/{key}/override/`

The API must validate against the Baseline definition, enforce IAM authorization, apply the setting's application policy, and record administrative changes through central Audit Log.

## 6. Part 02 — Localization and User Preferences

### 6.1 Supported languages

V3 supports exactly two languages:
- Arabic: `ar` — platform default and fallback.
- English: `en`.

No additional language is in scope for V3, and no UI for adding languages is provided.

All nine modules must support both languages. Foundation supplies the central Translation Engine, resolver, fallback behavior, and direction resolver. Each module owns and supplies its own Arabic and English translation resources.

### 6.2 Translation resources and validation

Translations are stored in project source files, not managed through the database or an administrative translation UI.

The CI translation checks must verify:
- Required keys exist in both language resources.
- No duplicate keys exist.
- No translation value is empty.
- Used keys have definitions.
- The structure of language resources is consistent.

When an English translation is missing, the resolver falls back to Arabic. Modules must not create independent translation engines.

### 6.3 User language preference

Language preference is user-specific and stored in the database:
- A new account defaults to Arabic.
- A signed-in user's preference persists across sessions and devices.
- Before sign-in, Arabic is the default and the visitor may switch to English.
- After sign-in, the account preference is loaded and applied.
- On sign-out, the application returns to Arabic and must not retain the previous account's preference for the next visitor.
- A language change applies immediately without a full page reload and updates text direction.
- If persistence fails, the UI must communicate that the preference was not saved; it must not claim durable success.

The database is the source of truth. `localStorage` may be used only as a temporary cache, not as the authoritative preference store. Unsupported or unavailable preferences fall back to Arabic.

### 6.4 Time, date and number formatting

Platform-wide formatting rules:
- Timezone: `Africa/Cairo`.
- Store timestamps internally in UTC; display them in Cairo time.
- Gregorian calendar only.
- 12-hour time display.
- Western digits (`0–9`) in both Arabic and English.
- Default currency: EGP.
- Date and number formatting is centralized in Foundation and consumed by all modules.

There is no per-user timezone preference and no Hijri-calendar requirement in V3.

### 6.5 Integration contract

All modules consume the shared Language Resolver, Translation Service, Direction Resolver, Formatting Service, and User Preference Service. No module may independently change the global application language or maintain a separate language preference store.

## 7. Part 03 — Theme Management

### 7.1 Modes and behavior

Supported modes:
- `light`
- `dark`
- `system`

New accounts default to `system`. Before sign-in, the application follows the device preference. A manually selected Light or Dark mode takes precedence over the device setting. System mode follows device changes automatically.

Theme changes apply immediately without a page reload, without losing page state or entered data, and without disruptive visual flashing.

### 7.2 Persistence and fallback

The signed-in user's theme preference is stored in the database and follows the account across devices. `localStorage` is a temporary cache only.

On sign-out, the application returns to System mode. Missing, invalid, or unavailable preference data falls back to System mode.

### 7.3 Design tokens and visual consistency

Foundation owns centralized design tokens with Light and Dark values. Tokens cover:
- Colors and brand colors.
- Status colors.
- Typography.
- Spacing.
- Radius.
- Shadows.
- Shared component styling.

The approved visual direction is **Neutral Enterprise**: calm neutral colors with a primary brand color. Final token values are to be specified in the Design System Specification; this logical design does not invent or freeze specific color values.

Hardcoded colors are prohibited in shared UI and module interfaces except for explicitly justified cases. Modules consume the centralized tokens.

### 7.4 Component compatibility and quality

Shared components and all nine modules must support both themes, including buttons, inputs, forms, tables, cards, modals, navigation, dropdowns, notifications, charts, and loading/empty/error states.

Relevant component states include Default, Hover, Focus, Active, Disabled, Selected, Loading, and Error. CI must include theme compatibility checks.

Baseline quality expectations apply to all users: readable text and icons, suitable contrast in both themes, clear interaction states, consistent color meaning across modules, and checks across screen sizes. Specialized visual-accessibility modes or advanced personalization are not in V3 scope.

## 8. Part 04 — Shared Application Shell

### 8.1 Global shell

Foundation provides one shared application shell. Modules must not create independent global sidebars or headers.

The global header contains:
1. TR Hub logo and name.
2. Sidebar toggle.
3. Page title and breadcrumbs.
4. Notifications Center.
5. Language switcher.
6. Theme switcher.
7. User profile menu.

Specific header elements may be hidden in a page context when appropriate, without creating a separate header implementation.

### 8.2 Sidebar and navigation

- Desktop: sidebar is visible by default, initially expanded, and can be collapsed or expanded.
- Tablet: sidebar remains available and can be collapsed to icons or expanded to icons and labels.
- Mobile: no global sidebar and no mobile sidebar drawer are rendered. A fixed bottom Mobile Navigation Bar replaces the sidebar.
- The Mobile Navigation Bar contains four entries: Command Center, Modules, My Tasks, and More. More opens a dedicated full navigation page, not a drawer or overlay.
- The Sidebar Toggle is hidden on mobile. The mobile Notifications Drawer is a separate notification interface and remains available.
- Desktop and Tablet sidebar state, and the Administration group's expanded/collapsed state, are persisted locally per account on the same device. Mobile More-page state is not persisted.
- All navigation supports RTL/LTR.

The global sidebar contains:
- Command Center.
- Modules.
- My Tasks.
- Administration:
  - System Settings.
  - User & Access Management.
  - Audit Log.
  - Reference Data.

The nine modules do not appear as nine direct global sidebar entries. The Modules page presents them as independent entry points. Each module owns its own internal navigation.

Command Center is the platform starting point and overview. My Tasks is an aggregate experience, not a separate domain module; each module remains the owner of its tasks and task rules.

Notifications and Profile are available in the global header only, not duplicated in the sidebar.

Visibility of administrative navigation is governed by effective IAM permissions. Platform Super Admin has all Audit Log capabilities, including configuration management, subject to the structural prohibition on `auditlog.records.delete`. Committee ADMIN may read permitted audit records/events and manage permitted audit views, but does not receive `auditlog.configuration.manage`. DEPUTY_ADMIN may view limited operational audit events only and does not receive Audit Log configuration permissions. MEMBER has no general Audit Log access. Foundation does not define or expand these permissions; IAM remains authoritative.

### 8.3 Responsive shell behavior

- Mobile breakpoint: below 768px.
- Tablet: 768px through 1023px.
- Desktop: 1024px and above.

The shell adapts without losing core functionality. Content layouts use multiple columns on desktop, fewer columns on tablet, and a single-column approach on mobile. Large tables, forms, modals, and notifications receive responsive treatment. Horizontal scrolling of the overall page is prohibited.

### 8.4 Shared application states

Foundation provides reusable, localized, theme-aware states for:
- Loading.
- Empty.
- Error.
- Access Denied.
- Page Not Found.
- Session Expired.

All modules consume these common states.

## 9. Part 05 — Notifications and Error Handling

### 9.1 Ownership and channels

V3 supports In-App Notifications only. Email, SMS, and WhatsApp are outside the current scope.

Foundation owns notification infrastructure, persistence, delivery availability, read state, and the shared Notification Center. Each module owns its event source, notification content, recipients, business rules, and destination meaning.

### 9.2 Types and priority

Notification types:
- `INFO`
- `SUCCESS`
- `WARNING`
- `ACTION_REQUIRED`

Priority values:
- `LOW`
- `NORMAL`
- `HIGH`
- `URGENT`

Type describes the nature of the notification; priority describes its importance.

### 9.3 Lifecycle and read state

The approved lifecycle is:

`CREATED → VALIDATED → STORED → DELIVERED → READ`

Definitions:
- **CREATED:** request to create a notification.
- **VALIDATED:** notification data and recipient have been validated.
- **STORED:** notification has been persisted.
- **DELIVERED:** notification is available to its recipient in the Notification Center, whether online or offline.
- **READ:** recipient has read the notification.

A stored notification begins as `UNREAD`. Reading does not delete it. A user may mark one notification or a group as read. Opening a notification navigates to its associated destination only after IAM authorization is checked.

A delivery/display interruption must not lose a notification after storage. A notification does not automatically return from READ to UNREAD. V3 does not introduce SEEN or OPENED states.

### 9.4 Notification Center experience

The Notification Center is opened from the bell icon in the global header and includes:
- An unread counter.
- All and Unread tabs.
- Newest-first default ordering.
- Mark as Read and Mark All as Read actions.
- Pagination or Load More.
- Search and filters by type, module, and priority.

It supports Arabic/English, RTL/LTR, and Light/Dark.

### 9.5 Retention

Notifications are retained for 90 days and then automatically deleted under a centralized retention policy. Unread notifications are not deleted before the retention period expires. There is no user-initiated delete or separate archive feature in V3.

Audit Log records are independent of notification retention and remain subject to their own policy.

### 9.6 Security and recipient isolation

- A user can access only notifications assigned to that user.
- Ownership is checked on every read or update operation, including direct-ID access.
- Opening a linked destination requires current IAM authorization.
- A role change does not grant access to notifications that were not assigned to the user.
- Platform Super Admin does not automatically receive visibility into users' personal notification content; any exceptional administrative access requires a separate explicit policy and justification.

### 9.7 Reliability and updates

The database is the reliable source of notification records. Storage does not mean that the recipient has viewed the notification. Notifications remain available while a recipient is offline and become visible on return.

Creation must be idempotent to prevent duplicates. Failure to create a notification must not corrupt or roll back the module's primary business operation. The Notification Center updates without a full page reload.

The precise idempotency scope, retention execution mechanism, and live-update technology are deferred to technical design.

### 9.8 Error handling

Error categories:
- `VALIDATION_ERROR`
- `AUTHENTICATION_ERROR`
- `AUTHORIZATION_ERROR`
- `BUSINESS_ERROR`
- `SYSTEM_ERROR`

Foundation provides the shared error-handling infrastructure. Each module owns its business error rules. User-facing messages must be clear and localized; stack traces and sensitive internal details must never be exposed. Technical details are recorded in centralized logs and correlated through a `Correlation ID`.

### 9.9 Standard error response

The common error response contains:
- `code`
- `message`
- `details`
- `correlation_id`
- `timestamp`

Use appropriate HTTP status codes. The message must be suitable for localization. Details must not contain sensitive data. The correlation ID connects the response to technical logs. Internal implementation details must not be exposed to the user.

### 9.10 Global feedback and logging

Foundation provides shared Toast feedback for Success, Error, Warning, and Info. Toasts may close automatically or manually. Complex errors must be explained in the page context rather than relying on a toast alone.

System feedback is distinct from persisted in-app notifications; a success toast does not automatically create a notification.

Logging integration records technical errors, important exceptions, and notification creation/storage failures. Logs use `DEBUG`, `INFO`, `WARNING`, `ERROR`, and `CRITICAL` levels. Passwords, tokens, and sensitive personal data must not be logged. Administrative and sensitive actions go to the central Audit Log, not a parallel Foundation audit store. Logging and monitoring technologies are deferred to technical design.

## 10. Part 06 — Reference Data Management

### 10.1 Ownership and classification

Foundation owns only general shared reference data used across modules. Domain-specific reference data remains owned by the relevant module. IAM data and module-domain records are excluded.

The five approved classifications are:
1. Geographic Data.
2. Currency Data.
3. Document Data.
4. Contact Data.
5. General Lookup Data.

All modules consume shared reference data through one centralized Foundation service. Modules must not directly write to Foundation reference-data persistence.

### 10.2 Reference item structure

A reference item has:
- `id`: stable unique identifier.
- `code`: unique code within its reference group.
- `name_ar`: optional Arabic name.
- `name_en`: optional English name.
- At least one of `name_ar` or `name_en` must be provided.
- `description_ar` and `description_en`: optional descriptions.
- `image_url`: one optional primary image.
- `image_alt_ar` and `image_alt_en`: optional localized alternative descriptions.
- `is_active`.
- `sort_order`.
- `created_at` and `updated_at`.

Names are displayed exactly as entered by the user. They are not automatically translated, normalized, or selected according to the UI language. For example, an Arabic name remains Arabic in the English interface if that is what was entered.

An item without an image uses a placeholder or default icon. An image never replaces the item's name or code. Upload, storage, and file-validation mechanics are deferred to technical design.

### 10.3 Management operations and lifecycle

The management experience supports:
- Create.
- View.
- Update.
- Activate and Deactivate.
- Reorder.
- Search and Filter.
- View Usage.

There is no physical delete operation in the UI. Soft deactivation preserves historical relationships. An inactive item cannot be selected for new records but remains available to historical records. An item that is still required by an active process cannot be deactivated until its active dependency is addressed.

Changing a name or description does not change the stable ID or code. Codes cannot be duplicated within the same group.

### 10.4 Permissions and governance

Approved permissions:
- `foundation.references.view` — view and search.
- `foundation.references.manage` — create, update, activate, deactivate, and reorder.

These permissions apply uniformly to all reference groups. There is no separate permission per category and no physical-delete permission. All access decisions are made by IAM. Platform Super Admin retains the authority defined by the approved IAM policy.

### 10.5 API and consumption

A unified API and Reference Data Service provide reading and management operations, search, filtering, and pagination.

Active items are available by default for new usage. Inactive items remain retrievable for historical records. The API supports Arabic and English interfaces while preserving the user-entered name exactly as stored.

Modules consume the service contract and do not mutate reference data directly in the database.

### 10.6 Validation and integrity

The system enforces:
- Unique stable IDs.
- Unique codes within their group.
- No duplicate equivalent items within a group.
- At least one non-empty Arabic or English name.
- Optional descriptions.
- Optional images subject to file validation.
- Valid group/item relationships.
- No selection of inactive items for new records.
- Preservation of historical relationships.
- Transactions for related operations.
- Automated integrity tests.

Code normalization rules:
- Trim leading and trailing whitespace.
- Compare codes case-insensitively.
- Prevent duplicates after normalization.
- Reject empty or whitespace-only codes.

The case-normalization rule applies to codes; it does not establish a case-normalization rule for names.

### 10.7 Cache and audit

Frequently used reference data uses a centralized cache. Active items are the default cached set. Changes invalidate or refresh the cache so stale values are not used after a successful update. Search and pagination support performance. Cache technology and TTL are deferred to technical design.

Create, update, activate, and deactivate operations are recorded in the central Audit Log with actor, timestamp, affected group and item, and before/after values. History remains available after deactivation. No separate reference-data history or audit subsystem is created.

### 10.8 Management experience

One central Reference Data Management experience provides:
- Overview Dashboard.
- Categories.
- Reference Groups.
- Items Table.
- Create/Edit Form.
- Item Details.
- History sourced from the central Audit Log.

The experience supports Arabic/English, RTL/LTR, Light/Dark, responsive layouts, and shared Foundation states.

## 11. Part 07 — Accessibility and Responsive Experience

### 11.1 Scope and baseline principles

The V3 baseline covers:
- Visual clarity for text, icons, and controls.
- Suitable contrast in Light and Dark.
- Clear Hover, Focus, Active, Disabled, and Loading states.
- Consistent UI behavior across modules.
- Readable typography.
- Clear interaction feedback.
- Responsive usability on desktop, tablet, and mobile.
- RTL/LTR consistency.

Specialized accessibility features such as dedicated screen-reader optimization, voice navigation, specialized visual modes, and advanced accessibility personalization are not V3 requirements. Semantic HTML, natural keyboard navigation, clarity, and contrast remain general quality practices.

### 11.2 Breakpoints and layout

- Mobile: below 768px.
- Tablet: 768px–1023px.
- Desktop: 1024px and above.

All modules use the same platform breakpoints. A module may adapt an individual component to its data shape, but must not change the shared breakpoint rules. Content adapts to available space, the overall page must not develop horizontal scrolling, and essential functionality must not disappear solely because the screen is smaller.

### 11.3 Responsive component behavior

- Sidebar: expanded/collapsible desktop and tablet behavior; drawer on mobile.
- Header: full desktop, adaptive tablet, compact mobile.
- Cards: multiple desktop columns, fewer tablet columns, one mobile column.
- Tables: full desktop table; internal horizontal scrolling when needed on tablet; adaptive table or card presentation on mobile.
- Forms: flexible desktop layout, fewer tablet columns, one mobile column.
- Modals: suitable desktop dimensions, adaptive tablet dimensions, near-full-screen mobile presentation when needed.
- Dropdowns: positioned within the available viewport.
- Notifications: desktop panel, adaptive tablet panel, mobile-appropriate presentation.
- Charts: resize to available space and retain readable data.
- Touch interaction is supported on mobile.

### 11.4 Data presentation

Large tables may show all columns on desktop. Tablet may use horizontal scrolling within the table, not the page. Mobile may use cards for independently understandable records or a simplified table when column comparison is essential.

No essential data may be discarded merely to fit a smaller screen. Full record details remain accessible. Search, filters, sorting, pagination, and important actions remain available across screen sizes. Each module chooses the most suitable presentation for its data while following Foundation rules.

Charts adapt to screen space while preserving legibility. Important values must remain accessible, and a tabular alternative is provided when a chart is difficult to interpret on a small screen. Color alone must not be the only means of distinguishing data.

### 11.5 Forms and input experience

- Forms use one column on mobile.
- Desktop may use multiple columns where suitable for the form.
- Field order is preserved across screen sizes.
- Labels are clear and consistently placed above inputs.
- Validation messages appear beside the relevant fields.
- Save and Cancel actions remain clear and accessible.
- Responsive changes must not discard entered values.
- Input types and file/image upload controls work across supported devices.
- Important operations require confirmation where appropriate.

### 11.6 Modals, drawers and overlays

- Modal dimensions adapt to desktop, tablet, and mobile.
- Drawers respect RTL/LTR.
- Popovers and dropdowns remain within viewport bounds.
- Close controls are clear.
- Escape closes a modal when appropriate.
- Background interaction is prevented when a modal requires focus.
- Form state is preserved while interacting within the overlay.
- Sensitive operations receive suitable confirmation.

### 11.7 Navigation and touch

All navigation remains usable on desktop, tablet, and mobile. Menus adapt to the available space, touch targets are suitable for mobile use, and no essential function depends on Hover. Menus open in an appropriate position and direction, preserve the current page when opened/closed, and close after a mobile navigation selection. RTL/LTR behavior is consistent throughout.

### 11.8 Loading and performance experience

- Load large content progressively when appropriate.
- Use shared Foundation loading states.
- Avoid disruptive layout shifts.
- Keep the interface responsive while data loads.
- Load images and charts when needed.
- Use pagination or Load More for large lists.
- Avoid loading unnecessary UI content on small screens.
- Provide clear feedback for slow connections and temporary failures.
- Preserve user input and page state during temporary errors.

Detailed performance budgets and implementation techniques are deferred to technical design and module acceptance.

### 11.9 Interaction and general accessibility

- Interactive elements expose clear Hover, Focus, Active, Disabled, and Loading states.
- Keyboard navigation follows a logical order.
- Focus indication is visible.
- Buttons and links have understandable labels.
- State is not communicated by color alone; use text or icons as appropriate.
- Errors appear beside the relevant fields.
- Sensitive actions are confirmed before execution.
- Tab order is logical.
- Touch does not depend on Hover.
- Changing language or theme does not discard page state.

### 11.10 Acceptance testing

Every module must pass the relevant Foundation acceptance checks before being considered compliant. Shared requirements apply across all nine modules, with module-specific presentation tests where data shape requires them.

The approved test areas are:
1. Breakpoint behavior at mobile, tablet, and desktop widths.
2. Layout integrity and absence of page-level horizontal scroll.
3. Header, sidebar, and navigation behavior.
4. Tables, cards, search, filters, sorting, and pagination.
5. Forms, validation, and preservation of entered values.
6. Modals, drawers, overlays, and viewport positioning.
7. Chart readability and tabular alternatives where needed.
8. RTL/LTR rendering.
9. Light/Dark contrast and component states.
10. Hover, Focus, Active, Disabled, and Loading states.
11. Logical keyboard navigation.
12. Mobile touch interactions.
13. Loading/error behavior and preservation of page state.
14. Cross-module consistency.
15. Automated UI/responsive checks in CI, supplemented by manual checks where automation cannot reliably assess usability.

## 12. Cross-Part invariants

The following rules apply throughout Foundation:
- IAM remains the sole authorization authority.
- No Foundation domain creates a parallel Audit Log.
- No module directly mutates Foundation-owned records.
- User preferences are distinct from system-wide settings.
- Translation resources are code-owned by their respective modules and resolved centrally.
- The language set remains exactly Arabic and English for V3.
- Timezone remains `Africa/Cairo`; timestamps are stored in UTC.
- Theme and language changes apply without full reload and preserve current page state.
- Shared components support both themes and both directions.
- Foundation provides shared infrastructure; modules retain business ownership.
- Approval of logical design does not authorize production data changes or establish implementation acceptance.

## 13. Deferred technical-design decisions

The following are intentionally not fixed by this logical design and must be resolved in the appropriate technical design before implementation:
1. Cache technology, TTL, invalidation, and consistency implementation.
2. Notification idempotency key/scope and duplicate-prevention mechanism.
3. Mechanism for automatic deletion after 90 days.
4. Technology for Notification Center updates without a full reload.
5. Reference image upload, storage, file constraints, and validation implementation.
6. Detailed service/API schemas beyond the explicitly approved System Settings routes and shared logical contracts.
7. Logging and monitoring technologies.
8. Automated UI testing framework, responsive test implementation, and performance budgets.

These deferred items are not permission to change approved logical behavior.

## 14. Change control and acceptance gates

- Changes to approved Foundation decisions require explicit project-owner approval.
- IAM semantics must not be changed through Foundation documentation or implementation.
- Implementation must be checked against this design and the Acceptance Matrix.
- A capability is not marked implemented or accepted solely because its design is approved.
- Documentation-only changes must remain separate from code, migrations, deployment, and production database operations.
- No production migration, seed mutation, RLS change, destructive SQL, or deployment is authorized by this document.
- Any future implementation PR must include appropriate tests and be reviewed before merge.

## 15. Approval history

- **v1.0 — 2026-12-18:** Consolidated logical design for Foundation Parts 00–07, based on the project-owner-approved decisions recorded during the design sessions. This document is proposed for repository review through a documentation-only pull request.
