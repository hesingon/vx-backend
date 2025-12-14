#!/bin/bash

# Health Monitoring Script for VX Backend
# This script checks if your services are running and sends alerts if needed

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "================================================"
echo "  VX Backend Health Check"
echo "  $(date)"
echo "================================================"
echo ""

# Check if containers are running
echo "Checking Docker containers..."
API_STATUS=$(docker inspect -f '{{.State.Status}}' vx-api-prod 2>/dev/null || echo "not found")
DB_STATUS=$(docker inspect -f '{{.State.Status}}' vx-postgres-prod 2>/dev/null || echo "not found")

if [ "$API_STATUS" == "running" ]; then
    echo -e "${GREEN}✓ API Container: Running${NC}"
else
    echo -e "${RED}✗ API Container: $API_STATUS${NC}"
fi

if [ "$DB_STATUS" == "running" ]; then
    echo -e "${GREEN}✓ Database Container: Running${NC}"
else
    echo -e "${RED}✗ Database Container: $DB_STATUS${NC}"
fi

echo ""

# Check API health endpoint
echo "Checking API health endpoint..."
API_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost/health 2>/dev/null || echo "000")

if [ "$API_RESPONSE" == "200" ]; then
    echo -e "${GREEN}✓ API Health Check: OK (HTTP 200)${NC}"
else
    echo -e "${RED}✗ API Health Check: Failed (HTTP $API_RESPONSE)${NC}"
fi

echo ""

# Check database connectivity
echo "Checking database connectivity..."
DB_CHECK=$(docker exec vx-postgres-prod psql -U postgres -d vx_app -c "SELECT 1;" 2>/dev/null || echo "failed")

if [[ "$DB_CHECK" == *"1 row"* ]]; then
    echo -e "${GREEN}✓ Database Connection: OK${NC}"
else
    echo -e "${RED}✗ Database Connection: Failed${NC}"
fi

echo ""

# Check disk space
echo "Checking disk space..."
DISK_USAGE=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')

if [ "$DISK_USAGE" -lt 80 ]; then
    echo -e "${GREEN}✓ Disk Usage: ${DISK_USAGE}%${NC}"
elif [ "$DISK_USAGE" -lt 90 ]; then
    echo -e "${YELLOW}⚠ Disk Usage: ${DISK_USAGE}% (Warning)${NC}"
else
    echo -e "${RED}✗ Disk Usage: ${DISK_USAGE}% (Critical)${NC}"
fi

echo ""

# Check memory usage
echo "Checking memory usage..."
MEMORY_USAGE=$(free | awk 'NR==2 {printf "%.0f", $3*100/$2}')

if [ "$MEMORY_USAGE" -lt 80 ]; then
    echo -e "${GREEN}✓ Memory Usage: ${MEMORY_USAGE}%${NC}"
elif [ "$MEMORY_USAGE" -lt 90 ]; then
    echo -e "${YELLOW}⚠ Memory Usage: ${MEMORY_USAGE}% (Warning)${NC}"
else
    echo -e "${RED}✗ Memory Usage: ${MEMORY_USAGE}% (Critical)${NC}"
fi

echo ""

# Show container stats
echo "Container Resource Usage:"
docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}" vx-api-prod vx-postgres-prod

echo ""
echo "================================================"
echo "Health check completed"
echo "================================================"

# Optional: Send alert if any service is down
# Uncomment and configure your notification method
# if [ "$API_STATUS" != "running" ] || [ "$DB_STATUS" != "running" ]; then
#     # Send email, Slack notification, etc.
#     echo "ALERT: Service is down!"
# fi


