# IRON & BUILDING MATERIALS ENTERPRISE RESOURCE PLANNING SYSTEM

## Full Product Requirements Document

**Document Type:** Product Requirements Document
**Product:** Iron & Building Materials ERP
**Version:** 1.0
**Status:** Product Definition / Ready for Functional Decomposition
**Prepared By:** Product Management

---

# PART 1 — PRODUCT DEFINITION

## 1. Executive Summary

The Iron & Building Materials Enterprise Resource Planning System is an integrated ERP platform designed for a company that imports, stores, sells, and distributes iron rods and other building materials.

The company currently operates two storage dumps and conducts business activities covering:

* International and local procurement
* Import shipment management
* Supplier management
* Product and inventory management
* Multi-dump stock management
* Customer relationship management
* Quotations
* Sales invoicing
* Online and offline payments
* Partial-payment and credit sales
* Accounts receivable
* Delivery authorization
* Store release
* Transportation
* Company-owned and hired trucks
* Fuel management
* Driver journey advances
* Accounting
* Bank reconciliation
* Human resources
* Employee payroll
* Daily-pay workers
* Fixed assets
* Fleet management
* Machinery maintenance
* Management reporting
* User access control

The platform shall become the organization's central transactional and financial system of record.

The primary design principle is:

> A business transaction should be entered once and automatically update all affected operational, financial, inventory, audit, and reporting records.

---

# 2. Product Vision

To provide a unified enterprise platform that gives the organization real-time control and visibility across procurement, imports, inventory, sales, payments, deliveries, logistics, accounting, employees, workers, assets, and management reporting.

---

# 3. Product Objectives

The system shall:

1. Eliminate fragmented spreadsheets and duplicate data entry.
2. Digitize the full sales-to-cash workflow.
3. Digitize the full procure-to-pay workflow.
4. Maintain accurate stock quantities across multiple dumps.
5. Prevent unauthorized release of goods.
6. Automate payment-triggered delivery authorization.
7. Support controlled credit sales and partial-payment releases.
8. Maintain complete customer and supplier accounts.
9. Provide full double-entry accounting.
10. Support automated and manual bank reconciliation.
11. Track imported goods from purchase through arrival and warehousing.
12. Manage transportation and fuel authorization.
13. Manage company-owned and hired trucks.
14. Process employee payroll.
15. Calculate payments for daily-pay loading workers.
16. Maintain company assets and maintenance schedules.
17. Provide management with real-time dashboards and reporting.
18. Enforce role-based access and transaction approvals.
19. Maintain a complete audit trail of critical activities.
20. Support future expansion into additional warehouses, products, branches, and business units.

---

# 4. Product Scope

The initial product shall include the following Initiatives:

* I-001: Identity, User Access & Administration
* I-002: Master Data, Products & Configuration
* I-003: CRM, Customer Accounts & Credit Management
* I-004: Sales, Quotations, Invoicing & Payments
* I-005: Delivery, Store Release & Dispatch
* I-006: Inventory, Warehousing & Stock Control
* I-007: Procurement, Imports & Supplier Management
* I-008: Accounting, Finance & Bank Reconciliation
* I-009: Transportation, Fleet, Fuel & Logistics
* I-010: Human Resources, Payroll & Daily-Pay Workers
* I-011: Asset & Maintenance Management
* I-012: Approval Workflow, Notifications & Audit
* I-013: Dashboards, Reporting & Business Intelligence

---

# 5. Core Personas

## Management

Requires visibility into financial and operational performance.

## Purchase Manager

Manages RFQs, suppliers, purchase orders, approvals, imports, and procurement performance.

## Customer Care / Sales Assistant

Creates and manages customers, quotations, invoices, and customer enquiries.

## Accountant

Manages financial postings, payments, customer accounts, supplier bills, reconciliation, and financial reporting.

## Store Man / Warehouse Officer

Receives purchased goods and releases approved customer deliveries.

## Transport Manager

Coordinates transport assignments, trucks, drivers, fuel authorizations, and delivery trips.

## HR / Payroll Officer

Manages employees, payroll, and daily-pay worker records.

## Supplier

Provides goods and may receive RFQs and purchase orders.

## Customer / Buyer

Purchases products, receives quotations and invoices, and makes payments.

## Fuel Station

Provides authorized fuel and journey advances under the company's MOU.

## System Administrator

Manages users, roles, permissions, configurations, and master data controls.

---

# 6. High-Level Business Workflow

## Sales-to-Cash

```text
Customer
→ Quotation
→ Customer Acceptance
→ Invoice
→ Payment
→ Full Payment?
    ├── Yes
    │    → Delivery Note
    │
    └── No
         → Partial Payment
         → Credit Release Approval
         → Approved?
              ├── Yes → Delivery Note
              └── No → Hold

→ Store Release
→ Transport Assignment
→ Dispatch
→ Delivery
→ Customer Account Update
→ Accounting
```

## Procure-to-Pay

```text
RFQ
→ Supplier
→ Purchase Order
→ Approval
→ Import / Local Supply
→ Goods Receipt
→ Inventory Update
→ Vendor Bill
→ 3-Way Matching
→ Payment Approval
→ Supplier Payment
→ Bank Reconciliation
```

---

# INITIATIVE I-001 — IDENTITY, USER ACCESS & ADMINISTRATION

## Objective

Provide secure authentication, centralized user management, role-based access control, and application administration.

---

## Epic I-001-E01 — Authentication

### Feature I-001-E01-F01 — User Login

#### User Story

As an authorized system user, I want to log into the ERP securely so that I can access functions assigned to my role.

#### Acceptance Criteria

* User can log in using valid credentials.
* Invalid credentials are rejected.
* Disabled users cannot log in.
* Failed login attempts are recorded.
* Successful login creates a valid session.
* User is redirected to the authorized dashboard after login.

---

### Feature I-001-E01-F02 — Password Management

#### User Story

As a user, I want to securely change or reset my password.

#### Acceptance Criteria

