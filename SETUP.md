# Setup Guide - Job Market Analytics Platform

This guide will help you set up and run the Job Market Analytics Platform on your local machine or deploy it to the cloud.

## Prerequisites

- Python 3.10 or higher
- PostgreSQL 15 or higher
- Docker and Docker Compose (for containerized deployment)
- API keys for job search APIs:
  - Adzuna API (get from https://developer.adzuna.com/)
  - The Muse API (optional - basic access available without key)

## Local Development Setup

### Step 1: Clone and Navigate to Project

```bash
cd job-market-analytics
```

### Step 2: Create Virtual Environment

```bash
python -m venv venv

# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Set Up Environment Variables

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` and add your credentials:

```bash
# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=job_market_db
DB_USER=postgres
DB_PASSWORD=your_password

# API Keys
ADZUNA_APP_ID=your_adzuna_app_id
ADZUNA_API_KEY=your_adzuna_api_key
THEMUSE_API_KEY=your_themuse_key  # Optional

# Application Settings
ENVIRONMENT=development
LOG_LEVEL=INFO
```

### Step 5: Set Up PostgreSQL Database

#### Option A: Using existing PostgreSQL installation

```bash
# Create database
createdb job_market_db

# Run schema
psql -d job_market_db -f sql/schema.sql
```

#### Option B: Using Docker for PostgreSQL only

```bash
docker run -d \
  --name job_market_postgres \
  -e POSTGRES_DB=job_market_db \
  -e POSTGRES_PASSWORD=postgres \
  -p 5432:5432 \
  postgres:15-alpine

# Wait a few seconds, then run schema
psql -h localhost -U postgres -d job_market_db -f sql/schema.sql
```

### Step 6: Run the ETL Pipeline

```bash
# Run once
python -m src.orchestration.main_flow

# Or use make
make run-pipeline
```

### Step 7: Launch the Dashboard

```bash
# Run the dashboard
streamlit run src/dashboard/app.py

# Or use make
make run-dashboard
```

Visit http://localhost:8501 to view the dashboard.

## Docker Deployment (Recommended)

### Step 1: Set Up Environment Variables

```bash
cp .env.example .env
# Edit .env with your API keys
```

### Step 2: Build and Start Services

```bash
# Build images
docker-compose build

# Start all services
docker-compose up -d
```

This will start:
- PostgreSQL database (port 5432)
- ETL pipeline
- Prefect server (port 4200)
- Streamlit dashboard (port 8501)

### Step 3: Access the Services

- Dashboard: http://localhost:8501
- Prefect UI: http://localhost:4200
- PostgreSQL: localhost:5432

### Step 4: View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f dashboard
docker-compose logs -f etl_pipeline
```

### Step 5: Stop Services

```bash
docker-compose down
```

## Setting Up Scheduled Pipeline Execution

### Option 1: Using Prefect (Recommended)

1. Start Prefect server:
```bash
prefect server start
```

2. Deploy the flow:
```bash
cd src/orchestration
python deploy.py
```

3. The pipeline will now run automatically on schedule (default: daily at 6 AM)

4. Monitor executions at http://localhost:4200

### Option 2: Using Cron (Linux/Mac)

Add to crontab:
```bash
crontab -e

# Add this line (runs daily at 6 AM)
0 6 * * * cd /path/to/job-market-analytics && /path/to/venv/bin/python -m src.orchestration.main_flow >> logs/cron.log 2>&1
```

### Option 3: Using Task Scheduler (Windows)

Create a scheduled task that runs:
```
python -m src.orchestration.main_flow
```

## Customizing the Pipeline

### Modify Search Queries and Locations

Edit `config/config.yaml`:

```yaml
pipeline:
  queries:
    - "your custom query"
    - "another query"

  locations:
    - "Your City"
    - "Another City"
```

Or pass directly to the flow:

```python
from src.orchestration.main_flow import main_etl_flow

main_etl_flow(
    queries=["data engineer", "software engineer"],
    locations=["New York", "Remote"],
    max_pages=3
)
```

## Troubleshooting

### Issue: Database connection error

**Solution:**
- Check PostgreSQL is running: `psql -U postgres -c "SELECT 1"`
- Verify credentials in `.env` file
- Check firewall/network settings

### Issue: API rate limits

**Solution:**
- Reduce `max_pages` in config
- Increase `rate_limit_delay` in API client
- Use fewer queries/locations

### Issue: Out of memory

**Solution:**
- Process data in smaller batches
- Reduce `max_pages_per_query`
- Increase Docker memory allocation

### Issue: Dashboard shows no data

**Solution:**
- Verify database has data: `psql -d job_market_db -c "SELECT COUNT(*) FROM jobs"`
- Check database connection in dashboard
- Run pipeline first: `python -m src.orchestration.main_flow`

## Cloud Deployment

### AWS Deployment

1. **Database**: Use Amazon RDS for PostgreSQL
2. **Application**: Deploy on ECS/Fargate or EC2
3. **Scheduling**: Use Amazon EventBridge

```bash
# Example: Deploy to ECS
aws ecs create-cluster --cluster-name job-market-cluster

# Push images to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account>.dkr.ecr.us-east-1.amazonaws.com

docker tag job-market-analytics <account>.dkr.ecr.us-east-1.amazonaws.com/job-market-analytics
docker push <account>.dkr.ecr.us-east-1.amazonaws.com/job-market-analytics
```

### Google Cloud Deployment

1. **Database**: Use Cloud SQL for PostgreSQL
2. **Application**: Deploy on Cloud Run
3. **Scheduling**: Use Cloud Scheduler

```bash
# Deploy to Cloud Run
gcloud run deploy job-market-dashboard \
  --image gcr.io/PROJECT_ID/job-market-analytics \
  --platform managed \
  --region us-central1
```

### Azure Deployment

1. **Database**: Use Azure Database for PostgreSQL
2. **Application**: Deploy on Azure Container Instances
3. **Scheduling**: Use Azure Functions

## Performance Optimization

### Database Optimization

```sql
-- Add indexes for common queries
CREATE INDEX idx_jobs_created_at ON jobs(created_at);
CREATE INDEX idx_jobs_salary ON jobs(salary_avg);
CREATE INDEX idx_jobs_category ON jobs(category);

-- Refresh materialized views regularly
REFRESH MATERIALIZED VIEW CONCURRENTLY daily_job_stats;
```

### Pipeline Optimization

- Use parallel API calls (already implemented)
- Batch database inserts
- Cache intermediate results
- Use Parquet for processed data storage

### Dashboard Optimization

- Use database views for complex queries
- Implement caching with `@st.cache_data`
- Limit data fetched based on filters
- Use materialized views for aggregations

## Monitoring and Maintenance

### Monitor Pipeline Executions

```sql
-- View recent pipeline executions
SELECT * FROM pipeline_logs
ORDER BY started_at DESC
LIMIT 10;

-- Check for failures
SELECT * FROM pipeline_logs
WHERE status = 'FAILED'
ORDER BY started_at DESC;
```

### Database Maintenance

```sql
-- Check table sizes
SELECT
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

-- Vacuum and analyze
VACUUM ANALYZE jobs;
VACUUM ANALYZE job_skills;
```

## Next Steps

1. Customize the dashboard for your needs
2. Add more data sources
3. Implement ML models for salary prediction
4. Set up alerting for pipeline failures
5. Add data quality checks
6. Implement A/B testing for dashboard features

## Support

For issues or questions:
- Check the troubleshooting section above
- Review the code documentation
- Open an issue on GitHub
- Consult the API documentation for data sources
