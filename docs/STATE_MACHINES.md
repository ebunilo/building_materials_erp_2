# STATE_MACHINES.md
# Iron & Building Materials ERP — State Machine & Lifecycle Specification

**Document Version:** 1.0  
**Status:** Approved State Transition Baseline  
**Architecture:** Modular Monolith  
**Primary Consumers:** AI Coding Agents, Backend Engineers, Frontend Engineers, QA Engineers, Product Team  

---

# 1. Purpose

This document defines the authoritative lifecycle states and allowed transitions for major ERP entities.

Its objectives are to:

- Prevent inconsistent status handling across modules.
- Define valid and invalid state transitions.
- Define transition guards.
- Define required permissions.
- Define transactional side effects.
- Define domain events emitted by transitions.
- Clarify which states are stored and which should be derived.
- Provide deterministic behavior for implementation agents.

No AI agent or engineer may invent a new lifecycle transition for a governed entity without updating this document or creating an approved Architecture Decision Record.

---

# 2. General State Machine Principles

## 2.1 State Transitions Are Explicit

Status changes must happen through named application services or domain operations.

Do not update status fields directly from generic CRUD code.

Correct:

```text
invoice_service.post_invoice(invoice_id)
```

Incorrect:

```text
invoice.status = "POSTED"
```

without validation and side effects.

---

## 2.2 Transition Guards

Before a transition occurs, the application must validate all required guards.

Examples:

```text
Can Post Invoice?
- Invoice is DRAFT
- Customer is active
- Invoice has at least one line
- Totals are valid
- Accounting period is open
```

---

## 2.3 Atomicity

If a transition has required side effects, the state change and synchronous side effects must succeed atomically where required.

Example:

```text
POST Invoice
=
Update invoice state
+ Create AR
+ Create journal
```

If accounting fails, the invoice must not remain POSTED.

---

## 2.4 Audit

Every state transition must record:

```text
entity_type
entity_id
old_status
new_status
actor
timestamp
reason/comment where applicable
correlation_id
```

---

## 2.5 Idempotency

Repeated requests for the same transition must not duplicate side effects.

Example:

Calling:

```text
POST /invoices/{id}/post
```

twice must not create two journals.

---

# 3. Quotation State Machine

Stored status:

```text
DRAFT
SENT
ACCEPTED
REJECTED
EXPIRED
CONVERTED
CANCELLED
```

## Allowed Transitions

```text
DRAFT
 ├──> SENT
 ├──> CANCELLED
 └──> ACCEPTED

SENT
 ├──> ACCEPTED
 ├──> REJECTED
 ├──> EXPIRED
 └──> CANCELLED

ACCEPTED
 ├──> CONVERTED
 └──> CANCELLED

REJECTED
 └──> DRAFT        [optional reopen, privileged]

EXPIRED
 └──> DRAFT        [optional revise and resend]

CONVERTED
 └──> terminal

CANCELLED
 └──> terminal
```

## Guards

### DRAFT → SENT

- Customer exists and is active.
- At least one quotation line exists.
- All line quantities are greater than zero.
- Pricing totals are valid.

### SENT → ACCEPTED

- Quotation is not expired.
- Customer acceptance is recorded.

### ACCEPTED → CONVERTED

- Invoice creation succeeds.
- Conversion is idempotent.

## Side Effects

`CONVERTED`:

- Create sales invoice.
- Retain `quotation_id` on invoice.
- Emit `QuotationConverted`.

## Forbidden

- Editing financial line values after `CONVERTED`.
- Converting a `CANCELLED` quotation.
- Converting the same quotation into multiple invoices unless explicitly supported later.

---

# 4. Sales Invoice State Model

Invoice lifecycle should use separate dimensions:

```text
document_status
payment_status
delivery_status
```

These must not be collapsed into one status field.

---

# 5. Invoice Document State Machine

Stored status:

```text
DRAFT
POSTED
CANCELLED
REVERSED
```

## Allowed Transitions

