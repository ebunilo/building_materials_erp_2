# ACCOUNTING_RULES.md
# Iron & Building Materials ERP — Accounting Rules & Posting Specification

**Version:** 1.0  
**Status:** Approved Accounting Baseline  
**Architecture:** Modular Monolith  
**Database:** PostgreSQL 16+  
**Applies To:** Accounting, Sales, Payments, Inventory, Procurement, Imports, Payroll, Assets, Logistics

---

# 1. Purpose

This document defines the authoritative accounting rules for the ERP. All modules that create a financial effect must use the Accounting module's posting services.

Core principles:

- Double-entry bookkeeping is mandatory.
- Every posted journal must balance.
- Posted financial records are immutable.
- Corrections use reversals, credit notes, debit notes, or adjusting journals.
- Subledgers must reconcile to their control accounts.
- Every posting must retain its originating business transaction.
- Monetary values use `NUMERIC/Decimal`, never floating point.

```text
Operational Event
    ↓
Validated Business Transaction
    ↓
Accounting Posting Service
    ↓
Balanced Journal
    ↓
General Ledger
    ↓
Financial Statements
```

---

# 2. Accounting Module Ownership

The Accounting module owns:

```text
Chart of Accounts
Journal Entries
Journal Lines
General Ledger
Accounts Receivable
Accounts Payable
Fiscal Years
Accounting Periods
Posting Rules
Control Accounts
Financial Statements
Reversals
```

Other modules must not directly manipulate journal tables or General Ledger balances.

---

# 3. Core Double-Entry Invariant

For every POSTED journal:

```text
SUM(Debits) = SUM(Credits)
```

A journal that does not balance must not be posted.

Only `POSTED` journals affect financial statements.

Journal statuses:

```text
DRAFT
PENDING_APPROVAL
POSTED
REVERSED
CANCELLED
```

---

# 4. Chart of Accounts Baseline

```text
1000 Assets
1100 Cash and Bank
1110 Petty Cash
1120 Main Bank Account
1130 Collection Bank Account

1200 Accounts Receivable
1210 Trade Debtors

1300 Inventory
1310 Iron Rod Inventory
1320 Cement Inventory
1330 Goods in Transit

1400 Prepayments

1500 Fixed Assets
1510 Land
1520 Buildings
1530 Trucks
1540 Machinery
1550 Office Equipment

1600 Accumulated Depreciation

2000 Liabilities
2100 Accounts Payable
2110 Trade Creditors
2120 Goods Received Not Invoiced (GRNI)
2130 Fuel Station Payable
2140 Payroll Payable
2150 Daily Worker Payable
2160 Customer Deposits / Unapplied Receipts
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
4400 Sales Returns / Contra Revenue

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
6600 Inventory Adjustment Loss
6700 Depreciation Expense
6800 Bank Charges
6900 Foreign Exchange Loss

7000 Other Income
7100 Inventory Adjustment Gain
7200 Foreign Exchange Gain
```

The Chart of Accounts remains configurable.

---

# 5. Control Accounts

Recommended control accounts:

```text
Accounts Receivable
Accounts Payable
Inventory
Bank Accounts
GRNI
Payroll Payable
Tax Payable
```

Manual journals to control accounts should be blocked by default unless specifically authorized.

Subledger reconciliation rules:

```text
Customer Subledger = Accounts Receivable Control Account
Supplier Subledger = Accounts Payable Control Account
Inventory Valuation = Inventory Control Account
Bank Subledger = Corresponding Bank GL Account
```

---

# 6. Source Traceability

Every system-generated journal must contain:

```text
source_type
source_id
source_reference
posting_type
correlation_id
```

Recommended uniqueness:

```text
(source_type, source_id, posting_type)
```

This prevents duplicate journals when requests or events are retried.

---

# 7. Accounting Periods

Statuses:

```text
OPEN
SOFT_CLOSED
CLOSED
```

Rules:

- `OPEN`: normal posting allowed.
- `SOFT_CLOSED`: only privileged authorized posting allowed.
- `CLOSED`: posting prohibited.
- Reopening a closed period requires privileged authorization and audit logging.

---

# 8. Currency Rules

The business must configure one base currency. Initial recommendation:

```text
NGN
```

Foreign currency transactions store:

```text
transaction_currency
transaction_amount
exchange_rate
exchange_rate_date
base_currency_amount
```

