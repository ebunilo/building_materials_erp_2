# API_SPECIFICATION.md
# Iron & Building Materials ERP — API Specification

**Version:** 1.0  
**Status:** Approved API Baseline  
**Backend:** FastAPI  
**Style:** REST  
**Base Path:** `/api/v1`

---

# 1. Purpose

This document defines the API conventions and core endpoint contracts for the ERP.

The generated FastAPI OpenAPI document remains the executable API reference, but this file defines the business-level contract that implementation agents must follow.

The agent may refine DTO shapes and internal implementation details where this document is silent, provided that:
- the PRD is satisfied;
- the ERD is respected;
- state machines are respected;
- accounting and inventory rules are not violated;
- breaking changes are documented.

---

# 2. Global API Rules

All APIs must use:

```text
/api/v1
```

All protected endpoints require authentication.

All authorization is enforced server-side.

Use UUIDs as resource identifiers.

Use ISO-8601 timestamps.

Use Decimal-safe serialization for money and quantities.

Use consistent pagination, filtering, sorting, and error handling.

---

# 3. Standard Response Shape

Successful single-resource response:

```json
{
  "data": {}
}
```

Successful collection response:

```json
{
  "data": [],
  "meta": {
    "page": 1,
    "page_size": 25,
    "total": 100
  }
}
```

---

# 4. Standard Error Shape

```json
{
  "code": "INSUFFICIENT_STOCK",
  "message": "Requested quantity exceeds available stock.",
  "details": {},
  "request_id": "uuid-or-string"
}
```

Recommended error codes:

```text
VALIDATION_ERROR
AUTHENTICATION_REQUIRED
INVALID_CREDENTIALS
INSUFFICIENT_PERMISSION
RESOURCE_NOT_FOUND
RESOURCE_CONFLICT
INVALID_STATE_TRANSITION
TRANSITION_GUARD_FAILED
INSUFFICIENT_STOCK
PAYMENT_REQUIRED
APPROVAL_REQUIRED
ACCOUNTING_PERIOD_CLOSED
DUPLICATE_REQUEST
ALREADY_PROCESSED
DEPENDENCY_NOT_SATISFIED
INTERNAL_ERROR
```

---

# 5. Request and Correlation IDs

Each request should support or generate:

```text
X-Request-ID
X-Correlation-ID
```

Return `X-Request-ID` in the response.

Correlation IDs should flow through domain events and background jobs.

---

# 6. Idempotency

Endpoints that may cause duplicate financial or inventory effects must support idempotency.

Recommended header:

```text
Idempotency-Key
```

Required for, or internally enforced on:

- payment confirmation;
- payment provider callbacks;
- invoice posting;
- store release;
- goods receipt confirmation;
- vendor bill posting;
- supplier payment;
- payroll posting;
- document number generation;
- outbox/event processing.

---

# 7. Pagination

Recommended query parameters:

```text
page
page_size
sort
order
```

Maximum page size should be configurable.

---

# 8. Filtering

Use explicit query parameters.

Examples:

```text
GET /api/v1/invoices?customer_id=...
GET /api/v1/invoices?payment_status=PARTIALLY_PAID
GET /api/v1/inventory/balances?warehouse_id=...
```

---

# 9. Authentication APIs

```text
POST /api/v1/auth/login
POST /api/v1/auth/logout
POST /api/v1/auth/refresh
POST /api/v1/auth/password/change
POST /api/v1/auth/password/reset/request
POST /api/v1/auth/password/reset/confirm
GET  /api/v1/auth/me
```

Login must:
- validate credentials;
- reject disabled/locked users;
- record failed attempts;
- return or set secure session/token credentials;
- return effective roles and permissions where appropriate.

---

# 10. User and RBAC APIs

```text
GET    /api/v1/users
POST   /api/v1/users
GET    /api/v1/users/{id}
PATCH  /api/v1/users/{id}
POST   /api/v1/users/{id}/activate
POST   /api/v1/users/{id}/deactivate

GET    /api/v1/roles
POST   /api/v1/roles
GET    /api/v1/roles/{id}
PATCH  /api/v1/roles/{id}

GET    /api/v1/permissions
POST   /api/v1/roles/{id}/permissions
POST   /api/v1/users/{id}/roles
```

Do not use generic status updates for activate/deactivate where explicit action endpoints are more appropriate.

---

# 11. Master Data APIs

```text
GET/POST /api/v1/product-categories
GET/PATCH /api/v1/product-categories/{id}

GET/POST /api/v1/products
GET/PATCH /api/v1/products/{id}

GET/POST /api/v1/products/{id}/variants

GET/POST /api/v1/uoms
GET/POST /api/v1/uom-conversions

GET/POST /api/v1/warehouses

GET/POST /api/v1/currencies
GET/POST /api/v1/exchange-rates

GET/POST /api/v1/tax-codes
```

---

# 12. Customer APIs

```text
GET    /api/v1/customers
POST   /api/v1/customers
GET    /api/v1/customers/{id}
PATCH  /api/v1/customers/{id}

GET    /api/v1/customers/{id}/ledger
GET    /api/v1/customers/{id}/statement
GET    /api/v1/customers/{id}/credit-exposure
PATCH  /api/v1/customers/{id}/credit-profile
```

