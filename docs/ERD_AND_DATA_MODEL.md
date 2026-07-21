# ERD_AND_DATA_MODEL.md
# Iron & Building Materials ERP — Entity Relationship Diagram & Data Model Specification

**Version:** 1.0  
**Status:** Approved Data Model Baseline  
**Database:** PostgreSQL 16+  
**ORM:** SQLAlchemy 2.x  
**Migrations:** Alembic  
**Architecture:** Modular Monolith  

---

# 1. Purpose

This document defines the canonical data model for the Iron & Building Materials ERP. It is the authoritative schema reference for AI coding agents and engineers.

Its goals are to:

- Establish consistent entities and relationships.
- Define domain ownership.
- Prevent duplicate or incompatible schemas.
- Preserve accounting and inventory integrity.
- Define keys, constraints, indexes, statuses, and data types.
- Provide a stable foundation for APIs, domain events, and Jira implementation stories.

PostgreSQL is the system of record. Redis is never authoritative for financial, inventory, payment, payroll, customer, or supplier balances.

---

# 2. Data Modeling Standards

## 2.1 Primary Keys

Use UUID primary keys for business entities.

```text
id UUID PRIMARY KEY
```

Business document numbers are separate:

```text
invoice.id = UUID
invoice.invoice_number = INV-2026-000001
```

## 2.2 Audit Columns

Most business tables should include:

```text
created_at TIMESTAMPTZ
created_by UUID
updated_at TIMESTAMPTZ
updated_by UUID
```

Use logical lifecycle states instead of physical deletion for posted or financially relevant records.

## 2.3 Timestamps

Store timestamps in UTC using `TIMESTAMPTZ`.

## 2.4 Monetary Values

Use:

```text
NUMERIC(19,4)
```

Never use floating-point types for money.

## 2.5 Quantities

Use:

```text
NUMERIC(19,6)
```

for inventory quantities and units.

## 2.6 Currency

Store currency references explicitly where transactions may be multi-currency.

---

# 3. Domain Ownership

## Identity & Administration

```text
users
roles
permissions
user_roles
role_permissions
user_sessions
password_reset_tokens
```

## CRM

```text
customers
customer_contacts
customer_credit_profiles
```

## Supplier Management

```text
suppliers
supplier_contacts
```

## Products & Master Data

```text
product_categories
products
product_variants
units_of_measure
unit_conversions
warehouses
currencies
exchange_rates
tax_codes
number_sequences
```

## Sales

```text
quotations
quotation_lines
sales_invoices
sales_invoice_lines
```

## Payments

```text
payments
payment_allocations
payment_provider_events
refunds
payment_reversals
```

## Approval & Credit

```text
credit_release_requests
approval_rules
approval_requests
approval_steps
approval_actions
```

## Delivery

```text
delivery_notes
delivery_note_lines
store_releases
store_release_lines
dispatches
```

## Inventory

```text
inventory_transactions
inventory_balances
stock_reservations
stock_transfers
stock_transfer_lines
stock_counts
stock_count_lines
```

## Procurement & Imports

```text
rfqs
rfq_lines
purchase_orders
purchase_order_lines
import_shipments
import_shipment_costs
goods_receipts
goods_receipt_lines
vendor_bills
vendor_bill_lines
three_way_match_results
```

## Accounting

```text
chart_of_accounts
journal_entries
journal_lines
fiscal_years
accounting_periods
```

## Banking

```text
bank_accounts
bank_statements
bank_statement_lines
bank_reconciliations
bank_reconciliation_matches
```

## Logistics & Fuel

```text
transport_jobs
drivers
hired_trucks
fuel_station_accounts
fuel_authorizations
fuel_fulfilments
driver_advances
fuel_station_statements
```

## HR & Payroll

```text
employees
daily_workers
payroll_components
payroll_runs
payroll_entries
payroll_entry_components
loading_activities
loading_activity_workers
daily_worker_payments
```

## Assets & Maintenance

```text
asset_categories
assets
truck_assets
maintenance_schedules
maintenance_work_orders
maintenance_work_order_costs
depreciation_runs
depreciation_entries
```

## Platform

```text
stored_files
notifications
audit_logs
outbox_events
```

---

# 4. High-Level ERD

```text
USERS
  ├──< USER_ROLES >── ROLES ──< ROLE_PERMISSIONS >── PERMISSIONS
  └──< AUDIT_LOGS

CUSTOMERS
  ├──< QUOTATIONS ──< QUOTATION_LINES >── PRODUCTS
  ├──< SALES_INVOICES ──< SALES_INVOICE_LINES >── PRODUCTS
  ├──< PAYMENTS ──< PAYMENT_ALLOCATIONS >── SALES_INVOICES
  ├──< CREDIT_RELEASE_REQUESTS
  └──< DELIVERY_NOTES ──< DELIVERY_NOTE_LINES >── PRODUCTS

WAREHOUSES
  ├──< INVENTORY_BALANCES >── PRODUCTS
  ├──< INVENTORY_TRANSACTIONS >── PRODUCTS
  ├──< STOCK_RESERVATIONS >── PRODUCTS
  └──< GOODS_RECEIPTS

SUPPLIERS
  ├──< RFQS ──< RFQ_LINES >── PRODUCTS
  ├──< PURCHASE_ORDERS ──< PURCHASE_ORDER_LINES >── PRODUCTS
  ├──< VENDOR_BILLS
  └──< IMPORT_SHIPMENTS

PURCHASE_ORDERS
  ├──< GOODS_RECEIPTS
  ├──< VENDOR_BILLS
  └──< THREE_WAY_MATCH_RESULTS

SALES_INVOICES
  ├──< PAYMENT_ALLOCATIONS
  ├──< CREDIT_RELEASE_REQUESTS
  └──< DELIVERY_NOTES

DELIVERY_NOTES
  ├──< STORE_RELEASES
  ├──< DISPATCHES
  └──< TRANSPORT_JOBS

TRANSPORT_JOBS
  ├──< FUEL_AUTHORIZATIONS
  ├──< DRIVER_ADVANCES
  └──< LOADING_ACTIVITIES

CHART_OF_ACCOUNTS
  └──< JOURNAL_LINES >── JOURNAL_ENTRIES

BANK_ACCOUNTS
  ├──< PAYMENTS
  ├──< BANK_STATEMENTS
  └──< BANK_RECONCILIATIONS

EMPLOYEES
  └──< PAYROLL_ENTRIES

DAILY_WORKERS
  └──< LOADING_ACTIVITY_WORKERS

ASSETS
  ├──< MAINTENANCE_SCHEDULES
  ├──< MAINTENANCE_WORK_ORDERS
  └──< DEPRECIATION_ENTRIES
```

---

# 5. Identity & Access Control

## users

```text
id UUID PK
email VARCHAR UNIQUE NOT NULL
username VARCHAR UNIQUE NULL
password_hash TEXT NOT NULL
user_type VARCHAR NOT NULL
status VARCHAR NOT NULL
employee_id UUID NULL FK employees.id
customer_id UUID NULL FK customers.id
supplier_id UUID NULL FK suppliers.id
failed_login_count INTEGER DEFAULT 0
locked_until TIMESTAMPTZ NULL
last_login_at TIMESTAMPTZ NULL
password_changed_at TIMESTAMPTZ NULL
created_at TIMESTAMPTZ
created_by UUID NULL
updated_at TIMESTAMPTZ
updated_by UUID NULL
```

User types:

```text
EMPLOYEE
CUSTOMER
SUPPLIER
FUEL_STATION
TRANSPORT_CONTRACTOR
ADMINISTRATOR
```

## roles

```text
id UUID PK
code VARCHAR UNIQUE NOT NULL
name VARCHAR NOT NULL
description TEXT NULL
status VARCHAR NOT NULL
created_at
created_by
updated_at
updated_by
```

## permissions

```text
id UUID PK
code VARCHAR UNIQUE NOT NULL
module VARCHAR NOT NULL
resource VARCHAR NOT NULL
action VARCHAR NOT NULL
description TEXT NULL
```

