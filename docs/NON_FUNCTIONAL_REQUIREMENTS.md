# NON_FUNCTIONAL_REQUIREMENTS.md
# Iron & Building Materials ERP — Non-Functional Requirements

**Version:** 1.0  
**Status:** Approved NFR Baseline  
**Deployment:** Private Cloud Server  
**Architecture:** Modular Monolith

---

# 1. Purpose

This document defines the quality, security, performance, reliability, operational, and maintainability requirements for the ERP.

Where an exact business target is not yet known, the values in this document act as initial engineering targets and should remain configurable or revisable.

---

# 2. Availability

Initial production target:

```text
99.5% monthly availability
```

Mature target:

```text
99.9%
```

Planned maintenance windows may be excluded if agreed.

---

# 3. Performance

Initial targets under normal load:

```text
Standard API p95 response time: <= 500 ms
Complex transactional API p95: <= 1.5 seconds
Dashboard initial load: <= 3 seconds
Common search result: <= 2 seconds
```

Long-running reports may execute asynchronously.

---

# 4. Capacity

Initial design target:

```text
100 concurrent authenticated users
```

The architecture should support future horizontal scaling of stateless application components.

No business logic should assume a single application process.

---

# 5. Database Performance

Requirements:

- indexes on major lookup paths;
- no unbounded table scans for common operations;
- pagination for large lists;
- transaction duration kept short;
- long reports should not unnecessarily block transactional workloads.

Slow queries should be observable.

---

# 6. Scalability

Initial deployment may use one private-cloud server.

The system must permit later separation of:

```text
Application
PostgreSQL
Redis
Monitoring
File Storage
```

without redesigning business modules.

---

# 7. Reliability

Critical operations must be atomic or use an approved consistency mechanism.

Examples:

```text
Invoice posting
Payment confirmation
Store release
Goods receipt
Vendor bill posting
Payroll posting
```

Partial success that leaves inconsistent financial or stock state is prohibited.

---

# 8. Data Integrity

Mandatory:

```text
Foreign keys
Unique constraints
Check constraints
Transactional operations
Idempotency
Concurrency control
Auditability
```

Core invariants are defined in the accounting and inventory documents.

---

# 9. Recovery Objectives

Initial targets:

```text
RPO: <= 24 hours
RTO: <= 4 hours
```

Recommended mature targets:

```text
RPO: 15–60 minutes
RTO: 1–2 hours
```

The business may revise these.

---

# 10. Backups

PostgreSQL:

```text
Nightly full backup
WAL archiving where practical
```

File storage:

```text
Daily incremental
Weekly full
```

Backups must exist outside the primary application server.

Backup restoration must be tested periodically.

---

# 11. Security

Required controls:

- HTTPS;
- secure authentication;
- Argon2id password hashing;
- RBAC;
- server-side authorization;
- least privilege;
- secure secret handling;
- input validation;
- SQL injection protection;
- XSS protection;
- CSRF protection where applicable;
- rate limiting;
- security headers;
- audit logs;
- dependency scanning;
- secret scanning.

---

# 12. Authentication Security

Requirements:

- configurable password policy;
- failed-login tracking;
- account lockout or throttling;
- session/token invalidation;
- secure reset tokens;
- expiring reset tokens;
- secure cookie flags where cookies are used.

MFA should remain future-compatible.

---

# 13. Authorization

All protected operations require server-side permission checks.

The frontend may hide unauthorized functionality, but frontend checks are not authoritative.

High-risk permissions include:

```text
accounting.journal.post
inventory.delivery.release
credit.release.approve
procurement.po.approve
payroll.approve
asset.dispose
```

---

# 14. Secrets

Production secrets must not be stored in Git.

Initial private-cloud storage may use protected environment files with strict host permissions.

The architecture must allow future migration to a secrets manager.

---

# 15. Auditability

Critical business activity must record:

```text
actor
action
entity
old value where applicable
new value where applicable
timestamp
request ID
correlation ID
```

Audit data should be append-only for normal users.

---

# 16. Logging

Use structured JSON logs.

Required common fields:

```text
timestamp
level
service
module
request_id
correlation_id
user_id
event
entity_type
entity_id
```

Do not log secrets or authentication credentials.

---

# 17. Observability

Use:

```text
Prometheus
Grafana
Alertmanager
```

Monitor:

- availability;
- API latency;
- HTTP errors;
- PostgreSQL;
- Redis;
- Celery queues;
- disk;
- CPU;
- memory;
- payment failures;
- accounting posting failures;
- inventory release failures.

---

# 18. Alerting

Critical alerts:

```text
Application unavailable
PostgreSQL unavailable
Redis unavailable
Disk > 80%
Storage critically low
High 5xx rate
Sustained high latency
Payment callback failure spike
Accounting posting failure
Celery queue backlog
Backup failure
```

---

# 19. Maintainability

Requirements:

- modular domain boundaries;
- typed interfaces;
- clear naming;
- automated tests;
- migration discipline;
- API documentation;
- ADRs for major decisions;
- small reviewable PRs.

