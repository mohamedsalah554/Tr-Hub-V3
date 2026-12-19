# Foundation — Shared Application Shell
## Technical Design v1.0

**Project:** TR Hub V3  
**Module:** Foundation  
**Part:** 04 — Shared Application Shell  
**Status:** Approved — Pending Pull Request Review  
**Document Type:** Technical Design  
**Scope:** Documentation and architecture specification only

---

## 1. Purpose

This document defines the technical design of the shared application shell used across all authenticated areas of TR Hub V3.

The Shared Application Shell provides a consistent navigation and application experience across the platform, including:

- Global Header.
- Desktop and Tablet Sidebar.
- Mobile Navigation Bar.
- Page Title and Breadcrumbs.
- Notifications access.
- User Profile access.
- Responsive navigation behavior.
- Route integration.
- Accessibility and keyboard navigation.
- Shared page-level states.

The shell is owned by Foundation. Business modules must consume it rather than implementing independent global navigation systems.

## 2. Architectural Principles

1. A single shared application shell serves all authenticated modules.
2. Authentication pages are separate from the authenticated application shell.
3. React Router is the navigation authority on the frontend.
4. IAM is the sole authorization authority.
5. Frontend navigation visibility is a usability mechanism, not a security boundary.
6. Backend APIs enforce all permissions independently.
7. Foundation owns shared navigation, layout, theme integration, localization integration, and common UI states.
8. Modules own their internal navigation and domain-specific pages.
9. All shared shell components support Arabic/English, RTL/LTR, and Light/Dark themes.
10. Responsive behavior must preserve functionality without horizontal page scrolling.

## 3. Application Areas

### 3.1 Authentication / Pre-Application Area

The following pages use AuthenticationLayout and do not render the authenticated application shell:

- Login — the anonymous authentication entry point.
- Initial Committee Admin Bootstrap — a protected setup route accessible only to an already authenticated and authorized Platform Super Admin; it is not public registration.
- Forced Password Change — available only within the authenticated identity lifecycle when IAM requires the user to change the temporary password.

These pages share the no-shell layout, but they do not share the same access conditions. The bootstrap route must never be exposed as anonymous self-registration.

### 3.2 Authenticated Application Area

After successful identity verification, authenticated routes render through one ApplicationLayout.

ApplicationLayout contains:

- Global Header.
- Responsive navigation.
- Page Context Row.
- Main Content Area.

The requested route is rendered inside Main Content.

### 3.3 Route Guards

The router uses:

- AuthGuard: requires an authenticated session.
- PasswordChangeGuard: prevents access to ordinary application routes while a mandatory password change is pending.
- PermissionGuard: aligns frontend route visibility and navigation with effective IAM permissions.

Backend authorization remains mandatory regardless of frontend guards.

### 3.4 Approved Route Structure

| Route | Purpose |
|---|---|
| `/login` | Authentication |
| `/setup/committee-admin` | Initial Committee Admin bootstrap |
| `/account/change-password` | Forced password change |
| `/` | Command Center |
| `/modules` | Modules Hub |
| `/tasks` | My Tasks |
| `/admin/settings` | System Settings |
| `/admin/users` | User & Access Management |
| `/admin/audit-log` | Audit Log |
| `/admin/reference-data` | Reference Data |
| `/modules/:moduleKey/*` | Module-specific routes |
| `/more` | Mobile navigation index |

The `/more` route is a navigation utility page, not a business module.

Deep links must survive refresh and direct navigation.

After login, the application may return the user to the originally requested route only after validating the user's current access.

Unauthorized routes render the shared Access Denied state.

Unknown routes render the shared Page Not Found state.

## 4. Global Application Layout

The authenticated application layout consists of:

1. Global Header.
2. Responsive navigation area.
3. Page Context Row.
4. Main Content.

The Global Header is shared across authenticated pages.

The Page Context Row appears below the top header and contains:

- Page Title.
- Breadcrumbs.