* User can change an existing password.
* Current password must be validated before change.
* Forgotten-password workflow is supported.
* Password complexity policies are configurable.
* Expired reset links cannot be reused.

---

## Epic I-001-E02 — User Management

### Feature I-001-E02-F01 — User Creation

#### User Story

As an administrator, I want to create user accounts for employees and authorized external parties.

#### Acceptance Criteria

* Administrator can create a user.
* User can be linked to an employee, customer, supplier, or external partner.
* Email or username must be unique.
* User can be activated or deactivated.
* Creation activity is recorded in the audit log.

---

### Feature I-001-E02-F02 — User Categories

#### User Story

As an administrator, I want users categorized according to their relationship with the company.

#### Acceptance Criteria

Supported user types include:

* Employee
* Customer
* Supplier
* Fuel station representative
* Transport contractor
* System administrator

A user may only access functions permitted for their user type and assigned roles.

---

## Epic I-001-E03 — Role-Based Access Control

### Feature I-001-E03-F01 — Role Management

#### User Story

As an administrator, I want to define reusable roles so that permissions can be consistently assigned.

#### Acceptance Criteria

* Administrator can create roles.
* Administrator can edit roles.
* Administrator can deactivate roles.
* Existing users retain historical role references for audit purposes.

---

### Feature I-001-E03-F02 — Module Permissions

#### User Story

As an administrator, I want to control which modules each role can access.

#### Acceptance Criteria

Permissions can be configured at:

* Module
* Sub-module
* Feature
* Action

Actions include:

* View
* Create
* Edit
* Delete
* Approve
* Reject
* Post
* Reverse
* Print
* Export

---

## Epic I-001-E04 — Personalized Dashboard Access

### Feature I-001-E04-F01 — Role-Based Module Icons

#### User Story

As a user, I want my dashboard to display only the modules I am authorized to use.

#### Acceptance Criteria

* Unauthorized modules are hidden.
* Each visible module appears as a clickable card or icon.
* Clicking a module opens the appropriate workspace.
* Permission changes are reflected without requiring code changes.

---

# INITIATIVE I-002 — MASTER DATA, PRODUCTS & CONFIGURATION

## Objective

Provide standardized master data for products, units, warehouses, taxes, currencies, categories, and system configurations.

---

## Epic I-002-E01 — Product Categories

### Feature I-002-E01-F01 — Product Category Management

#### User Story

As an inventory administrator, I want to create hierarchical product categories for reporting and control.

#### Acceptance Criteria

The system supports:

```text
Category
→ Sub-category
→ Product
→ Variant
```

* Categories can be created and edited.
* Categories can be deactivated.
* Products retain historical category assignments.

---

## Epic I-002-E02 — Product Management

### Feature I-002-E02-F01 — Product Creation

#### User Story

As an authorized user, I want to create products so they can be purchased, stocked, and sold.

#### Acceptance Criteria

Product record supports:

* Product code
* SKU
* Name
* Description
* Category
* Sub-category
* Brand
* Diameter
* Length
* Grade
* Weight
* Unit of measure
* Purchase price
* Selling price
* Tax category
* Reorder level
* Status

---

### Feature I-002-E02-F02 — Iron Rod Variants

#### User Story

As an inventory user, I want iron rods differentiated by size and technical attributes.

#### Acceptance Criteria

* Diameter is configurable.
* Length is configurable.
* Grade is configurable.
* Each product variant can maintain independent stock quantities.

---

### Feature I-002-E02-F03 — Non-Rod Products

#### User Story

As the business expands, I want the system to support products such as cement.

#### Acceptance Criteria

* Product design is not restricted to iron rods.
* Cement can be measured by bags, kilograms, or other configured units.
* Product-specific attributes can be configured.

---

## Epic I-002-E03 — Units of Measure

### Feature I-002-E03-F01 — Configurable Units

#### User Story

As an administrator, I want to create units of measure suitable for different products.

#### Acceptance Criteria

Supported examples include:

* Rod
* Piece
* Bundle
* Ton
* Kilogram
* Bag
* Pallet

---

### Feature I-002-E03-F02 — Unit Conversion

#### User Story

As an inventory user, I want the system to convert between compatible units.

#### Acceptance Criteria

* Conversion ratios are configurable.
* Product-specific conversions are supported.
* Converted quantities maintain appropriate decimal precision.

---

## Epic I-002-E04 — Warehouse Master

### Feature I-002-E04-F01 — Multi-Dump Configuration

#### User Story

As an administrator, I want to configure the company's two existing dumps and add new warehouses later.

#### Acceptance Criteria

* Multiple warehouses are supported.
* Each warehouse has a unique code.
* Stock is tracked separately by warehouse.
* Warehouses can be activated and deactivated.

---

# INITIATIVE I-003 — CRM, CUSTOMER ACCOUNTS & CREDIT MANAGEMENT

## Objective

Manage customers, customer relationships, credit limits, balances, and account activity.

---

## Epic I-003-E01 — Customer Master

### Feature I-003-E01-F01 — Customer Creation

#### User Story

As a customer care assistant, I want to register new customers.

#### Acceptance Criteria

Customer record supports:

* Individual or company
* Customer name
* Contact person
* Phone
* Email
* Address
* Tax details
* Credit terms
* Credit limit
* Status

---

## Epic I-003-E02 — Customer Account

### Feature I-003-E02-F01 — Customer Ledger

#### User Story

As an accountant, I want every customer to have an account showing financial activity.

#### Acceptance Criteria

Customer account shows:

```text
Opening Balance
+ Invoices
+ Debit Adjustments
- Payments
- Credit Notes
= Closing Balance
```

---

### Feature I-003-E02-F02 — Customer Statement

#### User Story

As an accountant, I want to generate a customer statement for a selected period.

#### Acceptance Criteria

Statement includes:

* Opening balance
* Invoices
* Payments
* Credit notes
* Adjustments
* Closing balance

Statement can be printed or exported.

---

## Epic I-003-E03 — Credit Management

### Feature I-003-E03-F01 — Credit Limit

#### User Story