---

# 13. Supplier APIs

```text
GET    /api/v1/suppliers
POST   /api/v1/suppliers
GET    /api/v1/suppliers/{id}
PATCH  /api/v1/suppliers/{id}
GET    /api/v1/suppliers/{id}/balance
GET    /api/v1/suppliers/{id}/statement
```

---

# 14. Quotation APIs

```text
GET    /api/v1/quotations
POST   /api/v1/quotations
GET    /api/v1/quotations/{id}
PATCH  /api/v1/quotations/{id}

POST   /api/v1/quotations/{id}/send
POST   /api/v1/quotations/{id}/accept
POST   /api/v1/quotations/{id}/reject
POST   /api/v1/quotations/{id}/cancel
POST   /api/v1/quotations/{id}/convert
```

Transition endpoints must follow `STATE_MACHINES.md`.

---

# 15. Invoice APIs

```text
GET    /api/v1/invoices
POST   /api/v1/invoices
GET    /api/v1/invoices/{id}
PATCH  /api/v1/invoices/{id}

POST   /api/v1/invoices/{id}/post
POST   /api/v1/invoices/{id}/reverse

GET    /api/v1/invoices/{id}/payments
GET    /api/v1/invoices/{id}/delivery-eligibility
```

Only DRAFT invoices may have commercial values edited.

---

# 16. Payment APIs

```text
GET    /api/v1/payments
POST   /api/v1/payments
GET    /api/v1/payments/{id}

POST   /api/v1/payments/{id}/confirm
POST   /api/v1/payments/{id}/allocate
POST   /api/v1/payments/{id}/reverse
POST   /api/v1/payments/{id}/refund
```

Provider callback endpoint:

```text
POST /api/v1/payment-providers/{provider}/webhook
```

Webhook processing must be:
- signature-validated where supported;
- idempotent;
- server-side verified;
- auditable.

---

# 17. Credit Release APIs

```text
GET  /api/v1/credit-release-requests
POST /api/v1/invoices/{id}/credit-release-request
GET  /api/v1/credit-release-requests/{id}
POST /api/v1/credit-release-requests/{id}/approve
POST /api/v1/credit-release-requests/{id}/reject
POST /api/v1/credit-release-requests/{id}/cancel
```

---

# 18. Delivery APIs

```text
GET  /api/v1/delivery-notes
POST /api/v1/delivery-notes
GET  /api/v1/delivery-notes/{id}

POST /api/v1/delivery-notes/{id}/release
POST /api/v1/delivery-notes/{id}/dispatch
POST /api/v1/delivery-notes/{id}/deliver
```

Store release payload must identify:
- warehouse;
- delivery-note lines;
- quantities being released.

The backend must validate available stock and authorized quantity atomically.

---

# 19. Inventory APIs

```text
GET /api/v1/inventory/balances
GET /api/v1/inventory/transactions
GET /api/v1/inventory/availability

POST /api/v1/inventory/reservations
POST /api/v1/inventory/reservations/{id}/release

GET  /api/v1/stock-transfers
POST /api/v1/stock-transfers
POST /api/v1/stock-transfers/{id}/approve
POST /api/v1/stock-transfers/{id}/issue
POST /api/v1/stock-transfers/{id}/receive

GET  /api/v1/stock-counts
POST /api/v1/stock-counts
POST /api/v1/stock-counts/{id}/complete
POST /api/v1/stock-counts/{id}/approve
POST /api/v1/stock-counts/{id}/post
```

Direct mutation of inventory balances through generic CRUD APIs is prohibited.

---

# 20. RFQ and Procurement APIs

```text
GET/POST /api/v1/rfqs
GET/PATCH /api/v1/rfqs/{id}
POST /api/v1/rfqs/{id}/send
POST /api/v1/rfqs/{id}/select
POST /api/v1/rfqs/{id}/convert

GET/POST /api/v1/purchase-orders
GET/PATCH /api/v1/purchase-orders/{id}
POST /api/v1/purchase-orders/{id}/submit-for-approval
POST /api/v1/purchase-orders/{id}/approve
POST /api/v1/purchase-orders/{id}/confirm
POST /api/v1/purchase-orders/{id}/cancel
```

---

# 21. Import APIs

```text
GET/POST /api/v1/import-shipments
GET/PATCH /api/v1/import-shipments/{id}

POST /api/v1/import-shipments/{id}/costs
POST /api/v1/import-shipments/{id}/allocate-landed-costs
```

---

# 22. Goods Receipt APIs

```text
GET  /api/v1/goods-receipts
POST /api/v1/goods-receipts
GET  /api/v1/goods-receipts/{id}

POST /api/v1/goods-receipts/{id}/confirm
POST /api/v1/goods-receipts/{id}/reverse
```

Confirmation must create inventory transactions and accounting side effects as defined by `ACCOUNTING_RULES.md`.

---

# 23. Vendor Bill APIs