Examples:

```text
sales.quotation.create
sales.invoice.post
inventory.delivery.release
accounting.journal.post
procurement.po.approve
```

## user_roles

```text
user_id UUID FK users.id
role_id UUID FK roles.id
assigned_at TIMESTAMPTZ
assigned_by UUID FK users.id
PRIMARY KEY(user_id, role_id)
```

## role_permissions

```text
role_id UUID FK roles.id
permission_id UUID FK permissions.id
PRIMARY KEY(role_id, permission_id)
```

---

# 6. Customer Model

## customers

```text
id UUID PK
customer_number VARCHAR UNIQUE NOT NULL
customer_type VARCHAR NOT NULL
name VARCHAR NOT NULL
legal_name VARCHAR NULL
tax_identifier VARCHAR NULL
phone VARCHAR NULL
email VARCHAR NULL
billing_address TEXT NULL
delivery_address TEXT NULL
status VARCHAR NOT NULL
default_currency_id UUID NULL FK currencies.id
payment_terms_days INTEGER NULL
created_at
created_by
updated_at
updated_by
```

Types:

```text
INDIVIDUAL
COMPANY
```

## customer_contacts

```text
id UUID PK
customer_id UUID FK customers.id NOT NULL
name VARCHAR NOT NULL
title VARCHAR NULL
phone VARCHAR NULL
email VARCHAR NULL
is_primary BOOLEAN DEFAULT FALSE
```

## customer_credit_profiles

```text
id UUID PK
customer_id UUID UNIQUE FK customers.id NOT NULL
credit_limit NUMERIC(19,4) DEFAULT 0
currency_id UUID FK currencies.id NOT NULL
credit_terms_days INTEGER NULL
credit_status VARCHAR NOT NULL
block_new_credit_sales BOOLEAN DEFAULT FALSE
updated_at
updated_by
```

Credit statuses:

```text
NORMAL
WATCHLIST
SUSPENDED
BLOCKED
```

---

# 7. Supplier Model

## suppliers

```text
id UUID PK
supplier_number VARCHAR UNIQUE NOT NULL
name VARCHAR NOT NULL
legal_name VARCHAR NULL
country_code VARCHAR NULL
currency_id UUID NULL FK currencies.id
payment_terms_days INTEGER NULL
tax_identifier VARCHAR NULL
bank_details_encrypted TEXT NULL
status VARCHAR NOT NULL
created_at
created_by
updated_at
updated_by
```

---

# 8. Product & Master Data Model

## product_categories

```text
id UUID PK
parent_id UUID NULL FK product_categories.id
code VARCHAR UNIQUE NOT NULL
name VARCHAR NOT NULL
description TEXT NULL
status VARCHAR NOT NULL
```

## products

```text
id UUID PK
product_code VARCHAR UNIQUE NOT NULL
sku VARCHAR UNIQUE NULL
name VARCHAR NOT NULL
description TEXT NULL
category_id UUID FK product_categories.id NOT NULL
product_type VARCHAR NOT NULL
brand VARCHAR NULL
base_uom_id UUID FK units_of_measure.id NOT NULL
purchase_uom_id UUID NULL FK units_of_measure.id
sales_uom_id UUID NULL FK units_of_measure.id
tax_code_id UUID NULL FK tax_codes.id
reorder_level NUMERIC(19,6) NULL
status VARCHAR NOT NULL
created_at
created_by
updated_at
updated_by
```

Types:

```text
IRON_ROD
CEMENT
OTHER
```

## product_variants

```text
id UUID PK
product_id UUID FK products.id NOT NULL
variant_code VARCHAR UNIQUE NOT NULL
diameter_mm NUMERIC(10,2) NULL
length_m NUMERIC(10,2) NULL
grade VARCHAR NULL
weight_kg NUMERIC(19,6) NULL
attributes JSONB NULL
status VARCHAR NOT NULL
```

## units_of_measure

```text
id UUID PK
code VARCHAR UNIQUE NOT NULL
name VARCHAR NOT NULL
uom_type VARCHAR NOT NULL
decimal_scale INTEGER DEFAULT 6
status VARCHAR NOT NULL
```

## unit_conversions

```text
id UUID PK
product_id UUID NULL FK products.id
from_uom_id UUID FK units_of_measure.id NOT NULL
to_uom_id UUID FK units_of_measure.id NOT NULL
factor NUMERIC(19,8) NOT NULL
effective_from TIMESTAMPTZ NULL
effective_to TIMESTAMPTZ NULL
```

## warehouses

```text
id UUID PK
warehouse_code VARCHAR UNIQUE NOT NULL
name VARCHAR NOT NULL
address TEXT NULL
status VARCHAR NOT NULL
created_at
created_by
updated_at
updated_by
```

## currencies

```text
id UUID PK
code CHAR(3) UNIQUE NOT NULL
name VARCHAR NOT NULL
symbol VARCHAR NULL
decimal_places INTEGER DEFAULT 2
is_base_currency BOOLEAN DEFAULT FALSE
status VARCHAR NOT NULL
```

Only one active base currency is permitted.

## exchange_rates

```text
id UUID PK
from_currency_id UUID FK currencies.id NOT NULL
to_currency_id UUID FK currencies.id NOT NULL
rate NUMERIC(19,8) NOT NULL
rate_date DATE NOT NULL
source VARCHAR NULL
UNIQUE(from_currency_id, to_currency_id, rate_date)
```

## tax_codes

```text
id UUID PK
code VARCHAR UNIQUE NOT NULL
name VARCHAR NOT NULL
rate NUMERIC(9,6) NOT NULL
tax_type VARCHAR NOT NULL
is_inclusive BOOLEAN DEFAULT FALSE
status VARCHAR NOT NULL
effective_from DATE NULL
effective_to DATE NULL
```

---

# 9. Sales Model

## quotations

```text
id UUID PK
quotation_number VARCHAR UNIQUE NOT NULL
customer_id UUID FK customers.id NOT NULL
quotation_date DATE NOT NULL
expiry_date DATE NULL
currency_id UUID FK currencies.id NOT NULL
exchange_rate NUMERIC(19,8) NULL
status VARCHAR NOT NULL
subtotal NUMERIC(19,4) NOT NULL
discount_total NUMERIC(19,4) DEFAULT 0
tax_total NUMERIC(19,4) DEFAULT 0
grand_total NUMERIC(19,4) NOT NULL
delivery_terms TEXT NULL
terms_and_conditions TEXT NULL
created_at
created_by
updated_at
updated_by
```

Statuses:

```text
DRAFT
SENT
ACCEPTED
REJECTED
EXPIRED
CONVERTED
CANCELLED
```

## quotation_lines

```text
id UUID PK
quotation_id UUID FK quotations.id NOT NULL
line_number INTEGER NOT NULL
product_id UUID FK products.id NOT NULL
product_variant_id UUID NULL FK product_variants.id
uom_id UUID FK units_of_measure.id NOT NULL
quantity NUMERIC(19,6) NOT NULL
unit_price NUMERIC(19,4) NOT NULL
discount_amount NUMERIC(19,4) DEFAULT 0
tax_code_id UUID NULL FK tax_codes.id
tax_amount NUMERIC(19,4) DEFAULT 0
line_total NUMERIC(19,4) NOT NULL
UNIQUE(quotation_id, line_number)
```

## sales_invoices

```text
id UUID PK
invoice_number VARCHAR UNIQUE NOT NULL
customer_id UUID FK customers.id NOT NULL
quotation_id UUID NULL FK quotations.id
invoice_date DATE NOT NULL
due_date DATE NULL
currency_id UUID FK currencies.id NOT NULL
exchange_rate NUMERIC(19,8) NULL
document_status VARCHAR NOT NULL
payment_status VARCHAR NOT NULL
delivery_status VARCHAR NOT NULL
subtotal NUMERIC(19,4) NOT NULL
discount_total NUMERIC(19,4) DEFAULT 0
tax_total NUMERIC(19,4) DEFAULT 0
grand_total NUMERIC(19,4) NOT NULL
amount_paid NUMERIC(19,4) DEFAULT 0
amount_outstanding NUMERIC(19,4) NOT NULL
posted_at TIMESTAMPTZ NULL
posted_by UUID NULL FK users.id
created_at
created_by
updated_at
updated_by
```