Page title and breadcrumbs must not compete for space with the header's primary controls.

## 5. Global Header

### 5.1 Components

The Global Header contains:

- TR Hub logo and platform name.
- Sidebar toggle on Desktop and Tablet.
- Notifications control.
- Language switcher.
- Theme switcher.
- User Profile menu.

Page Title and Breadcrumbs are rendered in a separate row beneath the header.

### 5.2 Profile Menu

The Profile Menu includes:

- Account information.
- Organizational role/position.
- Account settings.
- Logout.

Account role and organizational position are descriptive information. Authorization must always be resolved through IAM.

### 5.3 Notifications

- Desktop: Notifications Panel.
- Mobile: dedicated Notifications Drawer.
- Notifications remain a header feature and must not be duplicated in the global navigation.

### 5.4 Localization and Theme Integration

The language switcher consumes the Foundation Localization and User Preferences services defined in Part 02.

The theme switcher consumes the centralized Foundation Theme Management service defined in Part 03.

No independent header-specific language or theme state is permitted.

### 5.5 Responsive Header

Desktop:
- Full header controls remain visible.
- Sidebar toggle remains available.

Tablet:
- Compact header layout.
- Primary controls remain accessible.

Mobile:
- Compact header.
- Sidebar toggle is not displayed.
- Notifications, language, theme, and profile controls remain accessible through the responsive header layout.

## 6. Desktop and Tablet Sidebar

### 6.1 Ownership

Foundation owns the global Sidebar component.

Business modules must not create independent global sidebars or replace the shared navigation.

### 6.2 Navigation Structure

The global Sidebar contains the following sections.

**Workspace**
- Command Center.
- Modules.
- My Tasks.

**Administration**
- System Settings.
- User & Access Management.
- Audit Log.
- Reference Data.

The nine business modules are not displayed as nine direct global Sidebar entries.

The Modules entry opens the independent Modules Hub.

Each module owns its internal navigation within the Main Content Area.

### 6.3 Administration Group

Administration is a collapsible navigation group.

Its expanded/collapsed state is persisted locally.

The entire group is hidden when the authenticated user has no accessible entries within it.

Each child entry is independently controlled by its effective permission.

### 6.4 Sidebar States

Supported states:

- Expanded.
- Collapsed.

Expanded:
- Icons and labels are visible.

Collapsed:
- Icons remain visible.
- Tooltips provide supplementary descriptions.
- Accessible Labels remain available to assistive technologies.

### 6.5 Responsive Behavior

**Desktop — 1024px and above**
- Sidebar is visible and expanded by default.
- User may collapse or expand it.

**Tablet — 768px to 1023px**
- Sidebar remains available.
- User may use expanded or icon-only mode.
- The default state is expanded unless a locally stored preference exists.

**Mobile — below 768px**
- No global Sidebar.
- No Mobile Sidebar Drawer.
- Navigation uses the approved Mobile Navigation Bar.

## 7. Mobile Navigation Bar

### 7.1 Structure

The Mobile Navigation Bar is fixed at the bottom of the viewport.

It contains four primary entries:

1. Command Center.
2. Modules.
3. My Tasks.
4. More.

### 7.2 More Page

The More entry opens a dedicated full navigation page.

The page provides access to Administration entries and other shared navigation destinations not included in the four primary entries. Administration entries are displayed according to effective IAM permissions. Account information, account settings, and logout remain in the Global Header Profile Menu and are not duplicated here.

The More page is not a Drawer or overlay navigation panel.

### 7.3 Mobile Behavior

- The active destination is visibly distinguished.
- Selecting a destination navigates normally through React Router.
- The bottom navigation remains available across authenticated pages.
- Navigation respects RTL/LTR.
- The navigation bar must account for device safe areas.
- Main Content must not be obscured by the fixed navigation bar.

## 8. Navigation and Active States

### 8.1 Active Navigation

The current navigation destination uses:

