# Iron & Building Materials ERP — AI Agent Implementation Guide

**Document Version:** 1.0

**Status:** Mandatory Implementation Instructions

**Applies To:** All AI coding agents, sub-agents, automated development tools, and human contributors

**Primary Planning Sources:** Product Requirements Document and Jira Implementation Backlog

---

# 1. Purpose

This document defines the mandatory engineering, workflow, testing, security, quality, and delivery rules that all AI agents must follow when implementing the Iron & Building Materials ERP.

The ERP is a business-critical transactional system covering:

- Identity and access control
- Products and master data
- Customer management
- Sales and quotations
- Invoicing
- Payments
- Credit management
- Delivery authorization
- Store release
- Inventory
- Procurement
- Imports
- Supplier management
- Accounting
- Banking
- Bank reconciliation
- Transportation
- Fleet
- Fuel management
- Human resources
- Payroll
- Daily-pay workers
- Assets
- Maintenance
- Approval workflows
- Audit
- Reporting

Because the platform manages financial transactions, inventory, payments, goods release, payroll, and company assets, correctness and auditability take priority over implementation speed.

Agents must not implement features in a way that compromises:

- Accounting integrity
- Inventory integrity
- Payment integrity
- Authorization
- Auditability
- Traceability
- Data consistency
- Security

---

# 2. Source of Truth

Agents must treat the following documents as the authoritative implementation sources:

1. Product Requirements Document
2. Jira CSV Implementation Backlog
3. This `AGENTS.md`
4. Architecture Decision Records
5. API contracts
6. Database schema documentation

Priority of interpretation:

```
AGENTS.md Engineering Rules
        ↓
Approved Architecture Decisions
        ↓
PRD Business Requirements
        ↓
Jira Stories and Acceptance Criteria
        ↓
Implementation Details
```

If requirements conflict:

1. Do not silently choose one interpretation.
2. Document the conflict.
3. Create a blocking issue or implementation note.
4. Do not merge functionality based on assumptions that affect financial, inventory, payment, or authorization behaviour.

---

# 3. Core Implementation Principle

The ERP shall be treated as an integrated transactional platform.

Do not build modules as isolated CRUD applications.

A single business transaction may affect several domains.

Example:

```
Customer Payment
      ↓
Payment Record
      ↓
Invoice Balance
      ↓
Customer Receivable
      ↓
General Ledger
      ↓
Delivery Eligibility
      ↓
Notification
      ↓
Audit Log
```

Another example:

```
Store Release
      ↓
Delivery Status
      ↓
Inventory Movement
      ↓
Stock Balance
      ↓
Sales Fulfilment
      ↓
Transport Workflow
      ↓
Audit Log
```

Agents must preserve these cross-module effects.

---

# 4. Mandatory Feature Development Workflow

Every Jira Story or independently deployable Feature must be implemented in a dedicated branch.

Agents must never implement multiple unrelated features directly on the default branch.

The default branch shall be:

```
main
```

---

# 5. Branching Strategy

Before starting a feature:

```
git checkout main
git pull origin main
```

Create a new feature branch.

Branch naming convention:

```
feature/<jira-id>-<short-description>
```

Example:

```
feature/ERP-I004-E01-S001-create-quotation
```

Bug fixes:

```
fix/<jira-id>-<short-description>
```

Example:

```
fix/ERP-I004-E03-S002-payment-callback-idempotency
```

Technical work:

```
tech/<jira-id>-<short-description>
```

Example:

```
tech/ERP-TECH-E03-T02-event-publisher
```

Hotfix:

```
hotfix/<jira-id>-<short-description>
```

Agents must not reuse a feature branch for another Jira Story after its PR is merged.

---

# 6. One Story Per Pull Request

Default rule:

```
1 Jira Story
=
1 Feature Branch
=
1 Pull Request
```

Exceptions are allowed only when:

- Two stories cannot technically be separated.
- A prerequisite refactoring must be included.
- The combined scope remains small and coherent.

When combining stories, the Pull Request must explicitly list every Jira ID.

Large stories should be decomposed rather than implemented as oversized Pull Requests.

---

# 7. Mandatory Pre-Implementation Process

Before writing code, the agent must:

1. Read the relevant PRD section.
2. Read the Jira Story.
3. Read the acceptance criteria.
4. Identify dependencies.
5. Review related domain models.
6. Review existing APIs.
7. Review database schemas.
8. Review authorization requirements.
9. Review accounting impact.
10. Review inventory impact.
11. Review audit requirements.
12. Review notification requirements.
13. Review integration requirements.

