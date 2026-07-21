# ADR-004: Transactional Outbox Pattern for Domain Events

**Date:** 2025-01-01  
**Status:** Accepted  
**Deciders:** Engineering Team  

---

## Context

Cross-module integration (e.g. `InvoicePosted` → accounts receivable update → delivery eligibility) requires reliable event delivery. Simply publishing events to Redis in the same code path risks:

- Events published but the database transaction rolled back → ghost events.
- Database committed but Redis publish failed → lost events.

For financial and inventory events, lost or duplicated events can compromise business integrity.

## Decision

Implement the **Transactional Outbox Pattern** for all critical domain events.

### Pattern

```
Business Service Method
  ↓
  BEGIN DATABASE TRANSACTION
    ↓
    Save business entity (e.g. invoice record)
    ↓
    INSERT INTO outbox_events (event_type, payload, status='PENDING')
  ↓
  COMMIT (both business record and outbox event atomically)
  ↓
  [Background] Outbox Processor (Celery Beat, every 10s)
    ↓
    SELECT * FROM outbox_events WHERE status='PENDING' FOR UPDATE SKIP LOCKED
    ↓
    Publish to Redis (Celery task queue)
    ↓
    UPDATE outbox_events SET status='PUBLISHED', published_at=now()
```

### `outbox_events` Table

```sql
CREATE TABLE outbox_events (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_type      VARCHAR(100) NOT NULL,
    aggregate_type  VARCHAR(100) NOT NULL,
    aggregate_id    UUID NOT NULL,
    payload         JSONB NOT NULL,
    correlation_id  UUID,
    status          VARCHAR(20) DEFAULT 'PENDING',  -- PENDING | PUBLISHED | FAILED
    retry_count     INTEGER DEFAULT 0,
    created_at      TIMESTAMPTZ DEFAULT now(),
    published_at    TIMESTAMPTZ
);
```

### Event Idempotency

Every event consumer checks `event_id` before processing:

```python
if await event_already_processed(event_id):
    return  # idempotent — skip
await process_event(event)
await mark_event_processed(event_id)
```

### Non-Critical Events

Non-critical events (e.g. in-app notifications, email triggers) may be published directly to Redis without the outbox, accepting at-most-once delivery.

Critical events (those affecting accounting, inventory, payments, or delivery eligibility) **must** use the outbox.

## Critical Events Using Outbox

- `InvoicePosted`
- `PaymentReceived`
- `PaymentAllocated`
- `CreditReleaseApproved`
- `GoodsReleased`
- `StockReceived`
- `VendorBillPosted`
- `PayrollPosted`

## Consequences

- **Positive:** Atomicity between business record and event — no ghost or lost events.
- **Positive:** Retry-safe — PENDING events are retried by the background processor.
- **Positive:** Idempotent consumers prevent double-processing.
- **Constraint:** All critical event publishing must use the outbox service, never direct Redis publish.
- **Constraint:** The outbox processor is a critical background task — its health must be monitored.
- **Constraint:** Outbox table must be included in the database backup strategy.