- Distinct background treatment.
- A clear visual indicator.
- Accessible active-state semantics.

Active indicators must not rely on color alone.

### 8.2 Parent Navigation

When a user opens a nested module route, the Modules parent entry remains highlighted.

When a child Administration route is active, its parent group remains expanded and visually identifiable.

### 8.3 Route Navigation

- Navigation must not reload the entire application.
- Browser Back and Forward must work correctly.
- Deep links must work after refresh.
- Route changes update Page Title and Breadcrumbs automatically.
- Navigation must preserve appropriate page context when returning to an existing module.
- Route state must not bypass authentication or permission checks.

## 9. Sidebar and Navigation Persistence

### 9.1 Persisted Preferences

The following UI preferences are stored locally:

- Sidebar Expanded/Collapsed.
- Administration Expanded/Collapsed.

### 9.2 Storage Scope

Preferences are:

- Stored locally on the same device/browser.
- Namespaced by stable Account ID.
- Independent for different accounts using the same device.
- Not synchronized across devices.
- Non-sensitive UI state only.

They must not be stored as authentication credentials or security tokens.

### 9.3 Identity Lifecycle

- Do not load account-specific preferences before identity verification.
- Load the matching account's preferences after successful identity verification.
- Clear active in-memory navigation state on logout or account switch.
- Preserve locally stored preferences after logout.
- Do not apply another account's preferences to the current session.

### 9.4 Default Behavior

When no local preference exists:

- Desktop: Sidebar expanded.
- Tablet: Sidebar expanded.
- Mobile: Mobile Navigation Bar displayed; More page is not automatically opened.

The Mobile Navigation Bar does not persist an open/closed state.

### 9.5 Foundation User Preferences Boundary

Sidebar preferences are separate from the centralized UserPreference record defined in Part 02.

They must not add duplicate language or theme fields to the Sidebar storage mechanism.

Language and theme remain centrally managed by Foundation.

## 10. IAM Integration

### 10.1 Authorization Authority

IAM is the only authorization authority.

The frontend may use the authenticated user's effective access summary to determine navigation visibility.

The backend must independently validate every protected request.

### 10.2 Administration Visibility

Navigation entries are controlled by their corresponding effective permissions, not by hardcoded role-name checks.

Examples:

- System Settings: appropriate Foundation settings permissions.
- User & Access Management: appropriate IAM permissions.
- Audit Log: appropriate Audit Log permissions.
- Reference Data: appropriate Foundation reference permissions.

A user must never gain access merely because a navigation entry is visible.

### 10.3 Audit Log Access Policy

The approved access policy is:

| Principal | Access |
|---|---|
| Platform Super Admin | All Audit Log capabilities, including configuration management, subject to structural restrictions |
| Committee ADMIN | Read permitted audit records/events and manage permitted audit views |
| DEPUTY_ADMIN | View limited operational audit events only |
| MEMBER | No general Audit Log access |

Additional restrictions:

- Committee ADMIN's read access maps to `auditlog.records.view`; permitted view management is limited to the scope granted by the IAM Permission Matrix. Committee ADMIN does not receive `auditlog.configuration.manage`.
- DEPUTY_ADMIN's limited operational-event access maps to `auditlog.operational_events.view` and does not include Audit Log configuration permissions.
- `auditlog.configuration.manage` is reserved to Platform Super Admin.
- Platform Super Admin retains all applicable catalog permissions subject to structural restrictions.
- Audit records are append-only.
- `auditlog.records.delete` is prohibited for every principal, including Platform Super Admin.

The frontend must distinguish Audit Log reading from Audit Log configuration management.

## 11. Breadcrumbs and Page Context

Breadcrumbs are generated from the active route configuration.

Requirements:

- Reflect the actual route hierarchy.
- Use localized labels.
- Support RTL/LTR.
- Provide navigable parent destinations where appropriate.
- Avoid exposing unauthorized destinations.
- Remain consistent across modules.