Document status:

```text
DRAFT
POSTED
CANCELLED
REVERSED
```

Payment status:

```text
UNPAID
PARTIALLY_PAID
PAID
OVERPAID
```

Delivery status:

```text
NOT_ELIGIBLE
PENDING_APPROVAL
ELIGIBLE
PARTIALLY_RELEASED
RELEASED
DISPATCHED
DELIVERED
```

Payment status should be derived from confirmed allocations where practical.

## sales_invoice_lines

```text
id UUID PK
invoice_id UUID FK sales_invoices.id NOT NULL
line_number INTEGER NOT NULL
product_id UUID FK products.id NOT NULL
product_variant_id UUID NULL FK product_variants.id
uom_id UUID FK units_of_measure.id NOT NULL
quantity NUMERIC(19,6) NOT NULL
unit_price NUMERIC(19,4) NOT NULL
discount_amount NUMERIC(19,4) DEFAULT 0
tax_code_id UUID NULL FK tax_codes.id
tax_amount NUMERIC(19,4) DEFAULT 0
line_total NUMERIC(19,4) NOT NULL
UNIQUE(invoice_id, line_number)
```

---

# 10. Payment Model

## payments

```text
id UUID PK
payment_number VARCHAR UNIQUE NOT NULL
customer_id UUID FK customers.id NOT NULL
payment_date DATE NOT NULL
payment_method VARCHAR NOT NULL
bank_account_id UUID NULL FK bank_accounts.id
currency_id UUID FK currencies.id NOT NULL
amount NUMERIC(19,4) NOT NULL
unallocated_amount NUMERIC(19,4) NOT NULL
provider_name VARCHAR NULL
provider_reference VARCHAR NULL
provider_transaction_id VARCHAR NULL
external_reference VARCHAR NULL
status VARCHAR NOT NULL
posted_at TIMESTAMPTZ NULL
posted_by UUID NULL FK users.id
created_at
created_by
```

Methods:

```text
BANK_TRANSFER
ONLINE_PAYMENT
CASH
OTHER
```

Statuses:

```text
PENDING
CONFIRMED
REVERSED
REFUNDED
PARTIALLY_REFUNDED
FAILED
```

Recommended uniqueness:

```text
(provider_name, provider_transaction_id)
```

## payment_allocations

```text
id UUID PK
payment_id UUID FK payments.id NOT NULL
invoice_id UUID FK sales_invoices.id NOT NULL
allocated_amount NUMERIC(19,4) NOT NULL CHECK allocated_amount > 0
allocated_at TIMESTAMPTZ NOT NULL
allocated_by UUID FK users.id NOT NULL
```

Invariant:

```text
SUM(payment_allocations.allocated_amount)
<= confirmed payment amount
```

This model supports:

```text
One Payment → Multiple Invoices
One Invoice → Multiple Payments
```

## payment_provider_events

```text
id UUID PK
provider_name VARCHAR NOT NULL
provider_event_id VARCHAR NOT NULL
provider_transaction_id VARCHAR NULL
payload JSONB NOT NULL
received_at TIMESTAMPTZ NOT NULL
processed_at TIMESTAMPTZ NULL
processing_status VARCHAR NOT NULL
error_message TEXT NULL
UNIQUE(provider_name, provider_event_id)
```

## refunds

```text
id UUID PK
payment_id UUID FK payments.id NOT NULL
refund_number VARCHAR UNIQUE NOT NULL
amount NUMERIC(19,4) NOT NULL
currency_id UUID FK currencies.id NOT NULL
reason TEXT NOT NULL
status VARCHAR NOT NULL
provider_reference VARCHAR NULL
created_at
created_by
approved_at TIMESTAMPTZ NULL
approved_by UUID NULL
```

## payment_reversals

```text
id UUID PK
payment_id UUID FK payments.id NOT NULL
reason TEXT NOT NULL
reversed_at TIMESTAMPTZ NOT NULL
reversed_by UUID FK users.id NOT NULL
reversal_journal_entry_id UUID NULL FK journal_entries.id
```

---

# 11. Credit & Approval Model

## credit_release_requests

```text
id UUID PK
invoice_id UUID FK sales_invoices.id NOT NULL
customer_id UUID FK customers.id NOT NULL
amount_paid NUMERIC(19,4) NOT NULL
amount_outstanding NUMERIC(19,4) NOT NULL
requested_at TIMESTAMPTZ NOT NULL
requested_by UUID FK users.id NOT NULL
approval_request_id UUID NULL FK approval_requests.id
status VARCHAR NOT NULL
decision_reason TEXT NULL
```

Statuses:

```text
PENDING
APPROVED
REJECTED
CANCELLED
```

## approval_rules

```text
id UUID PK
code VARCHAR UNIQUE NOT NULL
transaction_type VARCHAR NOT NULL
rule_name VARCHAR NOT NULL
conditions JSONB NOT NULL
approval_mode VARCHAR NOT NULL
priority INTEGER DEFAULT 100
status VARCHAR NOT NULL
effective_from TIMESTAMPTZ NULL
effective_to TIMESTAMPTZ NULL
```

Modes:

```text
SINGLE
SEQUENTIAL
PARALLEL
```

## approval_requests

```text
id UUID PK
request_number VARCHAR UNIQUE NOT NULL
transaction_type VARCHAR NOT NULL
entity_type VARCHAR NOT NULL
entity_id UUID NOT NULL
requested_by UUID FK users.id NOT NULL
requested_at TIMESTAMPTZ NOT NULL
status VARCHAR NOT NULL
current_step INTEGER NULL
completed_at TIMESTAMPTZ NULL
```

## approval_steps

```text
id UUID PK
approval_request_id UUID FK approval_requests.id NOT NULL
step_number INTEGER NOT NULL
required_role_id UUID NULL FK roles.id
required_user_id UUID NULL FK users.id
approval_mode VARCHAR NOT NULL
status VARCHAR NOT NULL
```

## approval_actions

```text
id UUID PK
approval_step_id UUID FK approval_steps.id NOT NULL
action VARCHAR NOT NULL
acted_by UUID FK users.id NOT NULL
acted_at TIMESTAMPTZ NOT NULL
comments TEXT NULL
```

Actions:

```text
APPROVE
REJECT
RETURN
CANCEL
```

---

# 12. Delivery Model

## delivery_notes

```text
id UUID PK
delivery_note_number VARCHAR UNIQUE NOT NULL
invoice_id UUID FK sales_invoices.id NOT NULL
customer_id UUID FK customers.id NOT NULL
warehouse_id UUID FK warehouses.id NOT NULL
delivery_address TEXT NULL
status VARCHAR NOT NULL
created_at
created_by
updated_at
updated_by
```

Statuses:

```text
PENDING_RELEASE
PARTIALLY_RELEASED
RELEASED
DISPATCHED
DELIVERED
CANCELLED
```

## delivery_note_lines

```text
id UUID PK
delivery_note_id UUID FK delivery_notes.id NOT NULL
invoice_line_id UUID FK sales_invoice_lines.id NOT NULL
product_id UUID FK products.id NOT NULL
product_variant_id UUID NULL FK product_variants.id
uom_id UUID FK units_of_measure.id NOT NULL
authorized_quantity NUMERIC(19,6) NOT NULL
released_quantity NUMERIC(19,6) DEFAULT 0
CHECK released_quantity <= authorized_quantity
```

## store_releases

