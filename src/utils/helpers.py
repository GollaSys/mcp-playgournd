"""Helper utilities for the MCP learning project."""

import asyncio
import json
import platform
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

# Import with fallbacks
try:
    import aiofiles
    AIOFILES_AVAILABLE = True
except ImportError:
    AIOFILES_AVAILABLE = False

try:
    from loguru import logger
except ImportError:
    import logging
    logger = logging.getLogger(__name__)


async def safe_read_file(
    file_path: Path, 
    encoding: str = "utf-8",
    max_size: int = 10 * 1024 * 1024  # 10MB
) -> str:
    """Safely read a file with size and encoding checks.
    
    Args:
        file_path: Path to the file
        encoding: File encoding
        max_size: Maximum file size in bytes
        
    Returns:
        File contents as string
        
    Raises:
        ValueError: If file is too large
        FileNotFoundError: If file doesn't exist
        UnicodeDecodeError: If encoding is invalid
    """
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    file_size = file_path.stat().st_size
    if file_size > max_size:
        raise ValueError(f"File too large: {file_size} bytes (max: {max_size})")
    
    if AIOFILES_AVAILABLE:
        async with aiofiles.open(file_path, 'r', encoding=encoding) as f:
            return await f.read()
    else:
        # Fallback to synchronous file reading
        return file_path.read_text(encoding=encoding)


async def safe_write_file(
    file_path: Path,
    content: str,
    encoding: str = "utf-8",
    create_dirs: bool = True
) -> bool:
    """Safely write content to a file.
    
    Args:
        file_path: Path to the file
        content: Content to write
        encoding: File encoding
        create_dirs: Whether to create parent directories
        
    Returns:
        True if successful
        
    Raises:
        PermissionError: If no write permission
    """
    if create_dirs:
        file_path.parent.mkdir(parents=True, exist_ok=True)
    
    if AIOFILES_AVAILABLE:
        async with aiofiles.open(file_path, 'w', encoding=encoding) as f:
            await f.write(content)
    else:
        # Fallback to synchronous file writing
        file_path.write_text(content, encoding=encoding)
    
    return True


def get_file_info(file_path: Path) -> Dict[str, Any]:
    """Get comprehensive file information.
    
    Args:
        file_path: Path to the file
        
    Returns:
        Dictionary with file metadata
    """
    try:
        stat = file_path.stat()
        return {
            "path": str(file_path),
            "name": file_path.name,
            "size": stat.st_size,
            "modified": time.ctime(stat.st_mtime),
            "created": time.ctime(stat.st_ctime),
            "is_file": file_path.is_file(),
            "is_dir": file_path.is_dir(),
            "permissions": oct(stat.st_mode)[-3:],
            "extension": file_path.suffix,
        }
    except (OSError, FileNotFoundError) as e:
        logger.error(f"Error getting file info for {file_path}: {e}")
        return {"path": str(file_path), "error": str(e)}


def get_system_info() -> Dict[str, Any]:
    """Get system information.
    
    Returns:
        Dictionary with system metadata
    """
    return {
        "platform": platform.platform(),
        "system": platform.system(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "python_version": platform.python_version(),
        "disk_usage": {
            "total": shutil.disk_usage("/").total if platform.system() != "Windows" 
                    else shutil.disk_usage("C:\\").total,
            "used": shutil.disk_usage("/").used if platform.system() != "Windows" 
                   else shutil.disk_usage("C:\\").used,
            "free": shutil.disk_usage("/").free if platform.system() != "Windows" 
                   else shutil.disk_usage("C:\\").free,
        }
    }


async def execute_safe_command(
    command: List[str],
    timeout: int = 30,
    allowed_commands: Optional[List[str]] = None
) -> Dict[str, Any]:
    """Execute a command safely with restrictions.
    
    Args:
        command: Command and arguments as list
        timeout: Command timeout in seconds
        allowed_commands: List of allowed command names
        
    Returns:
        Dictionary with command results
        
    Raises:
        ValueError: If command is not allowed
        asyncio.TimeoutError: If command times out
    """
    if allowed_commands is None:
        allowed_commands = ["ls", "pwd", "echo", "cat", "head", "tail", "wc", "grep"]
    
    if command[0] not in allowed_commands:
        raise ValueError(f"Command not allowed: {command[0]}")
    
    try:
        process = await asyncio.create_subprocess_exec(
            *command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=Path.cwd()
        )
        
        stdout, stderr = await asyncio.wait_for(
            process.communicate(), 
            timeout=timeout
        )
        
        return {
            "command": " ".join(command),
            "returncode": process.returncode,
            "stdout": stdout.decode("utf-8", errors="replace"),
            "stderr": stderr.decode("utf-8", errors="replace"),
            "success": process.returncode == 0
        }
        
    except asyncio.TimeoutError:
        logger.error(f"Command timed out: {' '.join(command)}")
        raise
    except Exception as e:
        logger.error(f"Command execution failed: {e}")
        return {
            "command": " ".join(command),
            "returncode": -1,
            "stdout": "",
            "stderr": str(e),
            "success": False
        }


def validate_path(path: Union[str, Path], base_path: Optional[Path] = None) -> Path:
    """Validate and normalize a file path for security.
    
    Args:
        path: Path to validate
        base_path: Base path to restrict access to
        
    Returns:
        Normalized Path object
        
    Raises:
        ValueError: If path is invalid or outside base_path
    """
    path = Path(path).resolve()
    
    if base_path:
        base_path = Path(base_path).resolve()
        try:
            path.relative_to(base_path)
        except ValueError:
            raise ValueError(f"Path outside allowed base: {path}")
    
    return path


def format_size(size_bytes: int) -> str:
    """Format file size in human-readable format.
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Formatted size string
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} PB"


def parse_config_file(config_path: Path) -> Dict[str, Any]:
    """Parse a configuration file (JSON or simple key=value).
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Parsed configuration dictionary
    """
    try:
        content = config_path.read_text(encoding="utf-8")
        
        # Try JSON first
        if config_path.suffix.lower() == '.json':
            return json.loads(content)
        
        # Parse simple key=value format
        config = {}
        for line in content.splitlines():
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                config[key.strip()] = value.strip()
        
        return config
        
    except Exception as e:
        logger.error(f"Error parsing config file {config_path}: {e}")
        return {}