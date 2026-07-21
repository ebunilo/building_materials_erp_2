# Iron & Building Materials ERP

A production-quality, modular-monolith ERP for iron rods, cement, and building materials businesses.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 14, TypeScript, React, TanStack Query, React Hook Form, Zod, Tailwind CSS |
| Backend | FastAPI, Python 3.12+, Pydantic v2, SQLAlchemy 2.x, Alembic |
| Database | PostgreSQL 16+ |
| Cache / Broker | Redis 7+ |
| Background Jobs | Celery + Celery Beat |
| Reverse Proxy | Nginx |
| Containerisation | Docker + Docker Compose |
| CI/CD | GitHub Actions |
| Observability | Prometheus, Grafana, Alertmanager, Node/PG/Redis exporters |

## Repository Structure

```
.
├── AGENTS.md                  # AI agent implementation rules
├── README.md
├── docs/                      # All specification documents
│   ├── PRD.md
│   ├── SYSTEM_ARCHITECTURE.md
│   ├── ERD_AND_DATA_MODEL.md
│   ├── ACCOUNTING_RULES.md
│   ├── STATE_MACHINES.md
│   ├── API_SPECIFICATION.md
│   ├── DOMAIN_EVENTS.md
│   ├── INVENTORY_RULES.md
│   ├── APPROVAL_MATRIX.md
│   ├── NON_FUNCTIONAL_REQUIREMENTS.md
│   └── adr/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/              # Config, security, DB, Redis, Celery, logging
│   │   ├── modules/           # Business domain modules
│   │   └── shared/            # Cross-cutting utilities
│   ├── migrations/            # Alembic migrations
│   └── tests/
├── frontend/
│   ├── app/                   # Next.js App Router
│   ├── components/
│   ├── features/
│   ├── services/
│   ├── hooks/
│   ├── lib/
│   └── tests/
├── infra/
│   ├── docker/
│   ├── nginx/
│   ├── prometheus/
│   ├── grafana/
│   └── scripts/
├── .github/
│   └── workflows/
└── docker-compose.yml
```

## Local Development

### Prerequisites

- Docker & Docker Compose
- Python 3.12+ (for running backend outside Docker)
- Node.js 20+ (for running frontend outside Docker)

### Setup

1. Copy the environment template:

```bash
cp .env.example .env
# Edit .env with your local values
```

2. Start all services:

```bash
docker compose up --build
```

3. Run database migrations:

```bash
docker compose exec backend alembic upgrade head
```

4. Access services:

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |
| Grafana | http://localhost:3001 |
| Prometheus | http://localhost:9090 |

### Backend (standalone)

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend (standalone)

```bash
cd frontend
npm install
npm run dev
```

## Running Tests

### Backend

```bash
cd backend
pytest --cov=app --cov-report=term-missing
```

### Frontend

```bash
cd frontend
npm run test
```

## Quality Gates

Before raising a PR, all of the following must pass:

**Backend:** `ruff check . && black --check . && mypy . && pytest`  
**Frontend:** `eslint . && tsc --noEmit && vitest run && next build`  
**Security:** `bandit -r app && pip-audit && npm audit`  
**Database:** `alembic check`

## Implementation Order

See `docs/PRD.md` and the Jira backlog for the phased implementation plan.  
All features are implemented on separate `feature/<jira-id>-<description>` branches.

---

*This ERP is built to maintain financial integrity, inventory integrity, payment integrity, authorization integrity, audit integrity, transactional consistency, traceability, and security at all times.*