```text
DRAFT
 ├──> POSTED
 └──> CANCELLED

POSTED
 └──> REVERSED

CANCELLED
 └──> terminal

REVERSED
 └──> terminal
```

## DRAFT → POSTED Guards

- Customer is active.
- Invoice has at least one valid line.
- Currency is valid.
- Totals reconcile.
- Accounting period is OPEN or authorized SOFT_CLOSED.
- Required tax configuration exists.
- Posting idempotency key is unused.

## Side Effects

- Create Accounts Receivable posting.
- Create General Ledger journal.
- Lock posted financial values.
- Emit `InvoicePosted`.
- Recalculate payment status.

## POSTED → REVERSED Guards

- User has reversal permission.
- Accounting period allows reversal.
- Reversal reason provided.

## Side Effects

- Create reversing accounting journal.
- Reverse receivable effect.
- Preserve original invoice.
- Emit `InvoiceReversed`.

## Forbidden

- Editing line prices on POSTED invoice.
- Hard deleting POSTED invoice.
- Posting same invoice twice.

---

# 6. Invoice Payment Status

Recommended as derived status:

```text
UNPAID
PARTIALLY_PAID
PAID
OVERPAID
```

Derived from valid payment allocations:

```text
allocated = 0
→ UNPAID

0 < allocated < grand_total
→ PARTIALLY_PAID

allocated = grand_total
→ PAID

allocated > grand_total
→ OVERPAID
```

Direct manual update is prohibited.

---

# 7. Invoice Delivery Status

Stored/derived hybrid:

```text
NOT_ELIGIBLE
PENDING_APPROVAL
ELIGIBLE
PARTIALLY_RELEASED
RELEASED
DISPATCHED
DELIVERED
```

## Allowed Transitions

```text
NOT_ELIGIBLE
 ├──> ELIGIBLE          [fully paid]
 └──> PENDING_APPROVAL  [partially paid]

PENDING_APPROVAL
 ├──> ELIGIBLE          [approved]
 └──> NOT_ELIGIBLE      [rejected/cancelled]

ELIGIBLE
 ├──> PARTIALLY_RELEASED
 └──> RELEASED

PARTIALLY_RELEASED
 └──> RELEASED

RELEASED
 └──> DISPATCHED

DISPATCHED
 └──> DELIVERED
```

## Guards

### NOT_ELIGIBLE → ELIGIBLE

- Invoice is POSTED.
- Payment status is PAID.

### NOT_ELIGIBLE → PENDING_APPROVAL

- Invoice is POSTED.
- Payment status is PARTIALLY_PAID.
- Credit release request created.

### PENDING_APPROVAL → ELIGIBLE

- Credit release request is APPROVED.

## Forbidden

- Moving to ELIGIBLE because of manual status update.
- Release before payment or approval condition is satisfied.

---

# 8. Payment State Machine

Stored status:

```text
PENDING
CONFIRMED
FAILED
REVERSED
PARTIALLY_REFUNDED
REFUNDED
```

## Allowed Transitions

```text
PENDING
 ├──> CONFIRMED
 └──> FAILED

CONFIRMED
 ├──> REVERSED
 ├──> PARTIALLY_REFUNDED
 └──> REFUNDED

PARTIALLY_REFUNDED
 ├──> PARTIALLY_REFUNDED
 └──> REFUNDED

FAILED
 └──> terminal

REVERSED
 └──> terminal

REFUNDED
 └──> terminal
```

## Guards

### PENDING → CONFIRMED

- Provider confirmation verified server-side, or accountant confirms validated bank receipt.
- Provider event not previously processed.
- Amount and currency valid.

## Side Effects

- Create accounting receipt.
- Update unapplied amount.
- Emit `PaymentReceived`.

## CONFIRMED → REVERSED

- User authorized.
- Reversal reason supplied.
- Allocations reversed consistently.
- Reversal journal created.

## Refund Guards

- Refund amount <= remaining refundable amount.
- Approval completed if configured.
- Refund transaction linked to original payment.

## Forbidden

- Confirming payment from browser redirect only.
- Deleting confirmed payment.
- Reprocessing provider callback as new payment.

