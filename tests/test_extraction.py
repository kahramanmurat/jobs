import pytest
from unittest.mock import Mock, patch
from src.extraction import AdzunaClient, TheMuseClient


class TestAdzunaClient:
    """Tests for Adzuna API client"""

    def test_client_initialization(self):
        """Test client initialization"""
        with patch.dict('os.environ', {
            'ADZUNA_APP_ID': 'test_id',
            'ADZUNA_API_KEY': 'test_key'
        }):
            client = AdzunaClient()
            assert client.app_id == 'test_id'
            assert client.api_key == 'test_key'

    def test_normalize_job_data(self):
        """Test job data normalization"""
        with patch.dict('os.environ', {
            'ADZUNA_APP_ID': 'test_id',
            'ADZUNA_API_KEY': 'test_key'
        }):
            client = AdzunaClient()

            raw_job = {
                'id': '12345',
                'title': 'Data Engineer',
                'company': {'display_name': 'Tech Corp'},
                'location': {'display_name': 'New York, NY'},
                'description': 'Great job opportunity',
                'salary_min': 100000,
                'salary_max': 150000,
                'created': '2024-01-15T10:00:00Z'
            }

            normalized = client.normalize_job_data(raw_job)

            assert normalized['source'] == 'adzuna'
            assert normalized['job_id'] == '12345'
            assert normalized['title'] == 'Data Engineer'
            assert normalized['company'] == 'Tech Corp'
            assert normalized['salary_min'] == 100000


class TestTheMuseClient:
    """Tests for The Muse API client"""

    def test_client_initialization(self):
        """Test client initialization"""
        client = TheMuseClient()
        assert client.base_url == "https://www.themuse.com/api/public"

    def test_normalize_job_data(self):
        """Test job data normalization"""
        client = TheMuseClient()

        raw_job = {
            'id': '67890',
            'name': 'Software Engineer',
            'company': {'name': 'Startup Inc', 'id': 123},
            'locations': [{'name': 'San Francisco, CA'}],
            'contents': 'Exciting opportunity',
            'categories': ['Engineering', 'Backend'],
            'levels': ['Mid Level'],
            'publication_date': '2024-01-15',
            'refs': {'landing_page': 'https://example.com/job'}
        }

        normalized = client.normalize_job_data(raw_job)

        assert normalized['source'] == 'themuse'
        assert normalized['job_id'] == '67890'
        assert normalized['title'] == 'Software Engineer'
        assert normalized['company'] == 'Startup Inc'
        assert normalized['location'] == 'San Francisco, CA'


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