The exchange rate on a posted transaction is immutable.

All financial statements are produced in the base currency.

---

# 9. Foreign Exchange Gain/Loss

When settlement occurs at a different rate from original recognition, recognize FX gain or loss.

Example:

```text
Original Payable: NGN 15,000,000
Settlement Cost:  NGN 15,500,000

Dr Accounts Payable      15,000,000
Dr Foreign Exchange Loss    500,000
    Cr Bank              15,500,000
```

Reverse the difference to Foreign Exchange Gain when favorable.

---

# 10. Sales Invoice Posting

Recommended revenue recognition point:

```text
When the sales invoice is POSTED
```

Posting:

```text
Dr Accounts Receivable
    Cr Sales Revenue
    Cr Output Tax Payable, if applicable
```

Revenue account mapping should be configuration-driven by product or product category.

Examples:

```text
Iron Rod → Iron Rod Sales
Cement   → Cement Sales
Other    → Other Product Sales
```

---

# 11. Customer Receivables

Customer receivable balance is derived from:

```text
Posted Invoices
+ Debit Adjustments
- Payment Allocations
- Credit Notes
- Approved Write-Offs
```

Receivable balances must never be manually overwritten.

---

# 12. Customer Payments

## Recommended receipt model

For maximum traceability, a newly confirmed receipt is initially posted to Unapplied Receipts:

```text
Dr Bank
    Cr Customer Deposits / Unapplied Receipts
```

When allocated to an invoice:

```text
Dr Customer Deposits / Unapplied Receipts
    Cr Accounts Receivable
```

This supports:

```text
One Payment → Multiple Invoices
One Invoice → Multiple Payments
Unallocated customer balances
Overpayments
```

A confirmed payment callback or bank payment must be idempotent.

---

# 13. Partial Payment

Example:

```text
Invoice:     10,000,000
Allocated:    7,000,000
Outstanding:  3,000,000
```

The remaining `3,000,000` stays in Accounts Receivable.

Credit-release approval changes operational delivery eligibility only. It does not remove or reduce the outstanding receivable and creates no accounting journal by itself.

---

# 14. Customer Overpayments

Excess payment remains in:

```text
Customer Deposits / Unapplied Receipts
```

It may later be:

- Applied to another invoice.
- Applied to a future invoice.
- Refunded through an approved refund workflow.

---

# 15. Payment Reversal and Refund

Confirmed payments must not be deleted.

Reversal of a bank receipt:

```text
Dr Customer Deposits / Unapplied Receipts
    Cr Bank
```

If already allocated, the allocation must first be reversed consistently so the customer receivable is restored.

Refunds must be separate authorized transactions and retain linkage to the original payment.

---

# 16. Sales Credit Notes

Typical posting:

```text
Dr Sales Returns / Contra Revenue
Dr Tax Payable, where applicable
    Cr Accounts Receivable
```

If goods are physically returned and accepted into stock, Inventory handles the stock receipt and inventory valuation separately.

---

# 17. Inventory Costing Method

Approved initial method:

```text
Weighted Average Cost
```

Rationale:

- Suitable for fungible iron rods and building materials.
- Simpler operationally than lot-level FIFO.
- Works well with landed-cost allocation.
- Supports warehouse-level costing.

Recommended average cost scope:

```text
Product
+ Product Variant
+ Warehouse
+ Base UOM
```

Any future change requires an ADR and accounting approval.

---

# 18. Weighted Average Cost Formula

```text
New Average Cost =
(
Existing Quantity × Existing Average Cost
+
Received Quantity × Receipt Unit Cost
+
Allocated Landed Cost
)
/
New Total Quantity
```

All calculations use Decimal arithmetic.

---

# 19. Goods Receipt Posting

Recommended accrual model:

```text
Dr Inventory
    Cr GRNI
```

Use accepted quantity only.

When vendor bill is posted:

```text
Dr GRNI
    Cr Accounts Payable
```

Purchase-price or other invoice differences may post to a configured variance account.

This GRNI approach is preferred because the ERP supports receipt-before-invoice and three-way matching.

---

# 20. Goods in Transit

For imported goods where ownership/liability is recognized before warehouse receipt:

```text
Dr Goods in Transit
    Cr Accounts Payable
```

Upon warehouse receipt:

```text
Dr Inventory
    Cr Goods in Transit
```

