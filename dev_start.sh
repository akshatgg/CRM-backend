#!/bin/bash
#
# CRM-backend local development bootstrap.
# Brings up the Dockerized PostgreSQL (+ Redis), installs deps, runs Alembic
# migrations, and starts the FastAPI dev server.
#
set -e

GREEN='\033[0;32m'; BLUE='\033[0;34m'; YELLOW='\033[1;33m'; RED='\033[0;31m'; NC='\033[0m'

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}   CRM-API Development Environment${NC}"
echo -e "${BLUE}========================================${NC}"

# ── 1. Resolve Poetry ─────────────────────────────────────────────
echo -e "${YELLOW}[1/4] Installing Python dependencies...${NC}"
if ! command -v poetry &> /dev/null; then
    echo -e "${RED}Poetry not found. Install it: https://python-poetry.org/docs/#installation${NC}"
    exit 1
fi
poetry env use python3.12 >/dev/null 2>&1 || true
poetry install
echo -e "${GREEN}✓ Dependencies installed${NC}"

# ── 2. Start infrastructure containers ────────────────────────────
echo -e "${YELLOW}[2/4] Starting Docker containers (PostgreSQL, Redis)...${NC}"
docker compose -f docker-compose.dev.yml up -d

echo -e "${YELLOW}Waiting for PostgreSQL to be ready...${NC}"
for i in {1..30}; do
    if docker compose -f docker-compose.dev.yml exec -T postgres-db pg_isready -U postgres -d crm &> /dev/null; then
        echo -e "${GREEN}✓ PostgreSQL is ready${NC}"
        break
    fi
    [ "$i" -eq 30 ] && echo -e "${RED}PostgreSQL did not become ready in time${NC}" && exit 1
    sleep 2
done

# ── 3. Environment + migrations ───────────────────────────────────
echo -e "${YELLOW}[3/4] Running database migrations...${NC}"
if [ -f .env ]; then set -a; source .env; set +a; fi
export DATABASE_URL="${DATABASE_URL:-postgresql://postgres:postgres@localhost:54322/crm}"
export ENVIRONMENT="${ENVIRONMENT:-local}"
poetry run alembic upgrade head
echo -e "${GREEN}✓ Migrations applied${NC}"

# ── 4. Start the API ──────────────────────────────────────────────
echo -e "${YELLOW}[4/4] Starting uvicorn on http://localhost:8000 ...${NC}"
if command -v lsof &> /dev/null; then
    PID=$(lsof -ti:8000 2>/dev/null || true)
    [ -n "$PID" ] && kill -9 "$PID" 2>/dev/null || true
fi

echo ""
echo -e "${GREEN}Services:${NC}"
echo -e "  • API:        http://localhost:8000   (docs: /docs)"
echo -e "  • PostgreSQL: postgresql://postgres:postgres@localhost:54322/crm"
echo -e "  • Redis:      redis://localhost:6379"
echo ""

poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