---

# 9. Payment Provider Event State Machine

```text
RECEIVED
PROCESSING
PROCESSED
FAILED
```

Flow:

```text
RECEIVED
 └──> PROCESSING
       ├──> PROCESSED
       └──> FAILED
```

Retry from `FAILED` is allowed.

Unique key:

```text
(provider_name, provider_event_id)
```

A `PROCESSED` event must never create duplicate payment side effects.

---

# 10. Credit Release Request State Machine

```text
PENDING
APPROVED
REJECTED
CANCELLED
```

## Allowed Transitions

```text
PENDING
 ├──> APPROVED
 ├──> REJECTED
 └──> CANCELLED
```

Terminal:

```text
APPROVED
REJECTED
CANCELLED
```

## Guards

### PENDING → APPROVED

- Required approval workflow completed.
- Customer not hard-blocked.
- Invoice still has outstanding balance.
- Invoice has not been cancelled or reversed.

## Side Effects

- Invoice delivery status → ELIGIBLE.
- Emit `CreditReleaseApproved`.

## Forbidden

- Approving request after invoice is fully paid if workflow is no longer required.
- Reusing approval for unrelated invoice.

---

# 11. Generic Approval Request State Machine

```text
PENDING
IN_PROGRESS
APPROVED
REJECTED
CANCELLED
EXPIRED
```

Flow:

```text
PENDING
 └──> IN_PROGRESS
       ├──> APPROVED
       ├──> REJECTED
       ├──> CANCELLED
       └──> EXPIRED
```

Sequential approval:

```text
Step 1 Approved
→ Step 2 Active
→ ...
→ Final Step Approved
→ Request APPROVED
```

Parallel approval:

Completion depends on configured rule:

```text
ALL_REQUIRED
ANY_ONE
MINIMUM_COUNT
```

All actions must be immutable and auditable.

---

# 12. Delivery Note State Machine

```text
PENDING_RELEASE
PARTIALLY_RELEASED
RELEASED
DISPATCHED
DELIVERED
CANCELLED
```

## Allowed Transitions

```text
PENDING_RELEASE
 ├──> PARTIALLY_RELEASED
 ├──> RELEASED
 └──> CANCELLED

PARTIALLY_RELEASED
 ├──> PARTIALLY_RELEASED
 └──> RELEASED

RELEASED
 └──> DISPATCHED

DISPATCHED
 └──> DELIVERED
```

## Guards

### Create Delivery Note

- Invoice delivery status is ELIGIBLE.
- Invoice is POSTED.
- Delivery note quantity does not exceed invoice quantity available for delivery.

### Release

- Store Man has permission.
- Warehouse matches release source.
- Stock available.
- Authorized quantity not exceeded.

## Side Effects

Release:

- Create store release.
- Create inventory transaction.
- Update delivery released quantity.
- Post COGS.
- Emit `GoodsReleased`.

## Forbidden

- Releasing from CANCELLED delivery note.
- Releasing beyond authorized quantity.
- Releasing unavailable stock.

---

# 13. Store Release State Machine

```text
DRAFT
CONFIRMED
CANCELLED
REVERSED
```

Flow:

```text
DRAFT
 ├──> CONFIRMED
 └──> CANCELLED

CONFIRMED
 └──> REVERSED   [exceptional, privileged]
```

## CONFIRMED Side Effects

- Inventory transaction created.
- Inventory balance reduced.
- COGS journal posted.
- Delivery note released quantity updated.

A confirmed release must be treated as a critical irreversible transaction; reversal requires compensating inventory and accounting entries.

---

# 14. Stock Reservation State Machine

```text
ACTIVE
PARTIALLY_FULFILLED
FULFILLED
RELEASED
EXPIRED
CANCELLED
```

Flow:

```text
ACTIVE
 ├──> PARTIALLY_FULFILLED
 ├──> FULFILLED
 ├──> RELEASED
 ├──> EXPIRED
 └──> CANCELLED

PARTIALLY_FULFILLED
 ├──> FULFILLED
 ├──> RELEASED
 └──> CANCELLED
```

