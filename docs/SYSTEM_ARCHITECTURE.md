# SYSTEM_ARCHITECTURE.md
# Iron & Building Materials ERP — System Architecture Specification

**Document Version:** 1.0  
**Status:** Approved Architecture Baseline  
**Architecture Style:** Modular Monolith  
**Deployment Model:** Private Cloud Server  
**Primary Consumers:** AI Coding Agents, Software Engineers, DevOps Engineers, QA Engineers, Product Team  

---

# 1. Purpose

This document defines the approved system architecture for the Iron & Building Materials ERP.

The platform shall be implemented as a **modular monolith** with clearly separated business domains, shared infrastructure services, strong transactional consistency, and explicit module boundaries.

The architecture is designed to support:

- Sales and quotations
- Invoicing and payments
- Customer accounts and credit
- Delivery and store release
- Inventory and warehouses
- Procurement and imports
- Supplier management
- Accounting and banking
- Bank reconciliation
- Transportation and logistics
- Fuel management
- Human resources
- Payroll
- Daily-pay workers
- Assets
- Maintenance
- Approval workflows
- Audit
- Reporting

The architecture must prioritize:

```text
Correctness
Transactional consistency
Financial integrity
Inventory integrity
Security
Auditability
Maintainability
Operational simplicity
```

---

# 2. Approved Technology Stack

## Frontend

```text
Next.js
TypeScript
```

Recommended supporting libraries:

```text
React
TanStack Query
Zod
React Hook Form
Tailwind CSS
```

## Backend

```text
FastAPI
Python 3.12+
```

Recommended supporting libraries:

```text
Pydantic
SQLAlchemy 2.x
Alembic
psycopg
Redis client
Celery or Dramatiq
```

The backend shall expose REST APIs under a versioned API namespace:

```text
/api/v1/
```

## Database

```text
PostgreSQL 16+
```

PostgreSQL is the authoritative system of record for all transactional, financial, operational, identity, approval, and audit data.

## Cache

```text
Redis
```

Redis shall be used for:

- Application caching
- Session support where required
- Rate-limit counters
- Short-lived lookup caches
- Distributed locks where appropriate
- Background task state
- Temporary workflow state

Redis must never become the authoritative store for financial or inventory records.

## Message Broker

```text
Redis
```

Redis shall serve as the initial broker for asynchronous background tasks and domain-event processing.

Recommended worker framework:

```text
Celery
```

Celery is recommended because the ERP requires retries, scheduled tasks, queue routing, and operational visibility.

Recommended pattern:

```text
FastAPI
   ↓
Redis Broker
   ↓
Celery Worker
```

Use Celery Beat for scheduled jobs.

## Object Storage

Object storage shall initially reside on the same private cloud server that hosts the application.

Recommended root path:

```text
/srv/erp/storage/
```

Recommended logical structure:

```text
/srv/erp/storage/
├── customers/
├── suppliers/
├── quotations/
├── invoices/
├── purchase-orders/
├── vendor-bills/
├── bank-statements/
├── imports/
├── employees/
├── assets/
└── audit-exports/
```

Application code must access files only through a dedicated storage abstraction.

Raw filesystem paths must never be exposed to end users.

The design must allow future migration to S3-compatible storage without changing business modules.

## Authentication Provider

```text
In-app authentication
```

Recommended security model:

```text
Username or Email
+ Password
+ Secure password hashing
+ Short-lived access token
+ Refresh token or secure session
```

Preferred password hashing:

```text
Argon2id
```

Authentication must support:

- Login
- Logout
- Password change
- Password reset
- Account activation/deactivation
- Failed login tracking
- Session/token invalidation
- Role-based authorization

The design should permit MFA to be added later.

## Deployment Platform

```text
Private Cloud Server
```

The initial release may run on one private cloud server, but all application services must be containerized so they can later be distributed across multiple hosts.

## CI/CD Platform

```text
GitHub Actions
```

GitHub Actions shall be used for:

- Linting
- Type checking
- Unit tests
- Integration tests
- Security scans
- Build validation
- Container image builds
- Deployment automation

## Observability

```text
Prometheus
Grafana
```

Recommended supporting components:

```text
Prometheus FastAPI instrumentation
Node Exporter
PostgreSQL Exporter
Redis Exporter
Alertmanager
```

Application logs should use structured JSON logging.

---

# 3. Architecture Style