The agent should create a short implementation plan before coding.

The plan should identify:

```
Feature
Affected modules
Database changes
API changes
UI changes
Domain events
Accounting impact
Inventory impact
Security impact
Audit requirements
Tests required
Migration requirements
Rollback considerations
```

---

# 8. Dependency Enforcement

Agents must respect dependencies defined in the Jira backlog.

A Story must not assume that an unimplemented dependency exists.

Example:

```
ERP-I004-E02-S002 Post Invoice
```

depends on:

```
General Ledger
Accounts Receivable
Customer Ledger
```

If a required dependency has not been implemented:

- Do not create temporary hidden business logic that bypasses it.
- Either implement an approved interface/mock boundary or mark the Story blocked.
- Document assumptions clearly.

---

# 9. Pull Request Workflow

After completing a feature:

1. Run all required tests.
2. Run linting.
3. Run formatting checks.
4. Run static analysis.
5. Run security checks where applicable.
6. Verify database migrations.
7. Verify rollback behaviour where relevant.
8. Verify acceptance criteria.
9. Update documentation.
10. Commit changes.
11. Push the feature branch.
12. Create a Pull Request.
13. Do not merge the Pull Request.

The repository owner must perform or authorize the merge.

The AI agent must stop after creating the Pull Request unless explicitly instructed otherwise.

---

# 10. Pull Request Requirements

Every PR must include:

## Title

```
[JIRA-ID] Feature description
```

Example:

```
[ERP-I004-E01-S001] Implement customer quotation creation
```

## Description

The PR description must contain:

### Summary

What was implemented.

### Jira Reference

```
ERP-I004-E01-S001
```

### Business Requirement

A concise description of the requirement.

### Changes

List major code changes.

### Database Changes

Describe migrations or state:

```
No database changes.
```

### API Changes

List endpoints added or modified.

### UI Changes

List screens/components changed.

### Domain Events

List events published or consumed.

### Security Impact

Describe permission or authentication changes.

### Accounting Impact

Describe financial posting impact.

### Inventory Impact

Describe stock impact.

### Tests Performed

List:

- Unit tests
- Integration tests
- End-to-end tests
- Security tests
- Manual validation

### Acceptance Criteria

Copy each acceptance criterion and mark:

```
PASS
```

or:

```
FAIL
```

A PR with failed acceptance criteria must not be presented as ready to merge.

### Screenshots

Include screenshots for UI changes where applicable.

### Risks

List known risks.

### Rollback

Describe rollback strategy.

---

# 11. Pull Request Creation Rule

Agents must create the PR only after the feature passes its required tests.

The workflow is:

```
Create Branch
      ↓
Implement
      ↓
Unit Test
      ↓
Integration Test
      ↓
Acceptance Test
      ↓
Security Test
      ↓
Regression Test
      ↓
Documentation
      ↓
Push Branch
      ↓
Create Pull Request
      ↓
Human Review
      ↓
Human Merge
```

The agent must not raise a PR that is knowingly failing required tests.

---

# 12. Testing Requirements

Every Story must include tests appropriate to its scope.

Minimum test requirements:

```
Unit Tests
+
Integration Tests
+
Acceptance Criteria Validation
```

Critical workflows additionally require:

```
End-to-End Tests
Security Tests
Concurrency Tests
Idempotency Tests
```

---

# 13. Minimum Test Coverage

Recommended targets:

```
Domain/Business Logic: >= 90%
Application Services: >= 85%
Overall Backend: >= 80%
```

Critical financial and inventory calculations should have complete branch coverage where practical.

Coverage alone does not prove correctness.

Agents must test business rules explicitly.

---

# 14. Critical End-to-End Test Scenarios

The following flows must have automated end-to-end coverage.

## Sales-to-Cash

```
Customer
→ Quotation
→ Invoice
→ Payment
→ Delivery Eligibility
→ Delivery Note
→ Store Release
→ Inventory Reduction
→ Accounting Posting
```

---

## Partial Payment

```
Invoice
→ Partial Payment
→ Outstanding Receivable
→ Credit Release Approval
→ Delivery Authorization
→ Store Release
```

Verify that release cannot occur before approval.

---

## Procure-to-Pay

