from loguru import logger
import sys
from pathlib import Path


def setup_logging(log_level: str = "INFO") -> None:
    logger.remove()
    
    log_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )
    
    logger.add(
        sys.stderr,
        format=log_format,
        level=log_level,
        colorize=True,
    )
    
    log_dir = Path(__file__).parent.parent.parent / "logs"
    log_dir.mkdir(exist_ok=True)
    
    logger.add(
        log_dir / "api_{time:YYYY-MM-DD}.log",
        rotation="10 MB",
        retention="7 days",
        format=log_format,
        level="DEBUG",
        enqueue=True,
    )
    
    logger.info("Logging configured successfully")


__all__ = ["setup_logging"]
