# 🐳 Docker PostgreSQL - Ready to Run!

## Current Status

✅ Docker Desktop is installed
✅ Setup script created and ready
✅ Database schema prepared
✅ Python environment ready
✅ All code tested

⏳ Waiting for Docker Desktop to fully start

---

## Quick Setup (Once Docker is Running)

### Option 1: Automated Script (Easiest!)

Just run this one command:

```bash
cd /Users/muratkahraman/Downloads/jobs/job-market-analytics
./QUICK_START_DOCKER.sh
```

**This script will:**
- ✅ Check if Docker is running
- ✅ Start PostgreSQL container
- ✅ Wait for initialization
- ✅ Create database schema (6 tables + 3 views)
- ✅ Update .env file
- ✅ Test the connection
- ✅ Show you next steps

**Takes 2 minutes!**

### Option 2: Manual Commands

If you prefer to run commands manually:

```bash
cd /Users/muratkahraman/Downloads/jobs/job-market-analytics

# 1. Start PostgreSQL
docker run -d \
  --name job_market_postgres \
  -e POSTGRES_DB=job_market_db \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -p 5432:5432 \
  postgres:15-alpine

# 2. Wait for startup
sleep 15

# 3. Run schema
docker exec -i job_market_postgres psql -U postgres -d job_market_db < sql/schema.sql

# 4. Verify
docker exec -it job_market_postgres psql -U postgres -d job_market_db -c "\dt"
```

---

## How to Check if Docker is Ready

### Method 1: Menu Bar
Look at the top-right of your screen for the Docker whale icon 🐳
- If steady: ✅ Ready
- If animated: ⏳ Still starting

### Method 2: Terminal
```bash
docker info
```
- If you see Docker info: ✅ Ready
- If you see error: ⏳ Wait a bit more

### Method 3: Docker Desktop Window
Open Docker Desktop app and check the bottom-left corner
- Should say "Engine running"

---

## After PostgreSQL is Running

### 1. Verify Setup

```bash
# Check container is running
docker ps | grep job_market_postgres

# Check tables were created
docker exec -it job_market_postgres psql -U postgres -d job_market_db -c "\dt"

# Expected: 6 tables
# - jobs
# - skills
# - job_skills
# - companies
# - skill_statistics
# - pipeline_logs
```

### 2. Add API Keys

Edit `.env` file:
```bash
ADZUNA_APP_ID=your_app_id_here
ADZUNA_API_KEY=your_api_key_here
```

Get free keys: https://developer.adzuna.com/

### 3. Run Your Project!

```bash
cd /Users/muratkahraman/Downloads/jobs/job-market-analytics
source venv/bin/activate

# Run ETL pipeline (5-10 minutes)
python -m src.orchestration.main_flow

# Launch dashboard
streamlit run src/dashboard/app.py
```

Visit: **http://localhost:8501**

---

## Container Management

### Useful Commands

```bash
# Start container
docker start job_market_postgres

# Stop container
docker stop job_market_postgres

# Restart container
docker restart job_market_postgres

# View logs
docker logs job_market_postgres

# Connect to database
docker exec -it job_market_postgres psql -U postgres -d job_market_db

# Check container status
docker ps | grep job_market_postgres
```

### If Something Goes Wrong

**Remove and start over:**
```bash
docker rm -f job_market_postgres
./QUICK_START_DOCKER.sh
```

---

## Alternative: Full Docker Compose

If you want **everything** in Docker (database + ETL + dashboard):

```bash
cd /Users/muratkahraman/Downloads/jobs/job-market-analytics

# Make sure .env has your API keys first!

# Start all services
docker-compose up -d
```

This starts:
- PostgreSQL (port 5432)
- ETL Pipeline (automated)
- Prefect Server (port 4200)
- Streamlit Dashboard (port 8501)

**Access:**
- Dashboard: http://localhost:8501
- Prefect UI: http://localhost:4200

**Stop all:**
```bash
docker-compose down
```

---

## Troubleshooting

### Docker Desktop won't start

**Try:**
1. Quit Docker Desktop completely
2. Restart your Mac
3. Open Docker Desktop again
4. Wait 2-3 minutes

### "Cannot connect to Docker daemon"

**Solution:** Docker isn't fully started yet
- Check menu bar icon
- Wait a bit longer
- Try: `docker info`

### "Port 5432 already in use"

**Solution:** Another PostgreSQL is running
```bash
# Option 1: Use different port
docker run -d --name job_market_postgres \
  -e POSTGRES_DB=job_market_db \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -p 5433:5432 \
  postgres:15-alpine

# Then update .env: DB_PORT=5433

# Option 2: Stop other PostgreSQL
lsof -i :5432  # See what's using it
```

### Schema fails to run

**Solution:** Check file exists
```bash
ls -la sql/schema.sql
# Run from project root directory
cd /Users/muratkahraman/Downloads/jobs/job-market-analytics
```

---

## Files Available

| File | Purpose |
|------|---------|
| **QUICK_START_DOCKER.sh** | Automated setup script (use this!) |
| **DOCKER_POSTGRES_SETUP.md** | Detailed manual instructions |
| **DOCKER_READY.md** | This file - Quick reference |
| **docker-compose.yml** | Full stack deployment |

---

## Summary

🐳 **Docker PostgreSQL Setup**

**Step 1:** Wait for Docker Desktop to fully start (check menu bar icon)

**Step 2:** Run the automated script:
```bash
./QUICK_START_DOCKER.sh
```

**Step 3:** Add API keys to `.env`

**Step 4:** Run your project!

**That's it!** PostgreSQL will be running in Docker, completely isolated from your system.

---

## Next Action

**Right now:** Check if Docker is ready

```bash
docker info
```

**If ready:** Run `./QUICK_START_DOCKER.sh`

**If not ready:** Wait 1-2 minutes, Docker Desktop is still starting up

---

**You're almost there! Just waiting on Docker Desktop to finish starting.** 🚀
