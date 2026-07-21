# INVENTORY_RULES.md
# Iron & Building Materials ERP — Inventory Rules & Stock Control Specification

**Version:** 1.0  
**Status:** Approved Inventory Baseline  
**Costing Method:** Weighted Average Cost  
**Authoritative Stock Ledger:** Inventory Transactions

---

# 1. Purpose

This document defines all inventory integrity rules for the ERP.

The Inventory module is the sole authority for:
- stock movements;
- reservations;
- warehouse balances;
- transfers;
- stock counts;
- stock adjustments.

No other module may directly manipulate inventory balances.

---

# 2. Core Inventory Principle

Every physical inventory change must create an `InventoryTransaction`.

```text
Business Event
→ Inventory Service
→ Inventory Transaction
→ Inventory Balance Projection
```

Never:

```text
UPDATE inventory_balances
```

without a corresponding canonical inventory transaction.

---

# 3. Authoritative Quantities

For each:

```text
Product
+ Variant
+ Warehouse
+ UOM
```

maintain:

```text
physical_quantity
reserved_quantity
available_quantity
```

Invariant:

```text
available_quantity = physical_quantity - reserved_quantity
```

---

# 4. Negative Stock

Default:

```text
Negative stock is prohibited.
```

A transaction that would reduce physical stock below zero must fail.

A future override may be introduced only as a configurable privileged policy with audit.

---

# 5. Inventory Transaction Types

```text
OPENING_BALANCE
GOODS_RECEIPT
STORE_RELEASE
TRANSFER_OUT
TRANSFER_IN
ADJUSTMENT_IN
ADJUSTMENT_OUT
RETURN_IN
RETURN_OUT
DAMAGE
```

Every transaction must record:

```text
product_id
product_variant_id
warehouse_id
uom_id
quantity_delta
source_type
source_id
occurred_at
created_by
unit_cost where relevant
total_cost where relevant
```

---

# 6. Inventory Costing

Approved initial method:

```text
Weighted Average Cost
```

Recommended scope:

```text
Product
+ Variant
+ Warehouse
+ Base UOM
```

Formula:

```text
New Average Cost =
(
Existing Qty × Existing Average Cost
+
Received Qty × Receipt Unit Cost
+
Allocated Landed Cost
)
/
New Total Qty
```

Use Decimal arithmetic only.

---

# 7. Goods Receipt

Only `accepted_quantity` enters available physical inventory.

Confirmed receipt:

```text
GOODS_RECEIPT
quantity_delta = +accepted_quantity
```

Damaged/rejected quantity must not automatically become saleable inventory.

If damaged goods are retained in a separate condition/location, a future stock-condition model may be added.

---

# 8. Store Release

Store Release is the authoritative physical issue event for customer deliveries.

Before confirming release, validate:

- delivery note is valid;
- invoice is delivery-eligible;
- credit approval exists where required;
- warehouse is correct;
- requested quantity does not exceed authorized quantity;
- requested quantity does not exceed available stock;
- user has release permission.

Confirmed release:

```text
STORE_RELEASE
quantity_delta = -released_quantity
```

At the same time:
- delivery released quantity updates;
- reservation is fulfilled/reduced where applicable;
- COGS accounting is posted.

---

# 9. Stock Deduction Timing

Stock must not be physically deducted on:

- quotation creation;
- invoice creation;
- invoice posting;
- payment receipt;
- delivery-note creation.

Physical stock is reduced only on confirmed store release or another valid physical issue event.

---

# 10. Reservation Rules

Reservation does not reduce physical quantity.

It reduces available quantity.

```text
Physical = 100
Reserved = 30
Available = 70
```

Reservation states:

```text
ACTIVE
PARTIALLY_FULFILLED
FULFILLED
RELEASED
EXPIRED
CANCELLED
```

---

# 11. Recommended Reservation Trigger

Default recommendation:

```text
Create reservation when a Delivery Note is created for an eligible invoice.
```

This is configurable.

Reason:
- avoids reserving stock for uncommitted quotations;
- avoids holding stock merely because an invoice exists;
- aligns stock commitment with approved delivery eligibility.

The agent may implement the reservation trigger as configuration.

Example:

```text
reservation_trigger =
DELIVERY_NOTE_CREATED
```

Future values:

```text
INVOICE_POSTED
FULL_PAYMENT
CREDIT_RELEASE_APPROVED
DELIVERY_NOTE_CREATED
```

---

# 12. Reservation Fulfilment

When goods are released:

- reduce reservation by released quantity;
- reduce physical stock by released quantity.

If full reserved quantity is released:

```text
reservation.status = FULFILLED
```

If partially released:

```text
reservation.status = PARTIALLY_FULFILLED
```

---

# 13. Reservation Expiry

Reservations may have configurable expiry.

Expired reservation:

```text
reserved_quantity decreases
available_quantity increases
physical_quantity unchanged
```

