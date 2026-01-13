import os
from typing import Optional
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from loguru import logger
from contextlib import contextmanager


class DatabaseManager:
    """Manages database connections and operations"""

    def __init__(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        database: Optional[str] = None,
        user: Optional[str] = None,
        password: Optional[str] = None
    ):
        """
        Initialize database manager

        Args:
            host: Database host
            port: Database port
            database: Database name
            user: Database user
            password: Database password
        """
        self.host = host or os.getenv('DB_HOST', 'localhost')
        self.port = port or int(os.getenv('DB_PORT', '5432'))
        self.database = database or os.getenv('DB_NAME', 'job_market_db')
        self.user = user or os.getenv('DB_USER', 'postgres')
        self.password = password or os.getenv('DB_PASSWORD', 'postgres')

        self.connection_string = self._build_connection_string()
        self.engine = None
        self.SessionLocal = None

        self._initialize_engine()

    def _build_connection_string(self) -> str:
        """Build PostgreSQL connection string"""
        return (
            f"postgresql://{self.user}:{self.password}"
            f"@{self.host}:{self.port}/{self.database}"
        )

    def _initialize_engine(self):
        """Initialize SQLAlchemy engine and session factory"""
        try:
            self.engine = create_engine(
                self.connection_string,
                poolclass=QueuePool,
                pool_size=5,
                max_overflow=10,
                pool_pre_ping=True,
                echo=False
            )

            self.SessionLocal = sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self.engine
            )

            # Test connection
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))

            logger.info(
                f"Database connection established: "
                f"{self.host}:{self.port}/{self.database}"
            )

        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise

    @contextmanager
    def get_session(self) -> Session:
        """
        Context manager for database sessions

        Yields:
            SQLAlchemy Session
        """
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Session error: {e}")
            raise
        finally:
            session.close()

    def execute_query(self, query: str, params: Optional[dict] = None):
        """
        Execute a SQL query

        Args:
            query: SQL query string
            params: Query parameters

        Returns:
            Query result
        """
        with self.engine.connect() as conn:
            result = conn.execute(text(query), params or {})
            conn.commit()
            return result

    def execute_script(self, script_path: str):
        """
        Execute a SQL script file

        Args:
            script_path: Path to SQL script
        """
        try:
            with open(script_path, 'r') as f:
                script = f.read()

            with self.engine.connect() as conn:
                conn.execute(text(script))
                conn.commit()

            logger.info(f"Executed SQL script: {script_path}")

        except Exception as e:
            logger.error(f"Failed to execute script {script_path}: {e}")
            raise

    def table_exists(self, table_name: str) -> bool:
        """
        Check if a table exists

        Args:
            table_name: Name of the table

        Returns:
            True if table exists
        """
        query = """
            SELECT EXISTS (
                SELECT FROM information_schema.tables
                WHERE table_name = :table_name
            )
        """
        result = self.execute_query(query, {'table_name': table_name})
        return result.fetchone()[0]

    def get_table_row_count(self, table_name: str) -> int:
        """
        Get row count for a table

        Args:
            table_name: Name of the table

        Returns:
            Number of rows
        """
        query = f"SELECT COUNT(*) FROM {table_name}"
        result = self.execute_query(query)
        return result.fetchone()[0]

    def truncate_table(self, table_name: str):
        """
        Truncate a table

        Args:
            table_name: Name of the table
        """
        query = f"TRUNCATE TABLE {table_name} CASCADE"
        self.execute_query(query)
        logger.info(f"Truncated table: {table_name}")

    def refresh_materialized_view(self, view_name: str):
        """
        Refresh a materialized view

        Args:
            view_name: Name of the materialized view
        """
        query = f"REFRESH MATERIALIZED VIEW CONCURRENTLY {view_name}"
        try:
            self.execute_query(query)
            logger.info(f"Refreshed materialized view: {view_name}")
        except Exception as e:
            logger.warning(f"Failed to refresh view {view_name}: {e}")
            # Try without CONCURRENTLY
            query = f"REFRESH MATERIALIZED VIEW {view_name}"
            self.execute_query(query)

    def close(self):
        """Close database connections"""
        if self.engine:
            self.engine.dispose()
            logger.info("Database connections closed")