The system shall use a **Modular Monolith** architecture.

The application is deployed as one logical backend while maintaining strong internal module boundaries.

High-level architecture:

```text
Users
   ↓
Nginx
   ↓
Next.js Frontend
   ↓
FastAPI Backend
   ↓
Application Modules
   ├── Identity
   ├── Administration
   ├── Customers
   ├── Suppliers
   ├── Products
   ├── Sales
   ├── Payments
   ├── Delivery
   ├── Inventory
   ├── Procurement
   ├── Imports
   ├── Accounting
   ├── Banking
   ├── Logistics
   ├── Fleet
   ├── Fuel
   ├── HR
   ├── Payroll
   ├── Assets
   ├── Maintenance
   ├── Approvals
   ├── Notifications
   ├── Audit
   └── Reporting
   ↓
PostgreSQL
Redis
Filesystem Object Storage
```

---

# 4. Why Modular Monolith

The ERP contains many operations requiring strong consistency.

Examples:

```text
Invoice Posting
→ Accounts Receivable
→ General Ledger
```

```text
Store Release
→ Inventory Transaction
→ Stock Balance
→ Delivery Status
```

```text
Customer Payment
→ Payment Allocation
→ Invoice Balance
→ Customer Account
→ General Ledger
→ Delivery Eligibility
```

These are safer to implement within a shared application and database.

The codebase must nevertheless preserve strict module ownership so modules can later be extracted into services if needed.

---

# 5. Recommended Repository Structure

```text
erp/
├── AGENTS.md
├── README.md
├── docs/
│   ├── PRD.md
│   ├── SYSTEM_ARCHITECTURE.md
│   ├── ERD_AND_DATA_MODEL.md
│   ├── API_SPECIFICATION.md
│   ├── DOMAIN_EVENTS.md
│   ├── ACCOUNTING_RULES.md
│   ├── INVENTORY_RULES.md
│   ├── APPROVAL_MATRIX.md
│   ├── STATE_MACHINES.md
│   ├── NON_FUNCTIONAL_REQUIREMENTS.md
│   └── adr/
│
├── frontend/
│   ├── app/
│   ├── components/
│   ├── features/
│   ├── services/
│   ├── hooks/
│   ├── lib/
│   └── tests/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/
│   │   ├── modules/
│   │   └── shared/
│   ├── migrations/
│   └── tests/
│
├── infra/
│   ├── docker/
│   ├── nginx/
│   ├── prometheus/
│   ├── grafana/
│   └── scripts/
│
├── .github/
│   └── workflows/
│
└── docker-compose.yml
```

---

# 6. Backend Module Structure

Recommended module pattern:

```text
backend/app/modules/inventory/
├── models/
├── schemas/
├── repositories/
├── services/
├── routes/
├── events/
└── tests/
```

All modules should follow the same internal structure unless an ADR approves an exception.

---

# 7. Module Ownership Rules

Each module owns its own business logic.

The Inventory module owns:

- Stock movements
- Reservations
- Warehouse balances
- Transfers
- Adjustments

The Accounting module owns:

- Chart of Accounts
- Journal entries
- General Ledger
- Accounts Receivable
- Accounts Payable

The Sales module must not directly update inventory tables.

The Payments module must not directly manipulate General Ledger tables.

Cross-module interaction must use:

```text
Application service interfaces
or
Domain events
```

---

# 8. Frontend Architecture

The frontend shall use:

```text
Next.js
TypeScript
```

Recommended supporting libraries:

```text
TanStack Query
Zod
React Hook Form
Tailwind CSS
```

Feature-oriented frontend structure:

```text
frontend/features/
├── quotations/
├── invoices/
├── payments/
├── inventory/
├── procurement/
├── accounting/
├── logistics/
├── hr/
└── assets/
```

The frontend is never authoritative for:

- Permissions
- Accounting calculations
- Stock balances
- Payment status
- Credit approval

All authoritative validation must occur in the backend.

---

# 9. API Architecture

FastAPI shall expose versioned REST APIs.

Examples:

```text
/api/v1/auth
/api/v1/users
/api/v1/customers
/api/v1/products
/api/v1/quotations
/api/v1/invoices
/api/v1/payments
/api/v1/delivery-notes
/api/v1/inventory
/api/v1/purchase-orders
/api/v1/accounting
```

Requirements:

- Authentication
- Server-side authorization
- Input validation
- Pagination
- Filtering
- Sorting
- Request IDs
- Correlation IDs
- Idempotency where required
- Consistent error handling

Standard error shape:

```json
{
  "code": "INSUFFICIENT_STOCK",
  "message": "Requested quantity exceeds available stock.",
  "details": {},
  "request_id": "..."
}
```

---

# 10. Database Architecture

Use one PostgreSQL database as the authoritative transactional store.

Logical domain separation may use:

```text
public
identity
crm
sales
inventory
procurement
accounting
logistics
hr
assets
audit
```

Whether PostgreSQL schemas are used must be finalized in an ADR.

All module-owned tables must have explicit ownership.

---

# 11. Database Transactions

Critical cross-module synchronous operations must execute atomically.

Example:

```text
Post Invoice
→ Create Receivable
→ Create General Ledger Journal
```

must fully succeed or fully fail.

Likewise:

```text
Store Release
→ Create Inventory Movement
→ Reduce Stock
→ Update Delivery Status
```

must not partially succeed.

Use PostgreSQL transactions through SQLAlchemy transaction scopes.

---

# 12. Database Migrations

Use:

```text
Alembic
```

Rules:

- All schema changes use migrations.
- No manual production schema changes.
- Migrations are tested.
- Destructive migrations require explicit review.
- Rollback guidance is documented.
- Existing data must be preserved.

---

# 13. Redis Architecture

Redis has two logical purposes.

## Cache

Used for:

- Frequently accessed reference data
- Permission lookups
- Dashboard cache
- Rate-limit counters
- Distributed locks

## Broker

Used for:

- Background jobs
- Notifications
- Report generation
- Scheduled tasks
- Non-blocking event processing

Use separate Redis logical databases or namespaces.

Recommended:

```text
Redis DB 0: Cache
Redis DB 1: Celery Broker
Redis DB 2: Celery Results
```

A future production scale-out may use separate Redis instances.

---

# 14. Background Workers

Recommended:

```text
Celery Worker
Celery Beat
Redis Broker
```

Background jobs include:

- Email notifications
- Report generation
- Bank statement processing
- Maintenance alerts
- Aging calculations
- Scheduled reconciliation checks
- Retry of failed non-critical tasks

Suggested queues:

```text
default
notifications
accounting
reports
maintenance
```

Critical financial state changes must not be moved asynchronously unless a reliable consistency mechanism is implemented.

---

# 15. Domain Events

The modular monolith shall support internal domain events.

Core examples:

```text
InvoicePosted
PaymentReceived
InvoiceFullyPaid
InvoicePartiallyPaid
CreditReleaseRequested
CreditReleaseApproved
DeliveryNoteCreated
GoodsReleased
GoodsReceived
PurchaseOrderApproved
VendorBillPosted
SupplierPaymentRegistered
PayrollPosted
```

Each event should contain:

```text
event_id
event_type
event_version
occurred_at
correlation_id
aggregate_id
payload
```

Consumers must be idempotent.

---

# 16. Transactional Outbox

For critical events, implement the **Transactional Outbox Pattern**.

Example:

```text
Database Transaction
├── Business Record
└── Outbox Event
```

After commit:

```text
Outbox Processor
→ Redis Broker
→ Event Consumer
```

Use this pattern for:

- Payment events
- Accounting events
- Inventory events
- Delivery events
- Procurement events

This prevents committed business transactions from losing required downstream events.

---

# 17. Authentication Architecture

Authentication is handled inside FastAPI.

Recommended workflow:

```text
User Login
   ↓
Credential Validation
   ↓
Argon2id Password Verification
   ↓
Access Token
   ↓
Refresh Token / Secure Session
```

Recommended approach:

- Short-lived access tokens
- Refresh token rotation
- Secure HttpOnly cookies where practical
- CSRF protection if cookie-based authentication is used

The final session/token strategy must be documented in an ADR.

---

# 18. Authorization

Use RBAC.

```text
User
→ Role
→ Permission
```

Permissions should follow a consistent format.

Example:

```text
inventory.delivery.release
accounting.journal.post
sales.invoice.create
```

Backend enforcement is mandatory.

UI permission filtering is supplementary only.

---

# 19. File Storage Architecture

Root:

```text
/srv/erp/storage
```

The storage service must:

- Generate internal file IDs.
- Store metadata in PostgreSQL.
- Prevent directory traversal.
- Validate file types.
- Enforce file-size limits.
- Enforce access control.
- Stream files through controlled endpoints or secure proxy paths.

Recommended metadata:

```text
file_id
original_filename
stored_filename
content_type
size
checksum
storage_path
entity_type
entity_id
uploaded_by
created_at
```

---

# 20. Reverse Proxy

Use:

```text
Nginx
```

Responsibilities:

- TLS termination
- Reverse proxying
- Security headers
- Request size limits
- Static asset delivery
- Optional rate limiting

Routing:

```text
Client
  ↓
Nginx
  ├── /      → Next.js
  ├── /api   → FastAPI
  └── /metrics → Restricted monitoring access
```

---

# 21. TLS

Production traffic must use HTTPS.

Use:

```text
Let's Encrypt
```

where a public domain is available.

Otherwise use an internal CA.

HTTP should redirect to HTTPS.

---

# 22. Containerization

Use:

```text
Docker
Docker Compose
```

Recommended containers:

```text
nginx
frontend
backend
worker
scheduler
postgres
redis
prometheus
grafana
postgres-exporter
redis-exporter
node-exporter
alertmanager
```

Persistent host volumes are required for:

- PostgreSQL
- File storage
- Grafana
- Prometheus where retention is needed

---

# 23. Initial Production Topology

```text
Private Cloud Server
│
├── Nginx
├── Next.js
├── FastAPI
├── Celery Worker
├── Celery Beat
├── PostgreSQL
├── Redis
├── Filesystem Storage
├── Prometheus
├── Grafana
├── Alertmanager
└── Exporters
```

This is acceptable for initial production.

The deployment must remain portable to a future multi-host topology.

---

# 24. Recommended Server Layout

```text
/srv/erp/
├── app/
├── storage/
├── backups/
├── postgres/
├── redis/
├── prometheus/
├── grafana/
└── logs/
```

Host permissions must restrict unauthorized access.

---

# 25. CI/CD Architecture

GitHub Actions workflow:

```text
Feature Branch
      ↓
Pull Request
      ↓
CI
      ├── Lint
      ├── Type Check
      ├── Unit Tests
      ├── Integration Tests
      ├── Security Scan
      └── Build
      ↓
Human Review
      ↓
Merge to main
      ↓
Deployment Workflow
      ↓
Private Cloud Server
```

Direct production deployment from feature branches is prohibited.

---

# 26. CI Jobs

Frontend:

```text
ESLint
TypeScript type check
Vitest or Jest
Playwright
Next.js build
```

Backend:

```text
Ruff
Black check
mypy
pytest
pytest-cov
Alembic migration validation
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

# 27. Deployment Pipeline

After merge to `main`:

```text
GitHub Actions
      ↓
Build versioned container images
      ↓
Deploy through SSH or self-hosted runner
      ↓
Run database migrations
      ↓
Start/restart containers
      ↓
