import pandas as pd
from typing import List, Dict, Optional
from loguru import logger
from sqlalchemy import text
from .database import DatabaseManager


class DataLoader:
    """Loads processed data into the database"""

    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize data loader

        Args:
            db_manager: Database manager instance
        """
        self.db = db_manager
        logger.info("DataLoader initialized")

    def load_jobs(self, df: pd.DataFrame) -> int:
        """
        Load job data into the database

        Args:
            df: DataFrame containing processed job data

        Returns:
            Number of jobs loaded
        """
        if df.empty:
            logger.warning("No jobs to load")
            return 0

        logger.info(f"Loading {len(df)} jobs into database")

        # Prepare DataFrame for database insertion
        df_db = self._prepare_jobs_dataframe(df)

        try:
            # Use pandas to_sql for bulk insert with conflict handling
            loaded_count = 0

            with self.db.get_session() as session:
                for _, row in df_db.iterrows():
                    try:
                        # Insert or update job
                        query = text("""
                            INSERT INTO jobs (
                                source, job_id, title, company, location,
                                city, state, country, is_remote, description,
                                salary_min, salary_max, salary_avg, salary_is_predicted,
                                contract_type, contract_time, category, url,
                                created_at, extracted_at, seniority_level,
                                job_type, requires_degree, latitude, longitude
                            ) VALUES (
                                :source, :job_id, :title, :company, :location,
                                :city, :state, :country, :is_remote, :description,
                                :salary_min, :salary_max, :salary_avg, :salary_is_predicted,
                                :contract_type, :contract_time, :category, :url,
                                :created_at, :extracted_at, :seniority_level,
                                :job_type, :requires_degree, :latitude, :longitude
                            )
                            ON CONFLICT (source, job_id)
                            DO UPDATE SET
                                title = EXCLUDED.title,
                                company = EXCLUDED.company,
                                location = EXCLUDED.location,
                                extracted_at = EXCLUDED.extracted_at
                            RETURNING id
                        """)

                        result = session.execute(query, row.to_dict())
                        job_id = result.fetchone()[0]

                        # Load skills for this job
                        if 'all_skills' in row and row['all_skills']:
                            self._load_job_skills(session, job_id, row['all_skills'])

                        loaded_count += 1

                    except Exception as e:
                        logger.error(f"Failed to load job {row.get('job_id')}: {e}")
                        continue

                session.commit()

            logger.info(f"Successfully loaded {loaded_count} jobs")
            return loaded_count

        except Exception as e:
            logger.error(f"Failed to load jobs: {e}")
            raise

    def _prepare_jobs_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Prepare DataFrame for database insertion"""
        # Select only columns that exist in the database schema
        db_columns = [
            'source', 'job_id', 'title', 'company', 'location',
            'city', 'state', 'country', 'is_remote', 'description',
            'salary_min', 'salary_max', 'salary_avg', 'salary_is_predicted',
            'contract_type', 'contract_time', 'category', 'url',
            'created_at', 'extracted_at', 'seniority_level',
            'job_type', 'requires_degree', 'latitude', 'longitude'
        ]

        # Create a copy with only available columns
        df_db = df.copy()

        # Ensure all required columns exist
        for col in db_columns:
            if col not in df_db.columns:
                df_db[col] = None

        return df_db[db_columns + ['all_skills']]

    def _load_job_skills(
        self,
        session,
        job_id: int,
        skills: List[str]
    ):
        """
        Load skills for a job

        Args:
            session: Database session
            job_id: Job ID
            skills: List of skill names
        """
        if not skills:
            return

        for skill_name in skills:
            try:
                # Insert skill if not exists
                skill_query = text("""
                    INSERT INTO skills (skill_name)
                    VALUES (:skill_name)
                    ON CONFLICT (skill_name) DO NOTHING
                    RETURNING id
                """)

                result = session.execute(skill_query, {'skill_name': skill_name})
                skill_row = result.fetchone()

                if skill_row:
                    skill_id = skill_row[0]
                else:
                    # Skill already exists, get its ID
                    get_skill_query = text(
                        "SELECT id FROM skills WHERE skill_name = :skill_name"
                    )
                    skill_id = session.execute(
                        get_skill_query,
                        {'skill_name': skill_name}
                    ).fetchone()[0]

                # Link job to skill
                job_skill_query = text("""
                    INSERT INTO job_skills (job_id, skill_id)
                    VALUES (:job_id, :skill_id)
                    ON CONFLICT (job_id, skill_id) DO NOTHING
                """)

                session.execute(
                    job_skill_query,
                    {'job_id': job_id, 'skill_id': skill_id}
                )

            except Exception as e:
                logger.error(f"Failed to load skill {skill_name}: {e}")
                continue

    def update_company_stats(self):
        """Update aggregated company statistics"""
        logger.info("Updating company statistics")

        query = """
            INSERT INTO companies (
                company_name, total_jobs, avg_salary,
                remote_jobs, most_common_title, last_updated
            )
            SELECT
                company,
                COUNT(*) as total_jobs,
                AVG(salary_avg) as avg_salary,
                SUM(CASE WHEN is_remote THEN 1 ELSE 0 END) as remote_jobs,
                MODE() WITHIN GROUP (ORDER BY COALESCE(title, 'Unknown')) as most_common_title,
                NOW() as last_updated
            FROM jobs
            WHERE company IS NOT NULL
            GROUP BY company
            ON CONFLICT (company_name)
            DO UPDATE SET
                total_jobs = EXCLUDED.total_jobs,
                avg_salary = EXCLUDED.avg_salary,
                remote_jobs = EXCLUDED.remote_jobs,
                most_common_title = EXCLUDED.most_common_title,
                last_updated = EXCLUDED.last_updated
        """

        self.db.execute_query(query)
        logger.info("Company statistics updated")

    def update_skill_stats(self):
        """Update aggregated skill statistics"""
        logger.info("Updating skill statistics")

        query = """
            INSERT INTO skill_statistics (
                skill_name, job_count, avg_salary, last_updated
            )
            SELECT
                s.skill_name,
                COUNT(DISTINCT j.id) as job_count,
                AVG(j.salary_avg) as avg_salary,
                NOW() as last_updated
            FROM skills s
            JOIN job_skills js ON s.id = js.skill_id
            JOIN jobs j ON js.job_id = j.id
            GROUP BY s.skill_name
            ON CONFLICT (skill_name)
            DO UPDATE SET
                job_count = EXCLUDED.job_count,
                avg_salary = EXCLUDED.avg_salary,
                last_updated = EXCLUDED.last_updated
        """

        self.db.execute_query(query)
        logger.info("Skill statistics updated")

    def log_pipeline_execution(
        self,
        pipeline_name: str,
        status: str,
        records_extracted: int = 0,
        records_transformed: int = 0,
        records_loaded: int = 0,
        error_message: Optional[str] = None,
        execution_id: Optional[str] = None
    ) -> str:
        """
        Log pipeline execution

        Args:
            pipeline_name: Name of the pipeline
            status: Execution status
            records_extracted: Number of records extracted
            records_transformed: Number of records transformed
            records_loaded: Number of records loaded
            error_message: Error message if failed
            execution_id: Optional execution ID

        Returns:
            Execution ID
        """
        query = text("""
            INSERT INTO pipeline_logs (
                execution_id, pipeline_name, status,
                records_extracted, records_transformed, records_loaded,
                error_message, completed_at
            )
            VALUES (
                COALESCE(:execution_id::uuid, uuid_generate_v4()),
                :pipeline_name, :status,
                :records_extracted, :records_transformed, :records_loaded,
                :error_message, NOW()
            )
            RETURNING execution_id
        """)

        result = self.db.execute_query(query, {
            'execution_id': execution_id,
            'pipeline_name': pipeline_name,
            'status': status,
            'records_extracted': records_extracted,
            'records_transformed': records_transformed,
            'records_loaded': records_loaded,
            'error_message': error_message
        })

        return str(result.fetchone()[0])
