from prefect import task
from typing import List, Dict
import pandas as pd
from loguru import logger
from dotenv import load_dotenv

# Load environment variables explicitly
load_dotenv()

from src.extraction import AdzunaClient, TheMuseClient
from src.transformation import JobDataProcessor
from src.loading import DatabaseManager, DataLoader


@task(name="Extract jobs from Adzuna", retries=3, retry_delay_seconds=60)
def extract_adzuna_jobs(
    queries: List[str],
    locations: List[str],
    max_pages: int = 5
) -> List[Dict]:
    """
    Extract jobs from Adzuna API

    Args:
        queries: List of job search queries
        locations: List of locations to search
        max_pages: Maximum pages per query

    Returns:
        List of job dictionaries
    """
    logger.info("Starting Adzuna job extraction")

    client = AdzunaClient()
    all_jobs = []

    try:
        for query in queries:
            for location in locations:
                for page in range(1, max_pages + 1):
                    jobs = client.fetch_jobs(
                        query=query,
                        location=location,
                        page=page
                    )
                    all_jobs.extend(jobs)

                    if len(jobs) < 50:  # Less than full page, no more results
                        break

        logger.info(f"Extracted {len(all_jobs)} jobs from Adzuna")
        return all_jobs

    except Exception as e:
        logger.error(f"Adzuna extraction failed: {e}")
        raise
    finally:
        client.close()


@task(name="Extract jobs from The Muse", retries=3, retry_delay_seconds=60)
def extract_themuse_jobs(
    queries: List[str],
    locations: List[str],
    max_pages: int = 5
) -> List[Dict]:
    """
    Extract jobs from The Muse API

    Args:
        queries: List of job search queries
        locations: List of locations to search
        max_pages: Maximum pages per query

    Returns:
        List of job dictionaries
    """
    logger.info("Starting The Muse job extraction")

    client = TheMuseClient()
    all_jobs = []

    try:
        for query in queries:
            for location in locations:
                for page in range(max_pages):
                    jobs = client.fetch_jobs(
                        query=query,
                        location=location,
                        page=page
                    )
                    all_jobs.extend(jobs)

                    if len(jobs) < 20:  # Less than full page
                        break

        logger.info(f"Extracted {len(all_jobs)} jobs from The Muse")
        return all_jobs

    except Exception as e:
        logger.error(f"The Muse extraction failed: {e}")
        raise
    finally:
        client.close()


@task(name="Combine job data", retries=2)
def combine_jobs(adzuna_jobs: List[Dict], themuse_jobs: List[Dict]) -> List[Dict]:
    """
    Combine jobs from multiple sources

    Args:
        adzuna_jobs: Jobs from Adzuna
        themuse_jobs: Jobs from The Muse

    Returns:
        Combined list of jobs
    """
    all_jobs = adzuna_jobs + themuse_jobs
    logger.info(f"Combined {len(all_jobs)} jobs from all sources")
    return all_jobs


@task(name="Transform and clean job data", retries=2)
def transform_jobs(jobs: List[Dict]) -> pd.DataFrame:
    """
    Transform and clean job data

    Args:
        jobs: Raw job data

    Returns:
        Cleaned DataFrame
    """
    logger.info("Starting job data transformation")

    processor = JobDataProcessor()
    df = processor.process_jobs(jobs)

    logger.info(f"Transformation completed: {len(df)} jobs processed")
    return df


@task(name="Load jobs to database", retries=2)
def load_jobs(df: pd.DataFrame) -> int:
    """
    Load jobs to database

    Args:
        df: Processed job DataFrame

    Returns:
        Number of jobs loaded
    """
    logger.info("Starting database load")

    db_manager = DatabaseManager()
    loader = DataLoader(db_manager)

    try:
        count = loader.load_jobs(df)
        logger.info(f"Successfully loaded {count} jobs to database")
        return count

    except Exception as e:
        logger.error(f"Database load failed: {e}")
        raise
    finally:
        db_manager.close()


@task(name="Update aggregated statistics", retries=2)
def update_statistics():
    """Update company and skill statistics"""
    logger.info("Updating aggregated statistics")

    db_manager = DatabaseManager()
    loader = DataLoader(db_manager)

    try:
        loader.update_company_stats()
        loader.update_skill_stats()

        # Refresh materialized view
        db_manager.refresh_materialized_view('daily_job_stats')

        logger.info("Statistics update completed")

    except Exception as e:
        logger.error(f"Statistics update failed: {e}")
        raise
    finally:
        db_manager.close()


@task(name="Log pipeline execution", retries=2)
def log_execution(
    pipeline_name: str,
    status: str,
    records_extracted: int = 0,
    records_transformed: int = 0,
    records_loaded: int = 0,
    error_message: str = None
) -> str:
    """
    Log pipeline execution to database

    Args:
        pipeline_name: Name of the pipeline
        status: Execution status
        records_extracted: Number of records extracted
        records_transformed: Number of records transformed
        records_loaded: Number of records loaded
        error_message: Error message if failed

    Returns:
        Execution ID
    """
    db_manager = DatabaseManager()
    loader = DataLoader(db_manager)

    try:
        execution_id = loader.log_pipeline_execution(
            pipeline_name=pipeline_name,
            status=status,
            records_extracted=records_extracted,
            records_transformed=records_transformed,
            records_loaded=records_loaded,
            error_message=error_message
        )

        logger.info(f"Logged pipeline execution: {execution_id}")
        return execution_id

    finally:
        db_manager.close()


@task(name="Save raw data backup", retries=1)
def save_raw_data(jobs: List[Dict], filename: str):
    """
    Save raw data as backup

    Args:
        jobs: Raw job data
        filename: Output filename
    """
    import json
    from pathlib import Path

    output_dir = Path('data/raw')
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / filename

    with open(output_path, 'w') as f:
        json.dump(jobs, f, indent=2, default=str)

    logger.info(f"Saved raw data to {output_path}")


@task(name="Save processed data", retries=1)
def save_processed_data(df: pd.DataFrame, filename: str):
    """
    Save processed data

    Args:
        df: Processed DataFrame
        filename: Output filename
    """
    from pathlib import Path

    output_dir = Path('data/processed')
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / filename

    df.to_parquet(output_path, index=False)

    logger.info(f"Saved processed data to {output_path}")