```text
id UUID PK
release_number VARCHAR UNIQUE NOT NULL
delivery_note_id UUID FK delivery_notes.id NOT NULL
warehouse_id UUID FK warehouses.id NOT NULL
released_at TIMESTAMPTZ NOT NULL
released_by UUID FK users.id NOT NULL
status VARCHAR NOT NULL
```

## store_release_lines

```text
id UUID PK
store_release_id UUID FK store_releases.id NOT NULL
delivery_note_line_id UUID FK delivery_note_lines.id NOT NULL
product_id UUID FK products.id NOT NULL
product_variant_id UUID NULL FK product_variants.id
quantity NUMERIC(19,6) NOT NULL
inventory_transaction_id UUID FK inventory_transactions.id NOT NULL
```

## dispatches

```text
id UUID PK
delivery_note_id UUID FK delivery_notes.id NOT NULL
transport_job_id UUID NULL FK transport_jobs.id
truck_reference VARCHAR NULL
driver_id UUID NULL FK drivers.id
dispatched_at TIMESTAMPTZ NOT NULL
dispatched_by UUID FK users.id NOT NULL
status VARCHAR NOT NULL
```

---

# 13. Inventory Model

## inventory_transactions

Canonical stock movement ledger:

```text
id UUID PK
transaction_number VARCHAR UNIQUE NOT NULL
transaction_type VARCHAR NOT NULL
product_id UUID FK products.id NOT NULL
product_variant_id UUID NULL FK product_variants.id
warehouse_id UUID FK warehouses.id NOT NULL
uom_id UUID FK units_of_measure.id NOT NULL
quantity_delta NUMERIC(19,6) NOT NULL
unit_cost NUMERIC(19,4) NULL
total_cost NUMERIC(19,4) NULL
source_type VARCHAR NOT NULL
source_id UUID NOT NULL
occurred_at TIMESTAMPTZ NOT NULL
created_at TIMESTAMPTZ NOT NULL
created_by UUID NULL FK users.id
```

Types:

```text
GOODS_RECEIPT
STORE_RELEASE
TRANSFER_OUT
TRANSFER_IN
ADJUSTMENT_IN
ADJUSTMENT_OUT
RETURN_IN
RETURN_OUT
DAMAGE
OPENING_BALANCE
```

## inventory_balances

Projection table:

```text
id UUID PK
product_id UUID FK products.id NOT NULL
product_variant_id UUID NULL FK product_variants.id
warehouse_id UUID FK warehouses.id NOT NULL
uom_id UUID FK units_of_measure.id NOT NULL
physical_quantity NUMERIC(19,6) DEFAULT 0
reserved_quantity NUMERIC(19,6) DEFAULT 0
available_quantity NUMERIC(19,6) DEFAULT 0
average_unit_cost NUMERIC(19,4) NULL
updated_at TIMESTAMPTZ NOT NULL
version INTEGER DEFAULT 1
UNIQUE(product_id, product_variant_id, warehouse_id, uom_id)
```

Invariant:

```text
available_quantity = physical_quantity - reserved_quantity
```

## stock_reservations

```text
id UUID PK
reservation_number VARCHAR UNIQUE NOT NULL
product_id UUID FK products.id NOT NULL
product_variant_id UUID NULL FK product_variants.id
warehouse_id UUID FK warehouses.id NOT NULL
uom_id UUID FK units_of_measure.id NOT NULL
quantity NUMERIC(19,6) NOT NULL
source_type VARCHAR NOT NULL
source_id UUID NOT NULL
status VARCHAR NOT NULL
reserved_at TIMESTAMPTZ NOT NULL
expires_at TIMESTAMPTZ NULL
released_at TIMESTAMPTZ NULL
```

Statuses:

```text
ACTIVE
PARTIALLY_FULFILLED
FULFILLED
RELEASED
EXPIRED
CANCELLED
```

## stock_transfers

```text
id UUID PK
transfer_number VARCHAR UNIQUE NOT NULL
source_warehouse_id UUID FK warehouses.id NOT NULL
destination_warehouse_id UUID FK warehouses.id NOT NULL
status VARCHAR NOT NULL
requested_at TIMESTAMPTZ NOT NULL
requested_by UUID FK users.id NOT NULL
issued_at TIMESTAMPTZ NULL
received_at TIMESTAMPTZ NULL
```

Statuses:

```text
REQUESTED
APPROVED
ISSUED
IN_TRANSIT
PARTIALLY_RECEIVED
RECEIVED
CANCELLED
```

## stock_transfer_lines

```text
id UUID PK
stock_transfer_id UUID FK stock_transfers.id NOT NULL
product_id UUID FK products.id NOT NULL
product_variant_id UUID NULL FK product_variants.id
uom_id UUID FK units_of_measure.id NOT NULL
requested_quantity NUMERIC(19,6) NOT NULL
issued_quantity NUMERIC(19,6) DEFAULT 0
received_quantity NUMERIC(19,6) DEFAULT 0
```

## stock_counts

```text
id UUID PK
count_number VARCHAR UNIQUE NOT NULL
warehouse_id UUID FK warehouses.id NOT NULL
status VARCHAR NOT NULL
started_at TIMESTAMPTZ NOT NULL
completed_at TIMESTAMPTZ NULL
created_by UUID FK users.id NOT NULL
approved_by UUID NULL FK users.id
```

## stock_count_lines

```text
id UUID PK
stock_count_id UUID FK stock_counts.id NOT NULL
product_id UUID FK products.id NOT NULL
product_variant_id UUID NULL FK product_variants.id
system_quantity NUMERIC(19,6) NOT NULL
counted_quantity NUMERIC(19,6) NOT NULL
variance_quantity NUMERIC(19,6) NOT NULL
```

---

# 14. Procurement Model

## rfqs

```text
id UUID PK
rfq_number VARCHAR UNIQUE NOT NULL
supplier_id UUID FK suppliers.id NOT NULL
rfq_date DATE NOT NULL
expected_arrival_date DATE NULL
currency_id UUID FK currencies.id NOT NULL
status VARCHAR NOT NULL
created_at
created_by
```

Statuses:

```text
DRAFT
SENT
RECEIVED
SELECTED
CONVERTED
CANCELLED
```

## rfq_lines

```text
id UUID PK
rfq_id UUID FK rfqs.id NOT NULL
product_id UUID FK products.id NOT NULL
product_variant_id UUID NULL FK product_variants.id
uom_id UUID FK units_of_measure.id NOT NULL
quantity NUMERIC(19,6) NOT NULL
expected_unit_price NUMERIC(19,4) NULL
```

## purchase_orders

```text
id UUID PK
po_number VARCHAR UNIQUE NOT NULL
supplier_id UUID FK suppliers.id NOT NULL
rfq_id UUID NULL FK rfqs.id
order_date DATE NOT NULL
expected_arrival_date DATE NULL
currency_id UUID FK currencies.id NOT NULL
exchange_rate NUMERIC(19,8) NULL
status VARCHAR NOT NULL
subtotal NUMERIC(19,4) NOT NULL
tax_total NUMERIC(19,4) DEFAULT 0
grand_total NUMERIC(19,4) NOT NULL
approval_request_id UUID NULL FK approval_requests.id
created_at
created_by
approved_at TIMESTAMPTZ NULL
approved_by UUID NULL
```

Statuses:

```text
DRAFT
PENDING_APPROVAL
APPROVED
CONFIRMED
PARTIALLY_RECEIVED
RECEIVED
CANCELLED
CLOSED
```

## purchase_order_lines

```text
id UUID PK
purchase_order_id UUID FK purchase_orders.id NOT NULL
line_number INTEGER NOT NULL
product_id UUID FK products.id NOT NULL
product_variant_id UUID NULL FK product_variants.id
uom_id UUID FK units_of_measure.id NOT NULL
ordered_quantity NUMERIC(19,6) NOT NULL
received_quantity NUMERIC(19,6) DEFAULT 0
unit_price NUMERIC(19,4) NOT NULL
tax_code_id UUID NULL FK tax_codes.id
line_total NUMERIC(19,4) NOT NULL
UNIQUE(purchase_order_id, line_number)
```

