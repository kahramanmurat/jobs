# Job Market Analytics Platform

An end-to-end data engineering project that automates the collection, processing, and visualization of job market data to provide insights into hiring trends, in-demand skills, and salary patterns.

## Project Overview

This platform demonstrates a complete ETL pipeline implementation with:
- Automated data extraction from job posting APIs
- Data cleaning and transformation workflows
- PostgreSQL database for structured storage
- Prefect orchestration for scheduled pipeline execution
- Interactive Streamlit dashboard for analytics and visualization
- Full containerization with Docker for easy deployment

## Architecture

```
┌─────────────────┐
│  Job APIs       │
│  (Data Sources) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Extraction     │
│  Module         │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Transformation │
│  & Cleaning     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  PostgreSQL DB  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Streamlit      │
│  Dashboard      │
└─────────────────┘
         ▲
         │
    ┌────┴────┐
    │ Prefect │
    │ Scheduler│
    └─────────┘
```

## Features

- **Automated Data Collection**: Fetches job postings from multiple APIs
- **Data Processing**: Cleans, normalizes, and enriches job data
- **Database Management**: Structured storage with PostgreSQL
- **Scheduled Execution**: Prefect workflows for automated daily updates
- **Interactive Analytics**: Streamlit dashboard with multiple visualizations:
  - Hiring trends over time
  - Top in-demand skills
  - Salary distributions by role/location
  - Company hiring patterns
  - Remote vs on-site opportunities

## Tech Stack

- **Python 3.10+**
- **Data Processing**: Pandas, NumPy
- **Database**: PostgreSQL, SQLAlchemy
- **Orchestration**: Prefect
- **Visualization**: Streamlit, Plotly, Matplotlib
- **Containerization**: Docker, Docker Compose
- **APIs**: Job search APIs (Adzuna, The Muse, etc.)

## Project Structure

```
job-market-analytics/
├── src/
│   ├── extraction/          # API clients and data extraction
│   ├── transformation/      # Data cleaning and processing
│   ├── loading/            # Database operations
│   ├── orchestration/      # Prefect flows and tasks
│   └── dashboard/          # Streamlit app
├── config/                 # Configuration files
├── data/
│   ├── raw/               # Raw data from APIs
│   └── processed/         # Cleaned and transformed data
├── sql/                   # Database schemas and queries
├── tests/                 # Unit and integration tests
├── docs/                  # Additional documentation
├── docker-compose.yml     # Multi-container setup
├── Dockerfile            # Application container
├── requirements.txt      # Python dependencies
└── README.md
```

## Getting Started

### Prerequisites

- Docker and Docker Compose
- Python 3.10+
- API keys for job posting services

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd job-market-analytics
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys and configuration
```

3. Build and run with Docker:
```bash
docker-compose up -d
```

4. Access the dashboard:
```
http://localhost:8501
```

### Local Development Setup

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up PostgreSQL database:
```bash
psql -U postgres -f sql/schema.sql
```

4. Run the pipeline:
```bash
python -m src.orchestration.main_flow
```

5. Start the dashboard:
```bash
streamlit run src/dashboard/app.py
```

## Pipeline Execution

The ETL pipeline can be run in multiple ways:

### Manual Execution
```bash
python -m src.orchestration.main_flow
```

### Scheduled Execution (Prefect)
```bash
# Start Prefect server
prefect server start

# Deploy the flow
python -m src.orchestration.deploy

# The pipeline will run on schedule (default: daily at 6 AM)
```

## Data Sources

This project uses the following job posting APIs:
- **Adzuna API**: Job listings with salary data
- **The Muse API**: Company and culture information
- *Additional sources can be easily integrated*

## Dashboard Features

The Streamlit dashboard provides:

1. **Overview Metrics**
   - Total jobs processed
   - Average salaries by category
   - Top hiring companies

2. **Trend Analysis**
   - Job posting volume over time
   - Salary trends by role
   - Geographic distribution

3. **Skills Analysis**
   - Most in-demand technical skills
   - Skills correlation with salary
   - Emerging skills trends

4. **Filters and Exploration**
   - Filter by location, company, salary range
   - Search specific job titles
   - Export filtered data

## Configuration

Edit `config/config.yaml` to customize:
- API endpoints and keys
- Database connection settings
- Pipeline schedule
- Dashboard appearance

## Testing

Run the test suite:
```bash
pytest tests/
```

## Deployment

### Cloud Deployment Options

**AWS**:
- RDS for PostgreSQL
- ECS/Fargate for containers
- CloudWatch for monitoring

**GCP**:
- Cloud SQL for PostgreSQL
- Cloud Run for containers
- Cloud Scheduler for orchestration

**Azure**:
- Azure Database for PostgreSQL
- Azure Container Instances
- Azure Functions for scheduling

## Future Enhancements

- [ ] Add more job APIs for broader coverage
- [ ] Implement ML model for salary prediction
- [ ] Add email alerts for specific job matches
- [ ] Create API endpoints for programmatic access
- [ ] Add sentiment analysis on job descriptions
- [ ] Implement data quality monitoring
- [ ] Add A/B testing for dashboard features

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## License

MIT License - see LICENSE file for details

## Contact

[Your Name] - [Your Email]
Project Link: [GitHub Repository URL]

## Acknowledgments

- Job posting data from Adzuna and The Muse APIs
- Built with Python and open-source tools
- Inspired by real-world data engineering practices