```
RFQ
→ PO
→ Approval
→ Goods Receipt
→ Inventory Increase
→ Vendor Bill
→ Three-Way Match
→ Supplier Payment
→ Accounting
```

---

## Online Payment

Verify:

- Valid callback
- Invalid callback
- Duplicate callback
- Delayed callback
- Concurrent callback

Payment must never be duplicated.

---

## Bank Reconciliation

Verify:

- Exact match
- Suggested match
- Manual match
- Duplicate statement import
- Bank charge
- Unmatched transaction

---

## Inventory

Verify:

- Goods receipt
- Goods release
- Partial release
- Warehouse transfer
- Stock adjustment
- Concurrent release attempt
- Insufficient stock

---

## Payroll

Verify:

- Payroll calculation
- Approval
- Posting
- Payslip
- Reversal or correction

---

# 15. Test Naming

Tests should clearly identify behaviour.

Example:

```
test_fully_paid_invoice_becomes_delivery_eligible
```

Preferred over:

```
test_invoice_1
```

---

# 16. No Feature Without Tests

A feature is incomplete if:

- Business logic has no unit test.
- Cross-module interactions have no integration test.
- Critical workflow acceptance criteria are not tested.

Agents must not defer testing to another Story unless explicitly approved.

---

# 17. Accounting Non-Negotiable Rules

The accounting system must enforce double-entry accounting.

For every journal:

```
Total Debit = Total Credit
```

Agents must never create code paths that allow unbalanced journals.

Posted financial transactions must not be physically deleted.

Corrections must use:

- Reversal
- Credit note
- Debit note
- Adjusting journal

as appropriate.

Every accounting posting must include a source transaction reference.

Example:

```
Journal Entry
Source Type: SALES_INVOICE
Source ID: INV-000123
```

Subledgers must reconcile to control accounts.

Examples:

```
Customer Receivables Total
=
Accounts Receivable GL Balance
```

```
Supplier Payables Total
=
Accounts Payable GL Balance
```

Agents must include reconciliation tests.

---

# 18. Accounting Transaction Atomicity

Operations that affect both business and accounting records must execute atomically where synchronous processing is used.

Example:

```
Post Invoice
+
Create Accounts Receivable
+
Create General Ledger Journal
```

must not result in:

```
Invoice Posted
but
Accounting Failed
```

without a defined recovery strategy.

Use database transactions, reliable event processing, or an approved consistency pattern.

---

# 19. Inventory Non-Negotiable Rules

Inventory must never be altered by directly updating a stock balance field without a corresponding inventory transaction.

Correct pattern:

```
Inventory Transaction
      ↓
Stock Balance Calculation / Projection
```

Every inventory movement must include:

- Product
- Warehouse
- Quantity
- Movement type
- Source transaction
- User/system actor
- Timestamp

Negative stock must be blocked by default.

Any exception must be explicitly configured and authorized.

---

# 20. Store Release Security

Goods must not leave the warehouse merely because an invoice exists.

The following sequence is mandatory:

```
Invoice
→ Payment Condition Satisfied
→ Approval if Required
→ Delivery Note
→ Store Release
→ Inventory Deduction
```

For partially paid invoices:

```
Partial Payment
+
Approved Credit Release
=
Delivery Eligibility
```

Without approval:

```
Delivery Blocked
```

Agents must test this rule.

---

# 21. Concurrent Inventory Protection

Agents must account for concurrent release scenarios.

Example:

```
Available Stock = 100 rods

User A attempts release = 80
User B attempts release = 50
```

The system must prevent total confirmed release of 130.

Use an appropriate concurrency mechanism, such as:

- Database locking
- Optimistic concurrency
- Serializable transaction
- Atomic stock reservation

The chosen pattern must be documented.

---

# 22. Payment Integrity

Every external payment transaction must have an idempotency strategy.

Payment identifiers should include:

- Internal payment ID
- Provider reference
- Provider transaction ID

Duplicate provider events must not create duplicate payments.

Never trust payment success based only on a browser redirect.

Payment confirmation must be verified using the provider's trusted server-side mechanism.

---

# 23. Money Representation

Do not use floating-point types for monetary calculations.

Use:

```
Decimal
```

or database-native fixed precision types.

Example:

```
DECIMAL(19, 4)
```

The exact precision should be defined in the architecture.

Currency must be explicitly stored where multi-currency transactions exist.

---

# 24. Quantity Representation

Quantities must support the configured unit of measure.