Exact ownership timing must follow company accounting policy.

---

# 21. Landed Costs

Capitalizable landed costs may include:

- Freight
- Insurance
- Customs
- Clearing
- Port charges
- Handling
- Other directly attributable costs

Supported allocation methods:

```text
BY_QUANTITY
BY_WEIGHT
BY_VALUE
MANUAL
```

Recommended default:

```text
BY_VALUE
```

unless weight or quantity better reflects the cost driver.

Recommended posting:

When landed-cost vendor bill is posted:

```text
Dr Landed Cost Clearing
    Cr Accounts Payable
```

When allocated:

```text
Dr Inventory
    Cr Landed Cost Clearing
```

---

# 22. Cost of Goods Sold

Approved initial recognition point:

```text
Store Release
```

At store release:

```text
Dr Cost of Goods Sold
    Cr Inventory
```

Only the quantity actually released is expensed.

For partial releases, COGS is recognized proportionately using the current weighted-average inventory cost.

---

# 23. Stock Transfer

Transfer between company warehouses:

```text
No General Ledger entry
```

The Inventory module records:

```text
TRANSFER_OUT
TRANSFER_IN
```

The inventory value must be preserved.

---

# 24. Inventory Adjustments

Approved quantity increase:

```text
Dr Inventory
    Cr Inventory Adjustment Gain
```

Approved quantity decrease:

```text
Dr Inventory Adjustment Loss
    Cr Inventory
```

Material adjustments should require approval.

---

# 25. Damaged or Written-Off Inventory

When inventory is written off:

```text
Dr Inventory Write-Off / Adjustment Loss
    Cr Inventory
```

If the damaged stock remains saleable at a reduced value, the final write-down approach must follow configured accounting policy.

---

# 26. Purchase Orders

Creating, approving, or confirming a Purchase Order normally creates:

```text
No General Ledger entry
```

A PO is a commitment, not an accounting recognition event.

---

# 27. Vendor Bills

Possible posting patterns:

Inventory purchase already received:

```text
Dr GRNI
    Cr Accounts Payable
```

Expense purchase:

```text
Dr Expense
    Cr Accounts Payable
```

Asset purchase:

```text
Dr Fixed Asset
    Cr Accounts Payable
```

A Vendor Bill in unresolved `MATCH_EXCEPTION` status must not be posted unless an authorized override exists.

---

# 28. Three-Way Matching

Compare:

```text
Purchase Order
Goods Receipt
Vendor Bill
```

Configurable tolerances:

```text
Quantity Tolerance
Price Tolerance
Amount Tolerance
```

Example starting placeholders only:

```text
Quantity: 0%
Price:    ±1%
Amount:   NGN 5,000
```

Management must confirm final thresholds.

Overrides must record:

```text
Approver
Timestamp
Reason
Original variance
```

---

# 29. Supplier Payments

Normal payment:

```text
Dr Accounts Payable
    Cr Bank
```

Payment entered in error must be reversed, not deleted.

Supplier prepayment:

```text
Dr Supplier Prepayment
    Cr Bank
```

Application to bill:

```text
Dr Accounts Payable
    Cr Supplier Prepayment
```

---

# 30. Fuel Station Transactions

When the fuel station supplies fuel and advances journey cash:

```text
Dr Fuel Expense
Dr Driver Advance / Trip Expense
    Cr Fuel Station Payable
```

If driver cash is treated as recoverable pending retirement:

```text
Dr Driver Advance Receivable
    Cr Fuel Station Payable
```

When fuel station is reimbursed:

```text
Dr Fuel Station Payable
    Cr Bank
```

The final driver-advance retirement policy should be configurable.

---

# 31. Hired Truck Expense

When liability is recognized:

```text
Dr Hired Truck Expense
    Cr Accounts Payable / Accrued Expense
```

When paid:

```text
Dr Accounts Payable / Accrued Expense
    Cr Bank
```

---

# 32. Payroll

Approved payroll posting:

```text
Dr Salary Expense
Dr Employer Contribution Expense, where applicable
    Cr Payroll Payable
    Cr Tax Payable
    Cr Pension Payable
    Cr Other Deduction Payables
```

Salary payment:

```text
Dr Payroll Payable
    Cr Bank
```

Payroll must not be posted before required approval.

---

# 33. Daily-Pay Workers

Approved loading work:

```text
Dr Daily Worker Expense
    Cr Daily Worker Payable
```

