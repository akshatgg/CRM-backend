# CRM-backend

FastAPI backend for the CRM, using a feature-module layout with async SQLAlchemy 2.0,
Alembic migrations, and a Dockerized PostgreSQL database.

## Stack
- **FastAPI** (async)
- **SQLAlchemy 2.0** + **asyncpg**
- **Alembic** for migrations
- **PostgreSQL** (Docker) + **Redis**
- **Poetry** for dependency management

## Folder structure
```
CRM-backend/
├── app/
│   ├── main.py                 # FastAPI app entrypoint
│   ├── models.py               # imports every model for Alembic autogenerate
│   ├── api/routers/            # central API router aggregator
│   ├── core/                   # config, database, security, logging
│   ├── middleware/             # request-id, etc.
│   ├── auth/                   # users + JWT auth  (models/schemas/service/routes)
│   ├── contacts/               # CRM contacts      (models/schemas/service/routes)
│   ├── companies/              # CRM companies
│   ├── leads/                  # CRM leads
│   ├── deals/                  # CRM deals / pipeline
│   ├── activities/             # calls, emails, tasks, notes
│   └── utils/
├── alembic/                    # migration environment + versions/
├── scripts/                    # one-off scripts (e.g. seed.py)
├── tests/
├── docker-compose.dev.yml      # Postgres + Redis
├── Dockerfile / Dockerfile.dev
├── dev_start.sh                # one-command local bootstrap
└── pyproject.toml
```

Each feature module follows the same four-file convention:
`models.py` (ORM), `schemas.py` (Pydantic), `service.py` (DB logic), `routes.py` (endpoints).

## Quick start
```bash
cp .env.example .env
./dev_start.sh
```
This installs deps, starts Docker Postgres + Redis, runs `alembic upgrade head`,
and serves the API at http://localhost:8000 (docs at `/docs`).

## Migrations
```bash
poetry run alembic revision --autogenerate -m "add table"
poetry run alembic upgrade head
```