Do not assume all quantities are integers.

Examples:

```
100 Rods
25 Bags
1.5 Tons
250.75 Kilograms
```

Use suitable decimal quantity types.

---

# 

# 25. Document Numbering

All business documents must use the centralized number-sequence service.

Agents must not generate document numbers using local ad hoc logic.

Examples:

```
QUO-2026-000001
INV-2026-000001
DN-2026-000001
PO-2026-000001
GRN-2026-000001
```

Number generation must be concurrency-safe.

---

# 26. Database Migration Rules

All schema changes must use version-controlled migrations.

Agents must never manually modify production database structures.

Each migration must:

- Have a clear name.
- Be forward compatible where practical.
- Preserve existing data.
- Include rollback guidance.
- Be tested against representative data.

Destructive migrations require explicit review.

Examples of destructive changes:

- Dropping tables
- Dropping columns
- Changing data types with data loss
- Replacing enums
- Removing constraints

---

# 27. Data Deletion

Business-critical records must generally use logical deletion or status transitions.

Examples:

```
Active
Inactive
Cancelled
Voided
Reversed
Archived
```

Do not physically delete:

- Posted invoices
- Payments
- Posted journals
- Goods releases
- Stock movements
- Approved purchase orders
- Vendor bills
- Payroll runs
- Audit records

except where an approved retention policy explicitly allows it.

---

# 28. Audit Requirements

Critical operations must create audit events.

Audit data should include:

```
Actor
Action
Timestamp
Entity Type
Entity ID
Transaction Reference
Old Value
New Value
Request/Correlation ID
```

Critical audit records should be immutable to ordinary application users.

---

# 29. Authorization Rules

Authorization must be enforced server-side.

Hiding a button in the UI is not authorization.

Every protected API operation must validate:

```
Authenticated User
+
Role
+
Permission
+
Resource Scope where applicable
```

For example:

A Store Man may:

```
View Delivery Note
Release Goods
```

but may not:

```
Approve Credit
Modify Invoice Payment
Post Journal
```

---

# 30. Least Privilege

All users, services, and service accounts must receive the minimum permissions necessary.

Avoid:

```
Administrator access for all users
```

Avoid broad database privileges for application services.

---

# 31. Secrets Management

Never commit secrets to Git.

Prohibited:

- Passwords
- API keys
- Database credentials
- Payment provider secrets
- Private keys
- OAuth secrets

Use environment variables or an approved secret-management system.

Provide:

```
.env.example
```

with non-secret placeholder values.

---

# 32. Logging

All services must use structured logging.

Recommended fields:

```
timestamp
level
service
environment
request_id
correlation_id
user_id
event
entity_type
entity_id
```

Never log:

- Passwords
- Authentication tokens
- Full payment credentials
- Secret keys
- Sensitive personal data unless explicitly required and protected

---

# 33. Correlation IDs

Requests crossing multiple modules or services should maintain a correlation ID.

Example:

```
PaymentReceived
Correlation ID: 4f8...
```

This should allow tracing:

```
Payment
→ Invoice
→ Accounting
→ Delivery
→ Notification
```

---

# 34. Domain Events

Cross-module integration should use clearly defined domain events where appropriate.

Core events may include:

```
CustomerCreated

QuotationCreated
QuotationAccepted
QuotationConverted

InvoiceCreated
InvoicePosted
InvoicePartiallyPaid
InvoiceFullyPaid

PaymentReceived
PaymentAllocated

CreditReleaseRequested
CreditReleaseApproved
CreditReleaseRejected

DeliveryNoteCreated

GoodsReleased
GoodsDispatched
GoodsDelivered

StockReceived
StockTransferred
StockAdjusted

RFQCreated
PurchaseOrderCreated
PurchaseOrderApproved

GoodsReceived

VendorBillPosted
VendorBillMatched

SupplierPaymentRegistered

TransportJobCreated

FuelAuthorized
FuelDispensed
DriverAdvanceIssued

PayrollApproved
PayrollPosted

AssetCreated
MaintenanceDue
MaintenanceCompleted
```

Event contracts must be versioned.

---

# 35. Event Idempotency

Event consumers must be idempotent.

Processing the same event twice must not:

- Duplicate accounting journals.
- Duplicate payments.
- Duplicate stock movements.
- Duplicate delivery notes.
- Duplicate liabilities.

---

# 36. Event Failure Handling

Event-driven operations must have a failure strategy.