Expiry must be audited.

---

# 14. Partial Release

Partial releases are allowed.

Invariant:

```text
Cumulative Released Quantity
<= Authorized Delivery Quantity
```

Remaining authorized quantity stays pending.

---

# 15. Concurrent Release Protection

The system must prevent overselling due to concurrent requests.

Example:

```text
Available = 100
Release A = 80
Release B = 50
```

Only one sequence of transactions may succeed such that total confirmed release never exceeds 100.

Recommended approach:

```text
PostgreSQL row-level locking
SELECT ... FOR UPDATE
```

on the relevant inventory balance row within the release transaction.

Alternative concurrency mechanisms require an ADR.

---

# 16. Warehouse Transfers

Workflow:

```text
REQUESTED
→ APPROVED
→ ISSUED
→ IN_TRANSIT
→ RECEIVED
```

At issue:

```text
TRANSFER_OUT
source warehouse quantity decreases
```

At receipt:

```text
TRANSFER_IN
destination warehouse quantity increases
```

Transferred value must be preserved.

No GL entry is required for transfers within the same legal entity.

---

# 17. Partial Transfer Receipt

Partial receipt is allowed.

Track:

```text
requested_quantity
issued_quantity
received_quantity
```

The system must identify quantity still in transit.

---

# 18. Stock Counts

Stock count workflow:

```text
DRAFT
→ IN_PROGRESS
→ COMPLETED
→ PENDING_APPROVAL
→ APPROVED
→ POSTED
```

System quantity should be captured at count start or according to the approved counting strategy.

Variance:

```text
counted_quantity - system_quantity
```

Posting creates adjustment transactions.

---

# 19. Stock Adjustments

Adjustment increase:

```text
ADJUSTMENT_IN
```

Adjustment decrease:

```text
ADJUSTMENT_OUT
```

Material adjustments should require configurable approval.

Accounting impact follows `ACCOUNTING_RULES.md`.

---

# 20. Damage

Confirmed write-off:

```text
DAMAGE
quantity_delta = negative
```

Must capture:
- reason;
- product;
- quantity;
- warehouse;
- actor;
- supporting evidence where applicable.

---

# 21. Returns

Customer return accepted back into saleable inventory:

```text
RETURN_IN
```

Supplier return:

```text
RETURN_OUT
```

Returns must reference the originating transaction where possible.

---

# 22. UOM Rules

Inventory should maintain a canonical base UOM per product.

Transactions may be entered in alternate UOMs, but must convert consistently.

Example:

```text
1 Bundle = configured number of Rods
```

Conversion must be product-specific where required.

Do not hard-code iron-rod bundle assumptions globally.

---

# 23. Iron Rod Product Rules

Iron rod inventory may vary by:

```text
diameter
length
grade
weight
```

Different variants must maintain distinct stock where commercially relevant.

---

# 24. Cement and Other Products

The inventory design must not assume all products are rods.

Examples:

```text
Cement → Bags / KG
Other Product → Piece / Pallet / KG / Ton
```

---

# 25. Opening Stock

Opening stock must create:

```text
OPENING_BALANCE
```

inventory transactions.

Do not directly seed only inventory balance projections.

---

# 26. Inventory Valuation

Inventory valuation report must derive from:

```text
quantity on hand
×
weighted average cost
```

Totals should reconcile with the Inventory GL control account.

---

# 27. Landed Cost

Allocated landed cost must increase inventory cost but not physical quantity.

Allocation methods:

```text
BY_QUANTITY
BY_WEIGHT
BY_VALUE
MANUAL
```

---

# 28. Inventory Reconciliation

Required reconciliations:

```text
Inventory Transactions
→ Inventory Balances

Inventory Valuation
→ Inventory GL Control Account

Goods Receipts
→ Purchase Order Received Quantities

Store Releases
→ Delivery Note Released Quantities
```

---

# 29. Inventory Reporting

Required reports:

```text
Stock by Warehouse
Available vs Reserved Stock
Stock Movement
Stock Valuation
Low Stock
Fast-Moving Stock
Slow-Moving Stock
Stock Transfer Status
Stock Count Variance
Inventory Adjustment Report
```

---

# 30. Non-Negotiable Inventory Invariants

```text
No physical stock change without InventoryTransaction.
No release above authorized quantity.
No release above available stock.
No negative stock by default.
Reservation does not reduce physical stock.
Available = Physical - Reserved.
Transfer preserves company-wide inventory value.
Opening stock uses opening transactions.
Money and quantity calculations use Decimal.
```

---

# 31. Agent Decision Authority

The agent may decide:
- repository implementation details;
- exact locking helper structure;
- projection update strategy;
- cache usage;
- query optimization.

The agent may not independently change:
- stock deduction timing;
- negative stock default;
- reservation semantics;
- store-release authorization;
- inventory costing method;
- canonical inventory transaction requirement.

Any material change requires an ADR and human review.
