import os
import yaml
from pathlib import Path
from typing import Dict, Any
from loguru import logger
import sys


def load_config(config_path: str = None) -> Dict[str, Any]:
    """
    Load configuration from YAML file

    Args:
        config_path: Path to config file

    Returns:
        Configuration dictionary
    """
    if config_path is None:
        config_path = Path(__file__).parent.parent / "config" / "config.yaml"

    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        logger.info(f"Configuration loaded from {config_path}")
        return config
    except Exception as e:
        logger.error(f"Failed to load configuration: {e}")
        return {}


def setup_logging(level: str = "INFO"):
    """
    Setup logging configuration

    Args:
        level: Logging level
    """
    logger.remove()  # Remove default handler

    # Console handler
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
        level=level,
        colorize=True
    )

    # File handler
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    logger.add(
        log_dir / "pipeline_{time:YYYY-MM-DD}.log",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function} - {message}",
        level=level,
        rotation="500 MB",
        retention="10 days",
        compression="zip"
    )

    logger.info(f"Logging setup complete (level: {level})")


def get_env_variable(var_name: str, default: Any = None, required: bool = False) -> Any:
    """
    Get environment variable with validation

    Args:
        var_name: Environment variable name
        default: Default value if not found
        required: Whether the variable is required

    Returns:
        Environment variable value

    Raises:
        ValueError: If required variable is not found
    """
    value = os.getenv(var_name, default)

    if required and value is None:
        raise ValueError(f"Required environment variable {var_name} not found")

    return value


def format_salary(salary: float) -> str:
    """
    Format salary for display

    Args:
        salary: Salary amount

    Returns:
        Formatted salary string
    """
    if salary is None:
        return "N/A"

    if salary >= 1000:
        return f"${salary:,.0f}"
    else:
        return f"${salary:.2f}"


def calculate_percentage(part: float, total: float) -> float:
    """
    Calculate percentage safely

    Args:
        part: Part value
        total: Total value

    Returns:
        Percentage value
    """
    if total == 0:
        return 0.0

    return (part / total) * 100


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate text to maximum length

    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated

    Returns:
        Truncated text
    """
    if text is None or len(text) <= max_length:
        return text

    return text[:max_length - len(suffix)] + suffix