The current page title is rendered in the Page Context Row below the Global Header.

## 12. Accessibility and Keyboard Navigation

### 12.1 General Requirements

The Shell follows WCAG 2.2 AA as its accessibility design and testing target.

### 12.2 Keyboard Navigation

- Tab: move through focusable navigation elements.
- Shift + Tab: move backward.
- Enter: activate links and buttons.
- Space: activate buttons and controls where appropriate.
- Arrow keys: navigate within composite navigation controls that explicitly implement an arrow-key interaction pattern.
- Home/End: move to the first/last item within applicable composite controls.
- Escape: close open menus or popovers and return focus to their invoking control.

Ordinary navigation links retain standard browser keyboard behavior. The application must not incorrectly implement every group of links as an ARIA Menu.

### 12.3 Focus Management

- Visible focus indicators are mandatory.
- Focus order follows the logical visual order.
- Focus must remain understandable in RTL and LTR.
- After route navigation, focus moves appropriately to the new page's main heading or designated page context.
- Closing a popup returns focus to its invoking element.
- Keyboard traps are prohibited.

### 12.4 Screen Reader Support

Interactive elements must provide:

- Appropriate semantic HTML.
- Accessible names.
- Correct roles.
- `aria-current="page"` for active destinations.
- `aria-expanded` for expandable controls.
- Appropriate live announcements for relevant navigation state changes.

Decorative icons must not create redundant screen reader announcements.

Tooltips are supplementary and must never be the only accessible label.

### 12.5 Mobile Touch Accessibility

- Project design target: every mobile touch target must be at least 44 × 44 CSS pixels; aim for 48 × 48 CSS pixels where layout permits.
- This 44 × 44 target is the project's design minimum and must not be described as the normative WCAG 2.2 AA minimum. Applicable WCAG 2.2 criteria must be assessed independently.
- Active navigation must be identifiable without color alone.
- Safe areas must be respected.
- The bottom navigation must not obscure page content.

### 12.6 Accessibility Validation

Testing includes:

- Keyboard-only navigation.
- Screen reader behavior.
- Focus visibility.
- Text and UI contrast.
- Reduced Motion.
- RTL/LTR.
- Light/Dark.
- Responsive layouts.
- No keyboard traps.

Contrast targets:

- Normal text: at least 4.5:1.
- Large text: at least 3:1.
- Relevant UI boundaries and focus indicators: at least 3:1 where WCAG criteria apply.

Meeting these component-level targets does not automatically establish full-system WCAG compliance.

## 13. Shared Page States

The Shell integrates the common Foundation page states:

- Loading.
- Empty.
- Error.
- Access Denied.
- Page Not Found.
- Session Expired.

These states must be localized, theme-aware, responsive, and accessible.

Business modules consume the shared states instead of implementing incompatible global versions.

## 14. Integration with Other Foundation Parts

### Part 00 — Architecture

- The Shell follows the approved Modular Monolith architecture.
- React uses feature-based organization.
- Shared responsibilities remain Foundation-owned.
- Modules integrate through explicit contracts.

### Part 01 — System Settings

- Shared settings pages render inside ApplicationLayout.
- Configuration behavior remains owned by the centralized Configuration Service.
- The Shell does not introduce independent settings storage.

### Part 02 — Localization and User Preferences

- The Shell consumes the centralized language preference.
- Arabic and English are supported.
- RTL/LTR is applied consistently.
- Sidebar persistence remains local UI state and does not duplicate UserPreference.

### Part 03 — Theme Management

- The Shell consumes the centralized ThemeProvider.
- Light, Dark, and System modes are supported.
- Shell components use semantic design tokens.
- Modules must not introduce independent theme implementations.

### Part 07 — Accessibility and Responsive

- The Shell implements the approved responsive breakpoints.
- It follows shared accessibility standards.
- Common responsive and accessibility tests are part of Foundation validation.

### IAM

