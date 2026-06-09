#!/bin/sh
set -e

echo "=== Database Migration ==="
echo "Running: alembic upgrade head"
alembic upgrade head
echo "Migrations complete."
