# Docker PostgreSQL Setup - Step by Step

## Current Situation

Docker Desktop is installed but needs to be fully started. Here's how to set up PostgreSQL with Docker.

---

## Step 1: Ensure Docker Desktop is Running

1. **Check the menu bar** (top-right of your screen) for the Docker icon 🐳
2. Click on it and make sure it says **"Docker Desktop is running"**
3. If it says "Docker Desktop is starting...", wait 1-2 minutes

### Verify Docker is Ready

Open Terminal and run:

```bash
docker info
```

If you see Docker information (not an error), you're ready! If not, wait a bit longer.

---

## Step 2: Start PostgreSQL Container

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

**What this does:**
- Downloads PostgreSQL 15 (Alpine Linux - lightweight)
- Creates a container named `job_market_postgres`
- Sets up database `job_market_db`
- Username: `postgres`
- Password: `postgres`
- Exposes port 5432 on your machine

**Output:** You'll see a long container ID if successful.

---

## Step 3: Wait for PostgreSQL to Start

PostgreSQL needs about 10 seconds to initialize:

```bash
sleep 10
```

Verify it's running:

```bash
docker ps
```

You should see a row with `postgres:15-alpine` and status "Up".

Check logs to confirm it's ready:

```bash
docker logs job_market_postgres
```

Look for: `"database system is ready to accept connections"`

---

## Step 4: Run Database Schema

Now we need to create the tables. We'll run the schema directly in the container:

```bash
cd /Users/muratkahraman/Downloads/jobs/job-market-analytics

docker exec -i job_market_postgres psql -U postgres -d job_market_db < sql/schema.sql
```

**Expected output:** A series of `CREATE TABLE`, `CREATE INDEX`, and `CREATE VIEW` messages.

---

## Step 5: Verify Database Setup

Check that tables were created:

```bash
docker exec -it job_market_postgres psql -U postgres -d job_market_db -c "\dt"
```

You should see **6 tables**:
1. jobs
2. skills
3. job_skills
4. companies
5. skill_statistics
6. pipeline_logs

Check views:

```bash
docker exec -it job_market_postgres psql -U postgres -d job_market_db -c "\dv"
```

You should see **2 views** + 1 materialized view:
- job_analytics
- top_hiring_companies
- daily_job_stats (materialized)

---

## Step 6: Update .env File

Your `.env` file should already have these settings, but verify:

```bash
cat .env | grep DB_
```

Should show:
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=job_market_db
DB_USER=postgres
DB_PASSWORD=postgres
```

If not, edit `.env`:

```bash
nano .env
```

And add/update:
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=job_market_db
DB_USER=postgres
DB_PASSWORD=postgres
```

Save (Ctrl+O, Enter, Ctrl+X)

---

## Step 7: Test Database Connection with Python

```bash
cd /Users/muratkahraman/Downloads/jobs/job-market-analytics
source venv/bin/activate

python3 << 'EOF'
from src.loading.database import DatabaseManager
try:
    db = DatabaseManager()
    result = db.execute_query("SELECT version();")
    version = result.fetchone()[0]
    print(f"✓ Database connection successful!")
    print(f"PostgreSQL version: {version}")
except Exception as e:
    print(f"✗ Connection failed: {e}")
EOF
```

If you see "✓ Database connection successful!", you're all set!

---

## Quick Commands Reference

### Container Management

```bash
# Start container (if stopped)
docker start job_market_postgres

# Stop container
docker stop job_market_postgres

# Restart container
docker restart job_market_postgres

# View logs
docker logs job_market_postgres

# Follow logs in real-time
docker logs -f job_market_postgres

# Remove container (if you need to start over)
docker stop job_market_postgres
docker rm job_market_postgres
```

### Database Access

```bash
# Connect to database
docker exec -it job_market_postgres psql -U postgres -d job_market_db

# Inside psql:
\dt          # List tables
\dv          # List views
\d jobs      # Describe jobs table
SELECT COUNT(*) FROM jobs;
\q           # Quit

# Run SQL from outside
docker exec -i job_market_postgres psql -U postgres -d job_market_db -c "SELECT COUNT(*) FROM jobs;"
```

### Check Status

```bash
# Check if container is running
docker ps | grep job_market_postgres

# Check container stats
docker stats job_market_postgres --no-stream
```

---

## Troubleshooting