As management, I want credit limits assigned to customers to control exposure.

#### Acceptance Criteria

* Credit limit is configurable per customer.
* System calculates current exposure.
* System warns when a transaction exceeds the limit.
* Configurable rules determine whether approval is required.

---

### Feature I-003-E03-F02 — Receivables Aging

#### User Story

As an accountant, I want outstanding customer balances aged according to due dates.

#### Acceptance Criteria

Aging buckets support configurations such as:

* Current
* 1–30 days
* 31–60 days
* 61–90 days
* Over 90 days

---

# INITIATIVE I-004 — SALES, QUOTATIONS, INVOICING & PAYMENTS

## Objective

Manage the complete sales cycle from customer enquiry through quotation, invoicing, payment, and delivery eligibility.

---

## Epic I-004-E01 — Quotation Management

### Feature I-004-E01-F01 — Create Quotation

#### User Story

As a customer care or sales user, I want to create a quotation for a customer.

#### Acceptance Criteria

Quotation contains:

* Customer
* Quotation date
* Expiry date
* Product
* Quantity
* Unit
* Unit price
* Discount
* Tax
* Delivery terms
* Terms and conditions

Total is calculated automatically.

---

### Feature I-004-E01-F02 — Quotation Status

#### User Story

As a sales user, I want to track quotation progress.

#### Acceptance Criteria

Statuses include:

* Draft
* Sent
* Accepted
* Rejected
* Expired
* Converted
* Cancelled

---

### Feature I-004-E01-F03 — Quotation Conversion

#### User Story

As a sales user, I want to convert an accepted quotation into an invoice.

#### Acceptance Criteria

* Customer information is copied.
* Product lines are copied.
* Quantities are copied.
* Prices and discounts are copied.
* Original quotation is marked Converted.
* Link between invoice and quotation is retained.

---

## Epic I-004-E02 — Sales Invoice Management

### Feature I-004-E02-F01 — Invoice Creation

#### User Story

As an authorized sales or accounting user, I want to create a sales invoice.

#### Acceptance Criteria

Invoice can originate from:

* Accepted quotation
* Direct invoice creation

Invoice contains:

* Invoice number
* Customer
* Date
* Due date
* Products
* Quantities
* Prices
* Taxes
* Total
* Amount paid
* Outstanding amount

---

### Feature I-004-E02-F02 — Invoice Status

#### Acceptance Criteria

Statuses include:

* Draft
* Posted
* Unpaid
* Partially Paid
* Paid
* Overdue
* Cancelled

---

## Epic I-004-E03 — Online Payment

### Feature I-004-E03-F01 — Payment Provider Integration

#### User Story

As a customer, I want to pay an invoice through an online payment provider.

#### Acceptance Criteria

* Customer can initiate payment.
* Payment transaction reference is generated.
* Payment provider confirmation is validated.
* Successful payment creates a payment record.
* Duplicate confirmations do not duplicate payments.
* Invoice balance is recalculated.

---

## Epic I-004-E04 — Bank Payment Registration

### Feature I-004-E04-F01 — Manual Payment Registration

#### User Story

As an accountant, I want to apply a customer's bank transfer to an invoice.

#### Acceptance Criteria

* Accountant selects customer.
* Accountant records amount.
* Accountant records bank.
* Accountant records reference.
* Payment can be allocated to one or more invoices.
* Invoice balances update immediately after posting.

---

## Epic I-004-E05 — Partial Payments

### Feature I-004-E05-F01 — Partial Invoice Allocation

#### User Story

As an accountant, I want an invoice to receive partial payment.

#### Acceptance Criteria

Example:

```text
Invoice: ₦10,000,000
Payment: ₦7,000,000
Outstanding: ₦3,000,000
```

System shall:

* Mark invoice Partially Paid.
* Maintain outstanding balance.
* Update customer receivable balance.
* Prevent automatic unrestricted delivery unless credit approval exists.

---

## Epic I-004-E06 — Delivery Eligibility

### Feature I-004-E06-F01 — Fully Paid Invoice

#### User Story

As the business, I want fully paid goods automatically eligible for release.

#### Acceptance Criteria

When invoice balance becomes zero:

* Invoice is marked Paid.
* Delivery authorization becomes valid.
* Delivery note can be automatically generated.
* No additional credit approval is required.

---

### Feature I-004-E06-F02 — Partially Paid Invoice

#### User Story

As management, I want goods sold on partial payment to require approval before release.

#### Acceptance Criteria

* Partial payment creates a credit release request.
* Delivery remains blocked until approval.
* Approver can approve or reject.
* Approved outstanding balance remains in accounts receivable.
* Approved transaction generates delivery eligibility.

---

# INITIATIVE I-005 — DELIVERY, STORE RELEASE & DISPATCH

## Objective

Control the physical release of goods and prevent unauthorized stock movement.

---

## Epic I-005-E01 — Delivery Note

### Feature I-005-E01-F01 — Generate Delivery Note

#### User Story

As the system, I want to generate a delivery note when an invoice qualifies for delivery.

#### Acceptance Criteria

A delivery note can be created when:

* Invoice is fully paid, or
* Partial payment release has been approved.

Delivery note includes:

* Customer
* Invoice
* Product
* Quantity
* Warehouse
* Delivery address
* Delivery status

---

## Epic I-005-E02 — Store Release

### Feature I-005-E02-F01 — Electronic Goods Release

#### User Story

As a Store Man, I want to release goods electronically before they physically leave the dump.

#### Acceptance Criteria

Store Man must verify:

* Delivery note
* Product
* Quantity
* Warehouse

Before release:

* Delivery note must be valid.
* Delivery must not be cancelled.
* Requested stock must be available.

On confirmation:

* Release transaction is created.
* Inventory is deducted.
* User and timestamp are recorded.

---

### Feature I-005-E02-F02 — Partial Release

#### User Story

As a Store Man, I want to partially release a delivery when operationally necessary.

#### Acceptance Criteria

