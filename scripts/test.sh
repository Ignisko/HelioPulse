#!/bin/bash
# Test script for HelioPulse project
# Tests all API endpoints and services

set -e

echo "🧪 HelioPulse Test Script"
echo "========================="
echo ""

BASE_URL_SIM="http://localhost:8000"
BASE_URL_API="http://localhost:8001"

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

test_endpoint() {
    local url=$1
    local description=$2
    
    echo -n "Testing $description... "
    if curl -f -s "$url" > /dev/null; then
        echo -e "${GREEN}✓ PASS${NC}"
        return 0
    else
        echo -e "${RED}✗ FAIL${NC}"
        return 1
    fi
}

test_json_endpoint() {
    local url=$1
    local description=$2
    
    echo -n "Testing $description... "
    response=$(curl -s "$url")
    if echo "$response" | grep -q "timestamp\|id\|angle"; then
        echo -e "${GREEN}✓ PASS${NC}"
        echo "  Response preview: $(echo "$response" | head -c 100)..."
        return 0
    else
        echo -e "${RED}✗ FAIL${NC}"
        echo "  Response: $response"
        return 1
    fi
}

# Test Simulator
echo "📡 Testing Simulator (Port 8000)"
echo "--------------------------------"
test_endpoint "$BASE_URL_SIM/" "Simulator root"
test_endpoint "$BASE_URL_SIM/health" "Simulator health"
test_json_endpoint "$BASE_URL_SIM/telemetry" "Simulator telemetry"
echo ""

# Test API
echo "🔌 Testing Analytics API (Port 8001)"
echo "------------------------------------"
test_endpoint "$BASE_URL_API/" "API root"
test_endpoint "$BASE_URL_API/health" "API health"
test_json_endpoint "$BASE_URL_API/latest" "Latest telemetry"
test_json_endpoint "$BASE_URL_API/history?hours=1&limit=10" "Telemetry history"
test_json_endpoint "$BASE_URL_API/anomalies?hours=24" "Anomalies"
echo ""

# Test Database Connection
echo "🗄️  Testing Database"
echo "--------------------"
if docker exec heliopulse-postgres psql -U postgres -d heliopulse -c "SELECT COUNT(*) FROM telemetry;" &> /dev/null; then
    count=$(docker exec heliopulse-postgres psql -U postgres -d heliopulse -t -c "SELECT COUNT(*) FROM telemetry;" | tr -d ' ')
    echo -e "${GREEN}✓ Database connected${NC}"
    echo "  Records in database: $count"
else
    echo -e "${RED}✗ Database connection failed${NC}"
fi
echo ""

# Summary
echo "✨ Test Summary"
echo "==============="
echo "All critical endpoints tested."
echo ""
echo "Next steps:"
echo "  1. Open dashboard/dashboard.ipynb in VS Code"
echo "  2. Run all cells to visualize data"
echo "  3. Check logs: docker-compose logs -f"

