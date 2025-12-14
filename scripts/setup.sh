#!/bin/bash
# Setup script for HelioPulse project
# Demonstrates Bash scripting skills

set -e  # Exit on error

echo "🚀 HelioPulse Setup Script"
echo "=========================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"
echo ""

# Build and start services
echo "📦 Building Docker images..."
docker-compose build

echo ""
echo "🚀 Starting services..."
docker-compose up -d

echo ""
echo "⏳ Waiting for services to be healthy..."
sleep 10

# Check service health
echo ""
echo "🏥 Checking service health..."

# Check simulator
if curl -f http://localhost:8000/health &> /dev/null; then
    echo "✅ Simulator is healthy"
else
    echo "⚠️  Simulator health check failed"
fi

# Check API
if curl -f http://localhost:8001/health &> /dev/null; then
    echo "✅ API is healthy"
else
    echo "⚠️  API health check failed"
fi

# Check PostgreSQL
if docker exec heliopulse-postgres pg_isready -U postgres &> /dev/null; then
    echo "✅ PostgreSQL is healthy"
else
    echo "⚠️  PostgreSQL health check failed"
fi

echo ""
echo "✨ Setup complete!"
echo ""
echo "Services are running:"
echo "  - Simulator: http://localhost:8000"
echo "  - API: http://localhost:8001"
echo "  - PostgreSQL: localhost:5432"
echo ""
echo "View logs: docker-compose logs -f"
echo "Stop services: docker-compose down"