---

# 15. Import Model

## import_shipments

```text
id UUID PK
shipment_number VARCHAR UNIQUE NOT NULL
purchase_order_id UUID FK purchase_orders.id NOT NULL
supplier_id UUID FK suppliers.id NOT NULL
country_of_origin VARCHAR NULL
vessel_name VARCHAR NULL
shipping_company VARCHAR NULL
bill_of_lading_number VARCHAR NULL
container_number VARCHAR NULL
port_of_loading VARCHAR NULL
port_of_discharge VARCHAR NULL
departure_date DATE NULL
expected_arrival_date DATE NULL
actual_arrival_date DATE NULL
clearing_agent VARCHAR NULL
status VARCHAR NOT NULL
created_at
created_by
```

Statuses:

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

## import_shipment_costs

```text
id UUID PK
import_shipment_id UUID FK import_shipments.id NOT NULL
cost_type VARCHAR NOT NULL
amount NUMERIC(19,4) NOT NULL
currency_id UUID FK currencies.id NOT NULL
exchange_rate NUMERIC(19,8) NULL
base_currency_amount NUMERIC(19,4) NOT NULL
allocation_method VARCHAR NOT NULL
vendor_bill_id UUID NULL FK vendor_bills.id
```

Cost types:

```text
FREIGHT
INSURANCE
CUSTOMS
CLEARING
PORT_CHARGE
HANDLING
OTHER
```

Allocation:

```text
BY_QUANTITY
BY_WEIGHT
BY_VALUE
MANUAL
```

---

# 16. Goods Receipt Model

## goods_receipts

```text
id UUID PK
grn_number VARCHAR UNIQUE NOT NULL
purchase_order_id UUID FK purchase_orders.id NOT NULL
warehouse_id UUID FK warehouses.id NOT NULL
receipt_date DATE NOT NULL
status VARCHAR NOT NULL
received_by UUID FK users.id NOT NULL
created_at
```

Statuses:

```text
DRAFT
CONFIRMED
CANCELLED
```

## goods_receipt_lines

```text
id UUID PK
goods_receipt_id UUID FK goods_receipts.id NOT NULL
purchase_order_line_id UUID FK purchase_order_lines.id NOT NULL
product_id UUID FK products.id NOT NULL
product_variant_id UUID NULL FK product_variants.id
uom_id UUID FK units_of_measure.id NOT NULL
received_quantity NUMERIC(19,6) NOT NULL
accepted_quantity NUMERIC(19,6) NOT NULL
damaged_quantity NUMERIC(19,6) DEFAULT 0
rejected_quantity NUMERIC(19,6) DEFAULT 0
inventory_transaction_id UUID NULL FK inventory_transactions.id
```

Invariant:

```text
accepted_quantity + damaged_quantity + rejected_quantity
<= received_quantity
```

---

# 17. Vendor Billing & Three-Way Match

## vendor_bills

```text
id UUID PK
vendor_bill_number VARCHAR UNIQUE NOT NULL
supplier_id UUID FK suppliers.id NOT NULL
purchase_order_id UUID NULL FK purchase_orders.id
bill_date DATE NOT NULL
due_date DATE NULL
currency_id UUID FK currencies.id NOT NULL
exchange_rate NUMERIC(19,8) NULL
status VARCHAR NOT NULL
subtotal NUMERIC(19,4) NOT NULL
tax_total NUMERIC(19,4) DEFAULT 0
grand_total NUMERIC(19,4) NOT NULL
amount_paid NUMERIC(19,4) DEFAULT 0
amount_outstanding NUMERIC(19,4) NOT NULL
journal_entry_id UUID NULL FK journal_entries.id
created_at
created_by
posted_at TIMESTAMPTZ NULL
posted_by UUID NULL
```

Statuses:

```text
DRAFT
PENDING_MATCH
MATCH_EXCEPTION
MATCHED
POSTED
PARTIALLY_PAID
PAID
CANCELLED
```

## vendor_bill_lines

```text
id UUID PK
vendor_bill_id UUID FK vendor_bills.id NOT NULL
purchase_order_line_id UUID NULL FK purchase_order_lines.id
product_id UUID NULL FK products.id
description TEXT NULL
quantity NUMERIC(19,6) NULL
unit_price NUMERIC(19,4) NOT NULL
tax_code_id UUID NULL FK tax_codes.id
line_total NUMERIC(19,4) NOT NULL
```

## three_way_match_results

```text
id UUID PK
vendor_bill_id UUID FK vendor_bills.id NOT NULL
purchase_order_line_id UUID FK purchase_order_lines.id NOT NULL
goods_receipt_line_id UUID NULL FK goods_receipt_lines.id
vendor_bill_line_id UUID FK vendor_bill_lines.id NOT NULL
ordered_quantity NUMERIC(19,6) NOT NULL
received_quantity NUMERIC(19,6) NOT NULL
billed_quantity NUMERIC(19,6) NOT NULL
po_unit_price NUMERIC(19,4) NOT NULL
billed_unit_price NUMERIC(19,4) NOT NULL
quantity_variance NUMERIC(19,6) NOT NULL
price_variance NUMERIC(19,4) NOT NULL
amount_variance NUMERIC(19,4) NOT NULL
status VARCHAR NOT NULL
override_reason TEXT NULL
overridden_by UUID NULL FK users.id
```

Statuses:

```text
MATCHED
WITHIN_TOLERANCE
EXCEPTION
OVERRIDDEN
```

---

# 18. Accounting Model

## chart_of_accounts

```text
id UUID PK
account_code VARCHAR UNIQUE NOT NULL
account_name VARCHAR NOT NULL
account_type VARCHAR NOT NULL
parent_account_id UUID NULL FK chart_of_accounts.id
is_control_account BOOLEAN DEFAULT FALSE
control_account_type VARCHAR NULL
allow_manual_posting BOOLEAN DEFAULT TRUE
status VARCHAR NOT NULL
```

Account types:

```text
ASSET
LIABILITY
EQUITY
REVENUE
COST_OF_SALES
EXPENSE
```

Control types:

```text
ACCOUNTS_RECEIVABLE
ACCOUNTS_PAYABLE
INVENTORY
SALES_REVENUE
COST_OF_GOODS_SOLD
BANK
PAYROLL_PAYABLE
TAX_PAYABLE
```

## journal_entries

```text
id UUID PK
journal_number VARCHAR UNIQUE NOT NULL
journal_date DATE NOT NULL
description TEXT NULL
source_type VARCHAR NOT NULL
source_id UUID NULL
status VARCHAR NOT NULL
currency_id UUID FK currencies.id NOT NULL
exchange_rate NUMERIC(19,8) NULL
posted_at TIMESTAMPTZ NULL
posted_by UUID NULL FK users.id
reversal_of_id UUID NULL FK journal_entries.id
created_at
created_by
```

Statuses:

```text
DRAFT
PENDING_APPROVAL
POSTED
REVERSED
CANCELLED
```

## journal_lines

```text
id UUID PK
journal_entry_id UUID FK journal_entries.id NOT NULL
line_number INTEGER NOT NULL
account_id UUID FK chart_of_accounts.id NOT NULL
description TEXT NULL
debit_amount NUMERIC(19,4) DEFAULT 0
credit_amount NUMERIC(19,4) DEFAULT 0
customer_id UUID NULL FK customers.id
supplier_id UUID NULL FK suppliers.id
product_id UUID NULL FK products.id
warehouse_id UUID NULL FK warehouses.id
```

Constraints:

```text
debit_amount >= 0
credit_amount >= 0
NOT (debit_amount > 0 AND credit_amount > 0)
```

Invariant:

```text
SUM(debit_amount) = SUM(credit_amount)
```

## fiscal_years

```text
id UUID PK
name VARCHAR NOT NULL
start_date DATE NOT NULL
end_date DATE NOT NULL
status VARCHAR NOT NULL
```

## accounting_periods

