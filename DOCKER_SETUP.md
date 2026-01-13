# Docker Setup for PostgreSQL

Docker Desktop is installed but needs to be fully started. Here's what to do:

## Current Status
- ✅ Docker Desktop is installed at `/Applications/Docker.app`
- ⏳ Docker Desktop is starting up (can take 1-2 minutes)
- ⏳ Waiting for Docker daemon to be ready

## Manual Setup Steps

### Step 1: Ensure Docker Desktop is Running

Look for the Docker icon in your menu bar (top-right of screen). It should show:
- 🐳 Docker Desktop is running (icon is steady)

If you see "Docker Desktop is starting..." wait a minute or two.

### Step 2: Start PostgreSQL Container

Once Docker is ready, run this command:

```bash
docker run -d \
  --name job_market_postgres \
  -e POSTGRES_DB=job_market_db \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -p 5432:5432 \
  postgres:15-alpine
```

This will:
- Download PostgreSQL 15 (Alpine Linux, lightweight)
- Create a container named `job_market_postgres`
- Set up database `job_market_db`
- Use password `postgres`
- Expose on port 5432

### Step 3: Wait for PostgreSQL to Start

```bash
# Wait 10 seconds for PostgreSQL to initialize
sleep 10

# Check if it's running
docker ps | grep job_market_postgres
```

You should see output showing the container is running.

### Step 4: Install PostgreSQL Client (if needed)

To run the schema, you need the `psql` client:

```bash
# Option A: Install via Homebrew (recommended)
brew install libpq
echo 'export PATH="/opt/homebrew/opt/libpq/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc

# Option B: Install full PostgreSQL (includes client)
brew install postgresql@15
```

### Step 5: Run the Database Schema

```bash
cd /Users/muratkahraman/Downloads/jobs/job-market-analytics

# Run schema to create tables
psql -h localhost -U postgres -d job_market_db -f sql/schema.sql
# Password: postgres
```

### Step 6: Verify Database Setup

```bash
# Connect to database
psql -h localhost -U postgres -d job_market_db
# Password: postgres

# Inside psql, run:
\dt                    # List tables (should show 6 tables)
\dv                    # List views (should show 2 views)
SELECT COUNT(*) FROM jobs;   # Should return 0 (no data yet)
\q                     # Quit
```

Expected tables:
- jobs
- skills
- job_skills
- companies
- skill_statistics
- pipeline_logs

### Step 7: Update .env File

Make sure your `.env` has these database settings:

```bash
DB_HOST=localhost
DB_PORT=5432
DB_NAME=job_market_db
DB_USER=postgres
DB_PASSWORD=postgres
```

## Quick Commands Reference

```bash
# Start container
docker start job_market_postgres

# Stop container
docker stop job_market_postgres

# View logs
docker logs job_market_postgres

# Remove container (if you need to start over)
docker rm -f job_market_postgres

# Connect to database
psql -h localhost -U postgres -d job_market_db
```

## Alternative: Use Docker Compose (Full Stack)

If you want everything (database + ETL + dashboard) in Docker:

```bash
cd /Users/muratkahraman/Downloads/jobs/job-market-analytics

# Make sure .env has your API keys first!

# Start all services
docker-compose up -d

# This starts:
# - PostgreSQL (port 5432)
# - ETL Pipeline
# - Prefect Server (port 4200)
# - Streamlit Dashboard (port 8501)
```

Then access:
- Dashboard: http://localhost:8501
- Prefect UI: http://localhost:4200

## Troubleshooting

### "Cannot connect to Docker daemon"
- Make sure Docker Desktop is running
- Check the Docker icon in menu bar
- Try: `docker info` to verify

### "Port 5432 already in use"
- Another PostgreSQL is running
- Stop it: `brew services stop postgresql`
- Or use different port: `-p 5433:5432`

### "Connection refused to localhost:5432"
- Container might not be ready yet
- Wait 10-15 seconds after starting
- Check logs: `docker logs job_market_postgres`

### Schema fails to run
- Make sure psql client is installed
- Check password is `postgres`
- Verify database exists: `docker exec job_market_postgres psql -U postgres -l`

## What's Next

Once PostgreSQL is set up:

1. **Add API Keys** to `.env`
2. **Run ETL Pipeline**: `python -m src.orchestration.main_flow`
3. **Launch Dashboard**: `streamlit run src/dashboard/app.py`

---

**Note**: Docker Desktop can take 1-2 minutes to fully start on first launch after a restart.
