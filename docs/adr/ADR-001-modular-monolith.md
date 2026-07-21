# ADR-001: Adopt Modular Monolith Architecture

**Date:** 2025-01-01  
**Status:** Accepted  
**Deciders:** Engineering Team  

---

## Context

The ERP must serve iron rod traders and building materials businesses with complex transactional domains including sales, invoicing, payments, inventory, accounting, procurement, HR, payroll, assets, and logistics.

A key engineering decision is how to structure the application — as a traditional monolith, a microservices system, or a modular monolith.

## Decision

Implement the ERP as a **Modular Monolith**.

### Architecture

- Single deployable unit (one FastAPI backend, one Next.js frontend).
- Internally organised into clearly bounded domain modules.
- Modules communicate through defined service interfaces, not direct table access.
- Each module owns its data tables and business logic.
- Cross-module integration uses domain events through the Transactional Outbox Pattern.

### Module Boundaries Enforced

- Module A may not directly import or modify Module B's ORM models.
- Cross-module calls go through service layer interfaces.
- Cross-module effects are triggered by events or explicit service calls.

## Rationale

| Factor | Modular Monolith | Microservices |
|---|---|---|
| Team size | ✅ Appropriate for a small team | ❌ Requires DevOps maturity |
| Transactional consistency | ✅ Single database; ACID transactions | ❌ Distributed sagas required |
| Deployment simplicity | ✅ Single compose stack | ❌ Kubernetes + service mesh |
| Development speed | ✅ No network latency, simpler debugging | ❌ Slower iteration |
| Scalability path | ✅ Can extract services later | N/A at this stage |
| Financial integrity | ✅ Single database = atomic postings | ❌ Two-phase commit or eventual consistency |

For a business where financial integrity, inventory integrity, and payment integrity are non-negotiable, the modular monolith with a single PostgreSQL database is the correct architecture.

## Consequences

- **Positive:** Simpler to develop, test, deploy, and reason about.
- **Positive:** ACID transactions span the full business operation.
- **Positive:** Single source of truth for accounting, inventory, and payments.
- **Constraint:** No module may introduce its own secondary database without a new approved ADR.
- **Constraint:** No micro-service may be extracted without an approved ADR.

---

*No AI agent or engineer may introduce a micro-service or secondary authoritative database without updating this ADR or creating a new ADR that supersedes it.*