* Partial quantity cannot exceed authorized quantity.
* Remaining quantity remains pending.
* Each release is independently recorded.
* Delivery is marked complete only when full authorized quantity is released.

---

## Epic I-005-E03 — Dispatch

### Feature I-005-E03-F01 — Dispatch Confirmation

#### User Story

As a logistics user, I want to mark released goods as dispatched.

#### Acceptance Criteria

Dispatch record includes:

* Delivery note
* Truck
* Driver
* Dispatch date
* Dispatch time

Status changes from Released to Dispatched.

---

# INITIATIVE I-006 — INVENTORY, WAREHOUSING & STOCK CONTROL

## Objective

Maintain accurate stock balances and complete visibility of inventory across multiple dumps.

---

## Epic I-006-E01 — Stock Ledger

### Feature I-006-E01-F01 — Inventory Transaction Ledger

#### User Story

As an inventory manager, I want every stock movement recorded.

#### Acceptance Criteria

Supported transaction types include:

* Purchase receipt
* Customer release
* Warehouse transfer
* Adjustment
* Return
* Damage
* Stock count adjustment

Each transaction records:

* Product
* Quantity
* Source warehouse
* Destination warehouse where applicable
* Reference
* User
* Timestamp

---

## Epic I-006-E02 — Stock Balance

### Feature I-006-E02-F01 — Stock by Warehouse

#### User Story

As a user, I want to see product quantities available at each dump.

#### Acceptance Criteria

System displays:

* Physical quantity
* Reserved quantity
* Available quantity

for each warehouse.

---

## Epic I-006-E03 — Stock Transfer

### Feature I-006-E03-F01 — Inter-Warehouse Transfer

#### User Story

As an inventory manager, I want to transfer stock between dumps.

#### Acceptance Criteria

Workflow:

```text
Transfer Request
→ Approval if required
→ Source Issue
→ In Transit
→ Destination Receipt
```

Stock is not duplicated during transfer.

---

## Epic I-006-E04 — Stock Count

### Feature I-006-E04-F01 — Physical Inventory Count

#### User Story

As an inventory manager, I want to conduct stock counts and reconcile physical differences.

#### Acceptance Criteria

* Count session can be created.
* Expected quantity can be controlled based on permissions.
* Physical quantity is entered.
* Variance is calculated.
* Adjustment requires authorization where configured.

---

## Epic I-006-E05 — Stock Reservation

### Feature I-006-E05-F01 — Reserve Stock

#### User Story

As the business, I want stock reserved for qualified customer transactions.

#### Acceptance Criteria

* Reservation does not immediately reduce physical stock.
* Reserved quantity reduces available quantity.
* Reservation is released when cancelled or fulfilled.

---

# INITIATIVE I-007 — PROCUREMENT, IMPORTS & SUPPLIER MANAGEMENT

## Objective

Manage supplier relationships and the complete procurement cycle.

---

## Epic I-007-E01 — Supplier Management

### Feature I-007-E01-F01 — Supplier Master

#### Acceptance Criteria

Supplier record includes:

* Supplier code
* Name
* Contact details
* Country
* Currency
* Payment terms
* Bank details
* Tax information
* Status

---

## Epic I-007-E02 — Request for Quotation

### Feature I-007-E02-F01 — Create RFQ

#### User Story

As a Purchase Manager, I want to create an RFQ for required products.

#### Acceptance Criteria

RFQ includes:

* Supplier
* Products
* Quantity
* Expected arrival
* Currency
* Delivery terms

---

## Epic I-007-E03 — Purchase Orders

### Feature I-007-E03-F01 — Convert RFQ to PO

#### User Story

As a Purchase Manager, I want to convert a selected RFQ into a binding purchase order.

#### Acceptance Criteria

* Supplier and products are transferred.
* Quantities and agreed prices are transferred.
* Purchase Order receives unique number.
* RFQ maintains link to PO.

---

### Feature I-007-E03-F02 — Purchase Approval

#### User Story

As management, I want high-value purchase orders to require approval.

#### Acceptance Criteria

* Approval thresholds are configurable.
* System identifies appropriate approver.
* PO cannot be confirmed before required approval.
* Approval history is retained.

---

## Epic I-007-E04 — Import Management

### Feature I-007-E04-F01 — Import Shipment Tracking

#### User Story

As a Purchase Manager, I want to track imported stock from supplier to warehouse.

#### Acceptance Criteria

Shipment records support:

* PO
* Supplier
* Country of origin
* Vessel
* Container
* Bill of lading
* Departure date
* ETA
* Arrival date
* Port
* Clearing agent

---

### Feature I-007-E04-F02 — Landed Cost

#### User Story

As an accountant, I want import-related expenses allocated to products.

#### Acceptance Criteria

Landed cost can include:

* Product purchase cost
* Freight
* Insurance
* Customs
* Clearing
* Port charges
* Other import costs

Allocation methodology is configurable.

---

## Epic I-007-E05 — Goods Receipt

### Feature I-007-E05-F01 — Receive Purchased Goods

#### User Story

As a warehouse officer, I want to receive products against a PO.

#### Acceptance Criteria

System supports:

* Full receipt
* Partial receipt
* Over receipt subject to policy
* Under receipt
* Damaged quantity
* Rejected quantity

Confirmed accepted quantities update inventory.

---

## Epic I-007-E06 — Vendor Bill

### Feature I-007-E06-F01 — Create Vendor Bill

#### User Story

As an accountant, I want to record supplier invoices against purchases.

#### Acceptance Criteria

Vendor Bill can be linked to:

* Supplier
* PO
* Goods receipt

---

## Epic I-007-E07 — Three-Way Matching

### Feature I-007-E07-F01 — PO/Receipt/Bill Matching

#### User Story

As an accountant, I want the system to identify procurement discrepancies before supplier payment.

#### Acceptance Criteria

System compares:

```text
Purchase Order
vs
Goods Received
vs
Vendor Bill
```

System detects:

* Quantity variance
* Price variance
* Billing variance

Material exceptions require resolution or approval.

---