Run readiness checks
```

Use immutable version tags.

Example:

```text
erp-backend:<git-sha>
erp-frontend:<git-sha>
```

Do not rely only on:

```text
latest
```

---

# 28. Deployment Rollback

Application rollback:

```text
Redeploy previous image tag
```

Database rollback:

- Prefer forward-fix migrations.
- Risky/destructive migrations require backup and explicit release planning.

---

# 29. Observability

Prometheus shall scrape:

- FastAPI
- Node Exporter
- PostgreSQL Exporter
- Redis Exporter
- Celery metrics where available

Grafana shall visualize:

Application:

```text
request_count
request_latency
error_rate
active_users
```

Business:

```text
payments_processed
payment_failures
invoice_posting_failures
inventory_release_failures
accounting_posting_failures
```

Infrastructure:

```text
cpu_usage
memory_usage
disk_usage
disk_io
network
```

PostgreSQL:

```text
connections
locks
transaction_rate
database_size
slow-query indicators
```

Redis:

```text
memory
connections
commands
queue_depth
```

---

# 30. Alerting

Use:

```text
Alertmanager
```

Recommended alerts:

- Application down
- HTTP 5xx spike
- High request latency
- PostgreSQL unavailable
- Redis unavailable
- Disk usage > 80%
- File storage capacity low
- Database storage low
- Celery queue backlog
- Payment callback failures
- Accounting posting failures

---

# 31. Logging

Use structured JSON logs.

Recommended fields:

```text
timestamp
level
service
request_id
correlation_id
user_id
module
event
entity_type
entity_id
```

Never log:

- Passwords
- Access tokens
- Refresh tokens
- Secret keys
- Sensitive payment credentials

A centralized log stack such as Loki can be added later.

---

# 32. Health Checks

Expose:

```text
GET /health/live
GET /health/ready
```

Readiness should verify required dependencies such as:

```text
PostgreSQL
Redis
```

---

# 33. Backup Strategy

## PostgreSQL

Recommended:

```text
Nightly full backup
+
WAL archiving where practical
```

Backups must be copied to a physically separate server or remote backup location.

Backups stored only on the application server are insufficient.

## File Storage

Back up:

```text
/srv/erp/storage
```

Recommended:

```text
Daily incremental
Weekly full
```

## Configuration

Back up:

- Deployment configuration
- Prometheus configuration
- Grafana dashboards
- Non-secret environment templates

Secrets must remain protected.

---

# 34. Disaster Recovery

Initial targets:

```text
RPO: 24 hours maximum
RTO: 4 hours maximum
```

Recommended future targets for mature production:

```text
RPO: 15–60 minutes
RTO: 1–2 hours
```

Final values must be approved in the Non-Functional Requirements document.

---

# 35. Security Architecture

Mandatory controls:

- HTTPS
- Argon2id password hashing
- Server-side authorization
- Secure secrets handling
- Least-privilege database access
- Input validation
- SQL injection protection
- CSRF protection where applicable
- XSS protection
- Secure HTTP headers
- Rate limiting
- Audit logging
- File upload validation
- Dependency scanning
- Secret scanning

---

# 36. Secrets Management

For the initial private-cloud deployment, protected environment files may be used.

Example:

```text
/srv/erp/config/.env
```

The file must have restricted host permissions.

Production secrets must never be committed to Git.

The design should permit future migration to a dedicated secrets manager.

---

# 37. Data Integrity

Enforce:

```text
Foreign keys
Unique constraints
Check constraints
Transactional updates
Idempotency
Concurrency control
```

Critical invariants:

```text
Journal Debit Total = Journal Credit Total
Released Quantity <= Authorized Quantity
Released Quantity <= Available Stock
Payment Allocation <= Available Payment Amount
```

---

# 38. Concurrency Control

Critical concurrent operations:

- Stock reservation
- Store release
- Payment callbacks
- Document numbering
- Bank statement imports
- Approval processing

Use appropriate mechanisms:

```text
Database row locking
Optimistic concurrency
Unique constraints
Idempotency keys
Atomic transactions
```

---

# 39. Accounting Architecture

Accounting is a first-class module.

Other modules interact through Accounting application services.

```text
Sales
   ↓
Accounting Posting Service
   ↓
Journal Entry
   ↓
