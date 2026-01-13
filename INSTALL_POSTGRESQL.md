# Install PostgreSQL - Step by Step Guide

## Current Situation
- ✅ Python environment ready
- ✅ All dependencies installed
- ✅ Code tested and working
- ⏳ Need to install PostgreSQL

Since you don't have Homebrew installed, here are your options:

---

## OPTION 1: Install Homebrew, then PostgreSQL (Recommended)

### Step 1: Install Homebrew

Open Terminal and run:

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

This will:
- Ask for your password (required for installation)
- Take 5-10 minutes to install
- Show instructions to add Homebrew to your PATH

### Step 2: Add Homebrew to PATH

After installation, run these commands (Homebrew will tell you the exact commands):

```bash
# For Apple Silicon (M1/M2/M3):
echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
eval "$(/opt/homebrew/bin/brew shellenv)"
```

### Step 3: Install PostgreSQL

```bash
brew install postgresql@15
```

### Step 4: Start PostgreSQL

```bash
brew services start postgresql@15
```

### Step 5: Create Database

```bash
createdb job_market_db
```

### Step 6: Run Schema

```bash
cd /Users/muratkahraman/Downloads/jobs/job-market-analytics
psql -d job_market_db -f sql/schema.sql
```

### Step 7: Update .env

Edit `.env` file:

```bash
DB_HOST=localhost
DB_PORT=5432
DB_NAME=job_market_db
DB_USER=muratkahraman
DB_PASSWORD=
```

✅ Done! Skip to "After Installation" section below.

---

## OPTION 2: Download PostgreSQL Installer (No Homebrew needed)

### Step 1: Download PostgreSQL

Visit: https://www.enterprisedb.com/downloads/postgres-postgresql-downloads

- Select: **macOS**
- Version: **15.x**
- Download the installer

### Step 2: Run Installer

- Open the downloaded .dmg file
- Follow the installation wizard
- **Remember the password you set for postgres user!**
- Default port: 5432 (keep this)

### Step 3: Add psql to PATH

```bash
echo 'export PATH="/Library/PostgreSQL/15/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

### Step 4: Create Database

```bash
# Connect as postgres user
psql -U postgres

# Inside psql:
CREATE DATABASE job_market_db;
\q
```

### Step 5: Run Schema

```bash
cd /Users/muratkahraman/Downloads/jobs/job-market-analytics
psql -U postgres -d job_market_db -f sql/schema.sql
```

### Step 6: Update .env

Edit `.env` file:

```bash
DB_HOST=localhost
DB_PORT=5432
DB_NAME=job_market_db
DB_USER=postgres
DB_PASSWORD=your_password_here
```

✅ Done! Skip to "After Installation" section below.

---

## OPTION 3: Use Postgres.app (Easiest GUI option)

### Step 1: Download Postgres.app

Visit: https://postgresapp.com/

Download and install Postgres.app

### Step 2: Start Postgres.app

- Open Postgres.app from Applications
- Click "Initialize" to create a new server
- The server will start automatically

### Step 3: Add to PATH

```bash
sudo mkdir -p /etc/paths.d
echo /Applications/Postgres.app/Contents/Versions/latest/bin | sudo tee /etc/paths.d/postgresapp
```

Close and reopen Terminal.

### Step 4: Create Database

```bash
psql -d postgres
CREATE DATABASE job_market_db;
\q
```

### Step 5: Run Schema

```bash
cd /Users/muratkahraman/Downloads/jobs/job-market-analytics
psql -d job_market_db -f sql/schema.sql
```

### Step 6: Update .env

Edit `.env` file:

```bash
DB_HOST=localhost
DB_PORT=5432
DB_NAME=job_market_db
DB_USER=muratkahraman
DB_PASSWORD=
```

✅ Done! Continue to "After Installation" below.

---

## OPTION 4: Use Docker (Simplest, no system install)

If Docker Desktop is now running:

```bash
# Start PostgreSQL container
docker run -d \
  --name job_market_postgres \
  -e POSTGRES_DB=job_market_db \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -p 5432:5432 \
  postgres:15-alpine

# Wait 10 seconds
sleep 10

# You'll need psql client (install with Homebrew or option 2)
# Then run schema:
psql -h localhost -U postgres -d job_market_db -f sql/schema.sql
# Password: postgres
```

Update `.env`:
```bash
DB_HOST=localhost
DB_PORT=5432
DB_NAME=job_market_db
DB_USER=postgres
DB_PASSWORD=postgres
```

---

## After Installation - Verify Setup

### Test Connection

```bash
psql -d job_market_db -c "SELECT version();"
```

Should show PostgreSQL version info.

### Verify Tables

```bash
psql -d job_market_db
```

Inside psql:
```sql
\dt          -- List tables (should show 6 tables)
\dv          -- List views (should show 2 views)
\q           -- Quit
```

Expected tables:
1. jobs
2. skills
3. job_skills
4. companies
5. skill_statistics
6. pipeline_logs

### Test with Python

```bash
cd /Users/muratkahraman/Downloads/jobs/job-market-analytics
source venv/bin/activate

python3 << 'EOF'
from src.loading.database import DatabaseManager
try:
    db = DatabaseManager()
    result = db.execute_query("SELECT 1")
    print("✓ Database connection successful!")
except Exception as e:
    print(f"✗ Connection failed: {e}")
EOF
```

---

## My Recommendation

**For beginners**: Option 3 (Postgres.app) - GUI, easy to use

**For developers**: Option 1 (Homebrew) - Command line, easy updates

**For Docker users**: Option 4 - No system installation needed

**Fastest**: Option 3 (Postgres.app) - Just download and click

---

## What's Next

After PostgreSQL is installed:

### 1. Add API Keys to .env

```bash
cd /Users/muratkahraman/Downloads/jobs/job-market-analytics
nano .env
```

Add:
```
ADZUNA_APP_ID=your_app_id
ADZUNA_API_KEY=your_api_key
```

Get free keys: https://developer.adzuna.com/

### 2. Run the ETL Pipeline

```bash
source venv/bin/activate
python -m src.orchestration.main_flow
```

This will:
- Fetch jobs from APIs (1000+ jobs)
- Clean and transform data
- Load into PostgreSQL
- Takes 5-10 minutes

### 3. Launch Dashboard

```bash
streamlit run src/dashboard/app.py
```

Visit: **http://localhost:8501**

---

## Troubleshooting

### "psql: command not found"
- Make sure you added PostgreSQL to PATH
- Restart Terminal after adding to PATH

### "FATAL: database does not exist"
- Run: `createdb job_market_db`

### "Connection refused"
- PostgreSQL isn't running
- Homebrew: `brew services start postgresql@15`
- Postgres.app: Make sure app is open
- Docker: `docker ps` to check container

### "password authentication failed"
- Check password in .env matches PostgreSQL
- Try with no password (leave field empty)

---

## Quick Install Script

If you have Homebrew (or after installing it):

```bash
#!/bin/bash
brew install postgresql@15
brew services start postgresql@15
sleep 2
createdb job_market_db
cd /Users/muratkahraman/Downloads/jobs/job-market-analytics
psql -d job_market_db -f sql/schema.sql
echo "✓ PostgreSQL setup complete!"
```

---

**Choose your option and follow the steps. You're almost there!** 🚀
