import re
from typing import List, Optional
from loguru import logger


class SkillsExtractor:
    """Extracts technical skills from job descriptions"""

    def __init__(self):
        """Initialize skills extractor with predefined skill sets"""
        self.skills_patterns = self._build_skills_patterns()
        logger.info("SkillsExtractor initialized")

    def _build_skills_patterns(self) -> dict:
        """Build regex patterns for skill extraction"""
        # Programming languages
        programming_languages = [
            'Python', 'Java', 'JavaScript', 'TypeScript', 'C\\+\\+', 'C#',
            'Ruby', 'Go', 'Rust', 'Swift', 'Kotlin', 'PHP', 'Scala',
            'R', 'MATLAB', 'Perl', 'Shell', 'Bash', 'PowerShell'
        ]

        # Databases
        databases = [
            'PostgreSQL', 'MySQL', 'MongoDB', 'Redis', 'Elasticsearch',
            'Cassandra', 'DynamoDB', 'Oracle', 'SQL Server', 'SQLite',
            'MariaDB', 'Neo4j', 'Couchbase', 'InfluxDB'
        ]

        # Cloud platforms
        cloud = [
            'AWS', 'Azure', 'GCP', 'Google Cloud', 'Heroku',
            'DigitalOcean', 'Kubernetes', 'Docker', 'Terraform',
            'CloudFormation', 'Ansible', 'Jenkins'
        ]

        # Data science and ML
        data_science = [
            'Machine Learning', 'Deep Learning', 'TensorFlow', 'PyTorch',
            'Scikit-learn', 'Keras', 'Pandas', 'NumPy', 'Spark',
            'Hadoop', 'Airflow', 'MLflow', 'Jupyter', 'NLP',
            'Computer Vision', 'Neural Networks'
        ]

        # Web frameworks
        web_frameworks = [
            'React', 'Angular', 'Vue', 'Node.js', 'Express',
            'Django', 'Flask', 'FastAPI', 'Spring', 'Rails',
            'ASP.NET', 'Laravel', 'Next.js', 'Svelte'
        ]

        # DevOps and tools
        devops = [
            'Git', 'GitHub', 'GitLab', 'CI/CD', 'DevOps',
            'Microservices', 'REST API', 'GraphQL', 'gRPC',
            'Nginx', 'Apache', 'Linux', 'Unix'
        ]

        # Data engineering
        data_engineering = [
            'ETL', 'Data Pipeline', 'Data Warehouse', 'Snowflake',
            'Redshift', 'BigQuery', 'Databricks', 'dbt',
            'Kafka', 'RabbitMQ', 'Prefect', 'Dagster'
        ]

        # Business intelligence
        bi_tools = [
            'Tableau', 'Power BI', 'Looker', 'Qlik', 'Metabase',
            'Grafana', 'Kibana', 'Superset'
        ]

        # Methodologies
        methodologies = [
            'Agile', 'Scrum', 'Kanban', 'Waterfall', 'TDD',
            'BDD', 'SOLID', 'Design Patterns'
        ]

        return {
            'programming_languages': programming_languages,
            'databases': databases,
            'cloud': cloud,
            'data_science': data_science,
            'web_frameworks': web_frameworks,
            'devops': devops,
            'data_engineering': data_engineering,
            'bi_tools': bi_tools,
            'methodologies': methodologies
        }

    def extract_skills(self, text: Optional[str]) -> List[str]:
        """
        Extract skills from text

        Args:
            text: Job description or title text

        Returns:
            List of extracted skills
        """
        if not text or not isinstance(text, str):
            return []

        skills = set()

        # Search for each skill category
        for category, skill_list in self.skills_patterns.items():
            for skill in skill_list:
                # Create case-insensitive pattern with word boundaries
                pattern = re.compile(rf'\b{re.escape(skill)}\b', re.IGNORECASE)

                if pattern.search(text):
                    # Store skill in its original casing from our list
                    skills.add(skill)

        return sorted(list(skills))

    def categorize_skills(self, skills: List[str]) -> dict:
        """
        Categorize extracted skills

        Args:
            skills: List of skill names

        Returns:
            Dictionary mapping categories to skills
        """
        categorized = {category: [] for category in self.skills_patterns.keys()}

        for skill in skills:
            for category, skill_list in self.skills_patterns.items():
                # Case-insensitive comparison
                if any(s.lower() == skill.lower() for s in skill_list):
                    categorized[category].append(skill)
                    break

        # Remove empty categories
        categorized = {k: v for k, v in categorized.items() if v}

        return categorized

    def get_top_skills(
        self,
        skill_counts: dict,
        top_n: int = 10,
        category: Optional[str] = None
    ) -> List[tuple]:
        """
        Get top N most common skills

        Args:
            skill_counts: Dictionary mapping skills to counts
            top_n: Number of top skills to return
            category: Optional category filter

        Returns:
            List of (skill, count) tuples
        """
        if category:
            # Filter by category
            category_skills = self.skills_patterns.get(category, [])
            skill_counts = {
                k: v for k, v in skill_counts.items()
                if any(s.lower() == k.lower() for s in category_skills)
            }

        # Sort by count and return top N
        sorted_skills = sorted(
            skill_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )

        return sorted_skills[:top_n]