---

# 20. Testability

The system must support isolated automated testing.

Required test layers:

```text
Unit
Integration
API
End-to-End
Security
```

Critical financial and inventory workflows require integration and end-to-end coverage.

---

# 21. Code Quality

Recommended quality gates:

Frontend:

```text
ESLint
TypeScript
Vitest/Jest
Playwright
```

Backend:

```text
Ruff
Black
mypy
pytest
pytest-cov
```

Security:

```text
Trivy
Bandit
pip-audit
npm audit
Gitleaks
```

---

# 22. Test Coverage Targets

Recommended:

```text
Domain/business logic >= 90%
Application services >= 85%
Overall backend >= 80%
```

Coverage targets do not replace behavior testing.

---

# 23. CI Requirements

Every PR must run automated CI.

Minimum:

```text
Lint
Type Check
Unit Tests
Integration Tests
Security Scans
Build
Migration Validation
```

Failed mandatory checks block PR readiness.

---

# 24. Deployment

Deployment must:
- use versioned immutable container tags;
- run validated migrations;
- perform readiness checks;
- support rollback to prior application image;
- avoid deploying feature branches directly to production.

---

# 25. Zero-Downtime Considerations

The initial single-host deployment may have short controlled maintenance during migrations.

However, migrations should follow expand/contract principles where practical so future zero-downtime deployment is possible.

---

# 26. File Storage Reliability

Files on private storage must:
- use persistent host storage;
- be included in backup;
- have checksums;
- enforce authorization;
- avoid raw path exposure.

The storage abstraction must permit future S3-compatible migration.

---

# 27. Accessibility

Frontend should support:

- keyboard navigation;
- semantic form labels;
- accessible validation messages;
- sufficient contrast;
- clear focus states.

Target WCAG 2.1 AA where practical.

---

# 28. Browser Support

Support current stable versions of major modern browsers:

```text
Chrome
Edge
Firefox
Safari
```

No requirement for obsolete browser support unless later specified.

---

# 29. Responsive Design

The main ERP should prioritize desktop and tablet workflows.

Critical read-only and approval workflows should remain usable on mobile.

---

# 30. Localization

Initial language:

```text
English
```

The architecture should avoid hard-coding user-facing strings in a way that prevents future localization.

---

# 31. Time Zone

Store timestamps in UTC.

Display using configured organization timezone.

The application should not hard-code a single timezone in domain logic.

---

# 32. Data Retention

Financial, accounting, inventory, payment, and audit records must not be physically deleted through normal application workflows.

Retention periods should be configurable according to legal/business policy.

---

# 33. Privacy

Access to personal employee/customer data must follow least privilege.

Sensitive bank and personal fields should be protected and not exposed unnecessarily.

---

# 34. Error Handling

User-facing errors should be understandable and not expose stack traces.

All server errors should include request IDs for support traceability.

---

# 35. Idempotency

Mandatory for operations vulnerable to retry duplication.

Examples:

```text
Payment callbacks
Invoice posting
Goods receipt confirmation
Store release
Vendor bill posting
Supplier payment
Payroll posting
Event consumption
```

---

# 36. Concurrency

The system must safely handle concurrent:

- stock release;
- stock reservation;
- payment callback;
- approval completion;
- document numbering.

Overselling or duplicate accounting effects are prohibited.

---

# 37. Reporting

Heavy reporting must not materially degrade transaction processing.

Use:

```text
views
materialized views
reporting projections
Redis cache
background generation
```

as appropriate.

---

# 38. Operational Health Endpoints

Required:

```text
/health/live
/health/ready
```

Readiness should reflect required dependencies such as PostgreSQL and Redis.

---

# 39. Documentation

The repository must maintain:

```text
README
AGENTS.md
PRD
SYSTEM_ARCHITECTURE
ERD_AND_DATA_MODEL
ACCOUNTING_RULES
INVENTORY_RULES
STATE_MACHINES
API_SPECIFICATION
DOMAIN_EVENTS
APPROVAL_MATRIX
NON_FUNCTIONAL_REQUIREMENTS
ADRs
```

Implementation changes affecting these contracts must update documentation.

---

# 40. Agent Decision Authority

The agent may make reasonable implementation decisions where the specification is silent, particularly for:
- library organization;
- helper abstractions;
- internal class names;
- UI component structure;
- performance optimizations;
- test utility design.

The agent should record significant decisions in an ADR.

The agent must not independently relax:
- financial integrity;
- inventory integrity;
- payment idempotency;
- authorization;
- approval requirements;
- audit requirements;
- posted-record immutability.

When a requirement is genuinely unnecessary for the implemented feature and omitting it creates no business, security, accounting, inventory, or compliance risk, the agent may omit it and document the reasoning in the PR.

---

# 41. Final Principle

The system should be:

```text
Correct before clever
Secure by default
Auditable by design
Tested before merge
Recoverable in production
Maintainable over time
```

These NFRs are the default engineering baseline unless explicitly superseded by an approved business or architecture decision.
