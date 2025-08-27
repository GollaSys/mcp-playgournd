"""Logging configuration for the MCP learning project."""

import sys
from pathlib import Path
from typing import Optional

try:
    from loguru import logger
    LOGURU_AVAILABLE = True
except ImportError:
    import logging
    logger = logging.getLogger(__name__)
    LOGURU_AVAILABLE = False


def setup_logging(
    level: str = "INFO",
    log_file: Optional[Path] = None,
    enable_console: bool = True
) -> None:
    """Configure logging for the MCP learning project.
    
    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional file path for log output
        enable_console: Whether to enable console logging
    """
    if LOGURU_AVAILABLE:
        # Remove default logger
        logger.remove()
        
        # Add console handler if enabled
        if enable_console:
            logger.add(
                sys.stdout,
                level=level,
                format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
                       "<level>{level: <8}</level> | "
                       "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
                       "<level>{message}</level>",
                colorize=True
            )
        
        # Add file handler if specified
        if log_file:
            log_file.parent.mkdir(parents=True, exist_ok=True)
            logger.add(
                str(log_file),
                level=level,
                format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | "
                       "{name}:{function}:{line} - {message}",
                rotation="10 MB",
                retention="1 week",
                compression="zip"
            )
    else:
        # Fallback to standard logging
        import logging
        
        # Clear any existing handlers
        logging.root.handlers = []
        
        handlers = []
        if enable_console:
            handlers.append(logging.StreamHandler(sys.stdout))
        if log_file:
            log_file.parent.mkdir(parents=True, exist_ok=True)
            handlers.append(logging.FileHandler(log_file))
            
        if not handlers:  # At least add a null handler
            handlers.append(logging.NullHandler())
            
        logging.basicConfig(
            level=getattr(logging, level),
            format='%(asctime)s | %(levelname)-8s | %(name)s:%(funcName)s:%(lineno)d - %(message)s',
            handlers=handlers
        )


def get_logger(name: str):
    """Get a logger instance for a specific module.
    
    Args:
        name: Name of the logger (typically __name__)
        
    Returns:
        Configured logger instance
    """
    if LOGURU_AVAILABLE:
        return logger.bind(name=name)
    else:
        import logging
        return logging.getLogger(name)