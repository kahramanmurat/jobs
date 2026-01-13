-- Job Market Analytics Database Schema

-- Create extension for UUID support
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Jobs table: stores individual job postings
CREATE TABLE IF NOT EXISTS jobs (
    id SERIAL PRIMARY KEY,
    source VARCHAR(50) NOT NULL,
    job_id VARCHAR(255) NOT NULL,
    title VARCHAR(500) NOT NULL,
    company VARCHAR(255) NOT NULL,
    location VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(50),
    is_remote BOOLEAN DEFAULT FALSE,
    description TEXT,
    salary_min DECIMAL(12, 2),
    salary_max DECIMAL(12, 2),
    salary_avg DECIMAL(12, 2),
    salary_is_predicted BOOLEAN,
    contract_type VARCHAR(50),
    contract_time VARCHAR(50),
    category VARCHAR(255),
    url TEXT,
    created_at TIMESTAMP WITH TIME ZONE,
    extracted_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    seniority_level VARCHAR(50),
    job_type VARCHAR(50),
    requires_degree BOOLEAN,
    latitude DECIMAL(10, 7),
    longitude DECIMAL(10, 7),
    UNIQUE(source, job_id)
);

CREATE INDEX IF NOT EXISTS idx_company ON jobs(company);
CREATE INDEX IF NOT EXISTS idx_location ON jobs(location);
CREATE INDEX IF NOT EXISTS idx_created_at ON jobs(created_at);
CREATE INDEX IF NOT EXISTS idx_salary_avg ON jobs(salary_avg);
CREATE INDEX IF NOT EXISTS idx_category ON jobs(category);

-- Skills table: stores unique skills
CREATE TABLE IF NOT EXISTS skills (
    id SERIAL PRIMARY KEY,
    skill_name VARCHAR(100) UNIQUE NOT NULL,
    category VARCHAR(50)
);

CREATE INDEX IF NOT EXISTS idx_skill_name ON skills(skill_name);
CREATE INDEX IF NOT EXISTS idx_skill_category ON skills(category);

-- Job skills junction table: many-to-many relationship
CREATE TABLE IF NOT EXISTS job_skills (
    id SERIAL PRIMARY KEY,
    job_id INTEGER REFERENCES jobs(id) ON DELETE CASCADE,
    skill_id INTEGER REFERENCES skills(id) ON DELETE CASCADE,
    source VARCHAR(20) DEFAULT 'description',
    UNIQUE(job_id, skill_id)
);

CREATE INDEX IF NOT EXISTS idx_job_skills_job_id ON job_skills(job_id);
CREATE INDEX IF NOT EXISTS idx_job_skills_skill_id ON job_skills(skill_id);

