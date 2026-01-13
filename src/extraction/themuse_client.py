from typing import Dict, List, Optional
from loguru import logger
import os
from .base_client import BaseAPIClient


class TheMuseClient(BaseAPIClient):
    """Client for The Muse Job Search API"""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize The Muse API client

        Args:
            api_key: The Muse API key (optional for basic access)
        """
        super().__init__(
            base_url="https://www.themuse.com/api/public",
            rate_limit_delay=0.5
        )

        self.api_key = api_key or os.getenv('THEMUSE_API_KEY')
        logger.info("The Muse API client initialized")

    def fetch_jobs(
        self,
        query: Optional[str] = None,
        location: Optional[str] = None,
        category: Optional[str] = None,
        level: Optional[str] = None,
        page: int = 0,
        page_size: int = 20
    ) -> List[Dict]:
        """
        Fetch job listings from The Muse API

        Args:
            query: Job search query
            location: Location filter
            category: Job category
            level: Experience level
            page: Page number (0-indexed)
            page_size: Number of results per page

        Returns:
            List of job dictionaries
        """
        endpoint = "jobs"

        params = {
            'page': page,
            'descending': True,
            'page_size': page_size
        }

        if query:
            params['query'] = query
        if location:
            params['location'] = location
        if category:
            params['category'] = category
        if level:
            params['level'] = level
        if self.api_key:
            params['api_key'] = self.api_key

        try:
            response = self._make_request(endpoint, params)
            jobs = response.get('results', [])

            logger.info(
                f"Fetched {len(jobs)} jobs from The Muse "
                f"(query: {query}, location: {location}, page: {page})"
            )

            return [self.normalize_job_data(job) for job in jobs]

        except Exception as e:
            logger.error(f"Failed to fetch jobs from The Muse: {e}")
            return []

    def normalize_job_data(self, raw_job: Dict) -> Dict:
        """
        Normalize The Muse job data to standard format

        Args:
            raw_job: Raw job data from The Muse API

        Returns:
            Normalized job dictionary
        """
        company = raw_job.get('company', {})
        locations = raw_job.get('locations', [])
        location_str = locations[0].get('name') if locations else None

        # Handle categories - API returns list of dicts with 'name' field
        categories = raw_job.get('categories', [])
        category_names = []
        for cat in categories:
            if isinstance(cat, dict):
                category_names.append(cat.get('name', ''))
            else:
                category_names.append(str(cat))

        # Handle levels - API returns list of dicts with 'name' field
        levels = raw_job.get('levels', [])
        level_names = []
        for level in levels:
            if isinstance(level, dict):
                level_names.append(level.get('name', ''))
            else:
                level_names.append(str(level))

        return {
            'source': 'themuse',
            'job_id': raw_job.get('id'),
            'title': raw_job.get('name'),
            'company': company.get('name'),
            'location': location_str,
            'description': raw_job.get('contents'),
            'salary_min': None,  # The Muse doesn't provide salary
            'salary_max': None,
            'salary_is_predicted': None,
            'contract_type': None,
            'contract_time': None,
            'category': ', '.join(category_names),
            'url': raw_job.get('refs', {}).get('landing_page'),
            'created_at': raw_job.get('publication_date'),
            'latitude': None,
            'longitude': None,
            'experience_level': ', '.join(level_names),
            'company_id': company.get('id'),
            'company_short_name': company.get('short_name'),
            'raw_data': raw_job
        }

    def get_company_details(self, company_id: int) -> Dict:
        """
        Get detailed information about a company

        Args:
            company_id: The Muse company ID

        Returns:
            Company details dictionary
        """
        endpoint = f"companies/{company_id}"

        params = {}
        if self.api_key:
            params['api_key'] = self.api_key

        try:
            response = self._make_request(endpoint, params)
            logger.info(f"Fetched details for company {company_id}")
            return response
        except Exception as e:
            logger.error(f"Failed to fetch company details: {e}")
            return {}

    def get_companies(
        self,
        industry: Optional[str] = None,
        location: Optional[str] = None,
        page: int = 0,
        page_size: int = 20
    ) -> List[Dict]:
        """
        Get list of companies

        Args:
            industry: Industry filter
            location: Location filter
            page: Page number
            page_size: Number of results per page

        Returns:
            List of companies
        """
        endpoint = "companies"

        params = {
            'page': page,
            'page_size': page_size
        }

        if industry:
            params['industry'] = industry
        if location:
            params['location'] = location
        if self.api_key:
            params['api_key'] = self.api_key

        try:
            response = self._make_request(endpoint, params)
            companies = response.get('results', [])
            logger.info(f"Fetched {len(companies)} companies from The Muse")
            return companies
        except Exception as e:
            logger.error(f"Failed to fetch companies: {e}")
            return []
