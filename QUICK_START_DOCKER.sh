#!/bin/bash

# Quick Start Script for Docker PostgreSQL Setup
# Run this once Docker Desktop is fully started

set -e  # Exit on error

echo "======================================================================"
echo "  Job Market Analytics - Docker PostgreSQL Setup"
echo "======================================================================"
echo ""

# Check if Docker is running
if ! docker info >/dev/null 2>&1; then
    echo "❌ Docker is not running!"
    echo ""
    echo "Please:"
    echo "1. Open Docker Desktop from Applications"
    echo "2. Wait for the whale icon in menu bar to be steady"
    echo "3. Run this script again"
    exit 1
fi

echo "✓ Docker is running"
echo ""

# Navigate to project directory
cd "$(dirname "$0")"
echo "✓ In project directory: $(pwd)"
echo ""

# Check if container already exists
if docker ps -a | grep -q job_market_postgres; then
    echo "⚠️  Container 'job_market_postgres' already exists"
    read -p "Remove and recreate? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        docker rm -f job_market_postgres
        echo "✓ Old container removed"
    else
        echo "Skipping container creation..."
    fi
fi

# Start PostgreSQL container
if ! docker ps | grep -q job_market_postgres; then
    echo "Starting PostgreSQL container..."
    docker run -d \
      --name job_market_postgres \
      -e POSTGRES_DB=job_market_db \
      -e POSTGRES_USER=postgres \
      -e POSTGRES_PASSWORD=postgres \
      -p 5432:5432 \
      postgres:15-alpine

    echo "✓ Container started"
    echo ""

    # Wait for PostgreSQL to initialize
    echo "Waiting for PostgreSQL to initialize (15 seconds)..."
    sleep 15
else
    echo "✓ Container already running"
    echo ""
fi

# Check if PostgreSQL is ready
echo "Checking PostgreSQL status..."
if docker exec job_market_postgres pg_isready -U postgres >/dev/null 2>&1; then
    echo "✓ PostgreSQL is ready"
else
    echo "⚠️  PostgreSQL might still be starting..."
    echo "Waiting 5 more seconds..."
    sleep 5
fi
echo ""

# Run database schema
echo "Creating database schema..."
if docker exec -i job_market_postgres psql -U postgres -d job_market_db < sql/schema.sql 2>&1 | grep -q "CREATE"; then
    echo "✓ Database schema created successfully"
else
    echo "⚠️  Schema may already exist or there was an error"
fi
echo ""

# Verify tables
echo "Verifying database setup..."
TABLE_COUNT=$(docker exec job_market_postgres psql -U postgres -d job_market_db -t -c "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE';" | tr -d ' ')

if [ "$TABLE_COUNT" = "6" ]; then
    echo "✓ All 6 tables created successfully"
else
    echo "⚠️  Expected 6 tables, found $TABLE_COUNT"
fi
echo ""

# Update .env file
echo "Checking .env configuration..."
if grep -q "DB_HOST=localhost" .env && grep -q "DB_USER=postgres" .env; then
    echo "✓ .env already configured for Docker PostgreSQL"
else
    echo "Updating .env file..."
    sed -i.bak 's/DB_HOST=.*/DB_HOST=localhost/' .env
    sed -i.bak 's/DB_USER=.*/DB_USER=postgres/' .env
    sed -i.bak 's/DB_PASSWORD=.*/DB_PASSWORD=postgres/' .env
    sed -i.bak 's/DB_PORT=.*/DB_PORT=5432/' .env
    sed -i.bak 's/DB_NAME=.*/DB_NAME=job_market_db/' .env
    echo "✓ .env file updated"
fi
echo ""

# Test connection with Python
echo "Testing database connection with Python..."
source venv/bin/activate 2>/dev/null || true

python3 << 'EOF'
import sys
sys.path.insert(0, '.')
try:
    from src.loading.database import DatabaseManager
    db = DatabaseManager()
    result = db.execute_query("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='public';")
    count = result.fetchone()[0]
    print(f"✓ Python connection successful! Found {count} tables")
except Exception as e:
    print(f"⚠️  Python connection test failed: {e}")
EOF

echo ""
echo "======================================================================"
echo "  PostgreSQL Setup Complete!"
echo "======================================================================"
echo ""
echo "Container Details:"
echo "  Name:     job_market_postgres"
echo "  Database: job_market_db"
echo "  User:     postgres"
echo "  Password: postgres"
echo "  Port:     5432"
echo ""
echo "Useful Commands:"
echo "  docker ps                                    # Check if running"
echo "  docker logs job_market_postgres              # View logs"
echo "  docker exec -it job_market_postgres psql -U postgres -d job_market_db  # Connect"
echo ""
echo "======================================================================"
echo "  Next Steps:"
echo "======================================================================"
echo ""
echo "1. Add API keys to .env file"
echo "   Get free keys from: https://developer.adzuna.com/"
echo ""
echo "2. Run the ETL pipeline:"
echo "   source venv/bin/activate"
echo "   python -m src.orchestration.main_flow"
echo ""
echo "3. Launch the dashboard:"
echo "   streamlit run src/dashboard/app.py"
echo "   Then visit: http://localhost:8501"
echo ""
echo "🚀 You're ready to go!"
echo ""