Recommended patterns include:

- Retry
- Exponential backoff
- Dead-letter queue
- Failed-event monitoring
- Manual replay

Agents must not silently discard failed business events.

---

# 37. API Design

APIs should use consistent conventions.

Requirements:

- Versioned endpoints
- Consistent error responses
- Input validation
- Pagination
- Filtering
- Sorting
- Request IDs
- Authorization
- Idempotency keys where necessary

Example:

```
/api/v1/customers
/api/v1/quotations
/api/v1/invoices
/api/v1/payments
```

---

# 38. API Error Format

Use a consistent error model.

Example:

```
{
  "code": "INSUFFICIENT_STOCK",
  "message": "Requested quantity exceeds available stock.",
  "details": {},
  "request_id": "..."
}
```

Do not expose internal stack traces to clients.

---

# 39. Validation

Validate business input at multiple layers where appropriate:

```
API Validation
+
Domain Validation
+
Database Constraints
```

Do not rely only on frontend validation.

---

# 40. UI Implementation Rules

UI screens must reflect permissions.

Actions that users cannot perform should not be presented as available.

However, server-side authorization remains mandatory.

UI forms should display:

- Validation errors
- Loading states
- Empty states
- Error states
- Success confirmation

Destructive or irreversible operations require confirmation.

---

# 41. Accessibility

UI development should follow appropriate accessibility standards.

At minimum:

- Keyboard navigation
- Form labels
- Semantic controls
- Sufficient contrast
- Accessible error messages

---

# 42. Date, Time and Time Zone

Store timestamps in UTC unless architecture explicitly specifies otherwise.

Display dates/times using the organization's configured timezone.

Audit records must have unambiguous timestamps.

---

# 43. Configuration

Business policies should be configurable where stated in the PRD.

Examples:

- Approval thresholds
- Credit limits
- Number sequences
- Units of measure
- Warehouse locations
- Payroll components
- Maintenance intervals
- Aging buckets

Do not hard-code configurable business values.

---

# 44. Feature Flags

Risky or partially released features should use feature flags where appropriate.

Examples:

- New payment provider
- New bank reconciliation algorithm
- New credit policy

Feature flags must not permanently replace proper configuration management.

---

# 45. Backward Compatibility

Agents must avoid breaking existing API consumers without versioning.

Database migrations and event schema changes must account for backward compatibility.

---

# 46. Security Testing

Security-sensitive features require tests for:

- Unauthorized access
- Privilege escalation
- IDOR/resource access
- Invalid tokens
- Disabled users
- Role restrictions
- Input injection
- Mass assignment where relevant

Financial and goods-release endpoints deserve particular scrutiny.

---

# 47. Static Analysis and Dependency Scanning

Before PR creation, agents should run:

- Linter
- Formatter
- Type checker where applicable
- Static analysis
- Dependency vulnerability scanning
- Secret scanning

Critical vulnerabilities must block PR readiness.

---

# 48. CI Requirements

Every PR should trigger automated CI.

Minimum pipeline:

```
Install Dependencies
      ↓
Lint
      ↓
Type Check
      ↓
Unit Tests
      ↓
Integration Tests
      ↓
Build
      ↓
Security Scan
```

Where infrastructure permits:

```
Temporary Test Environment
      ↓
End-to-End Tests
```

---

# 49. CI Merge Gate

A PR should not be merged unless:

```
Build = PASS
Tests = PASS
Lint = PASS
Security Checks = PASS
Required Review = APPROVED
```

Branch protection should prevent direct pushes to `main`.

---

# 50. Agent Commit Rules

Commits should be small and meaningful.

Recommended format:

```
type(scope): description
```

Examples:

```
feat(quotation): add quotation creation workflow
fix(payment): prevent duplicate callback processing
test(inventory): add concurrent release tests
docs(api): document invoice endpoints
```

Avoid vague commits such as:

```
updates
changes
fix stuff
```

---

# 51. Documentation Requirements

Every feature should update relevant documentation.

Possible documentation includes:

- API documentation
- Database schema
- Domain events
- Configuration
- Environment variables
- Operational runbooks
- User documentation

Agents must not leave documentation knowingly inconsistent with implementation.

---

# 52. Architecture Decision Records

Significant technical decisions must be captured as ADRs.

Examples:

- Monolith vs modular monolith vs microservices
- Event broker selection
- Database selection
- Stock-concurrency strategy
- Accounting posting strategy
- Multi-currency handling
- Payment provider integration strategy