Journal Lines
```

The Accounting module owns:

- Chart of Accounts
- General Ledger
- Journal Entries
- Accounts Receivable
- Accounts Payable
- Financial reporting

Other modules must not directly manipulate journal tables.

---

# 40. Inventory Architecture

All stock movements must be transaction-based.

Authoritative movement record:

```text
InventoryTransaction
```

Balance projection:

```text
InventoryBalance
```

Movement examples:

```text
GOODS_RECEIPT
STORE_RELEASE
TRANSFER_OUT
TRANSFER_IN
ADJUSTMENT
RETURN
DAMAGE
```

Direct stock-balance updates outside the Inventory module are prohibited.

---

# 41. Reporting Architecture

Operational reports may query transactional data where performance is acceptable.

Heavy reporting should use:

```text
Database views
Materialized views
Reporting projections
```

Reporting code must never modify transactional data.

Redis may cache dashboard results.

---

# 42. Scheduled Jobs

Celery Beat should handle:

- Overdue invoice calculations
- Receivable aging
- Payable aging
- Maintenance reminders
- Scheduled reports
- Session/token cleanup
- Retry of failed non-critical jobs
- Reconciliation health checks

---

# 43. Environments

Required environments:

```text
Local
Test
Staging
Production
```

Each must have separate:

- PostgreSQL database
- Redis instance or namespace
- Configuration
- File storage path

Production data must not be copied into development without approved anonymization.

---

# 44. Local Development

Use Docker Compose.

Minimum local services:

```text
frontend
backend
worker
postgres
redis
```

Monitoring is optional locally.

Developers should be able to start the system with documented commands.

---

# 45. Testing Architecture

Test layers:

```text
Unit Tests
Integration Tests
API Tests
End-to-End Tests
Security Tests
```

Backend:

```text
pytest
pytest-asyncio
pytest-cov
```

Frontend:

```text
Vitest or Jest
React Testing Library
Playwright
```

Critical workflows must have automated end-to-end tests.

---

# 46. Scalability Strategy

## Stage 1

```text
Single private cloud host
Single PostgreSQL
Single Redis
```

## Stage 2

```text
Application Host
Database Host
Redis Host
```

## Stage 3

```text
Multiple App Instances
Load Balancer
Dedicated Database
Dedicated Redis
Dedicated Storage
```

## Stage 4

Selected modules may be extracted into services.

Likely candidates:

- Reporting
- Notifications
- Document processing
- External payment integrations

Accounting and Inventory should remain strongly consistent unless there is a compelling reason to separate them.

---

# 47. Future Compatibility

The architecture must allow:

```text
Redis Broker → Dedicated message broker
Filesystem Storage → S3-compatible storage
Single PostgreSQL → Primary/Replica
Single Host → Multi-host deployment
In-app Authentication → External Identity Provider
Docker Compose → Container orchestration
```

These are future options, not initial requirements.

---

# 48. Required Architecture Decision Records

Create:

```text
ADR-001 Modular Monolith Architecture
ADR-002 Authentication Token and Session Strategy
ADR-003 Celery Worker Architecture
ADR-004 PostgreSQL Schema Organization
ADR-005 Inventory Concurrency Strategy
ADR-006 Accounting Posting Strategy
ADR-007 Transactional Outbox Implementation
ADR-008 Filesystem Storage Abstraction
ADR-009 GitHub Actions Deployment Strategy
ADR-010 Backup and Recovery Strategy
```

---

# 49. Architecture Guardrails

Agents and developers must not:

- Introduce another primary database without approval.
- Create new microservices without an ADR.
- Directly modify another module's owned tables from business logic.
- Store authoritative financial or inventory state in Redis.
- Store persistent files in ephemeral container storage.
- Expose raw filesystem paths.
- Bypass Accounting application services.
- Bypass Inventory application services.
- Hard-code production configuration.
- Commit secrets.
- Disable migration checks.
- Deploy feature branches directly to production.

---

# 50. Final Architecture Diagram

```text
                    ┌─────────────────────┐
                    │        Users        │
                    └──────────┬──────────┘
                               │ HTTPS
                               ▼
                    ┌─────────────────────┐
                    │        Nginx        │
                    │ Reverse Proxy / TLS │
                    └───────┬───────┬─────┘
                            │       │
                            ▼       ▼
                   ┌────────────┐  ┌────────────┐
                   │  Next.js   │  │  FastAPI   │
                   │  Frontend  │  │  Backend   │
                   └────────────┘  └─────┬──────┘
                                         │
                    ┌────────────────────┼───────────────────┐
                    │                    │                   │
                    ▼                    ▼                   ▼
             ┌────────────┐       ┌────────────┐      ┌──────────────┐
             │ PostgreSQL │       │   Redis    │      │ File Storage │
             │ Source of  │       │ Cache +    │      │ Private Host │
             │ Truth      │       │ Broker     │      │ Filesystem   │
             └────────────┘       └─────┬──────┘      └──────────────┘
                                        │
                                        ▼
                                ┌──────────────┐
                                │ Celery       │
                                │ Workers/Beat │
                                └──────────────┘

                 ┌───────────────────────────────────────┐
                 │ Prometheus + Grafana + Alertmanager  │
                 │ Exporters + Application Metrics      │
                 └───────────────────────────────────────┘
```

---

# 51. Final Architecture Principle

The approved architecture is a **containerized modular monolith** using:

```text
Next.js
FastAPI
PostgreSQL
Redis
Celery
Private filesystem storage
Nginx
Docker Compose
GitHub Actions
Prometheus
Grafana
Alertmanager
```

This architecture provides a practical balance between:

```text
Strong transactional consistency
Simple private-cloud deployment
Modular code organization
Reliable financial processing
Reliable inventory control
Future scalability
Operational maintainability
```

It is the approved baseline for implementation unless superseded by a documented Architecture Decision Record.