# INITIATIVE I-008 — ACCOUNTING, FINANCE & BANK RECONCILIATION

## Objective

Provide a fully functional double-entry accounting environment integrated with all operational modules.

---

## Epic I-008-E01 — Chart of Accounts

### Feature I-008-E01-F01 — Account Management

#### User Story

As an accountant, I want to configure the Chart of Accounts.

#### Acceptance Criteria

Account classifications include:

* Assets
* Liabilities
* Equity
* Revenue
* Cost of Sales
* Expenses

Accounts can be activated and deactivated without deleting historical postings.

---

## Epic I-008-E02 — General Ledger

### Feature I-008-E02-F01 — Automated Journal Posting

#### User Story

As an accountant, I want operational transactions to generate accounting entries automatically.

#### Acceptance Criteria

Examples include:

Sales invoice:

```text
Dr Accounts Receivable
Cr Sales Revenue
```

Customer payment:

```text
Dr Bank
Cr Accounts Receivable
```

Vendor bill:

```text
Dr Inventory/Expense
Cr Accounts Payable
```

Supplier payment:

```text
Dr Accounts Payable
Cr Bank
```

---

## Epic I-008-E03 — Manual Journals

### Feature I-008-E03-F01 — Journal Entry

#### User Story

As an authorized accountant, I want to create manual journals.

#### Acceptance Criteria

* Total debit must equal total credit.
* Journal may require approval.
* Posted journals cannot be directly deleted.
* Corrections are made using reversal or adjusting entries.

---

## Epic I-008-E04 — Accounts Receivable

### Features

* Customer balances
* Invoice aging
* Payment allocation
* Credit notes
* Customer statements
* Bad debt adjustments subject to approval

---

## Epic I-008-E05 — Accounts Payable

### Features

* Vendor bills
* Supplier balances
* Due dates
* Payment registration
* Supplier statements
* Payables aging

---

## Epic I-008-E06 — Bank Management

### Feature I-008-E06-F01 — Bank Accounts

#### Acceptance Criteria

* Multiple company bank accounts are supported.
* Each bank account links to a General Ledger account.
* Payments and receipts identify affected bank accounts.

---

## Epic I-008-E07 — Bank Statement Import

### Feature I-008-E07-F01 — Import Statement

#### User Story

As an accountant, I want to import bank statements for reconciliation.

#### Acceptance Criteria

Supported initial formats:

* CSV
* XLSX

Import process validates:

* Date
* Reference
* Description
* Debit
* Credit
* Balance where supplied

Duplicate statement lines are detected.

---

## Epic I-008-E08 — Bank Reconciliation

### Feature I-008-E08-F01 — Automatic Matching

#### Acceptance Criteria

System suggests matches using:

* Amount
* Date
* Reference
* Customer
* Supplier

Accountant can confirm or reject suggestions.

---

### Feature I-008-E08-F02 — Manual Reconciliation

#### Acceptance Criteria

* Accountant can manually match unmatched statement entries.
* Bank charges can be posted.
* Unknown transactions remain unresolved until investigated.
* Reconciliation history is retained.

---

## Epic I-008-E09 — Financial Statements

### Features

System shall produce:

* Trial Balance
* General Ledger
* Profit and Loss
* Balance Sheet
* Cash Flow Statement
* Receivables Aging
* Payables Aging

---

# INITIATIVE I-009 — TRANSPORTATION, FLEET, FUEL & LOGISTICS

## Objective

Manage customer delivery transportation from truck assignment through fuel authorization and trip completion.

---

## Epic I-009-E01 — Transport Job

### Feature I-009-E01-F01 — Create Transport Job

#### User Story

As a Transport Manager, I want to create a transport job for a delivery.

#### Acceptance Criteria

Transport job links to:

* Delivery note
* Customer
* Destination
* Products
* Quantity
* Truck
* Driver

---

## Epic I-009-E02 — Truck Types

### Feature I-009-E02-F01 — Company Truck

Company-owned trucks are selected from the fleet register.

### Feature I-009-E02-F02 — Hired Truck

#### Acceptance Criteria

Hired truck records support:

* Truck registration
* Owner
* Driver
* Agreed rate
* Contact information

---

## Epic I-009-E03 — Fuel Calculation

### Feature I-009-E03-F01 — Fuel Requirement

#### User Story

As a Transport Manager, I want to record the fuel required for each trip.

#### Acceptance Criteria

Fuel requirement records:

* Trip
* Truck
* Destination
* Approved quantity
* Fuel type
* Estimated cost

---

## Epic I-009-E04 — Fuel Authorization

### Feature I-009-E04-F01 — Fuel Station Instruction

#### User Story

As a Transport Manager, I want to authorize the partner fuel station to supply fuel and journey money.

#### Acceptance Criteria

Authorization includes:

* Unique authorization number
* Truck
* Driver
* Trip
* Fuel quantity
* Fuel value
* Cash advance amount

Fuel station cannot record a transaction above authorized limits without approval.

---

## Epic I-009-E05 — Driver Journey Advance

### Feature I-009-E05-F01 — Record Advance

#### Acceptance Criteria

* Cash advanced by fuel station is recorded separately from fuel.
* Advance is linked to driver and trip.
* Company liability to fuel station includes the advance.

---

## Epic I-009-E06 — Fuel Station Reimbursement

### Feature I-009-E06-F01 — Statement Reconciliation

#### User Story

As an accountant, I want to reconcile the fuel station's statement against authorized transactions.

#### Acceptance Criteria

System compares:

* Fuel authorizations
* Fuel supplied
* Driver advances
* Fuel station invoice/statement

Discrepancies are flagged.

---

# INITIATIVE I-010 — HUMAN RESOURCES, PAYROLL & DAILY-PAY WORKERS

## Objective

Manage formal employees and non-employee daily-pay loading workers.

---

## Epic I-010-E01 — Employee Management

### Feature I-010-E01-F01 — Employee Record

#### Acceptance Criteria

Employee profile includes:

* Employee ID
* Personal details
* Department
* Position
* Hire date
* Salary
* Bank details
* Tax details
* Pension details
* Employment status