Suggested location:

```
docs/adr/
```

Format:

```
ADR-001-title.md
```

---

# 53. Recommended Repository Structure

Example:

```
erp/
├── AGENTS.md
├── README.md
├── docs/
│   ├── PRD.md
│   ├── architecture/
│   ├── adr/
│   ├── api/
│   ├── database/
│   └── workflows/
├── apps/
│   ├── web/
│   └── api/
├── modules/
│   ├── identity/
│   ├── customers/
│   ├── products/
│   ├── sales/
│   ├── payments/
│   ├── delivery/
│   ├── inventory/
│   ├── procurement/
│   ├── accounting/
│   ├── banking/
│   ├── logistics/
│   ├── hr/
│   ├── payroll/
│   ├── assets/
│   ├── maintenance/
│   ├── approvals/
│   ├── audit/
│   └── reporting/
├── packages/
│   ├── shared-types/
│   ├── shared-utils/
│   └── test-fixtures/
├── migrations/
├── tests/
│   ├── integration/
│   ├── e2e/
│   └── security/
└── infra/
```

The actual structure may differ according to approved architecture.

---

# 54. Modular Boundaries

Modules should own their business logic.

Example:

```
Inventory Module
```

owns:

- Stock transactions
- Reservations
- Warehouse balances
- Transfers
- Adjustments

The Sales module must not directly alter inventory tables.

It should invoke an approved interface or publish an event.

Likewise:

The Payments module must not directly manipulate General Ledger tables except through the Accounting module's approved interface.

---

# 55. Reporting

Operational reports should read from authoritative transactional data or approved reporting projections.

Reporting code must not modify transactional data.

Heavy analytical queries should not degrade core transactional workloads.

---

# 56. Seed and Test Data

Provide realistic development fixtures.

Do not use production data.

Example fixture data should include:

- Two warehouses
- Multiple rod diameters
- Cement products
- Customers
- Suppliers
- Bank accounts
- Chart of Accounts
- Company trucks
- Hired truck examples
- Employees
- Daily workers

---

# 57. Definition of Ready

Do not begin a Story unless:

- Business objective is clear.
- Acceptance criteria exist.
- Dependencies are known.
- Required roles are known.
- Required data fields are known.
- Major architecture questions are resolved.
- Story is small enough for implementation.

If not Ready, document the missing information before implementation.

---

# 58. Definition of Done

A Story is Done only when:

- Code is implemented.
- Acceptance criteria pass.
- Unit tests pass.
- Integration tests pass.
- Required E2E tests pass.
- Security tests pass where applicable.
- Database migrations are verified.
- Documentation is updated.
- CI passes.
- Feature branch is pushed.
- Pull Request is created.
- PR is ready for human review.

The AI agent does not mark the Story complete merely because code compiles.

---

# 59. Agent Restrictions

Agents must not:

- Push directly to `main`.
- Merge their own PR unless explicitly instructed.
- Disable tests to make CI pass.
- Remove security checks without approval.
- Hard-code production credentials.
- Silently change business requirements.
- Physically delete posted accounting data.
- Create unbalanced journals.
- Bypass delivery approval rules.
- Directly modify stock without inventory transactions.
- Trust browser payment redirects as proof of payment.
- Use floating-point arithmetic for money.
- Ignore failed event processing.
- Implement undocumented breaking API changes.
- Combine unrelated Jira Stories into one large PR without justification.

---

# 60. Agent Final Output for Each Feature

When the agent finishes a Story, it must report:

```
Jira ID:
Feature:

Branch:
feature/...

Implementation Summary:

Files Changed:

Database Migrations:

API Changes:

UI Changes:

Domain Events:

Tests Added:

Test Results:

Security Checks:

Acceptance Criteria:
- AC1: PASS
- AC2: PASS

Known Limitations:

Pull Request:
<PR reference>

Status:
READY FOR HUMAN REVIEW
```

---

# 61. Final Engineering Principle

The implementation objective is not merely to satisfy individual screens or Jira Stories.

The system must maintain the following at all times:

```
Financial Integrity
Inventory Integrity
Payment Integrity
Authorization Integrity
Audit Integrity
Transactional Consistency
Traceability
```

When speed conflicts with these principles, correctness takes priority.

The AI agent should produce small, reviewable, tested Pull Requests that progressively build a reliable ERP platform.