Payment:

```text
Dr Daily Worker Payable
    Cr Bank / Cash
```

Daily-pay worker liabilities must remain separate from employee payroll liabilities.

---

# 34. Fixed Assets

Asset purchase on credit:

```text
Dr Fixed Asset
    Cr Accounts Payable
```

Immediate purchase:

```text
Dr Fixed Asset
    Cr Bank
```

Recommended initial depreciation method:

```text
Straight-Line
```

Depreciation:

```text
Dr Depreciation Expense
    Cr Accumulated Depreciation
```

Asset disposal must be approved and may generate gain or loss.

---

# 35. Maintenance

Routine maintenance:

```text
Dr Repairs and Maintenance Expense
    Cr Accounts Payable / Bank
```

Capital improvements must not automatically be expensed; qualifying improvements may be capitalized.

---

# 36. Bank Reconciliation

Matching an existing system transaction to a bank line creates:

```text
No new journal
```

A newly discovered bank charge:

```text
Dr Bank Charges Expense
    Cr Bank
```

A newly discovered interest receipt:

```text
Dr Bank
    Cr Interest Income
```

Duplicate bank statement lines must never create duplicate journals.

---

# 37. Bank Transfers

Immediate internal bank transfer:

```text
Dr Destination Bank
    Cr Source Bank
```

If settlement timing differs, use a configured Bank Transfer Clearing account.

---

# 38. Tax Rules

Tax must be configuration-driven.

Tax codes define:

```text
Tax type
Rate
Inclusive/exclusive treatment
Effective dates
GL account
```

Statutory rates are not hard-coded in application logic.

Tax-inclusive calculation:

```text
Taxable Base = Gross / (1 + Tax Rate)
Tax = Gross - Taxable Base
```

Tax-exclusive calculation:

```text
Tax = Taxable Base × Tax Rate
Grand Total = Taxable Base + Tax
```

---

# 39. Rounding

Use centralized Decimal rounding.

Recommended mode:

```text
ROUND_HALF_UP
```

Currency decimal precision must be honored.

Do not round repeatedly at intermediate steps unless required by the configured tax/accounting rule.

---

# 40. Customer Deposits

Customer deposit before invoicing:

```text
Dr Bank
    Cr Customer Deposit Liability
```

Application to invoice:

```text
Dr Customer Deposit Liability
    Cr Accounts Receivable
```

---

# 41. Bad Debt Write-Off

Requires approval.

Typical posting:

```text
Dr Bad Debt Expense
    Cr Accounts Receivable
```

---

# 42. Opening Balances

Opening financial balances must be loaded using balanced opening journals.

Opening inventory must create:

```text
OPENING_BALANCE
```

inventory transactions.

Never directly inject opening values into derived balance tables.

---

# 43. Accounting Posting Service

All posting flows must go through centralized Accounting application services.

Recommended service methods:

```text
post_sales_invoice()
post_customer_receipt()
post_payment_allocation()
post_payment_reversal()
post_goods_receipt()
post_vendor_bill()
post_supplier_payment()
post_store_release_cogs()
post_inventory_adjustment()
post_fuel_transaction()
post_payroll()
post_daily_worker_cost()
post_depreciation()
```

Each posting service must:

1. Validate source transaction.
2. Validate accounting period.
3. Resolve configured GL accounts.
4. Validate currency/rate.
5. Build journal lines.
6. Verify debit equals credit.
7. Post atomically.
8. Persist source linkage.
9. Record audit event.
10. Emit domain/outbox event where required.

---

# 44. Idempotent Posting

Every posting service must be idempotent.

Retries must not create duplicate journals.

Recommended uniqueness:

```text
source_type
source_id
posting_type
```

A duplicate posting request should return the existing journal or fail safely.

---

# 45. Account Mapping Configuration

Do not hard-code GL account IDs.

Configuration should support:

```text
Product Category → Revenue Account
Product Category → Inventory Account
Product Category → COGS Account
Tax Code → Tax Account
Bank Account → GL Account
Payroll Component → Expense/Payable Account
Fuel Type → Expense Account
Asset Category → Asset Account
Asset Category → Accumulated Depreciation Account
Asset Category → Depreciation Expense Account
```

---

# 46. Financial Statements

## Trial Balance

Must reconcile total debits and credits.

## Profit and Loss

