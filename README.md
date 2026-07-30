# Personal Finance Assistant RAG

A production-quality web application that uses **Retrieval-Augmented Generation (RAG)** to answer questions over personal financial records — statements, bills, budgets, policy documents, tax notes, and investment notes.

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python, FastAPI, Pydantic v2 |
| Frontend | HTML, CSS, vanilla JavaScript |
| Database | PostgreSQL + SQLAlchemy (async) + Alembic |
| Auth | JWT + RBAC (Phase 3) |
| AI / RAG | Claude, LangChain, ChromaDB (later phases) |
| DevOps | Docker, docker-compose, GitHub Actions |

## Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── core/           # Logging, exceptions, security
│   │   ├── models/         # SQLAlchemy ORM entities
│   │   ├── routers/        # FastAPI route modules
│   │   ├── schemas/        # Pydantic request/response models
│   │   ├── services/       # Business logic
│   │   ├── repositories/   # Data access layer
│   │   ├── config.py       # Environment-based settings
│   │   ├── database.py     # Async engine + session
│   │   └── main.py         # Application entry point
│   ├── alembic/            # Database migrations
│   └── requirements.txt
├── frontend/               # Static dashboard (vanilla JS)
├── docker/                 # Dockerfile
├── docs/                   # SRS, architecture, user manual
├── tests/                  # pytest suite
├── docker-compose.yml
└── .env.example
```

## Quick Start (Docker — recommended)

```bash
# 1. Copy environment template
cp .env.example .env

# 2. Start Postgres + API (runs migrations automatically)
docker compose up --build

# 3. Open the app
open http://localhost:8000          # Dashboard placeholder
open http://localhost:8000/api/v1/docs  # Swagger UI
```

## Local Development (without Docker)

```bash
# Prerequisites: Python 3.12+, PostgreSQL 16+

cp .env.example .env
# Edit DATABASE_URL / DATABASE_URL_SYNC if needed

python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt

# Create database
createdb finance_rag

# Run migrations
# Run migrations
cd backend && alembic upgrade head

# Start server
uvicorn app.main:app --reload --app-dir backend
```

## Environment Variables

See [`.env.example`](.env.example) for the full list. Key variables:

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | Async Postgres connection string |
| `DATABASE_URL_SYNC` | Sync URL for Alembic |
| `SECRET_KEY` | JWT signing secret |
| `ANTHROPIC_API_KEY` | Claude API key (RAG phases) |
| `CHROMA_PERSIST_DIR` | Local ChromaDB storage path |

## API Endpoints (Phase 1–3)

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/api/v1/health` | — | Liveness check |
| GET | `/api/v1/health/ready` | — | Readiness + DB connectivity |
| POST | `/api/v1/auth/register` | — | Register customer account |
| POST | `/api/v1/auth/login` | — | Login, receive JWT + refresh token |
| POST | `/api/v1/auth/refresh` | — | Rotate refresh token |
| POST | `/api/v1/auth/logout` | — | Revoke refresh token |
| POST | `/api/v1/auth/logout-all` | Bearer | Revoke all sessions |
| GET | `/api/v1/auth/me` | Bearer | Current user profile |
| GET | `/api/v1/users` | Admin | List users |
| PATCH | `/api/v1/users/{id}/role` | Admin | Update user role |
| GET/POST | `/api/v1/accounts` | Bearer | List / create accounts |
| GET/PATCH/DELETE | `/api/v1/accounts/{id}` | Bearer | Account CRUD |
| GET/POST | `/api/v1/transactions` | Bearer | List / create transactions |
| GET/PATCH/DELETE | `/api/v1/transactions/{id}` | Bearer | Transaction CRUD |
| GET/POST | `/api/v1/budgets` | Bearer | List / create budgets |
| GET | `/api/v1/budgets/{id}/summary` | Bearer | Spent vs limit for budget period |
| GET/PATCH/DELETE | `/api/v1/budgets/{id}` | Bearer | Budget CRUD |
| GET/POST | `/api/v1/goals` | Bearer | List / create savings goals |
| GET/PATCH/DELETE | `/api/v1/goals/{id}` | Bearer | Goal CRUD (includes progress %) |
| GET/POST | `/api/v1/reminders` | Bearer | List / create bill reminders |
| GET/PATCH/DELETE | `/api/v1/reminders/{id}` | Bearer | Reminder CRUD |

## Running Tests

```bash
# Requires a running Postgres instance (or use CI / docker compose)
export DATABASE_URL=postgresql+asyncpg://finance_user:finance_pass@localhost:5432/finance_rag_test
export DATABASE_URL_SYNC=postgresql://finance_user:finance_pass@localhost:5432/finance_rag_test
export SECRET_KEY=test-secret-key
pytest tests/ -v
```

## Build Phases

- [x] **Phase 1–2**: Repo scaffold, FastAPI skeleton, Postgres + Alembic
- [x] **Phase 3**: Auth (JWT, RBAC) + tests
- [x] **Phase 4**: Core CRUD (accounts, transactions, budgets, goals, reminders)
- [ ] **Phase 5**: Document upload + RAG pipeline + ChromaDB
- [ ] **Phase 6**: RAG query endpoint with citations
- [ ] **Phase 7**: Recommendation layer
- [ ] **Phase 8**: Frontend dashboard
- [ ] **Phase 9**: Docker polish, seed data, full test suite

## License

Private / internal use.