Reservation quantity reduces available stock but not physical stock.

---

# 15. Stock Transfer State Machine

```text
REQUESTED
APPROVED
ISSUED
IN_TRANSIT
PARTIALLY_RECEIVED
RECEIVED
CANCELLED
```

Flow:

```text
REQUESTED
 ├──> APPROVED
 └──> CANCELLED

APPROVED
 ├──> ISSUED
 └──> CANCELLED

ISSUED
 └──> IN_TRANSIT

IN_TRANSIT
 ├──> PARTIALLY_RECEIVED
 └──> RECEIVED

PARTIALLY_RECEIVED
 └──> RECEIVED
```

## Side Effects

`ISSUED`:

```text
TRANSFER_OUT inventory transaction
```

`RECEIVED`:

```text
TRANSFER_IN inventory transaction
```

No GL impact for same legal entity.

---

# 16. Stock Count State Machine

```text
DRAFT
IN_PROGRESS
COMPLETED
PENDING_APPROVAL
APPROVED
POSTED
CANCELLED
```

Flow:

```text
DRAFT
 └──> IN_PROGRESS
       └──> COMPLETED
             ├──> PENDING_APPROVAL
             └──> POSTED          [if no approval required]

PENDING_APPROVAL
 ├──> APPROVED
 └──> CANCELLED

APPROVED
 └──> POSTED
```

`POSTED` side effects:

- Create inventory adjustment transactions.
- Create accounting adjustment journals where required.

---

# 17. RFQ State Machine

```text
DRAFT
SENT
RECEIVED
SELECTED
CONVERTED
CANCELLED
```

Flow:

```text
DRAFT
 ├──> SENT
 └──> CANCELLED

SENT
 ├──> RECEIVED
 └──> CANCELLED

RECEIVED
 ├──> SELECTED
 └──> CANCELLED

SELECTED
 └──> CONVERTED
```

`CONVERTED` creates or links to Purchase Order.

---

# 18. Purchase Order State Machine

```text
DRAFT
PENDING_APPROVAL
APPROVED
CONFIRMED
PARTIALLY_RECEIVED
RECEIVED
CLOSED
CANCELLED
```

Flow:

```text
DRAFT
 ├──> PENDING_APPROVAL
 ├──> APPROVED          [if no approval required]
 └──> CANCELLED

PENDING_APPROVAL
 ├──> APPROVED
 └──> CANCELLED

APPROVED
 ├──> CONFIRMED
 └──> CANCELLED

CONFIRMED
 ├──> PARTIALLY_RECEIVED
 ├──> RECEIVED
 └──> CANCELLED         [only if nothing received]

PARTIALLY_RECEIVED
 └──> RECEIVED

RECEIVED
 └──> CLOSED
```

## Guards

Cannot cancel a PO after receipt without dedicated reversal/return process.

No GL entry on PO creation/approval/confirmation.

---

# 19. Import Shipment State Machine

```text
PLANNED
BOOKED
IN_TRANSIT
ARRIVED
CUSTOMS_CLEARANCE
CLEARED
DELIVERED_TO_WAREHOUSE
CLOSED
CANCELLED
```

Flow:

```text
PLANNED
 ├──> BOOKED
 └──> CANCELLED

BOOKED
 └──> IN_TRANSIT

IN_TRANSIT
 └──> ARRIVED

ARRIVED
 └──> CUSTOMS_CLEARANCE

CUSTOMS_CLEARANCE
 └──> CLEARED

CLEARED
 └──> DELIVERED_TO_WAREHOUSE

DELIVERED_TO_WAREHOUSE
 └──> CLOSED
```

Milestone dates must be retained.

---

# 20. Goods Receipt State Machine

```text
DRAFT
CONFIRMED
CANCELLED
REVERSED
```

Flow:

```text
DRAFT
 ├──> CONFIRMED
 └──> CANCELLED

CONFIRMED
 └──> REVERSED   [privileged correction]
```

## CONFIRMED Side Effects

