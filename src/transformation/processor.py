import pandas as pd
from typing import List, Dict
from loguru import logger
from .cleaner import JobDataCleaner
from .skills_extractor import SkillsExtractor


class JobDataProcessor:
    """Processes and enriches job data"""

    def __init__(self):
        """Initialize the data processor"""
        self.cleaner = JobDataCleaner()
        self.skills_extractor = SkillsExtractor()
        logger.info("JobDataProcessor initialized")

    def process_jobs(self, jobs: List[Dict]) -> pd.DataFrame:
        """
        Process raw job data into a clean DataFrame

        Args:
            jobs: List of job dictionaries

        Returns:
            Processed DataFrame
        """
        logger.info(f"Processing {len(jobs)} jobs")

        if not jobs:
            logger.warning("No jobs to process")
            return pd.DataFrame()

        # Convert to DataFrame
        df = pd.DataFrame(jobs)

        # Clean the data
        df = self.cleaner.clean_dataframe(df)

        # Validate
        df = self.cleaner.validate_data(df)

        # Extract skills
        df = self._extract_skills(df)

        # Enrich with additional features
        df = self._enrich_data(df)

        logger.info(f"Processing completed. {len(df)} jobs processed")

        return df

    def _extract_skills(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract skills from job descriptions"""
        if 'description' not in df.columns:
            df['skills'] = None
            return df

        logger.info("Extracting skills from job descriptions")

        df['skills'] = df['description'].apply(
            lambda desc: self.skills_extractor.extract_skills(desc)
        )

        # Also extract from title
        df['title_skills'] = df['title'].apply(
            lambda title: self.skills_extractor.extract_skills(title)
        )

        # Combine skills from both sources
        df['all_skills'] = df.apply(
            lambda row: list(set(
                (row['skills'] or []) + (row['title_skills'] or [])
            )),
            axis=1
        )

        return df

    def _enrich_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add enriched features to the data"""
        # Experience level from title
        df['seniority_level'] = df['title'].apply(self._extract_seniority)

        # Job type classification
        df['job_type'] = df.apply(self._classify_job_type, axis=1)

        # Education requirement detection
        df['requires_degree'] = df['description'].apply(
            self._detect_degree_requirement
        ) if 'description' in df.columns else False

        # Company size estimation (if data available)
        # This is a placeholder - would need additional data source
        df['estimated_company_size'] = None

        return df

    def _extract_seniority(self, title: str) -> str:
        """Extract seniority level from job title"""
        if pd.isna(title):
            return 'Mid-Level'

        title_lower = title.lower()

        if any(word in title_lower for word in ['junior', 'jr', 'entry', 'associate']):
            return 'Entry-Level'
        elif any(word in title_lower for word in ['senior', 'sr', 'lead', 'principal', 'staff']):
            return 'Senior-Level'
        elif any(word in title_lower for word in ['director', 'vp', 'head of', 'chief', 'manager']):
            return 'Management'
        else:
            return 'Mid-Level'

    def _classify_job_type(self, row: pd.Series) -> str:
        """Classify job type based on available information"""
        # Check contract_type first
        if pd.notna(row.get('contract_type')):
            contract_type = str(row['contract_type']).lower()
            if 'permanent' in contract_type or 'full' in contract_type:
                return 'Full-Time'
            elif 'contract' in contract_type:
                return 'Contract'
            elif 'part' in contract_type:
                return 'Part-Time'

        # Check title for clues
        title = str(row.get('title', '')).lower()
        if 'intern' in title:
            return 'Internship'
        elif 'contract' in title or 'contractor' in title:
            return 'Contract'
        elif 'part-time' in title or 'part time' in title:
            return 'Part-Time'

        # Default to full-time
        return 'Full-Time'

    def _detect_degree_requirement(self, description: str) -> bool:
        """Detect if job requires a degree"""
        if pd.isna(description):
            return False

        description_lower = description.lower()

        degree_keywords = [
            'bachelor', 'master', 'phd', 'degree required',
            'bs in', 'ms in', 'ba in', 'ma in',
            'undergraduate degree', 'graduate degree'
        ]

        return any(keyword in description_lower for keyword in degree_keywords)

    def aggregate_company_stats(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create company-level aggregations

        Args:
            df: Processed jobs DataFrame

        Returns:
            Company statistics DataFrame
        """
        company_stats = df.groupby('company').agg({
            'job_id': 'count',
            'salary_avg': 'mean',
            'is_remote': 'sum',
            'title': lambda x: x.mode()[0] if len(x.mode()) > 0 else None
        }).reset_index()

        company_stats.columns = [
            'company',
            'total_jobs',
            'avg_salary',
            'remote_jobs',
            'most_common_title'
        ]

        company_stats = company_stats.sort_values('total_jobs', ascending=False)

        return company_stats

    def aggregate_skills_stats(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create skill-level aggregations

        Args:
            df: Processed jobs DataFrame

        Returns:
            Skills statistics DataFrame
        """
        # Explode skills into separate rows
        skills_df = df.explode('all_skills')

        if skills_df.empty or 'all_skills' not in skills_df.columns:
            return pd.DataFrame()

        # Count skill occurrences
        skill_stats = skills_df.groupby('all_skills').agg({
            'job_id': 'count',
            'salary_avg': 'mean'
        }).reset_index()

        skill_stats.columns = ['skill', 'job_count', 'avg_salary']
        skill_stats = skill_stats.sort_values('job_count', ascending=False)

        return skill_stats
