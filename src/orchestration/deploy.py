from prefect.deployments import Deployment
from prefect.server.schemas.schedules import CronSchedule
from main_flow import main_etl_flow


def deploy_etl_pipeline():
    """Deploy the ETL pipeline with a schedule"""

    deployment = Deployment.build_from_flow(
        flow=main_etl_flow,
        name="job-market-daily-etl",
        version="1.0",
        work_queue_name="default",
        schedule=CronSchedule(
            cron="0 6 * * *",  # Run daily at 6 AM
            timezone="America/New_York"
        ),
        parameters={
            "queries": [
                "data engineer",
                "data analyst",
                "data scientist",
                "machine learning engineer",
                "software engineer"
            ],
            "locations": [
                "New York",
                "San Francisco",
                "Seattle",
                "Austin",
                "Remote"
            ],
            "max_pages": 5
        },
        tags=["etl", "jobs", "daily"]
    )

    deployment.apply()
    print("Deployment created successfully!")
    print("Pipeline will run daily at 6 AM EST")


if __name__ == "__main__":
    deploy_etl_pipeline()