- Update PO received quantities.
- Create GOODS_RECEIPT inventory transactions for accepted quantities.
- Update inventory balances.
- Post Inventory/GRNI journal where applicable.
- Emit `GoodsReceived`.

---

# 21. Vendor Bill State Machine

```text
DRAFT
PENDING_MATCH
MATCH_EXCEPTION
MATCHED
POSTED
PARTIALLY_PAID
PAID
CANCELLED
REVERSED
```

Flow:

```text
DRAFT
 ├──> PENDING_MATCH
 └──> CANCELLED

PENDING_MATCH
 ├──> MATCHED
 └──> MATCH_EXCEPTION

MATCH_EXCEPTION
 ├──> MATCHED       [resolved]
 └──> MATCHED       [authorized override]

MATCHED
 └──> POSTED

POSTED
 ├──> PARTIALLY_PAID
 ├──> PAID
 └──> REVERSED

PARTIALLY_PAID
 └──> PAID
```

## Guards

`MATCHED → POSTED`:

- Match complete.
- Accounting period open.
- Supplier active.
- Currency valid.

## Side Effects

- Create AP posting.
- Clear GRNI or post expense/asset.
- Emit `VendorBillPosted`.

---

# 22. Three-Way Match Result State Machine

```text
MATCHED
WITHIN_TOLERANCE
EXCEPTION
OVERRIDDEN
```

Transitions:

```text
EXCEPTION
 ├──> MATCHED
 └──> OVERRIDDEN
```

`OVERRIDDEN` requires:

- Authorized approver.
- Override reason.
- Audit entry.

---

# 23. Journal Entry State Machine

```text
DRAFT
PENDING_APPROVAL
POSTED
REVERSED
CANCELLED
```

Flow:

```text
DRAFT
 ├──> PENDING_APPROVAL
 ├──> POSTED
 └──> CANCELLED

PENDING_APPROVAL
 ├──> POSTED
 └──> CANCELLED

POSTED
 └──> REVERSED
```

## POSTED Guards

- Debit total equals credit total.
- Accounting period open/authorized.
- Account mappings valid.

Posted journal is immutable.

---

# 24. Accounting Period State Machine

```text
OPEN
SOFT_CLOSED
CLOSED
```

Flow:

```text
OPEN
 └──> SOFT_CLOSED
       ├──> OPEN
       └──> CLOSED

CLOSED
 └──> OPEN   [privileged reopen only]
```

Every reopen must be audited.

---

# 25. Bank Statement State Machine

```text
IMPORTED
VALIDATED
PROCESSING
RECONCILED
PARTIALLY_RECONCILED
FAILED
```

Flow:

```text
IMPORTED
 ├──> VALIDATED
 └──> FAILED

VALIDATED
 └──> PROCESSING

PROCESSING
 ├──> RECONCILED
 ├──> PARTIALLY_RECONCILED
 └──> FAILED
```

Duplicate statement lines must be rejected or marked duplicate before reconciliation.

---

# 26. Bank Reconciliation State Machine

```text
OPEN
IN_PROGRESS
COMPLETED
CANCELLED
```

Flow:

```text
OPEN
 └──> IN_PROGRESS
       ├──> COMPLETED
       └──> CANCELLED
```

Completion requires all intended matches for the reconciliation period to be finalized or unresolved items explicitly acknowledged.

---

# 27. Transport Job State Machine

```text
PLANNED
TRUCK_ASSIGNED
FUEL_AUTHORIZED
LOADING
DISPATCHED
IN_TRANSIT
DELIVERED
COMPLETED
CANCELLED
```

Flow:

```text
PLANNED
 ├──> TRUCK_ASSIGNED
 └──> CANCELLED

TRUCK_ASSIGNED
 ├──> FUEL_AUTHORIZED
 ├──> LOADING
 └──> CANCELLED

FUEL_AUTHORIZED
 └──> LOADING

LOADING
 └──> DISPATCHED

DISPATCHED
 └──> IN_TRANSIT

IN_TRANSIT
 └──> DELIVERED

DELIVERED
 └──> COMPLETED
```