### "Cannot connect to the Docker daemon"

**Problem:** Docker Desktop isn't running

**Solution:**
1. Open Docker Desktop from Applications
2. Wait for it to fully start (whale icon in menu bar)
3. Try again

### "Conflict. The container name is already in use"

**Problem:** A container with this name already exists

**Solution:**
```bash
# Remove old container
docker rm -f job_market_postgres

# Run the docker run command again
```

### "Port 5432 is already allocated"

**Problem:** Another service is using port 5432

**Solution Option 1** - Stop other PostgreSQL:
```bash
brew services stop postgresql
```

**Solution Option 2** - Use different port:
```bash
docker run -d \
  --name job_market_postgres \
  -e POSTGRES_DB=job_market_db \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -p 5433:5432 \
  postgres:15-alpine

# Update .env:
DB_PORT=5433
```

### "Database connection failed"

**Check 1** - Container is running:
```bash
docker ps | grep job_market_postgres
```

**Check 2** - PostgreSQL is ready:
```bash
docker logs job_market_postgres | grep "ready to accept connections"
```

**Check 3** - Port is correct:
```bash
cat .env | grep DB_PORT
```

### Schema fails to run

**Problem:** Syntax error or file not found

**Solution:**
```bash
# Verify you're in the right directory
pwd
# Should show: /Users/muratkahraman/Downloads/jobs/job-market-analytics

# Verify schema file exists
ls -la sql/schema.sql

# Try running it again
docker exec -i job_market_postgres psql -U postgres -d job_market_db < sql/schema.sql
```

---

## After Setup Complete

Once PostgreSQL is running and schema is loaded:

### 1. Add API Keys

Edit `.env` and add:
```bash
ADZUNA_APP_ID=your_app_id
ADZUNA_API_KEY=your_api_key
```

Get keys: https://developer.adzuna.com/

### 2. Run ETL Pipeline

```bash
cd /Users/muratkahraman/Downloads/jobs/job-market-analytics
source venv/bin/activate

python -m src.orchestration.main_flow
```

This will:
- Extract jobs from APIs (1000+ jobs)
- Clean and transform data
- Load into PostgreSQL
- Takes 5-10 minutes

### 3. Launch Dashboard

```bash
streamlit run src/dashboard/app.py
```

Visit: **http://localhost:8501**

---

## Alternative: Use Full Docker Compose Stack

If you want everything (database + ETL + dashboard) in Docker:

```bash
cd /Users/muratkahraman/Downloads/jobs/job-market-analytics

# Make sure .env has your API keys!

# Start all services
docker-compose up -d
```

This starts:
- PostgreSQL (port 5432)
- ETL Pipeline
- Prefect Server (port 4200)
- Streamlit Dashboard (port 8501)

Access:
- Dashboard: http://localhost:8501
- Prefect UI: http://localhost:4200

---

## Data Persistence

Your data is stored inside the Docker container. If you remove the container, you'll lose the data.

**To persist data** (optional):

```bash
# Create a volume for data persistence
docker volume create postgres_data

# Run with volume
docker run -d \
  --name job_market_postgres \
  -e POSTGRES_DB=job_market_db \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -p 5432:5432 \
  -v postgres_data:/var/lib/postgresql/data \
  postgres:15-alpine
```

Now data persists even if you remove/recreate the container.

---

## Quick Setup Script (All-in-One)

Once Docker is running, run this:

```bash
#!/bin/bash
cd /Users/muratkahraman/Downloads/jobs/job-market-analytics

# Start PostgreSQL
docker run -d \
  --name job_market_postgres \
  -e POSTGRES_DB=job_market_db \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -p 5432:5432 \
  postgres:15-alpine

# Wait for it to start
echo "Waiting for PostgreSQL to start..."
sleep 15

# Run schema
docker exec -i job_market_postgres psql -U postgres -d job_market_db < sql/schema.sql

# Test connection
docker exec -it job_market_postgres psql -U postgres -d job_market_db -c "\dt"

echo "✓ PostgreSQL setup complete!"
echo ""
echo "Next steps:"
echo "1. Add API keys to .env"
echo "2. Run: python -m src.orchestration.main_flow"
echo "3. Launch: streamlit run src/dashboard/app.py"
```

---

**You're all set! Once Docker Desktop is running, follow these steps and you'll have PostgreSQL ready in 2 minutes!** 🐳