```text
GET  /api/v1/vendor-bills
POST /api/v1/vendor-bills
GET  /api/v1/vendor-bills/{id}

POST /api/v1/vendor-bills/{id}/match
POST /api/v1/vendor-bills/{id}/override-match
POST /api/v1/vendor-bills/{id}/post
POST /api/v1/vendor-bills/{id}/reverse
```

---

# 24. Accounting APIs

```text
GET  /api/v1/chart-of-accounts
POST /api/v1/chart-of-accounts
PATCH /api/v1/chart-of-accounts/{id}

GET  /api/v1/journals
POST /api/v1/journals
GET  /api/v1/journals/{id}
POST /api/v1/journals/{id}/submit-for-approval
POST /api/v1/journals/{id}/post
POST /api/v1/journals/{id}/reverse

GET /api/v1/reports/trial-balance
GET /api/v1/reports/general-ledger
GET /api/v1/reports/profit-and-loss
GET /api/v1/reports/balance-sheet
GET /api/v1/reports/cash-flow
GET /api/v1/reports/ar-aging
GET /api/v1/reports/ap-aging
```

---

# 25. Banking APIs

```text
GET/POST /api/v1/bank-accounts

GET  /api/v1/bank-statements
POST /api/v1/bank-statements/import

GET  /api/v1/bank-reconciliations
POST /api/v1/bank-reconciliations
POST /api/v1/bank-reconciliations/{id}/suggest-matches
POST /api/v1/bank-reconciliations/{id}/match
POST /api/v1/bank-reconciliations/{id}/complete
```

---

# 26. Logistics and Fuel APIs

```text
GET/POST /api/v1/transport-jobs
GET /api/v1/transport-jobs/{id}
POST /api/v1/transport-jobs/{id}/assign-company-truck
POST /api/v1/transport-jobs/{id}/assign-hired-truck
POST /api/v1/transport-jobs/{id}/dispatch
POST /api/v1/transport-jobs/{id}/deliver

GET/POST /api/v1/fuel-authorizations
POST /api/v1/fuel-authorizations/{id}/authorize
POST /api/v1/fuel-authorizations/{id}/fulfil

GET/POST /api/v1/driver-advances

GET/POST /api/v1/fuel-station-statements
POST /api/v1/fuel-station-statements/{id}/reconcile
POST /api/v1/fuel-station-statements/{id}/approve-for-payment
POST /api/v1/fuel-station-statements/{id}/pay
```

---

# 27. HR and Payroll APIs

```text
GET/POST /api/v1/employees
GET/PATCH /api/v1/employees/{id}

GET/POST /api/v1/daily-workers

GET/POST /api/v1/payroll-components

GET/POST /api/v1/payroll-runs
POST /api/v1/payroll-runs/{id}/calculate
POST /api/v1/payroll-runs/{id}/submit-for-approval
POST /api/v1/payroll-runs/{id}/approve
POST /api/v1/payroll-runs/{id}/post
POST /api/v1/payroll-runs/{id}/pay

GET/POST /api/v1/loading-activities
POST /api/v1/loading-activities/{id}/verify
POST /api/v1/loading-activities/{id}/approve-payment
```

---

# 28. Assets and Maintenance APIs

```text
GET/POST /api/v1/assets
GET/PATCH /api/v1/assets/{id}

GET/POST /api/v1/truck-assets

GET/POST /api/v1/maintenance-schedules
GET/POST /api/v1/maintenance-work-orders
POST /api/v1/maintenance-work-orders/{id}/start
POST /api/v1/maintenance-work-orders/{id}/complete

GET/POST /api/v1/depreciation-runs
POST /api/v1/depreciation-runs/{id}/calculate
POST /api/v1/depreciation-runs/{id}/approve
POST /api/v1/depreciation-runs/{id}/post
```

---

# 29. Approval APIs

```text
GET/POST /api/v1/approval-rules
GET/PATCH /api/v1/approval-rules/{id}

GET /api/v1/approval-requests
GET /api/v1/approval-requests/{id}

POST /api/v1/approval-requests/{id}/approve
POST /api/v1/approval-requests/{id}/reject
POST /api/v1/approval-requests/{id}/cancel
```

Approval rules must be configurable and evaluated by the Approval Engine.

---

# 30. Files APIs

```text
POST /api/v1/files
GET  /api/v1/files/{id}
GET  /api/v1/files/{id}/download
```

Never return raw server filesystem paths.

---

# 31. Audit APIs

```text
GET /api/v1/audit-logs
GET /api/v1/audit-logs/{id}
```

Access requires privileged audit permissions.

---

# 32. API Versioning

Breaking changes require a new API version or an explicit compatibility strategy.

Do not silently change response contracts consumed by the frontend or integrations.

---

# 33. Agent Decision Authority

The implementation agent may decide:
- exact Pydantic schema organization;
- internal service class names;
- repository pattern details;
- serialization helpers;
- non-breaking endpoint refinements.

The agent may not independently change:
- business state transitions;
- accounting rules;
- inventory invariants;
- approval authorization semantics;
- payment integrity rules;
- posted-record immutability.

Material changes require documentation and human review.