## Guards

`DISPATCHED`:

- Valid truck.
- Valid driver.
- Delivery note released.
- Goods release completed.

---

# 28. Fuel Authorization State Machine

```text
PENDING
AUTHORIZED
PARTIALLY_FULFILLED
FULFILLED
CANCELLED
```

Flow:

```text
PENDING
 ├──> AUTHORIZED
 └──> CANCELLED

AUTHORIZED
 ├──> PARTIALLY_FULFILLED
 ├──> FULFILLED
 └──> CANCELLED

PARTIALLY_FULFILLED
 └──> FULFILLED
```

Cumulative fulfilment must not exceed authorized quantities/value/advance without approved override.

---

# 29. Fuel Station Statement State Machine

```text
DRAFT
SUBMITTED
RECONCILING
RECONCILED
APPROVED_FOR_PAYMENT
PAID
DISPUTED
CANCELLED
```

Flow:

```text
DRAFT
 └──> SUBMITTED

SUBMITTED
 └──> RECONCILING

RECONCILING
 ├──> RECONCILED
 └──> DISPUTED

DISPUTED
 └──> RECONCILING

RECONCILED
 └──> APPROVED_FOR_PAYMENT

APPROVED_FOR_PAYMENT
 └──> PAID
```

---

# 30. Payroll Run State Machine

```text
DRAFT
CALCULATED
PENDING_APPROVAL
APPROVED
POSTED
PAID
CANCELLED
```

Flow:

```text
DRAFT
 └──> CALCULATED

CALCULATED
 ├──> PENDING_APPROVAL
 └──> DRAFT

PENDING_APPROVAL
 ├──> APPROVED
 └──> DRAFT

APPROVED
 └──> POSTED

POSTED
 └──> PAID
```

## Guards

`APPROVED → POSTED`:

- Payroll totals validated.
- Accounting period open.
- Required account mappings exist.

## Side Effects

- Salary expense.
- Payroll payable.
- Tax/pension payable.
- Emit `PayrollPosted`.

---

# 31. Daily Worker Loading Activity State Machine

```text
DRAFT
RECORDED
VERIFIED
APPROVED
PAID
CANCELLED
```

Flow:

```text
DRAFT
 └──> RECORDED

RECORDED
 ├──> VERIFIED
 └──> CANCELLED

VERIFIED
 └──> APPROVED

APPROVED
 └──> PAID
```

Verification must confirm:

- Truck.
- Product.
- Quantity.
- Participating workers.
- Rate.

---

# 32. Asset State Machine

```text
ACTIVE
UNDER_MAINTENANCE
IDLE
DISPOSED
RETIRED
```

Flow:

```text
ACTIVE
 ├──> UNDER_MAINTENANCE
 ├──> IDLE
 ├──> DISPOSED
 └──> RETIRED

UNDER_MAINTENANCE
 ├──> ACTIVE
 └──> IDLE

IDLE
 ├──> ACTIVE
 ├──> DISPOSED
 └──> RETIRED
```

Disposed and retired are terminal operational states.

---

# 33. Truck Fleet State Machine

```text
AVAILABLE
ASSIGNED
IN_TRANSIT
UNDER_MAINTENANCE
OUT_OF_SERVICE
```

Flow:

```text
AVAILABLE
 ├──> ASSIGNED
 ├──> UNDER_MAINTENANCE
 └──> OUT_OF_SERVICE

ASSIGNED
 ├──> IN_TRANSIT
 └──> AVAILABLE

IN_TRANSIT
 └──> AVAILABLE

UNDER_MAINTENANCE
 ├──> AVAILABLE
 └──> OUT_OF_SERVICE

OUT_OF_SERVICE
 └──> AVAILABLE   [authorized reinstatement]
```

A truck that is:

```text
UNDER_MAINTENANCE
OUT_OF_SERVICE
IN_TRANSIT
```

must not be assigned to a new trip.

---

# 34. Maintenance Work Order State Machine

```text
SCHEDULED
DUE
OVERDUE
IN_PROGRESS
COMPLETED
CANCELLED
```

