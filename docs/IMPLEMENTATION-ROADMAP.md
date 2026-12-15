# V3 Implementation Roadmap

## Step 1 — Foundation scaffold
- [x] Establish independent frontend/backend/database layout.
- [x] Add local Docker Compose orchestration.
- [x] Add environment-variable template and ignore secrets.
- [ ] Verify Docker build and service health in the user's Codespaces environment.

## Step 2 — Architecture and database baseline
- [x] Fix the custom Django user model before the first migration.
- [ ] Finalize Foundation and IAM physical schema.
- [ ] Define security and audit-event boundaries.

## Step 3 — IAM vertical slice
- [x] Add internal-only Super Admin bootstrap command scaffold.
- [ ] Username/password authentication without mandatory email.
- [ ] Four committee admin accounts and member accounts.
- [ ] Atomic member + account + membership + role provisioning.
- [ ] Session invalidation and audit events.
- [ ] Permission matrix and tests.

## Step 4 — Remaining modules
Planning & Projects → Training + Trainers → Surveys → Evaluation & Performance → integration and regression tests.
