#!/bin/bash
#
# Stop the CRM-backend dev infrastructure containers.
#
set -e
echo "Stopping CRM dev containers..."
docker compose -f docker-compose.dev.yml down
echo "✓ Containers stopped. (add --volumes to also drop the database data)"