```text
Revenue
- Cost of Sales
= Gross Profit
- Operating Expenses
= Net Profit/Loss
```

## Balance Sheet

Must satisfy:

```text
Assets = Liabilities + Equity
```

## Cash Flow

Recommended initial method:

```text
Indirect Method
```

---

# 47. Period Close Workflow

Recommended:

```text
OPEN
→ SOFT_CLOSED
→ Reconciliation
→ Review
→ CLOSED
```

Before final close:

- Bank reconciliations completed.
- AR reconciled.
- AP reconciled.
- Inventory reconciled.
- Suspense balances reviewed.
- Payroll posted.
- Depreciation posted.
- Material adjustments completed.

---

# 48. Suspense and Clearing Accounts

Permitted for unresolved or transitional transactions, including:

- Unidentified bank receipts.
- Unmatched payments.
- Transfer timing differences.
- Landed-cost allocation.
- GRNI.

Suspense balances must remain visible for review and should not become permanent dumping accounts.

---

# 49. Required Reconciliation Reports

The ERP must provide:

```text
AR Subledger vs AR Control
AP Subledger vs AP Control
Inventory Valuation vs Inventory GL
Bank Ledger vs Reconciled Bank Statement
GRNI Outstanding Balance
Unapplied Customer Receipts
Supplier Prepayments
Customer Deposits
Fuel Station Payables
Payroll Payables
Daily Worker Payables
```

---

# 50. Minimum Automated Accounting Tests

## Sales

- Standard invoice posting.
- Taxed invoice posting.
- Duplicate-post prevention.
- Invoice reversal.

## Payments

- Full payment.
- Partial payment.
- Overpayment.
- Unallocated receipt.
- Multi-invoice allocation.
- Payment reversal.
- Refund.

## Procurement

- Goods receipt to GRNI.
- Vendor bill clearing GRNI.
- Three-way match exception.
- Supplier payment.
- Supplier prepayment.

## Inventory

- Store-release COGS.
- Partial release.
- Inventory adjustment.
- Damage write-off.
- Stock transfer with no GL effect.

## Multi-Currency

- Foreign vendor bill.
- Settlement at different exchange rate.
- FX gain.
- FX loss.

## Payroll

- Payroll posting.
- Payroll payment.
- Daily-worker cost/payment.

## Assets

- Asset acquisition.
- Depreciation.
- Disposal.

## Periods

- Reject closed-period posting.
- Privileged reopen.
- Reconciliation checks.

---

# 51. Non-Negotiable Accounting Invariants

```text
Every posted journal balances.
Posted journals are immutable.
Reversals reference originals.
Duplicate source postings are prevented.
Money uses Decimal/NUMERIC.
Closed periods reject unauthorized postings.
Control accounts reconcile to subledgers.
Account mappings are configuration-driven.
Every journal has source traceability.
Operational modules never manipulate the GL directly.
```

---

# 52. Open Business Decisions

The following remain configurable until management confirms them:

```text
Final base currency
Exchange-rate source
Tax codes and statutory rates
Three-way-match tolerances
Revenue recognition policy
Exact Goods-in-Transit recognition timing
Driver advance retirement policy
Bad-debt approval threshold
Fiscal year definition
Depreciation conventions
```

Agents must implement these as configurable rules, not hard-coded assumptions.

---

# 53. Agent Implementation Rules

AI agents must:

- Use Accounting application services.
- Add unit and integration tests for each posting.
- Test debit/credit equality.
- Test idempotency.
- Test period restrictions.
- Test reversals.
- Test subledger reconciliation.
- Include accounting impact in relevant PR descriptions.
- Implement each Jira Story in its own feature branch.
- Raise a PR only after all required tests pass.

Agents must not:

- Directly update General Ledger balances.
- Directly update control-account balances.
- Use floating point for money.
- Delete posted journals.
- Post to closed periods without authorized reopening.
- Create duplicate journals from retries.
- Hard-code GL account IDs.
- Treat credit approval as payment.
- Reduce receivables merely because goods were released.

---

# 54. Final Accounting Principle

The Accounting module is the sole authority for General Ledger postings.

```text
Business Event
→ Validated Transaction
→ Accounting Posting Service
→ Balanced Journal
→ General Ledger
→ Financial Statements
```

This document is the approved accounting baseline unless superseded by an approved Architecture Decision Record and formal business sign-off.