Flow:

```text
SCHEDULED
 ├──> DUE
 └──> CANCELLED

DUE
 ├──> IN_PROGRESS
 ├──> OVERDUE
 └──> CANCELLED

OVERDUE
 └──> IN_PROGRESS

IN_PROGRESS
 └──> COMPLETED
```

Completion updates the related maintenance schedule.

---

# 35. Depreciation Run State Machine

```text
DRAFT
CALCULATED
APPROVED
POSTED
CANCELLED
```

Flow:

```text
DRAFT
 └──> CALCULATED

CALCULATED
 ├──> APPROVED
 └──> DRAFT

APPROVED
 └──> POSTED
```

`POSTED` creates depreciation journal.

---

# 36. Notification State Machine

```text
UNREAD
READ
ARCHIVED
```

Flow:

```text
UNREAD
 └──> READ
       └──> ARCHIVED
```

---

# 37. Outbox Event State Machine

```text
PENDING
PUBLISHED
FAILED
```

Flow:

```text
PENDING
 ├──> PUBLISHED
 └──> FAILED

FAILED
 ├──> PUBLISHED
 └──> FAILED
```

Retry count must increment on failure.

Critical events must not be silently discarded.

---

# 38. Stored vs Derived Status Rules

The following should primarily be derived:

```text
Invoice Payment Status
Available Inventory Quantity
Customer Outstanding Balance
Supplier Outstanding Balance
```

The following are stored workflow states:

```text
Invoice Document Status
Invoice Delivery Status
Approval Status
Delivery Note Status
Purchase Order Status
Vendor Bill Status
Transport Job Status
Payroll Run Status
```

Derived statuses must not be manually editable.

---

# 39. Transition Permission Rules

Examples:

```text
Quotation DRAFT → SENT
Required Permission:
sales.quotation.send

Invoice DRAFT → POSTED
Required Permission:
sales.invoice.post

Credit Release PENDING → APPROVED
Required Permission:
credit.release.approve

Delivery Note → RELEASED
Required Permission:
inventory.delivery.release

PO PENDING_APPROVAL → APPROVED
Required Permission:
procurement.po.approve

Journal → POSTED
Required Permission:
accounting.journal.post

Payroll → APPROVED
Required Permission:
payroll.approve
```

Permission checks are enforced server-side.

---

# 40. Transition API Design

Prefer action endpoints for meaningful transitions.

Examples:

```text
POST /api/v1/quotations/{id}/send
POST /api/v1/quotations/{id}/accept
POST /api/v1/quotations/{id}/convert

POST /api/v1/invoices/{id}/post
POST /api/v1/invoices/{id}/reverse

POST /api/v1/payments/{id}/confirm
POST /api/v1/payments/{id}/reverse

POST /api/v1/credit-release-requests/{id}/approve
POST /api/v1/credit-release-requests/{id}/reject

POST /api/v1/delivery-notes/{id}/release
POST /api/v1/delivery-notes/{id}/dispatch

POST /api/v1/purchase-orders/{id}/submit-for-approval
POST /api/v1/purchase-orders/{id}/approve

POST /api/v1/vendor-bills/{id}/match
POST /api/v1/vendor-bills/{id}/post

POST /api/v1/payroll-runs/{id}/calculate
POST /api/v1/payroll-runs/{id}/approve
POST /api/v1/payroll-runs/{id}/post
```

Do not expose unrestricted generic status-update endpoints.

---

# 41. Transition Error Codes

Recommended standard errors:

```text
INVALID_STATE_TRANSITION
TRANSITION_GUARD_FAILED
INSUFFICIENT_PERMISSION
INSUFFICIENT_STOCK
PAYMENT_REQUIRED
APPROVAL_REQUIRED
ACCOUNTING_PERIOD_CLOSED
ALREADY_PROCESSED
DUPLICATE_TRANSITION
DEPENDENCY_NOT_SATISFIED
```

Example:

