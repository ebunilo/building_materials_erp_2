# ADR-002: PostgreSQL as the Sole Authoritative Database

**Date:** 2025-01-01  
**Status:** Accepted  
**Deciders:** Engineering Team  

---

## Context

The ERP manages financial transactions, inventory movements, payments, and payroll. These domains require strict ACID guarantees, complex relational queries, and long-term auditability.

## Decision

Use **PostgreSQL 16+** as the single authoritative transactional database for all business entities.

**Redis** is used as a cache, message broker, and Celery result backend only.  
**Redis must never** store authoritative financial or inventory records.

### Data Type Mandates (from AGENTS.md / ERD spec)

| Data Category | PostgreSQL Type | Python Type |
|---|---|---|
| Monetary values | `NUMERIC(19,4)` | `Decimal` |
| Inventory quantities | `NUMERIC(19,6)` | `Decimal` |
| Timestamps | `TIMESTAMPTZ` | `datetime` (UTC) |
| Primary keys | `UUID` | `uuid.UUID` |
| Text identifiers | `VARCHAR` / `TEXT` | `str` |

Floating-point types (`FLOAT`, `DOUBLE PRECISION`, Python `float`) are **prohibited** for money and quantities.

### PostgreSQL Features Utilised

- `gen_random_uuid()` for UUID generation.
- `TIMESTAMPTZ` for all timestamps (UTC stored, local displayed).
- `SELECT … FOR UPDATE` for inventory concurrency control (see ADR-003).
- `NUMERIC` for monetary precision.
- Foreign key constraints enforced at DB level.
- Check constraints for invariants (e.g. `debit + credit` balance).
- Partial indexes for common filtered queries.
- `pg_isready` health checks.

## Consequences

- **Positive:** Single source of truth; no data sync issues.
- **Positive:** Full ACID guarantees across accounting, inventory, and payments.
- **Positive:** Rich query capability for reports and analytics.
- **Constraint:** All schema changes go through Alembic migrations.
- **Constraint:** Production database schema must never be modified manually.
- **Constraint:** No other SQL or NoSQL database may be added without a new ADR.
