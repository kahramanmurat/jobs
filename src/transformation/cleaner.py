import pandas as pd
import re
from typing import Optional
from loguru import logger


class JobDataCleaner:
    """Cleans and standardizes job data"""

    def __init__(self):
        """Initialize the data cleaner"""
        logger.info("JobDataCleaner initialized")

    def clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Apply all cleaning operations to a DataFrame

        Args:
            df: Raw job data DataFrame

        Returns:
            Cleaned DataFrame
        """
        logger.info(f"Starting data cleaning for {len(df)} records")

        df = df.copy()

        # Remove duplicates
        df = self._remove_duplicates(df)

        # Clean text fields
        df = self._clean_text_fields(df)

        # Standardize locations
        df = self._standardize_locations(df)

        # Clean salary data
        df = self._clean_salary_data(df)

        # Handle missing values
        df = self._handle_missing_values(df)

        # Standardize dates
        df = self._standardize_dates(df)

        logger.info(f"Data cleaning completed. {len(df)} records remain")

        return df

    def _remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove duplicate job postings"""
        initial_count = len(df)

        # Remove exact duplicates based on job_id and source
        df = df.drop_duplicates(subset=['source', 'job_id'], keep='first')

        # Remove near-duplicates based on title, company, and location
        df = df.drop_duplicates(
            subset=['title', 'company', 'location'],
            keep='first'
        )

        removed = initial_count - len(df)
        if removed > 0:
            logger.info(f"Removed {removed} duplicate records")

        return df

    def _clean_text_fields(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean text fields (title, company, description)"""
        text_fields = ['title', 'company', 'description', 'category']

        for field in text_fields:
            if field in df.columns:
                # Remove extra whitespace
                df[field] = df[field].str.strip()
                df[field] = df[field].str.replace(r'\s+', ' ', regex=True)

                # Remove HTML tags from description
                if field == 'description':
                    df[field] = df[field].apply(self._remove_html_tags)

        return df

    def _remove_html_tags(self, text: Optional[str]) -> Optional[str]:
        """Remove HTML tags from text"""
        if pd.isna(text):
            return text

        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)

        # Decode common HTML entities
        text = text.replace('&nbsp;', ' ')
        text = text.replace('&amp;', '&')
        text = text.replace('&lt;', '<')
        text = text.replace('&gt;', '>')
        text = text.replace('&quot;', '"')

        return text.strip()

    def _standardize_locations(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize location formats"""
        if 'location' not in df.columns:
            return df

        # Extract city and state/country
        df['city'] = df['location'].apply(self._extract_city)
        df['state'] = df['location'].apply(self._extract_state)
        df['country'] = df['location'].apply(self._extract_country)

        # Determine if remote
        df['is_remote'] = df['location'].str.contains(
            r'\b(remote|work from home|wfh)\b',
            case=False,
            na=False
        )

        return df

    def _extract_city(self, location: Optional[str]) -> Optional[str]:
        """Extract city from location string"""
        if pd.isna(location):
            return None

        # Basic extraction (first part before comma)
        parts = location.split(',')
        return parts[0].strip() if parts else None

    def _extract_state(self, location: Optional[str]) -> Optional[str]:
        """Extract state from location string"""
        if pd.isna(location):
            return None

        parts = location.split(',')
        if len(parts) >= 2:
            # Extract state code (2 letters) or state name
            state_part = parts[1].strip()
            # Check if it's a US state code
            match = re.search(r'\b([A-Z]{2})\b', state_part)
            return match.group(1) if match else state_part

        return None

    def _extract_country(self, location: Optional[str]) -> Optional[str]:
        """Extract country from location string"""
        if pd.isna(location):
            return None

        # If location contains "US" or common US patterns, mark as US
        if re.search(r'\bUS\b|\bUSA\b|\bUnited States\b', location, re.IGNORECASE):
            return 'US'

        # Check for other countries
        parts = location.split(',')
        if len(parts) >= 3:
            return parts[-1].strip()

        # Default to US if only city and state
        return 'US' if len(parts) == 2 else None

    def _clean_salary_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and validate salary data"""
        if 'salary_min' in df.columns:
            # Convert to numeric
            df['salary_min'] = pd.to_numeric(df['salary_min'], errors='coerce')

            # Remove unrealistic values (< $10k or > $1M)
            df.loc[df['salary_min'] < 10000, 'salary_min'] = None
            df.loc[df['salary_min'] > 1000000, 'salary_min'] = None

        if 'salary_max' in df.columns:
            df['salary_max'] = pd.to_numeric(df['salary_max'], errors='coerce')
            df.loc[df['salary_max'] < 10000, 'salary_max'] = None
            df.loc[df['salary_max'] > 1000000, 'salary_max'] = None

        # Calculate average salary
        if 'salary_min' in df.columns and 'salary_max' in df.columns:
            df['salary_avg'] = (df['salary_min'] + df['salary_max']) / 2

        return df

    def _handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Handle missing values appropriately"""
        # Fill missing companies with "Unknown"
        if 'company' in df.columns:
            df['company'].fillna('Unknown Company', inplace=True)

        # Fill missing categories
        if 'category' in df.columns:
            df['category'].fillna('Other', inplace=True)

        # Keep other fields as None (will be handled in database)

        return df

    def _standardize_dates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize date formats"""
        if 'created_at' in df.columns:
            df['created_at'] = pd.to_datetime(
                df['created_at'],
                errors='coerce',
                utc=True
            )

        # Add extraction timestamp
        df['extracted_at'] = pd.Timestamp.now(tz='UTC')

        return df

    def validate_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Validate cleaned data and remove invalid records

        Args:
            df: Cleaned DataFrame

        Returns:
            Validated DataFrame
        """
        initial_count = len(df)

        # Required fields must not be null
        required_fields = ['title', 'company']
        df = df.dropna(subset=required_fields)

        # Title and company must have minimum length
        df = df[df['title'].str.len() >= 3]
        df = df[df['company'].str.len() >= 2]

        removed = initial_count - len(df)
        if removed > 0:
            logger.warning(f"Removed {removed} invalid records during validation")

        return df