```json
{
  "code": "INVALID_STATE_TRANSITION",
  "message": "A cancelled purchase order cannot be approved.",
  "details": {
    "current_state": "CANCELLED",
    "requested_state": "APPROVED"
  }
}
```

---

# 42. Concurrency Rules

Critical transitions must use database locking or equivalent concurrency control.

Especially:

```text
Store Release
Stock Reservation
Payment Confirmation
Document Number Generation
Approval Finalization
Goods Receipt
Vendor Bill Posting
```

Example:

Two store-release requests must not both consume the same remaining stock.

---

# 43. Transition Audit Record

Every transition should produce:

```text
entity_type
entity_id
transition_name
from_state
to_state
actor_user_id
timestamp
reason
correlation_id
request_id
```

---

# 44. Domain Events by Transition

Examples:

```text
Quotation SENT
→ QuotationSent

Quotation CONVERTED
→ QuotationConverted

Invoice POSTED
→ InvoicePosted

Payment CONFIRMED
→ PaymentReceived

Credit Release APPROVED
→ CreditReleaseApproved

Delivery Note RELEASED
→ GoodsReleased

Goods Receipt CONFIRMED
→ GoodsReceived

PO APPROVED
→ PurchaseOrderApproved

Vendor Bill POSTED
→ VendorBillPosted

Payroll POSTED
→ PayrollPosted

Maintenance Work Order COMPLETED
→ MaintenanceCompleted
```

Events must be published through the approved domain-event/outbox architecture where required.

---

# 45. Forbidden Generic Behavior

Agents must not implement:

```text
PATCH /entity/{id}
{
  "status": "ANY_VALUE"
}
```

for governed workflow entities.

State changes require specific domain actions.

---

# 46. Minimum State Machine Tests

For every stateful entity, test:

- Every valid transition.
- Every invalid transition.
- Permission failure.
- Guard failure.
- Idempotent duplicate request.
- Audit creation.
- Required side effects.
- Event emission.
- Concurrent transition where applicable.

---

# 47. Critical End-to-End State Tests

## Full Payment Sale

```text
Invoice POSTED
→ Payment CONFIRMED
→ Payment Status PAID
→ Delivery Status ELIGIBLE
→ Delivery Note PENDING_RELEASE
→ RELEASED
→ DISPATCHED
→ DELIVERED
```

## Partial Payment Sale

```text
Invoice POSTED
→ Payment CONFIRMED
→ Payment Status PARTIALLY_PAID
→ Delivery Status PENDING_APPROVAL
→ Credit Release APPROVED
→ Delivery Status ELIGIBLE
→ RELEASED
```

## Procure-to-Pay

```text
PO DRAFT
→ PENDING_APPROVAL
→ APPROVED
→ CONFIRMED
→ PARTIALLY_RECEIVED / RECEIVED

Goods Receipt DRAFT
→ CONFIRMED

Vendor Bill DRAFT
→ PENDING_MATCH
→ MATCHED
→ POSTED
→ PARTIALLY_PAID / PAID
```

---

# 48. Agent Implementation Rules

AI agents must:

- Use these state machines as authoritative.
- Implement transitions through application services.
- Enforce guards server-side.
- Add transition tests.
- Preserve audit history.
- Emit required domain events.
- Use idempotent transition handlers.
- Respect module ownership.
- Raise one PR per Jira Story or coherent feature.
- Update this document if an approved lifecycle change is introduced.

Agents must not:

- Add undocumented statuses.
- Allow arbitrary status writes.
- Skip transition guards.
- Bypass permissions.
- Hide invalid transitions only in the frontend.
- Create duplicate side effects during retries.
- Hard-delete terminal financial or inventory transactions.

---

# 49. Final State Machine Principle

Every lifecycle change must follow:

```text
Current State
    ↓
Permission Check
    ↓
Transition Guard Validation
    ↓
Atomic Business Operation
    ↓
New State
    ↓
Audit Record
    ↓
Domain Event
```

The state machine is part of the domain model, not a UI convenience.

This document is the approved lifecycle baseline unless superseded by an approved product decision and corresponding schema/API update.
