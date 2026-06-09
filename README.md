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
./dev_start.sh                       # deps + Docker Postgres/Redis + migrate + serve
poetry run python -m scripts.seed    # create the first superadmin (one time)
```
This installs deps, starts Docker Postgres + Redis, runs `alembic upgrade head`,
and serves the API at http://localhost:8000 (docs at `/docs`).
Postgres is published on host port **54324** (to coexist with other local DBs).

## Auth & roles (multi-tenant)

Two distinct concepts that share the word "company":
- **`organization`** = a **tenant** (a company that *uses* the CRM). Every tenant-scoped row carries `organization_id`.
- **`companies`** = CRM *account records* inside a tenant (a future domain module).

Three roles:

| Role | Scope | Can |
|---|---|---|
| `superadmin` | platform (no org) | create organizations (+ their first admin), list all orgs |
| `admin` | one organization | create/list users in their own org |
| `user` | one organization | use the CRM (no user/credential management) |

Provisioning chain: **superadmin → creates org + admin → admin creates users.**

Endpoints (all under `/api/v1`):

| Method | Path | Who |
|---|---|---|
| `POST` | `/auth/login` | anyone (email as `username`, form-encoded) → JWT |
| `GET`  | `/auth/me` | any authenticated user |
| `POST` | `/auth/users` | admin (creates user in own org) |
| `GET`  | `/auth/users` | admin (lists own-org users) |
| `POST` | `/organizations` | superadmin (org + first admin) |
| `GET`  | `/organizations` | superadmin |

Seed superadmin credentials come from `SUPERADMIN_EMAIL` / `SUPERADMIN_PASSWORD`
(`.env`). **Change them before any real deployment.**

## Migrations
```bash
poetry run alembic revision --autogenerate -m "add table"
poetry run alembic upgrade head
```
