import pandas as pd
from typing import Optional, List, Dict
from datetime import datetime, timedelta
from sqlalchemy import text
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.loading.database import DatabaseManager


class DataQueries:
    """Handles all database queries for the dashboard"""

    def __init__(self):
        """Initialize data queries with database connection"""
        self.db = DatabaseManager()

    def _apply_filters(self, base_query: str, filters: Dict) -> tuple:
        """
        Apply filters to a query

        Args:
            base_query: Base SQL query
            filters: Dictionary of filters

        Returns:
            Tuple of (query, parameters)
        """
        where_clauses = []
        params = {}

        # Date filter
        if filters.get('days_back'):
            where_clauses.append("j.created_at >= :date_from")
            params['date_from'] = datetime.now() - timedelta(days=filters['days_back'])

        # Category filter
        if filters.get('categories'):
            where_clauses.append("j.category = ANY(:categories)")
            params['categories'] = filters['categories']

        # Company filter
        if filters.get('companies'):
            where_clauses.append("j.company = ANY(:companies)")
            params['companies'] = filters['companies']

        # Location filter
        if filters.get('locations'):
            where_clauses.append("j.location = ANY(:locations)")
            params['locations'] = filters['locations']

        # Remote filter
        if filters.get('remote_only'):
            where_clauses.append("j.is_remote = TRUE")

        # Salary filter
        if filters.get('min_salary'):
            where_clauses.append("j.salary_avg >= :min_salary")
            params['min_salary'] = filters['min_salary']

        # Search query
        if filters.get('search_query'):
            where_clauses.append(
                "(j.title ILIKE :search OR j.company ILIKE :search)"
            )
            params['search'] = f"%{filters['search_query']}%"

        # Build final query
        if where_clauses:
            where_clause = " AND " + " AND ".join(where_clauses)
            query = base_query.replace("WHERE 1=1", f"WHERE 1=1 {where_clause}")
        else:
            query = base_query

        return query, params

    def get_overview_metrics(self, filters: Dict = None) -> Dict:
        """Get overview metrics for the dashboard"""
        filters = filters or {}

        query = """
            SELECT
                COUNT(*) as total_jobs,
                AVG(salary_avg) as avg_salary,
                COUNT(DISTINCT company) as unique_companies,
                SUM(CASE WHEN is_remote THEN 1 ELSE 0 END)::FLOAT / COUNT(*) * 100 as remote_percentage
            FROM jobs j
            WHERE 1=1
        """

        query, params = self._apply_filters(query, filters)

        result = self.db.execute_query(query, params).fetchone()

        return {
            'total_jobs': result[0] or 0,
            'avg_salary': result[1] or 0,
            'unique_companies': result[2] or 0,
            'remote_percentage': result[3] or 0
        }

    def get_hiring_trends(self, filters: Dict = None) -> pd.DataFrame:
        """Get hiring trends over time"""
        filters = filters or {}

        query = """
            SELECT
                DATE(created_at) as date,
                COUNT(*) as job_count
            FROM jobs j
            WHERE 1=1
            GROUP BY DATE(created_at)
            ORDER BY date
        """

        query, params = self._apply_filters(query, filters)

        return pd.read_sql(text(query), self.db.engine, params=params)

    def get_top_skills(self, filters: Dict = None, limit: int = 20) -> pd.DataFrame:
        """Get top in-demand skills"""
        filters = filters or {}

        query = """
            SELECT
                s.skill_name,
                COUNT(DISTINCT j.id) as job_count
            FROM skills s
            JOIN job_skills js ON s.id = js.skill_id
            JOIN jobs j ON js.job_id = j.id
            WHERE 1=1
            GROUP BY s.skill_name
            ORDER BY job_count DESC
            LIMIT :limit
        """

        query, params = self._apply_filters(query, filters)
        params['limit'] = limit

        return pd.read_sql(text(query), self.db.engine, params=params)

    def get_skills_by_salary(self, filters: Dict = None, limit: int = 15) -> pd.DataFrame:
        """Get skills sorted by average salary"""
        filters = filters or {}

        query = """
            SELECT
                s.skill_name,
                AVG(j.salary_avg) as avg_salary,
                COUNT(DISTINCT j.id) as job_count
            FROM skills s
            JOIN job_skills js ON s.id = js.skill_id
            JOIN jobs j ON js.job_id = j.id
            WHERE 1=1 AND j.salary_avg IS NOT NULL
            GROUP BY s.skill_name
            HAVING COUNT(DISTINCT j.id) >= 5
            ORDER BY avg_salary DESC
            LIMIT :limit
        """

        query, params = self._apply_filters(query, filters)
        params['limit'] = limit

        return pd.read_sql(text(query), self.db.engine, params=params)

    def get_salary_distribution(self, filters: Dict = None) -> pd.DataFrame:
        """Get salary distribution"""
        filters = filters or {}

        query = """
            SELECT salary_avg
            FROM jobs j
            WHERE 1=1 AND salary_avg IS NOT NULL
        """

        query, params = self._apply_filters(query, filters)

        return pd.read_sql(text(query), self.db.engine, params=params)

    def get_salary_by_category(self, filters: Dict = None) -> pd.DataFrame:
        """Get average salary by category"""
        filters = filters or {}

        query = """
            SELECT
                category,
                AVG(salary_avg) as avg_salary,
                COUNT(*) as job_count
            FROM jobs j
            WHERE 1=1 AND salary_avg IS NOT NULL AND category IS NOT NULL
            GROUP BY category
            ORDER BY avg_salary DESC
        """

        query, params = self._apply_filters(query, filters)

        return pd.read_sql(text(query), self.db.engine, params=params)

    def get_top_hiring_companies(self, filters: Dict = None, limit: int = 15) -> pd.DataFrame:
        """Get top hiring companies"""
        filters = filters or {}

        query = """
            SELECT
                company,
                COUNT(*) as job_count,
                AVG(salary_avg) as avg_salary
            FROM jobs j
            WHERE 1=1
            GROUP BY company
            ORDER BY job_count DESC
            LIMIT :limit
        """

        query, params = self._apply_filters(query, filters)
        params['limit'] = limit

        return pd.read_sql(text(query), self.db.engine, params=params)

    def get_location_distribution(self, filters: Dict = None, limit: int = 15) -> pd.DataFrame:
        """Get job distribution by location"""
        filters = filters or {}

        query = """
            SELECT
                city,
                COUNT(*) as job_count
            FROM jobs j
            WHERE 1=1 AND city IS NOT NULL
            GROUP BY city
            ORDER BY job_count DESC
            LIMIT :limit
        """

        query, params = self._apply_filters(query, filters)
        params['limit'] = limit

        return pd.read_sql(text(query), self.db.engine, params=params)

    def get_seniority_distribution(self, filters: Dict = None) -> pd.DataFrame:
        """Get job distribution by seniority level"""
        filters = filters or {}

        query = """
            SELECT
                seniority_level,
                COUNT(*) as job_count
            FROM jobs j
            WHERE 1=1 AND seniority_level IS NOT NULL
            GROUP BY seniority_level
            ORDER BY job_count DESC
        """

        query, params = self._apply_filters(query, filters)

        return pd.read_sql(text(query), self.db.engine, params=params)

    def get_jobs_detail(self, filters: Dict = None, limit: int = 100) -> pd.DataFrame:
        """Get detailed job listings"""
        filters = filters or {}

        query = """
            SELECT
                title,
                company,
                location,
                salary_avg,
                category,
                seniority_level,
                job_type,
                is_remote,
                url,
                created_at
            FROM jobs j
            WHERE 1=1
            ORDER BY created_at DESC
            LIMIT :limit
        """

        query, params = self._apply_filters(query, filters)
        params['limit'] = limit

        return pd.read_sql(text(query), self.db.engine, params=params)

    def get_categories(self) -> List[str]:
        """Get list of all categories"""
        query = """
            SELECT DISTINCT category
            FROM jobs
            WHERE category IS NOT NULL
            ORDER BY category
        """

        result = self.db.execute_query(query)
        return [row[0] for row in result.fetchall()]

    def get_top_companies(self, limit: int = 50) -> List[str]:
        """Get list of top companies"""
        query = """
            SELECT company
            FROM (
                SELECT company, COUNT(*) as cnt
                FROM jobs
                GROUP BY company
                ORDER BY cnt DESC
                LIMIT :limit
            ) t
            ORDER BY company
        """

        result = self.db.execute_query(query, {'limit': limit})
        return [row[0] for row in result.fetchall()]

    def get_locations(self) -> List[str]:
        """Get list of all locations"""
        query = """
            SELECT DISTINCT city
            FROM jobs
            WHERE city IS NOT NULL
            ORDER BY city
            LIMIT 100
        """

        result = self.db.execute_query(query)
        return [row[0] for row in result.fetchall()]