- IAM supplies effective access information.
- Navigation visibility reflects the current authorization state.
- Backend enforcement remains authoritative.
- Audit Log visibility follows the approved access policy in Section 10.

## 15. Target Frontend Organization

The following is a logical target structure, not an immediate file-movement instruction.

```text
frontend/src/
├── app/
│   ├── router/
│   │   ├── index.tsx
│   │   ├── routes.tsx
│   │   ├── guards/
│   │   │   ├── AuthGuard.tsx
│   │   │   ├── PasswordChangeGuard.tsx
│   │   │   └── PermissionGuard.tsx
│   │   └── layouts/
│   │       ├── AuthenticationLayout.tsx
│   │       └── ApplicationLayout.tsx
│   └── providers/
├── foundation/
│   └── shell/
│       ├── components/
│       │   ├── GlobalHeader/
│       │   ├── Sidebar/
│       │   ├── MobileNavigationBar/
│       │   ├── MoreNavigationPage/
│       │   ├── PageContext/
│       │   └── Breadcrumbs/
│       ├── navigation/
│       ├── persistence/
│       ├── hooks/
│       └── index.ts
├── shared/
└── modules/
```

Actual migration from the current codebase must be incremental and separately planned.

## 16. Testing Strategy

### Unit Tests

- Sidebar state transitions.
- Administration group state.
- Navigation active-state resolution.
- Breadcrumb generation.
- Permission-based navigation visibility.
- Account-specific persistence.
- Responsive navigation selection.

### Integration Tests

- Authentication and route guards.
- Forced password change.
- Direct route access.
- Deep links and refresh.
- Login redirect behavior.
- Account switching.
- Logout and preference isolation.
- IAM navigation visibility.
- Audit Log role visibility.

### Accessibility Tests

- Keyboard navigation.
- Screen reader labels and state.
- Focus management.
- Touch target dimensions.
- Contrast.
- Reduced Motion.

### Responsive and Visual Tests

Test combinations:

- Desktop, Tablet, Mobile.
- Arabic RTL and English LTR.
- Light and Dark themes.
- Expanded and Collapsed Sidebar.
- Authenticated and unauthorized states.
- Mobile Navigation Bar and More page.

### Security Tests

- Hidden navigation must not be treated as authorization.
- Direct API requests must enforce permissions.
- Direct URLs must be protected.
- Account switching must not expose another account's local preferences.
- Audit Log access must follow IAM policy.
- No audit-record deletion endpoint or UI action may be exposed.

## 17. Acceptance Criteria

Part 04 may be considered technically complete when:

1. Public and authenticated layouts are separated.
2. All authenticated pages use one shared ApplicationLayout.
3. React Router is used for route-based navigation.
4. Global Header behavior is consistent across authenticated pages.
5. Desktop and Tablet Sidebar behavior matches the approved design.
6. Mobile uses the fixed four-entry Navigation Bar and a dedicated More page.
7. No Mobile Sidebar Drawer exists.
8. Sidebar and Administration preferences are account-specific and locally persisted.
9. Language and theme remain owned by their centralized Foundation services.
10. Navigation visibility follows effective IAM permissions.
11. Audit Log visibility follows the approved role policy.
12. Deep links, browser navigation, and page context work correctly.
13. Accessibility and responsive acceptance tests pass.
14. Shared page states are consumed consistently.
15. The implementation does not create duplicate module-level global navigation.

## 18. Implementation Boundaries

This document defines the technical design only.

It does not authorize:

- Frontend implementation.
- Backend implementation.
- New dependencies or package installation.
- Database schema changes.
- Database migrations.
- RLS or permission-policy changes.
- Seed data changes.
- Production deployment.
- Direct modifications to `main`.

Any implementation must follow a separately reviewed and approved execution plan.

## 19. Document Approval

**Status:** Approved by project owner for documentation PR review.

This approval authorizes the document to be submitted through a dedicated documentation branch and Pull Request.

It does not authorize merging the Pull Request or implementing the described architecture.