-- Companies table: aggregated company information
CREATE TABLE IF NOT EXISTS companies (
    id SERIAL PRIMARY KEY,
    company_name VARCHAR(255) UNIQUE NOT NULL,
    total_jobs INTEGER DEFAULT 0,
    avg_salary DECIMAL(12, 2),
    remote_jobs INTEGER DEFAULT 0,
    most_common_title VARCHAR(500),
    first_seen TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_company_name ON companies(company_name);
CREATE INDEX IF NOT EXISTS idx_total_jobs ON companies(total_jobs);

-- Skill statistics table: pre-aggregated skill metrics
CREATE TABLE IF NOT EXISTS skill_statistics (
    id SERIAL PRIMARY KEY,
    skill_name VARCHAR(100) UNIQUE NOT NULL,
    job_count INTEGER DEFAULT 0,
    avg_salary DECIMAL(12, 2),
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_skill_stats_name ON skill_statistics(skill_name);
CREATE INDEX IF NOT EXISTS idx_skill_stats_count ON skill_statistics(job_count);

-- Pipeline execution logs
CREATE TABLE IF NOT EXISTS pipeline_logs (
    id SERIAL PRIMARY KEY,
    execution_id UUID DEFAULT uuid_generate_v4(),
    pipeline_name VARCHAR(100) NOT NULL,
    status VARCHAR(50) NOT NULL,
    records_extracted INTEGER DEFAULT 0,
    records_transformed INTEGER DEFAULT 0,
    records_loaded INTEGER DEFAULT 0,
    error_message TEXT,
    started_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE,
    duration_seconds INTEGER
);

CREATE INDEX IF NOT EXISTS idx_pipeline_execution_id ON pipeline_logs(execution_id);
CREATE INDEX IF NOT EXISTS idx_pipeline_started_at ON pipeline_logs(started_at);
CREATE INDEX IF NOT EXISTS idx_pipeline_status ON pipeline_logs(status);

-- Create view for job analytics
CREATE OR REPLACE VIEW job_analytics AS
SELECT
    j.id,
    j.title,
    j.company,
    j.location,
    j.city,
    j.state,
    j.country,
    j.is_remote,
    j.salary_avg,
    j.category,
    j.seniority_level,
    j.job_type,
    j.created_at,
    j.extracted_at,
    COUNT(DISTINCT js.skill_id) as skill_count,
    STRING_AGG(DISTINCT s.skill_name, ', ') as skills_list
FROM jobs j
LEFT JOIN job_skills js ON j.id = js.job_id
LEFT JOIN skills s ON js.skill_id = s.id
GROUP BY
    j.id, j.title, j.company, j.location, j.city, j.state,
    j.country, j.is_remote, j.salary_avg, j.category,
    j.seniority_level, j.job_type, j.created_at, j.extracted_at;

-- Create view for top hiring companies
CREATE OR REPLACE VIEW top_hiring_companies AS
SELECT
    company,
    COUNT(*) as total_jobs,
    AVG(salary_avg) as avg_salary,
    SUM(CASE WHEN is_remote THEN 1 ELSE 0 END) as remote_jobs,
    MAX(created_at) as latest_posting
FROM jobs
WHERE created_at >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY company
ORDER BY total_jobs DESC
LIMIT 50;

-- Create view for trending skills
CREATE OR REPLACE VIEW trending_skills AS
SELECT
    s.skill_name,
    s.category,
    COUNT(DISTINCT j.id) as job_count,
    AVG(j.salary_avg) as avg_salary,
    COUNT(DISTINCT j.company) as company_count
FROM skills s
JOIN job_skills js ON s.id = js.skill_id
JOIN jobs j ON js.job_id = j.id
WHERE j.created_at >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY s.skill_name, s.category
HAVING COUNT(DISTINCT j.id) >= 5
ORDER BY job_count DESC;

-- Create materialized view for faster dashboard queries
CREATE MATERIALIZED VIEW IF NOT EXISTS daily_job_stats AS
SELECT
    DATE(created_at) as job_date,
    COUNT(*) as total_jobs,
    AVG(salary_avg) as avg_salary,
    COUNT(DISTINCT company) as unique_companies,
    SUM(CASE WHEN is_remote THEN 1 ELSE 0 END) as remote_jobs,
    COUNT(CASE WHEN seniority_level = 'Entry-Level' THEN 1 END) as entry_level_jobs,
    COUNT(CASE WHEN seniority_level = 'Mid-Level' THEN 1 END) as mid_level_jobs,
    COUNT(CASE WHEN seniority_level = 'Senior-Level' THEN 1 END) as senior_level_jobs,
    COUNT(CASE WHEN seniority_level = 'Management' THEN 1 END) as management_jobs
FROM jobs
WHERE created_at >= CURRENT_DATE - INTERVAL '90 days'
GROUP BY DATE(created_at)
ORDER BY job_date DESC;

-- Create index on materialized view
CREATE UNIQUE INDEX IF NOT EXISTS idx_daily_job_stats_date
ON daily_job_stats(job_date);

-- Function to refresh materialized view
CREATE OR REPLACE FUNCTION refresh_daily_stats()
RETURNS VOID AS $$
BEGIN
    REFRESH MATERIALIZED VIEW CONCURRENTLY daily_job_stats;
END;
$$ LANGUAGE plpgsql;

-- Comments for documentation
COMMENT ON TABLE jobs IS 'Stores individual job postings from various sources';
COMMENT ON TABLE skills IS 'Master list of unique technical skills';
COMMENT ON TABLE job_skills IS 'Junction table linking jobs to their required skills';
COMMENT ON TABLE companies IS 'Aggregated statistics about hiring companies';
COMMENT ON TABLE skill_statistics IS 'Pre-computed metrics for skills analysis';
COMMENT ON TABLE pipeline_logs IS 'Audit log for ETL pipeline executions';
