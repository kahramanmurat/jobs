from prefect import flow
from datetime import datetime
from loguru import logger
from typing import List

from .tasks import (
    extract_adzuna_jobs,
    extract_themuse_jobs,
    combine_jobs,
    transform_jobs,
    load_jobs,
    update_statistics,
    log_execution,
    save_raw_data,
    save_processed_data
)


@flow(name="Job Market ETL Pipeline", log_prints=True)
def main_etl_flow(
    queries: List[str] = None,
    locations: List[str] = None,
    max_pages: int = 5
):
    """
    Main ETL pipeline flow

    Args:
        queries: List of job search queries
        locations: List of locations to search
        max_pages: Maximum pages per query
    """
    # Default queries and locations
    if queries is None:
        queries = [
            "data engineer",
            "data analyst",
            "data scientist",
            "machine learning engineer",
            "software engineer"
        ]

    if locations is None:
        locations = [
            "New York",
            "San Francisco",
            "Seattle",
            "Austin",
            "Remote"
        ]

    logger.info("=" * 80)
    logger.info("Starting Job Market ETL Pipeline")
    logger.info(f"Queries: {queries}")
    logger.info(f"Locations: {locations}")
    logger.info("=" * 80)

    pipeline_name = "job_market_etl"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    try:
        # ========== EXTRACT ==========
        logger.info("PHASE 1: EXTRACTION")

        # Extract from multiple sources in parallel
        adzuna_future = extract_adzuna_jobs.submit(
            queries=queries,
            locations=locations,
            max_pages=max_pages
        )

        themuse_future = extract_themuse_jobs.submit(
            queries=queries,
            locations=locations,
            max_pages=max_pages
        )

        # Wait for both extractions to complete
        adzuna_jobs = adzuna_future.result()
        themuse_jobs = themuse_future.result()

        # Combine results
        all_jobs = combine_jobs(adzuna_jobs, themuse_jobs)

        records_extracted = len(all_jobs)
        logger.info(f"Total records extracted: {records_extracted}")

        # Save raw data backup
        save_raw_data(all_jobs, f"jobs_raw_{timestamp}.json")

        # ========== TRANSFORM ==========
        logger.info("PHASE 2: TRANSFORMATION")

        df = transform_jobs(all_jobs)
        records_transformed = len(df)

        logger.info(f"Total records transformed: {records_transformed}")

        # Save processed data
        save_processed_data(df, f"jobs_processed_{timestamp}.parquet")

        # ========== LOAD ==========
        logger.info("PHASE 3: LOADING")

        records_loaded = load_jobs(df)

        logger.info(f"Total records loaded: {records_loaded}")

        # ========== POST-PROCESSING ==========
        logger.info("PHASE 4: POST-PROCESSING")

        update_statistics()

        # ========== LOG SUCCESS ==========
        log_execution(
            pipeline_name=pipeline_name,
            status="SUCCESS",
            records_extracted=records_extracted,
            records_transformed=records_transformed,
            records_loaded=records_loaded
        )

        logger.info("=" * 80)
        logger.info("Pipeline completed successfully!")
        logger.info(f"Extracted: {records_extracted}")
        logger.info(f"Transformed: {records_transformed}")
        logger.info(f"Loaded: {records_loaded}")
        logger.info("=" * 80)

        return {
            "status": "SUCCESS",
            "records_extracted": records_extracted,
            "records_transformed": records_transformed,
            "records_loaded": records_loaded
        }

    except Exception as e:
        logger.error(f"Pipeline failed: {e}")

        # Log failure
        log_execution(
            pipeline_name=pipeline_name,
            status="FAILED",
            records_extracted=locals().get('records_extracted', 0),
            records_transformed=locals().get('records_transformed', 0),
            records_loaded=locals().get('records_loaded', 0),
            error_message=str(e)
        )

        raise


if __name__ == "__main__":
    # Run the flow
    main_etl_flow()
