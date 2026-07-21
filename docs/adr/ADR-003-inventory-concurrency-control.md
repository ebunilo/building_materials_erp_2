# ADR-003: Inventory Concurrency Control Strategy

**Date:** 2025-01-01  
**Status:** Accepted  
**Deciders:** Engineering Team  

---

## Context

Iron rod and building materials inventory is subject to concurrent release attempts. For example:

```
Available Stock = 100 rods

Release Request A = 80 rods  (User A)
Release Request B = 50 rods  (User B)
```

A naive implementation would confirm both requests, resulting in 130 rods released against 100 available — an illegal negative stock condition.

The ERP requires a strategy that guarantees:
1. Total confirmed releases never exceed available stock.
2. Partial releases are tracked correctly.
3. The solution is auditable.

## Decision

Use **pessimistic row-level locking via `SELECT … FOR UPDATE`** on the `inventory_balances` row during any store release operation, combined with a stock reservation system.

### Reservation Flow

```
1. RESERVE: SELECT available_qty FROM inventory_balances
             WHERE product_id=X AND warehouse_id=Y
             FOR UPDATE NOWAIT
   → Fails immediately if another transaction holds the lock

2. VALIDATE: available_qty >= requested_quantity

3. REDUCE AVAILABLE:
   UPDATE inventory_balances
   SET reserved_qty = reserved_qty + requested_quantity,
       available_qty = physical_qty - reserved_qty - requested_quantity
   WHERE product_id=X AND warehouse_id=Y

4. Commit → release lock

5. On release confirmation:
   CREATE inventory_transaction (STORE_RELEASE)
   UPDATE inventory_balances SET physical_qty -= released_qty, reserved_qty -= released_qty

6. On cancellation:
   UPDATE inventory_balances SET reserved_qty -= cancelled_qty
```

### Negative Stock Prevention

A database-level check constraint enforces:

```sql
CHECK (physical_qty >= 0 AND available_qty >= 0 AND reserved_qty >= 0)
```

Even if application logic fails, the database rejects the operation.

## Considered Alternatives

| Strategy | Verdict |
|---|---|
| Optimistic concurrency (version column) | Rejected — causes retries and poor UX for high-contention releases |
| Application-level mutex (Redis) | Rejected — Redis is not authoritative; failure modes are complex |
| Serializable isolation level | Considered but rejected — higher performance cost across all transactions |
| `SELECT … FOR UPDATE NOWAIT` | **Selected** — immediate failure, clear error, no silent data corruption |

## Consequences

- **Positive:** No double-release possible; database guarantees it.
- **Positive:** Simple implementation leveraging PostgreSQL's built-in locking.
- **Positive:** Auditable — every reservation and release creates an inventory transaction.
- **Constraint:** Release operations must always occur within a single database transaction.
- **Constraint:** Long-running transactions during release are prohibited (connection timeout risk).
- **Constraint:** This approach is documented so that any future change requires a new ADR.