```text
id UUID PK
fiscal_year_id UUID FK fiscal_years.id NOT NULL
name VARCHAR NOT NULL
start_date DATE NOT NULL
end_date DATE NOT NULL
status VARCHAR NOT NULL
closed_at TIMESTAMPTZ NULL
closed_by UUID NULL FK users.id
```

Statuses:

```text
OPEN
SOFT_CLOSED
CLOSED
```

Posted transactions into closed periods must be blocked.

---

# 19. Banking Model

## bank_accounts

```text
id UUID PK
account_name VARCHAR NOT NULL
bank_name VARCHAR NOT NULL
account_number_masked VARCHAR NOT NULL
currency_id UUID FK currencies.id NOT NULL
gl_account_id UUID FK chart_of_accounts.id NOT NULL
status VARCHAR NOT NULL
created_at
created_by
```

## bank_statements

```text
id UUID PK
bank_account_id UUID FK bank_accounts.id NOT NULL
statement_reference VARCHAR NULL
period_start DATE NULL
period_end DATE NULL
imported_at TIMESTAMPTZ NOT NULL
imported_by UUID FK users.id NOT NULL
file_id UUID NULL FK stored_files.id
status VARCHAR NOT NULL
```

## bank_statement_lines

```text
id UUID PK
bank_statement_id UUID FK bank_statements.id NOT NULL
external_line_id VARCHAR NULL
transaction_date DATE NOT NULL
value_date DATE NULL
reference VARCHAR NULL
description TEXT NULL
debit_amount NUMERIC(19,4) DEFAULT 0
credit_amount NUMERIC(19,4) DEFAULT 0
running_balance NUMERIC(19,4) NULL
fingerprint VARCHAR NOT NULL
status VARCHAR NOT NULL
```

## bank_reconciliations

```text
id UUID PK
bank_account_id UUID FK bank_accounts.id NOT NULL
period_start DATE NOT NULL
period_end DATE NOT NULL
status VARCHAR NOT NULL
started_at TIMESTAMPTZ NOT NULL
completed_at TIMESTAMPTZ NULL
completed_by UUID NULL FK users.id
```

## bank_reconciliation_matches

```text
id UUID PK
bank_reconciliation_id UUID FK bank_reconciliations.id NOT NULL
bank_statement_line_id UUID FK bank_statement_lines.id NOT NULL
matched_entity_type VARCHAR NOT NULL
matched_entity_id UUID NOT NULL
matched_amount NUMERIC(19,4) NOT NULL
match_type VARCHAR NOT NULL
confidence_score NUMERIC(9,6) NULL
confirmed_by UUID NULL FK users.id
confirmed_at TIMESTAMPTZ NULL
```

---

# 20. Logistics & Fuel Model

## drivers

```text
id UUID PK
driver_number VARCHAR UNIQUE NOT NULL
name VARCHAR NOT NULL
phone VARCHAR NULL
license_number VARCHAR NULL
license_expiry DATE NULL
employment_type VARCHAR NOT NULL
employee_id UUID NULL FK employees.id
status VARCHAR NOT NULL
```

## hired_trucks

```text
id UUID PK
registration_number VARCHAR UNIQUE NOT NULL
owner_name VARCHAR NOT NULL
owner_phone VARCHAR NULL
default_driver_name VARCHAR NULL
agreed_rate NUMERIC(19,4) NULL
currency_id UUID NULL FK currencies.id
status VARCHAR NOT NULL
```

## transport_jobs

```text
id UUID PK
transport_job_number VARCHAR UNIQUE NOT NULL
delivery_note_id UUID FK delivery_notes.id NOT NULL
customer_id UUID FK customers.id NOT NULL
destination TEXT NOT NULL
truck_type VARCHAR NOT NULL
truck_asset_id UUID NULL FK truck_assets.id
hired_truck_id UUID NULL FK hired_trucks.id
driver_id UUID NULL FK drivers.id
status VARCHAR NOT NULL
planned_at TIMESTAMPTZ NULL
dispatched_at TIMESTAMPTZ NULL
delivered_at TIMESTAMPTZ NULL
created_at
created_by
```

Truck types:

```text
COMPANY_OWNED
HIRED
```

## fuel_station_accounts

```text
id UUID PK
name VARCHAR NOT NULL
contact_person VARCHAR NULL
phone VARCHAR NULL
address TEXT NULL
supplier_id UUID NULL FK suppliers.id
status VARCHAR NOT NULL
```

## fuel_authorizations

```text
id UUID PK
authorization_number VARCHAR UNIQUE NOT NULL
transport_job_id UUID FK transport_jobs.id NOT NULL
fuel_station_account_id UUID FK fuel_station_accounts.id NOT NULL
driver_id UUID FK drivers.id NOT NULL
fuel_type VARCHAR NOT NULL
authorized_quantity NUMERIC(19,6) NOT NULL
authorized_fuel_value NUMERIC(19,4) NULL
authorized_cash_advance NUMERIC(19,4) DEFAULT 0
currency_id UUID FK currencies.id NOT NULL
status VARCHAR NOT NULL
authorized_at TIMESTAMPTZ NOT NULL
authorized_by UUID FK users.id NOT NULL
```

## fuel_fulfilments

```text
id UUID PK
fuel_authorization_id UUID FK fuel_authorizations.id NOT NULL
quantity_supplied NUMERIC(19,6) NOT NULL
fuel_value NUMERIC(19,4) NOT NULL
cash_advance_given NUMERIC(19,4) DEFAULT 0
fulfilled_at TIMESTAMPTZ NOT NULL
reference VARCHAR NULL
```

## driver_advances

```text
id UUID PK
transport_job_id UUID FK transport_jobs.id NOT NULL
driver_id UUID FK drivers.id NOT NULL
fuel_fulfilment_id UUID NULL FK fuel_fulfilments.id
amount NUMERIC(19,4) NOT NULL
currency_id UUID FK currencies.id NOT NULL
issued_at TIMESTAMPTZ NOT NULL
status VARCHAR NOT NULL
```

---

# 21. HR & Payroll Model

## employees

```text
id UUID PK
employee_number VARCHAR UNIQUE NOT NULL
first_name VARCHAR NOT NULL
last_name VARCHAR NOT NULL
middle_name VARCHAR NULL
department VARCHAR NULL
job_title VARCHAR NULL
hire_date DATE NOT NULL
employment_status VARCHAR NOT NULL
basic_salary NUMERIC(19,4) NULL
currency_id UUID NULL FK currencies.id
bank_account_details_encrypted TEXT NULL
tax_identifier VARCHAR NULL
pension_identifier VARCHAR NULL
created_at
created_by
updated_at
updated_by
```

## daily_workers

```text
id UUID PK
worker_number VARCHAR UNIQUE NOT NULL
name VARCHAR NOT NULL
phone VARCHAR NULL
bank_details_encrypted TEXT NULL
status VARCHAR NOT NULL
created_at
created_by
```

Daily workers are not employees.

## payroll_components

```text
id UUID PK
code VARCHAR UNIQUE NOT NULL
name VARCHAR NOT NULL
component_type VARCHAR NOT NULL
calculation_type VARCHAR NOT NULL
default_amount NUMERIC(19,4) NULL
percentage NUMERIC(9,6) NULL
taxable BOOLEAN DEFAULT FALSE
status VARCHAR NOT NULL
```

## payroll_runs

```text
id UUID PK
payroll_run_number VARCHAR UNIQUE NOT NULL
period_start DATE NOT NULL
period_end DATE NOT NULL
status VARCHAR NOT NULL
currency_id UUID FK currencies.id NOT NULL
approval_request_id UUID NULL FK approval_requests.id
created_at
created_by
approved_at TIMESTAMPTZ NULL
approved_by UUID NULL
posted_at TIMESTAMPTZ NULL
journal_entry_id UUID NULL FK journal_entries.id
```

## payroll_entries

