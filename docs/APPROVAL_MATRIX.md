# APPROVAL_MATRIX.md
# Iron & Building Materials ERP — Configurable Approval Matrix

**Version:** 1.0  
**Status:** Approved Approval-Engine Baseline  
**Principle:** Approval rules are configuration-driven, not hard-coded.

---

# 1. Purpose

This document defines the approval framework for the ERP.

The Approval Engine must support configurable rules based on:

- transaction type;
- amount;
- percentage;
- currency;
- department;
- requester role;
- customer credit exposure;
- variance;
- transaction risk;
- warehouse;
- supplier;
- other approved attributes.

Business thresholds must be stored as configuration and may be changed by authorized administrators without code deployment.

---

# 2. Core Rule

Approval logic must not be embedded directly into feature code.

Incorrect:

```python
if amount >= 10_000_000:
    approver = "MD"
```

Correct:

```text
Transaction
→ Approval Engine
→ Evaluate Active Rules
→ Resolve Required Approval Route
```

---

# 3. Approval Hierarchy

Initial example approver roles:

```text
SUPERVISOR
MANAGER
FINANCE_MANAGER
PURCHASE_MANAGER
HR_MANAGER
GENERAL_MANAGER
MANAGING_DIRECTOR
```

Actual roles remain configurable.

---

# 4. Example Amount-Based Approval Matrix

The user's initial example contained an overlapping range between Manager and Supervisor. The recommended non-overlapping seed configuration is:

| Level | Minimum Amount | Maximum Amount | Approver |
|---|---:|---:|---|
| 1 | 0 | 5,000,000 inclusive | Manager |
| 2 | Greater than 5,000,000 | Less than 10,000,000 | Supervisor |
| 3 | 10,000,000 and above | No maximum | Managing Director |

These are **example seed values only**.

They must be editable through configuration.

An organization may instead choose another hierarchy, for example:

```text
Manager <= 5,000,000
Supervisor > 5,000,000 and < 10,000,000
Managing Director >= 10,000,000
```

The system must reject overlapping active rules unless the overlap is explicitly resolved by priority or multi-level routing.

---

# 5. Approval Rule Data Model

A rule should support:

```text
id
code
transaction_type
rule_name
conditions
approval_mode
priority
effective_from
effective_to
status
```

Conditions should be represented in a configurable structure.

Example:

```json
{
  "field": "grand_total",
  "operator": ">=",
  "value": 10000000,
  "currency": "NGN"
}
```

---

# 6. Supported Operators

Recommended:

```text
=
!=
>
>=
<
<=
IN
NOT_IN
BETWEEN
```

---

# 7. Approval Modes

Support:

```text
SINGLE
SEQUENTIAL
PARALLEL
```

## SINGLE

One approver is required.

## SEQUENTIAL

Approvals occur in order.

Example:

```text
Manager
→ General Manager
→ Managing Director
```

## PARALLEL

Multiple approvers may act simultaneously.

Completion rules:

```text
ALL_REQUIRED
ANY_ONE
MINIMUM_COUNT
```

---

# 8. Rule Evaluation

The engine should:

1. Identify transaction type.
2. Load active rules.
3. Filter by effective date.
4. Evaluate conditions.
5. Sort by priority.
6. Resolve approval route.
7. Create approval request and steps.
8. Prevent duplicate active approval requests for the same action unless allowed.
9. Audit the rule decision.

---

# 9. Rule Priority

When multiple rules match, use configured priority.

Recommended behavior:

```text
Lower priority number = higher precedence
```

Example:

```text
Priority 10
before
Priority 20
```

Alternatively, rules may combine if the transaction type explicitly supports cumulative approval.

The chosen behavior must be deterministic.

---

# 10. Purchase Order Approval

Example seed rules:

| Condition | Approval |
|---|---|
| Amount <= NGN 5,000,000 | Manager |
| Amount > NGN 5,000,000 and < NGN 10,000,000 | Supervisor |
| Amount >= NGN 10,000,000 | Managing Director |

The organization may configure additional levels.

No Purchase Order requiring approval may move to `APPROVED` without successful completion.

---

# 11. Partial-Payment Credit Release

Possible configurable criteria:

```text
outstanding_amount
percentage_paid
customer_credit_limit
current_credit_exposure
customer_credit_status
invoice_value
```

Example:

```text
If outstanding amount <= 2,000,000
→ Finance Manager

If outstanding amount > 2,000,000
→ Managing Director
```

These are example values only.

Credit approval does not clear Accounts Receivable.

---

# 12. Discount Approval

Possible criteria:

```text
discount_percentage
discount_amount
gross_margin
customer_type
```

Example:

```text
Discount <= 5%
→ Sales Manager

Discount > 5%
→ Management
```

Thresholds remain configurable.

---

# 13. Stock Adjustment Approval

Possible criteria:

```text
quantity_variance
value_variance
percentage_variance
warehouse
product_category
```

Material inventory adjustments should require approval.

---

# 14. Vendor Bill Match Override

Any three-way-match exception override should require configurable approval.

Conditions may include:

```text
price_variance
quantity_variance
amount_variance
supplier
purchase_order_value
```

Override must record:

```text
approver
reason
timestamp
original variance
```

---

# 15. Supplier Payment Approval

Possible conditions:

```text
payment_amount
supplier
bank_account
currency
```

Example seed logic:

```text
<= 5,000,000 → Manager
> 5,000,000 and < 10,000,000 → Supervisor
>= 10,000,000 → Managing Director
```

Again, configuration-driven.

---

# 16. Manual Journal Approval

Possible conditions:

```text
journal_amount
accounts_used
control_account_involvement
journal_type
```

Manual postings to sensitive/control accounts may require higher approval regardless of amount.

---

# 17. Payroll Approval

Typical route:

```text
Payroll Officer prepares
→ HR Manager reviews
→ Finance Manager approves
```

For payroll above a configured threshold:

```text
→ Managing Director final approval
```

This should be configurable.

---

# 18. Daily Worker Payment Approval

Possible criteria:

```text
total_payment_amount
worker_count
loading_activity
warehouse
```

Only verified loading records may enter payment approval.

---

# 19. Fuel and Driver Advance Approval

Possible criteria:

```text
fuel_quantity
fuel_value
cash_advance
trip_distance
truck_type
```

Fuel fulfilment above authorized value must require additional approval.

---

# 20. Asset Disposal Approval

Asset disposal should always require approval.

Possible route:

```text
Asset Manager
→ Finance Manager
→ Managing Director
```

depending on asset value.

---

# 21. Approval Request State

```text
PENDING
IN_PROGRESS
APPROVED
REJECTED
CANCELLED
EXPIRED
```

Follow `STATE_MACHINES.md`.

---

# 22. Approval Step Assignment

A step may target:

```text
specific user
specific role
department role
dynamic transaction owner manager
```

Initial implementation may support role and user assignment first.

---

# 23. Delegation

Future-compatible design should allow temporary delegation.

Example:

```text
Managing Director
delegates approval authority
to General Manager
from Date A to Date B
```

Delegation must be auditable.

---

# 24. Self-Approval

Default:

```text
Requester cannot approve own transaction
```

unless an explicit configuration permits it.

For high-risk transactions, self-approval should always be prohibited.

---

# 25. Approval Recalculation

If a transaction changes materially after approval:

```text
amount
quantity
supplier
customer
credit exposure
discount
```

the approval should be invalidated and re-evaluated where applicable.

---

# 26. Currency Handling

Amount thresholds should support a configured currency.

Options:

```text
Evaluate in transaction currency
or
Convert to company base currency
```

Recommended default:

```text
Convert to base currency for approval-threshold evaluation
```

using the transaction's approved exchange rate.

---

# 27. Rule Administration

Authorized administrators should be able to:

- create rule;
- edit rule;
- deactivate rule;
- set effective date;
- define conditions;
- define approvers;
- define sequence;
- define priority.

All changes must be audited.

---

# 28. Validation of Rules

The system should detect:

- overlapping ranges;
- unreachable rules;
- missing approvers;
- invalid date ranges;
- duplicate priorities where ambiguous;
- gaps if the business requires complete coverage.

An approval configuration should not be activated if it is internally inconsistent.

---

# 29. Default Fallback

If a transaction explicitly requires approval but no active rule matches:

```text
BLOCK TRANSACTION
```

and report:

```text
APPROVAL_RULE_NOT_CONFIGURED
```

Do not silently approve.

---

# 30. Agent Decision Authority

The agent may decide:
- internal condition-evaluator implementation;
- rule serialization structure;
- caching of active rules;
- UI layout for approval-rule administration.

The agent must not:
- hard-code approval thresholds;
- silently auto-approve when a required rule is missing;
- allow overlapping rules to behave nondeterministically;
- weaken required approval controls.

Where the PRD does not explicitly require approval for a low-risk action, the agent may omit an approval workflow if doing so does not affect financial, inventory, security, or compliance integrity. Such a decision should be documented in the PR or ADR.

---

# 31. Minimum Tests

Test:

- exact lower boundary;
- exact upper boundary;
- below threshold;
- above threshold;
- rule overlap detection;
- no-rule fallback;
- sequential approval;
- parallel approval;
- rejection;
- cancellation;
- requester self-approval restriction;
- rule change invalidating prior approval where applicable;
- currency conversion threshold evaluation.

---

# 32. Final Principle

```text
Business Transaction
→ Approval Required?
→ Evaluate Configured Rules
→ Build Approval Route
→ Complete Required Approval
→ Allow Protected Transition
```

Approval thresholds are business configuration, not application code.
