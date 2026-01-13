import pytest
import pandas as pd
from src.transformation import JobDataCleaner, SkillsExtractor


class TestJobDataCleaner:
    """Tests for job data cleaning"""

    def test_remove_html_tags(self):
        """Test HTML tag removal"""
        cleaner = JobDataCleaner()

        text = "<p>This is a <strong>test</strong> description</p>"
        cleaned = cleaner._remove_html_tags(text)

        assert cleaned == "This is a test description"
        assert '<' not in cleaned
        assert '>' not in cleaned

    def test_extract_city(self):
        """Test city extraction from location"""
        cleaner = JobDataCleaner()

        assert cleaner._extract_city("New York, NY") == "New York"
        assert cleaner._extract_city("San Francisco, CA, US") == "San Francisco"
        assert cleaner._extract_city("Remote") == "Remote"

    def test_clean_salary_data(self):
        """Test salary data cleaning"""
        cleaner = JobDataCleaner()

        df = pd.DataFrame({
            'salary_min': [50000, 5000, 2000000, None],
            'salary_max': [100000, 10000, 3000000, None]
        })

        cleaned_df = cleaner._clean_salary_data(df)

        # Should remove unrealistic salaries
        assert pd.isna(cleaned_df.loc[1, 'salary_min'])  # Too low
        assert pd.isna(cleaned_df.loc[2, 'salary_min'])  # Too high
        assert cleaned_df.loc[0, 'salary_min'] == 50000  # Valid


class TestSkillsExtractor:
    """Tests for skills extraction"""

    def test_extract_skills(self):
        """Test skill extraction from text"""
        extractor = SkillsExtractor()

        text = """
        We are looking for a Data Engineer with experience in Python,
        SQL, and AWS. Knowledge of Spark and Kubernetes is a plus.
        """

        skills = extractor.extract_skills(text)

        assert 'Python' in skills
        assert 'AWS' in skills
        assert 'Spark' in skills
        assert 'Kubernetes' in skills

    def test_categorize_skills(self):
        """Test skill categorization"""
        extractor = SkillsExtractor()

        skills = ['Python', 'React', 'AWS', 'PostgreSQL']
        categorized = extractor.categorize_skills(skills)

        assert 'Python' in categorized['programming_languages']
        assert 'React' in categorized['web_frameworks']
        assert 'AWS' in categorized['cloud']
        assert 'PostgreSQL' in categorized['databases']

    def test_extract_no_skills(self):
        """Test extraction with no matching skills"""
        extractor = SkillsExtractor()

        text = "This is a generic job description with no technical skills."
        skills = extractor.extract_skills(text)

        assert len(skills) == 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
