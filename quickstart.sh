#!/bin/bash

# Job Market Analytics - Quick Start Script
# This script helps you get started quickly with the project

set -e  # Exit on error

echo "=========================================="
echo "Job Market Analytics - Quick Start"
echo "=========================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✓ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and add your API keys before proceeding!"
    echo ""
    read -p "Press Enter after you've edited .env with your API keys..."
fi

# Check Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✓ Docker and Docker Compose are installed"
echo ""

# Ask user for deployment method
echo "Choose deployment method:"
echo "1) Docker (Recommended - includes database, ETL, and dashboard)"
echo "2) Local Python (Requires PostgreSQL to be installed separately)"
echo ""
read -p "Enter choice (1 or 2): " choice

if [ "$choice" = "1" ]; then
    echo ""
    echo "Starting Docker deployment..."
    echo ""

    # Build images
    echo "Building Docker images..."
    docker-compose build
    echo "✓ Docker images built"
    echo ""

    # Start services
    echo "Starting services..."
    docker-compose up -d
    echo "✓ Services started"
    echo ""

    # Wait for database to be ready
    echo "Waiting for database to be ready..."
    sleep 10
    echo "✓ Database ready"
    echo ""

    echo "=========================================="
    echo "Deployment Complete! 🎉"
    echo "=========================================="
    echo ""
    echo "Access your services:"
    echo "  • Dashboard: http://localhost:8501"
    echo "  • Prefect UI: http://localhost:4200"
    echo "  • PostgreSQL: localhost:5432"
    echo ""
    echo "To view logs:"
    echo "  docker-compose logs -f"
    echo ""
    echo "To stop services:"
    echo "  docker-compose down"
    echo ""

elif [ "$choice" = "2" ]; then
    echo ""
    echo "Setting up local Python environment..."
    echo ""

    # Check Python
    if ! command -v python3 &> /dev/null; then
        echo "❌ Python 3 is not installed. Please install Python 3.10+ first."
        exit 1
    fi

    echo "✓ Python 3 is installed"
    echo ""

    # Create virtual environment
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
    echo ""

    # Activate virtual environment
    echo "Activating virtual environment..."
    source venv/bin/activate
    echo "✓ Virtual environment activated"
    echo ""

    # Install dependencies
    echo "Installing Python dependencies..."
    pip install -r requirements.txt
    echo "✓ Dependencies installed"
    echo ""

    # Check PostgreSQL
    if ! command -v psql &> /dev/null; then
        echo "⚠️  PostgreSQL client not found in PATH"
        echo "Make sure PostgreSQL is installed and accessible"
    fi

    echo "=========================================="
    echo "Setup Complete! 🎉"
    echo "=========================================="
    echo ""
    echo "Next steps:"
    echo ""
    echo "1. Set up PostgreSQL database:"
    echo "   createdb job_market_db"
    echo "   psql -d job_market_db -f sql/schema.sql"
    echo ""
    echo "2. Run the ETL pipeline:"
    echo "   python -m src.orchestration.main_flow"
    echo ""
    echo "3. Start the dashboard:"
    echo "   streamlit run src/dashboard/app.py"
    echo ""
    echo "The dashboard will open at http://localhost:8501"
    echo ""

else
    echo "Invalid choice. Exiting."
    exit 1
fi

echo "For more details, see:"
echo "  • README.md - Project overview"
echo "  • SETUP.md - Detailed setup instructions"
echo "  • PROJECT_SUMMARY.md - Technical details"
echo ""