```text
id UUID PK
payroll_run_id UUID FK payroll_runs.id NOT NULL
employee_id UUID FK employees.id NOT NULL
gross_pay NUMERIC(19,4) NOT NULL
total_deductions NUMERIC(19,4) NOT NULL
net_pay NUMERIC(19,4) NOT NULL
UNIQUE(payroll_run_id, employee_id)
```

## payroll_entry_components

```text
id UUID PK
payroll_entry_id UUID FK payroll_entries.id NOT NULL
payroll_component_id UUID FK payroll_components.id NOT NULL
amount NUMERIC(19,4) NOT NULL
```

## loading_activities

```text
id UUID PK
loading_activity_number VARCHAR UNIQUE NOT NULL
transport_job_id UUID FK transport_jobs.id NOT NULL
product_id UUID FK products.id NOT NULL
product_variant_id UUID NULL FK product_variants.id
quantity_loaded NUMERIC(19,6) NOT NULL
rate_per_unit NUMERIC(19,4) NOT NULL
currency_id UUID FK currencies.id NOT NULL
activity_date DATE NOT NULL
status VARCHAR NOT NULL
verified_by UUID NULL FK users.id
verified_at TIMESTAMPTZ NULL
```

## loading_activity_workers

```text
id UUID PK
loading_activity_id UUID FK loading_activities.id NOT NULL
daily_worker_id UUID FK daily_workers.id NOT NULL
allocation_quantity NUMERIC(19,6) NULL
allocation_percentage NUMERIC(9,6) NULL
calculated_amount NUMERIC(19,4) NOT NULL
```

## daily_worker_payments

```text
id UUID PK
payment_number VARCHAR UNIQUE NOT NULL
daily_worker_id UUID FK daily_workers.id NOT NULL
amount NUMERIC(19,4) NOT NULL
currency_id UUID FK currencies.id NOT NULL
status VARCHAR NOT NULL
approval_request_id UUID NULL FK approval_requests.id
paid_at TIMESTAMPTZ NULL
journal_entry_id UUID NULL FK journal_entries.id
```

---

# 22. Assets & Maintenance Model

## asset_categories

```text
id UUID PK
code VARCHAR UNIQUE NOT NULL
name VARCHAR NOT NULL
default_useful_life_months INTEGER NULL
default_depreciation_method VARCHAR NULL
status VARCHAR NOT NULL
```

## assets

```text
id UUID PK
asset_number VARCHAR UNIQUE NOT NULL
asset_category_id UUID FK asset_categories.id NOT NULL
description VARCHAR NOT NULL
acquisition_date DATE NOT NULL
acquisition_cost NUMERIC(19,4) NOT NULL
currency_id UUID FK currencies.id NOT NULL
supplier_id UUID NULL FK suppliers.id
location VARCHAR NULL
custodian_employee_id UUID NULL FK employees.id
useful_life_months INTEGER NULL
depreciation_method VARCHAR NULL
salvage_value NUMERIC(19,4) DEFAULT 0
status VARCHAR NOT NULL
created_at
created_by
```

## truck_assets

```text
id UUID PK
asset_id UUID UNIQUE FK assets.id NOT NULL
registration_number VARCHAR UNIQUE NOT NULL
make VARCHAR NULL
model VARCHAR NULL
chassis_number VARCHAR UNIQUE NULL
engine_number VARCHAR UNIQUE NULL
manufacture_year INTEGER NULL
insurance_expiry DATE NULL
roadworthiness_expiry DATE NULL
current_mileage NUMERIC(19,2) NULL
fleet_status VARCHAR NOT NULL
```

## maintenance_schedules

```text
id UUID PK
asset_id UUID FK assets.id NOT NULL
maintenance_type VARCHAR NOT NULL
trigger_type VARCHAR NOT NULL
interval_value NUMERIC(19,4) NOT NULL
last_completed_at TIMESTAMPTZ NULL
last_meter_value NUMERIC(19,4) NULL
next_due_at TIMESTAMPTZ NULL
next_due_meter_value NUMERIC(19,4) NULL
status VARCHAR NOT NULL
```

Triggers:

```text
DATE
MILEAGE
OPERATING_HOURS
USAGE_COUNT
```

## maintenance_work_orders

```text
id UUID PK
work_order_number VARCHAR UNIQUE NOT NULL
asset_id UUID FK assets.id NOT NULL
maintenance_schedule_id UUID NULL FK maintenance_schedules.id
maintenance_type VARCHAR NOT NULL
vendor_id UUID NULL FK suppliers.id
technician_name VARCHAR NULL
status VARCHAR NOT NULL
scheduled_date DATE NULL
started_at TIMESTAMPTZ NULL
completed_at TIMESTAMPTZ NULL
total_cost NUMERIC(19,4) DEFAULT 0
currency_id UUID FK currencies.id NOT NULL
```

## maintenance_work_order_costs

```text
id UUID PK
maintenance_work_order_id UUID FK maintenance_work_orders.id NOT NULL
cost_type VARCHAR NOT NULL
description TEXT NULL
amount NUMERIC(19,4) NOT NULL
```

## depreciation_runs

```text
id UUID PK
run_number VARCHAR UNIQUE NOT NULL
period_start DATE NOT NULL
period_end DATE NOT NULL
status VARCHAR NOT NULL
journal_entry_id UUID NULL FK journal_entries.id
created_at
created_by
```

## depreciation_entries

```text
id UUID PK
depreciation_run_id UUID FK depreciation_runs.id NOT NULL
asset_id UUID FK assets.id NOT NULL
opening_book_value NUMERIC(19,4) NOT NULL
depreciation_amount NUMERIC(19,4) NOT NULL
closing_book_value NUMERIC(19,4) NOT NULL
```

---

# 23. Platform Tables

## stored_files

```text
id UUID PK
file_id VARCHAR UNIQUE NOT NULL
original_filename VARCHAR NOT NULL
stored_filename VARCHAR NOT NULL
content_type VARCHAR NOT NULL
size_bytes BIGINT NOT NULL
checksum VARCHAR NOT NULL
storage_path TEXT NOT NULL
entity_type VARCHAR NULL
entity_id UUID NULL
uploaded_by UUID FK users.id NOT NULL
created_at TIMESTAMPTZ NOT NULL
status VARCHAR NOT NULL
```

Never expose raw storage paths to clients.

## notifications

```text
id UUID PK
recipient_user_id UUID FK users.id NOT NULL
notification_type VARCHAR NOT NULL
title VARCHAR NOT NULL
message TEXT NOT NULL
entity_type VARCHAR NULL
entity_id UUID NULL
status VARCHAR NOT NULL
created_at TIMESTAMPTZ NOT NULL
read_at TIMESTAMPTZ NULL
```

## audit_logs

```text
id UUID PK
actor_user_id UUID NULL FK users.id
action VARCHAR NOT NULL
entity_type VARCHAR NOT NULL
entity_id UUID NULL
transaction_reference VARCHAR NULL
old_values JSONB NULL
new_values JSONB NULL
request_id VARCHAR NULL
correlation_id VARCHAR NULL
ip_address INET NULL
user_agent TEXT NULL
created_at TIMESTAMPTZ NOT NULL
```

Audit records are append-only for normal application roles.

## outbox_events

```text
id UUID PK
event_id UUID UNIQUE NOT NULL
event_type VARCHAR NOT NULL
event_version INTEGER NOT NULL
aggregate_type VARCHAR NOT NULL
aggregate_id UUID NOT NULL
payload JSONB NOT NULL
correlation_id VARCHAR NULL
status VARCHAR NOT NULL
created_at TIMESTAMPTZ NOT NULL
published_at TIMESTAMPTZ NULL
retry_count INTEGER DEFAULT 0
last_error TEXT NULL
```

Statuses:

```text
PENDING
PUBLISHED
FAILED
```

---

# 24. Number Sequences

## number_sequences

```text
id UUID PK
document_type VARCHAR UNIQUE NOT NULL
prefix VARCHAR NOT NULL
current_value BIGINT NOT NULL
padding INTEGER DEFAULT 6
include_year BOOLEAN DEFAULT TRUE
last_reset_year INTEGER NULL
updated_at TIMESTAMPTZ NOT NULL
```