---

## Epic I-010-E02 — Payroll

### Feature I-010-E02-F01 — Payroll Calculation

#### User Story

As a payroll officer, I want payroll automatically calculated.

#### Acceptance Criteria

Payroll supports:

```text
Basic Salary
+ Allowances
+ Bonuses
- Tax
- Pension
- Loans
- Deductions
= Net Pay
```

---

### Feature I-010-E02-F02 — Payroll Posting

#### Acceptance Criteria

Approved payroll generates accounting entries.

Payroll cannot be paid before required approval.

---

### Feature I-010-E02-F03 — Payslip

#### Acceptance Criteria

Employee payslip shows:

* Earnings
* Deductions
* Net pay
* Payroll period

---

## Epic I-010-E03 — Daily-Pay Worker Management

### Feature I-010-E03-F01 — Worker Registration

#### User Story

As HR, I want to register casual daily-pay workers separately from employees.

#### Acceptance Criteria

* Worker is not treated as a full employee.
* Worker record maintains identification and payment information.
* Worker can be activated or deactivated.

---

## Epic I-010-E04 — Loading Activity

### Feature I-010-E04-F01 — Record Loading Work

#### User Story

As a supervisor, I want to record the number of rods loaded by workers.

#### Acceptance Criteria

Record includes:

* Loading transaction
* Truck
* Product
* Quantity
* Workers
* Rate
* Date

---

### Feature I-010-E04-F02 — Calculate Worker Pay

#### Acceptance Criteria

The calculation follows configured business rules.

Example:

```text
Eligible Quantity × Rate = Worker Earnings
```

System supports configurable allocation rules where multiple workers participate.

---

# INITIATIVE I-011 — ASSET & MAINTENANCE MANAGEMENT

## Objective

Maintain control over company-owned assets and preventive maintenance activities.

---

## Epic I-011-E01 — Asset Register

### Feature I-011-E01-F01 — Asset Creation

#### Acceptance Criteria

Asset record contains:

* Asset number
* Category
* Description
* Acquisition date
* Cost
* Supplier
* Location
* Custodian
* Useful life
* Depreciation method
* Status

---

## Epic I-011-E02 — Fleet Assets

### Feature I-011-E02-F01 — Truck Asset

#### Acceptance Criteria

Truck record includes:

* Registration
* Make
* Model
* Chassis number
* Engine number
* Year
* Acquisition cost
* Insurance
* Roadworthiness
* Mileage
* Status

---

## Epic I-011-E03 — Depreciation

### Feature I-011-E03-F01 — Depreciation Calculation

#### Acceptance Criteria

* Depreciation policy is configurable.
* System calculates scheduled depreciation.
* Approved depreciation automatically posts accounting journals.

---

## Epic I-011-E04 — Maintenance Schedule

### Feature I-011-E04-F01 — Preventive Maintenance

#### Acceptance Criteria

Maintenance can be scheduled by:

* Date
* Mileage
* Operating hours
* Usage

System identifies upcoming, due, and overdue maintenance.

---

### Feature I-011-E04-F02 — Maintenance Work Order

#### Acceptance Criteria

Work order records:

* Asset
* Maintenance activity
* Vendor
* Technician
* Parts
* Labour
* Cost
* Start date
* Completion date

---

# INITIATIVE I-012 — APPROVAL WORKFLOW, NOTIFICATIONS & AUDIT

## Objective

Provide a centralized governance framework across all sensitive ERP transactions.

---

## Epic I-012-E01 — Approval Engine

### Feature I-012-E01-F01 — Configurable Approval Rules

#### User Story

As an administrator, I want to configure approval workflows without changing application code.

#### Acceptance Criteria

Approval rules support:

* Transaction type
* Amount
* Percentage
* Role
* Department
* Customer credit exposure

---

### Feature I-012-E01-F02 — Multi-Level Approval

#### Acceptance Criteria

Supported patterns include:

* Single approval
* Sequential approval
* Multi-level approval
* Parallel approval

---

## Epic I-012-E02 — Approval Use Cases

The approval engine shall support:

* Purchase orders
* Partially paid delivery releases
* Credit limit overrides
* Exceptional discounts
* Vendor payments
* Manual journals
* Stock adjustments
* Asset disposal
* Payroll
* Daily worker payments

---

## Epic I-012-E03 — Notifications

### Feature I-012-E03-F01 — In-App Notifications

#### Acceptance Criteria

Notifications are generated for relevant events including:

* Approval requested
* Approval completed
* Payment received
* Delivery note ready
* Goods released
* PO approved
* Stock low
* Vendor bill mismatch
* Maintenance due
* Invoice overdue

---

## Epic I-012-E04 — Audit Trail

### Feature I-012-E04-F01 — Transaction Audit

#### User Story

As an auditor, I want critical actions recorded so transactions can be reconstructed.

#### Acceptance Criteria

Audit record contains:

* User
* Action
* Date
* Time
* Entity
* Transaction reference
* Old value where applicable
* New value where applicable

---

### Feature I-012-E04-F02 — Financial Record Protection

#### Acceptance Criteria

Posted financial records cannot be permanently deleted.

Corrections use:

* Cancellation
* Reversal
* Adjustment

Historical record remains visible.

---

# INITIATIVE I-013 — DASHBOARDS, REPORTING & BUSINESS INTELLIGENCE

## Objective

Provide operational users and management with real-time insight into business performance.

---

## Epic I-013-E01 — Executive Dashboard

### Feature I-013-E01-F01 — Management KPIs

#### Acceptance Criteria

Dashboard can display:

* Today's sales
* Monthly sales
* Gross profit
* Accounts receivable
* Accounts payable
* Cash and bank
* Inventory value
* Pending deliveries
* Pending approvals
* Outstanding POs
* Transport cost
* Fuel cost
* Payroll cost

Widgets are clickable where underlying detailed records exist.

---

## Epic I-013-E02 — Sales Reports

Reports include:

