import sys
from loguru import logger
from pathlib import Path


def setup_logger(name: str, log_file: str = None) -> logger:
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
        level="INFO",
        colorize=True,
    )
    
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    logger.add(
        log_dir / "flood_risk_{time:YYYY-MM-DD}.log",
        rotation="10 MB",
        retention="7 days",
        format=log_format,
        level="DEBUG",
        enqueue=True,
    )
    
    if log_file:
        logger.add(
            log_file,
            format=log_format,
            level="DEBUG",
            enqueue=True,
        )
    
    return logger


__all__ = ["setup_logger"]