Examples:

```text
QUO-2026-000001
INV-2026-000001
PAY-2026-000001
DN-2026-000001
SR-2026-000001
RFQ-2026-000001
PO-2026-000001
GRN-2026-000001
VB-2026-000001
TRIP-2026-000001
FUEL-2026-000001
JE-2026-000001
AST-2026-000001
```

Generation must be concurrency-safe.

---

# 25. Critical Relationships

## Sales

```text
Customer 1 ──< Quotation
Quotation 1 ──< QuotationLine
Quotation 0..1 ──> SalesInvoice
Customer 1 ──< SalesInvoice
SalesInvoice 1 ──< SalesInvoiceLine
```

## Payments

```text
Customer 1 ──< Payment
Payment 1 ──< PaymentAllocation
SalesInvoice 1 ──< PaymentAllocation
```

## Delivery

```text
SalesInvoice 1 ──< DeliveryNote
DeliveryNote 1 ──< DeliveryNoteLine
DeliveryNote 1 ──< StoreRelease
StoreRelease 1 ──< StoreReleaseLine
```

## Inventory

```text
Product 1 ──< InventoryTransaction
Warehouse 1 ──< InventoryTransaction

Product + Variant + Warehouse + UOM
        1 ── 1 InventoryBalance
```

## Procurement

```text
Supplier 1 ──< RFQ
RFQ 0..1 ──> PurchaseOrder
PurchaseOrder 1 ──< PurchaseOrderLine
PurchaseOrder 1 ──< GoodsReceipt
PurchaseOrder 1 ──< VendorBill
```

## Accounting

```text
JournalEntry 1 ──< JournalLine
ChartOfAccount 1 ──< JournalLine
```

---

# 26. Critical Data Integrity Rules

## Accounting

```text
SUM(journal_lines.debit_amount)
=
SUM(journal_lines.credit_amount)
```

A posted journal must always balance.

## Payments

```text
SUM(payment_allocations.allocated_amount)
<= payments.amount
```

## Delivery

```text
SUM(store_release_lines.quantity)
<= delivery_note_lines.authorized_quantity
```

## Inventory

```text
available_quantity
=
physical_quantity - reserved_quantity
```

Negative stock is blocked by default.

## Goods Receipt

```text
accepted + damaged + rejected
<= received
```

## Partial-Payment Delivery

A partially paid invoice cannot become delivery eligible unless:

```text
credit_release_request.status = APPROVED
```

---

# 27. Recommended Indexes

Create indexes on major lookup and filtering paths:

```text
users.email
users.username

customers.customer_number
customers.name

suppliers.supplier_number
suppliers.name

products.product_code
products.sku

quotations.quotation_number
quotations.customer_id
quotations.status

sales_invoices.invoice_number
sales_invoices.customer_id
sales_invoices.document_status
sales_invoices.payment_status
sales_invoices.due_date

payments.payment_number
payments.customer_id
payments.provider_transaction_id
payments.status

payment_allocations.payment_id
payment_allocations.invoice_id

delivery_notes.delivery_note_number
delivery_notes.invoice_id
delivery_notes.status

inventory_transactions.product_id
inventory_transactions.warehouse_id
inventory_transactions.occurred_at
inventory_transactions.source_type
inventory_transactions.source_id

inventory_balances(product_id, product_variant_id, warehouse_id)

stock_reservations(source_type, source_id)
stock_reservations.status

purchase_orders.po_number
purchase_orders.supplier_id
purchase_orders.status

goods_receipts.grn_number
goods_receipts.purchase_order_id

vendor_bills.vendor_bill_number
vendor_bills.supplier_id
vendor_bills.status

journal_entries.journal_number
journal_entries.journal_date
journal_entries.source_type
journal_entries.source_id

journal_lines.account_id
journal_lines.customer_id
journal_lines.supplier_id

bank_statement_lines.fingerprint
bank_statement_lines.transaction_date

transport_jobs.transport_job_number
transport_jobs.status

audit_logs.entity_type
audit_logs.entity_id
audit_logs.created_at

outbox_events.status
outbox_events.created_at
```

---

# 28. Recommended Seed Data

## Roles

```text
SYSTEM_ADMIN
MANAGEMENT
PURCHASE_MANAGER
CUSTOMER_CARE
SALES_OFFICER
ACCOUNTANT
FINANCE_MANAGER
STORE_MAN
TRANSPORT_MANAGER
HR_OFFICER
PAYROLL_OFFICER
ASSET_MANAGER
AUDITOR
```

## Warehouses

```text
DUMP_1
DUMP_2
```

## Units

```text
ROD
PIECE
BUNDLE
TON
KG
BAG
PALLET
```

## Currencies

At minimum:

```text
NGN
USD
EUR
GBP
CNY
```

subject to business confirmation.

---

# 29. Recommended Chart of Accounts Seed

```text
1000 Assets
1100 Cash and Bank
1200 Accounts Receivable
1300 Inventory
1400 Prepayments
1500 Fixed Assets
1600 Accumulated Depreciation

2000 Liabilities
2100 Accounts Payable
2200 Accrued Expenses
2300 Taxes Payable
2400 Loans and Borrowings

3000 Equity
3100 Share Capital
3200 Retained Earnings

4000 Revenue
4100 Iron Rod Sales
4200 Cement Sales
4300 Other Product Sales

5000 Cost of Sales
5100 Cost of Iron Rods Sold
5200 Cost of Cement Sold
5300 Freight and Landing Costs

6000 Operating Expenses
6100 Salaries and Wages
6110 Employee Salaries
6120 Daily Worker Costs
6200 Transportation Expenses
6210 Diesel/Fuel
6220 Driver Allowances
6230 Hired Truck Expenses
6300 Repairs and Maintenance
6400 Utilities
6500 Administrative Expenses
```

Final posting mappings must be defined in `ACCOUNTING_RULES.md`.

---

# 30. Open Decisions for Companion Specifications

The following must be finalized in dedicated documents:

```text
Inventory costing method
COGS recognition point
Stock reservation trigger
Tax policy
Multi-currency accounting rules
Exchange-rate source
Three-way-match tolerance thresholds
Approval thresholds
Credit approval matrix
Payment refund workflow
Accounting period close process
```

Use:

```text
ACCOUNTING_RULES.md
INVENTORY_RULES.md
APPROVAL_MATRIX.md
STATE_MACHINES.md
```

---

# 31. Agent Implementation Rules

AI agents must:

- Treat this document as the canonical schema reference.
- Use Alembic for all schema changes.
- Preserve domain ownership.
- Use foreign keys and database constraints.
- Add indexes for major query paths.
- Add tests for data invariants.
- Update this document after approved schema changes.
- Implement each feature on its own branch.
- Raise a PR only after tests pass.

Agents must not:

- Introduce duplicate entities for existing concepts.
- Create parallel accounting ledgers.
- Create ad hoc stock-balance logic.
- Store money or quantities as float.
- Bypass journal entries for financial postings.
- Bypass inventory transactions for stock changes.
- Hard-delete posted financial transactions.
- Hard-delete stock movements.
- Allocate more payment than the available payment amount.
- Release more goods than authorized or available.

---

# 32. Final Data Model Principle

The canonical model follows:

```text
Business Documents
→ Drive Transactions

Transactions
→ Drive Accounting and Inventory

Accounting and Inventory
→ Remain Append-Oriented and Auditable

Derived Balances
→ Reconcile to Canonical Transactions
```

Authoritative records:

```text
Accounting:
Journal Entries + Journal Lines

Inventory:
Inventory Transactions

Customer Receivables:
Invoices + Payments + Payment Allocations + Adjustments

Supplier Payables:
Vendor Bills + Supplier Payments + Adjustments
```

This data model is the approved implementation baseline unless superseded by an approved Architecture Decision Record and corresponding migration.
