from typing import Dict, List, Optional
from loguru import logger
import os
from .base_client import BaseAPIClient


class AdzunaClient(BaseAPIClient):
    """Client for Adzuna Job Search API"""

    def __init__(self, app_id: Optional[str] = None, api_key: Optional[str] = None):
        """
        Initialize Adzuna API client

        Args:
            app_id: Adzuna application ID
            api_key: Adzuna API key
        """
        super().__init__(
            base_url="https://api.adzuna.com/v1/api/jobs",
            rate_limit_delay=1.0
        )

        self.app_id = app_id or os.getenv('ADZUNA_APP_ID')
        self.api_key = api_key or os.getenv('ADZUNA_API_KEY')

        if not self.app_id or not self.api_key:
            raise ValueError("Adzuna API credentials not provided")

        logger.info("Adzuna API client initialized")

    def fetch_jobs(
        self,
        query: str,
        location: Optional[str] = None,
        country: str = "us",
        page: int = 1,
        results_per_page: int = 50
    ) -> List[Dict]:
        """
        Fetch job listings from Adzuna API

        Args:
            query: Job search query
            location: Location filter (e.g., "New York")
            country: Country code (default: "us")
            page: Page number
            results_per_page: Number of results per page

        Returns:
            List of job dictionaries
        """
        endpoint = f"{country}/search/{page}"

        params = {
            'app_id': self.app_id,
            'app_key': self.api_key,
            'what': query,
            'results_per_page': results_per_page,
            'content-type': 'application/json'
        }

        if location:
            params['where'] = location

        try:
            response = self._make_request(endpoint, params)
            jobs = response.get('results', [])

            logger.info(
                f"Fetched {len(jobs)} jobs from Adzuna "
                f"(query: {query}, location: {location}, page: {page})"
            )

            return [self.normalize_job_data(job) for job in jobs]

        except Exception as e:
            logger.error(f"Failed to fetch jobs from Adzuna: {e}")
            return []

    def normalize_job_data(self, raw_job: Dict) -> Dict:
        """
        Normalize Adzuna job data to standard format

        Args:
            raw_job: Raw job data from Adzuna API

        Returns:
            Normalized job dictionary
        """
        return {
            'source': 'adzuna',
            'job_id': raw_job.get('id'),
            'title': raw_job.get('title'),
            'company': raw_job.get('company', {}).get('display_name'),
            'location': raw_job.get('location', {}).get('display_name'),
            'description': raw_job.get('description'),
            'salary_min': raw_job.get('salary_min'),
            'salary_max': raw_job.get('salary_max'),
            'salary_is_predicted': raw_job.get('salary_is_predicted'),
            'contract_type': raw_job.get('contract_type'),
            'contract_time': raw_job.get('contract_time'),
            'category': raw_job.get('category', {}).get('label'),
            'url': raw_job.get('redirect_url'),
            'created_at': raw_job.get('created'),
            'latitude': raw_job.get('latitude'),
            'longitude': raw_job.get('longitude'),
            'raw_data': raw_job
        }

    def get_top_companies(
        self,
        query: str,
        country: str = "us"
    ) -> List[Dict]:
        """
        Get top hiring companies for a query

        Args:
            query: Job search query
            country: Country code

        Returns:
            List of company statistics
        """
        endpoint = f"{country}/top_companies"

        params = {
            'app_id': self.app_id,
            'app_key': self.api_key,
            'what': query
        }

        try:
            response = self._make_request(endpoint, params)
            return response.get('leaderboard', [])
        except Exception as e:
            logger.error(f"Failed to fetch top companies: {e}")
            return []

    def get_salary_stats(
        self,
        query: str,
        location: Optional[str] = None,
        country: str = "us"
    ) -> Dict:
        """
        Get salary statistics for a job query

        Args:
            query: Job search query
            location: Location filter
            country: Country code

        Returns:
            Salary statistics dictionary
        """
        endpoint = f"{country}/history"

        params = {
            'app_id': self.app_id,
            'app_key': self.api_key,
            'what': query,
            'content-type': 'application/json'
        }

        if location:
            params['where'] = location

        try:
            response = self._make_request(endpoint, params)
            return response
        except Exception as e:
            logger.error(f"Failed to fetch salary stats: {e}")
            return {}
