from abc import ABC, abstractmethod
from typing import Dict, List, Optional
import requests
from loguru import logger
import time


class BaseAPIClient(ABC):
    """Base class for API clients with common functionality"""

    def __init__(self, base_url: str, rate_limit_delay: float = 1.0):
        """
        Initialize the base API client

        Args:
            base_url: Base URL for the API
            rate_limit_delay: Delay between API calls in seconds
        """
        self.base_url = base_url
        self.rate_limit_delay = rate_limit_delay
        self.session = requests.Session()

    def _make_request(
        self,
        endpoint: str,
        params: Optional[Dict] = None,
        method: str = "GET"
    ) -> Dict:
        """
        Make an HTTP request with error handling and rate limiting

        Args:
            endpoint: API endpoint
            params: Query parameters
            method: HTTP method

        Returns:
            JSON response as dictionary
        """
        url = f"{self.base_url}/{endpoint}"

        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                timeout=30
            )
            response.raise_for_status()

            # Rate limiting
            time.sleep(self.rate_limit_delay)

            return response.json()

        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error occurred: {e}")
            logger.error(f"Response: {response.text}")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {e}")
            raise
        except ValueError as e:
            logger.error(f"Invalid JSON response: {e}")
            raise

    @abstractmethod
    def fetch_jobs(
        self,
        query: str,
        location: Optional[str] = None,
        page: int = 1
    ) -> List[Dict]:
        """
        Fetch job listings from the API

        Args:
            query: Search query (job title, keywords)
            location: Location filter
            page: Page number for pagination

        Returns:
            List of job dictionaries
        """
        pass

    @abstractmethod
    def normalize_job_data(self, raw_job: Dict) -> Dict:
        """
        Normalize job data to a standard format

        Args:
            raw_job: Raw job data from API

        Returns:
            Normalized job dictionary
        """
        pass

    def close(self):
        """Close the session"""
        self.session.close()