* Sales by period
* Sales by product
* Sales by customer
* Sales by salesperson
* Sales by warehouse
* Quotation conversion
* Sales margin

---

## Epic I-013-E03 — Inventory Reports

Reports include:

* Stock balance
* Stock by dump
* Stock movement
* Stock valuation
* Low stock
* Fast-moving products
* Slow-moving products
* Stock adjustment history

---

## Epic I-013-E04 — Procurement Reports

Reports include:

* Purchases by supplier
* RFQ status
* Purchase orders
* Outstanding PO quantities
* Goods receipt
* Purchase price variance
* 3-way match exceptions

---

## Epic I-013-E05 — Customer Reports

Reports include:

* Customer statements
* Outstanding invoices
* Receivables aging
* Payment history
* Credit exposure
* Customer sales history

---

## Epic I-013-E06 — Finance Reports

Reports include:

* Trial Balance
* Profit and Loss
* Balance Sheet
* Cash Flow Statement
* General Ledger
* Receivables Aging
* Payables Aging
* Bank Reconciliation Status

---

## Epic I-013-E07 — Logistics Reports

Reports include:

* Number of trips
* Deliveries completed
* Delivery turnaround time
* Fuel consumption
* Fuel cost per trip
* Hired truck expenses
* Truck utilization
* Driver advances

---

## Epic I-013-E08 — HR Reports

Reports include:

* Employee register
* Payroll summary
* Department payroll cost
* Daily worker earnings
* Loading labour cost

---

## Epic I-013-E09 — Asset Reports

Reports include:

* Fixed asset register
* Net book value
* Depreciation
* Maintenance history
* Upcoming maintenance
* Maintenance cost
* Fleet availability

---

# PART 2 — CROSS-FUNCTIONAL BUSINESS RULES

## 7. Sales Release Rules

### BR-SALES-001

A fully paid invoice does not require additional credit approval for goods release.

### BR-SALES-002

A partially paid invoice requires approval before goods can be released.

### BR-SALES-003

The unpaid balance of an approved partial-payment transaction remains a customer receivable.

### BR-SALES-004

A Store Man cannot release goods without a valid delivery authorization.

### BR-SALES-005

A Store Man cannot release more than the quantity authorized.

### BR-SALES-006

Goods physically leaving the warehouse must have been released in the system.

---

# 8. Inventory Rules

### BR-INV-001

Inventory shall be maintained by warehouse.

### BR-INV-002

Physical stock shall not become negative unless specifically enabled by an authorized system configuration.

### BR-INV-003

Every inventory movement must reference a valid source transaction.

### BR-INV-004

A confirmed store release reduces physical inventory.

---

# 9. Procurement Rules

### BR-PROC-001

Purchase Orders above configured thresholds require approval.

### BR-PROC-002

Goods receipt updates inventory only after warehouse confirmation.

### BR-PROC-003

Vendor bills shall support 3-way matching.

### BR-PROC-004

Material 3-way matching discrepancies require resolution or authorized override.

---

# 10. Accounting Rules

### BR-ACC-001

Financial transactions must comply with double-entry accounting.

### BR-ACC-002

Total journal debits must equal total journal credits.

### BR-ACC-003

Posted accounting transactions cannot be permanently deleted.

### BR-ACC-004

Operational transactions should automatically generate accounting entries where applicable.

### BR-ACC-005

Every subledger transaction must reconcile to its controlling General Ledger account.

---

# 11. Transport Rules

### BR-TRN-001

Every customer delivery may have zero, one, or more transport jobs depending on operational requirements.

### BR-TRN-002

Fuel authorization must reference a valid transport job.

### BR-TRN-003

Fuel station transactions must not exceed authorized quantities and cash advances without approval.

### BR-TRN-004

Fuel and journey advances supplied by the partner station create a company liability until reimbursed.

---

# 12. Payroll Rules

### BR-HR-001

Employees and daily-pay workers shall be managed as separate worker classes.

### BR-HR-002

Daily-pay workers shall not automatically receive employee benefits.

### BR-HR-003

Daily worker earnings are calculated from approved work records.

### BR-HR-004

Payroll and daily-worker payments require appropriate authorization before payment.

---

# PART 3 — NON-FUNCTIONAL REQUIREMENTS

## 13. Security

The system shall provide:

* Secure authentication
* Role-based authorization
* Least-privilege access
* Encryption in transit
* Encryption of sensitive data at rest where applicable
* Session timeout
* Password security
* Audit logging
* Access logging

---

# 14. Performance

Normal transactional screens should respond within acceptable interactive response times under expected production load.

The architecture shall support:

* Concurrent users
* Growing transaction volume
* Additional warehouses
* Additional branches
* Additional products
* Increasing historical records

---

# 15. Availability

The production platform should target a minimum service availability suitable for a business-critical ERP environment.

Backup and recovery mechanisms shall be implemented for:

* Database
* Documents
* Configuration
* Financial records

---

# 16. Data Integrity

The platform shall enforce:

* Referential integrity
* Transaction consistency
* Unique document numbering
* Idempotent payment processing
* Controlled financial postings
* Controlled inventory transactions

---

# 17. Auditability

Critical records shall maintain:

* Created by
* Created at
* Modified by
* Modified at

Sensitive workflows shall additionally retain complete approval and status histories.

---

# 18. Search

Users should be able to search permitted records using relevant identifiers including:

* Customer
* Supplier
* Product
* Invoice
* Quotation
* Purchase Order
* Delivery Note
* Payment reference
* Truck registration
* Driver
* Asset number

---

# 19. Document Numbering

The system shall support configurable numbering sequences for:

* Quotations
* Sales Invoices
* Payments
* Delivery Notes
* Store Releases
* RFQs
* Purchase Orders
* Goods Receipts
* Vendor Bills
* Transport Jobs
* Fuel Authorizations
* Journal Entries
* Assets
* Employees

---

# PART 4 — END-TO-END ACCEPTANCE SCENARIOS

## Scenario 1 — Fully Paid Sale

Given a valid customer and available stock,

When:

1. A quotation is created.
2. The quotation is accepted.
3. The quotation is converted to an invoice.
4. The customer pays the full invoice.

Then:

* Payment is recorded.
* Invoice becomes Paid.
* Customer balance is updated.
* Delivery note becomes available.
* No credit approval is required.
* Store Man can release the authorized quantity.
* Stock is deducted when the goods are released.
* Relevant accounting entries are created.
* Transaction appears in reports and audit logs.

---

## Scenario 2 — Partial Payment Sale

Given an invoice of ₦10,000,000,

When the customer pays ₦7,000,000,

Then:

* Invoice becomes Partially Paid.
* Outstanding balance is ₦3,000,000.
* Goods cannot be released automatically.
* Credit release approval is created.

When an authorized manager approves the release:

* Delivery authorization is enabled.
* Store Man can release the goods.
* ₦3,000,000 remains in Accounts Receivable.
* Customer statement shows the outstanding balance.

---

## Scenario 3 — Bank Transfer Payment

When a customer transfers money directly to the company bank:

* Accountant records or identifies the payment.
* Accountant selects the customer.
* Accountant allocates the payment to an invoice.
* Invoice balance is recalculated.
* Fully paid invoice becomes delivery-eligible.
* Partial payment follows the credit-release process.
* Bank transaction can subsequently be reconciled.

---

## Scenario 4 — Procurement

When the Purchase Manager creates an RFQ and converts it to a PO:

* Required approval is evaluated.
* Approved PO becomes active.
* Incoming shipment can be tracked.
* Warehouse receives delivered goods.
* Inventory increases based on accepted quantity.
* Accountant creates Vendor Bill.
* System performs 3-way matching.
* Approved supplier payment reduces Accounts Payable.
* Bank transaction can be reconciled.

---

## Scenario 5 — Fuel Station Transaction

When a transport job is created:

* Transport Manager assigns truck and driver.
* Fuel requirement is calculated.
* Fuel authorization is issued.
* Fuel station supplies authorized fuel.
* Fuel station may provide authorized driver journey cash.
* Company liability to fuel station is created.
* Statement can be reconciled.
* Accountant pays fuel station.
* Accounting and bank records are updated.

---

## Scenario 6 — Daily Worker Payment

When workers load iron rods:

* Loading activity is recorded.
* Participating workers are identified.
* Eligible quantity is recorded.
* Applicable rate is applied.
* Earnings are calculated.
* Supervisor verifies activity.
* Payment is approved.
* Worker is paid.
* Labour expense is posted to accounting.

---

# PART 5 — PRODUCT SUCCESS CRITERIA

The first production release shall be considered functionally successful when:

1. Users can only access modules permitted by their roles.
2. Products and variants can be configured.
3. Inventory can be managed separately across the two dumps.
4. Quotations can be converted to invoices.
5. Full and partial invoice payments are supported.
6. Online and bank-transfer payments are supported.
7. Fully paid invoices can proceed to delivery without credit approval.
8. Partial-payment deliveries require approval.
9. Store personnel must electronically release goods before physical supply.
10. Stock balances update correctly after releases and receipts.
11. RFQs can be converted to approved purchase orders.
12. Goods receipts update inventory.
13. Vendor bills support 3-way matching.
14. Supplier payments update Accounts Payable.
15. Customer payments update Accounts Receivable.
16. Double-entry accounting remains balanced.
17. Bank statements can be imported and reconciled.
18. Company and hired trucks can be managed.
19. Fuel and journey advances can be authorized and reconciled.
20. Employees can be processed through payroll.
21. Daily-pay workers can be paid based on approved loading activity.
22. Assets and maintenance schedules can be managed.
23. Management can access operational and financial dashboards.
24. Critical transactions maintain complete audit histories.

---

# PART 6 — RECOMMENDED DELIVERY SEQUENCE

The recommended implementation order is:

## Phase 1 — Platform Foundation

* Identity
* Users
* Roles
* Permissions
* Master data
* Products
* Units
* Warehouses

## Phase 2 — Sales and Inventory Core

* Customers
* Quotations
* Invoices
* Payments
* Inventory
* Delivery notes
* Store releases

## Phase 3 — Accounting Core

* Chart of Accounts
* General Ledger
* Accounts Receivable
* Accounts Payable
* Banking
* Reconciliation

## Phase 4 — Procurement and Imports

* Suppliers
* RFQ
* Purchase Orders
* Approvals
* Import shipments
* Goods receipt
* Vendor bills
* 3-way matching

## Phase 5 — Transportation and Logistics

* Transport jobs
* Fleet
* Hired trucks
* Fuel authorization
* Driver advances
* Fuel station reconciliation

## Phase 6 — HR and Payroll

* Employee records
* Payroll
* Daily-pay workers
* Loading activities

## Phase 7 — Assets and Maintenance

* Asset register
* Depreciation
* Fleet assets
* Preventive maintenance

## Phase 8 — Analytics and Optimization

* Executive dashboards
* Advanced reporting
* KPI monitoring
* Operational analytics
* Management decision support

---

# PART 7 — PRODUCT ROADMAP CONCLUSION

The ERP should be developed as an integrated transactional platform rather than a collection of isolated modules.

The dependencies between Sales, Inventory, Accounting, Procurement, Logistics, HR, and Asset Management must therefore be designed around shared business events.

For example:

```text
PAYMENT RECEIVED
       │
       ├── Update Invoice
       ├── Update Customer Account
       ├── Post Accounting Entry
       ├── Evaluate Delivery Eligibility
       ├── Generate Approval if Required
       ├── Generate Delivery Note if Eligible
       ├── Notify Relevant Users
       └── Update Management Dashboard
```

Similarly:

```text
GOODS RELEASED
       │
       ├── Validate Delivery Authorization
       ├── Create Store Release
       ├── Reduce Warehouse Inventory
       ├── Update Delivery Status
       ├── Update Sales Fulfilment
       ├── Trigger Logistics Workflow
       ├── Record Audit Event
       └── Update Reporting
```

