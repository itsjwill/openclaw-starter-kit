"""
Utility functions for the OpenClaw AI assistant toolkit.

This module provides common utility functions for logging, configuration management,
file operations, and system interactions used throughout the OpenClaw framework.
"""

import json
import logging
import os
import platform
import sys
import time
from datetime import datetime
from functools import wraps
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, TypeVar, Union
import hashlib
import subprocess
import tempfile
import shutil

# Type variables for generic functions
T = TypeVar('T')
F = TypeVar('F', bound=Callable[..., Any])

# Constants
DEFAULT_CONFIG_DIR = Path.home() / ".openclaw"
DEFAULT_LOG_DIR = DEFAULT_CONFIG_DIR / "logs"
DEFAULT_CACHE_DIR = DEFAULT_CONFIG_DIR / "cache"

class OpenClawError(Exception):
    """Base exception class for OpenClaw toolkit."""
    pass

class ConfigError(OpenClawError):
    """Raised when configuration-related errors occur."""
    pass

class SystemError(OpenClawError):
    """Raised when system-related operations fail."""
    pass

def setup_logging(
    log_level: str = "INFO",
    log_file: Optional[Path] = None,
    console_output: bool = True
) -> logging.Logger:
    """
    Set up logging configuration for OpenClaw.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional path to log file. If None, uses default location
        console_output: Whether to output logs to console
        
    Returns:
        Configured logger instance
        
    Raises:
        ConfigError: If logging setup fails
    """
    try:
        # Ensure log directory exists
        if log_file is None:
            DEFAULT_LOG_DIR.mkdir(parents=True, exist_ok=True)
            log_file = DEFAULT_LOG_DIR / f"openclaw_{datetime.now().strftime('%Y%m%d')}.log"
        else:
            log_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Configure logging
        logger = logging.getLogger("openclaw")
        logger.setLevel(getattr(logging, log_level.upper()))
        
        # Clear existing handlers
        logger.handlers.clear()
        
        # File handler
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
        
        # Console handler
        if console_output:
            console_handler = logging.StreamHandler(sys.stdout)
            console_formatter = logging.Formatter(
                '%(levelname)s - %(message)s'
            )
            console_handler.setFormatter(console_formatter)
            logger.addHandler(console_handler)
        
        logger.info(f"Logging initialized - Level: {log_level}, File: {log_file}")
        return logger
        
    except Exception as e:
        raise ConfigError(f"Failed to setup logging: {e}") from e

def load_config(config_path: Optional[Path] = None) -> Dict[str, Any]:
    """
    Load configuration from JSON file.
    
    Args:
        config_path: Path to config file. If None, uses default location
        
    Returns:
        Configuration dictionary
        
    Raises:
        ConfigError: If config file cannot be loaded or parsed
    """
    try:
        if config_path is None:
            DEFAULT_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            config_path = DEFAULT_CONFIG_DIR / "config.json"
        
        if not config_path.exists():
            # Create default config
            default_config = {
                "version": "1.0.0",
                "log_level": "INFO",
                "max_cache_size_mb": 100,
                "timeout_seconds": 30,
                "platform": {
                    "system": platform.system(),
                    "version": platform.version(),
                    "architecture": platform.architecture()[0]
                }
            }
            save_config(default_config, config_path)
            return default_config
        
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        return config
        
    except json.JSONDecodeError as e:
        raise ConfigError(f"Invalid JSON in config file {config_path}: {e}") from e
    except Exception as e:
        raise ConfigError(f"Failed to load config from {config_path}: {e}") from e

def save_config(config: Dict[str, Any], config_path: Optional[Path] = None) -> None:
    """
    Save configuration to JSON file.
    
    Args:
        config: Configuration dictionary to save
        config_path: Path to save config file. If None, uses default location
        
    Raises:
        ConfigError: If config cannot be saved
    """
    try:
        if config_path is None:
            DEFAULT_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            config_path = DEFAULT_CONFIG_DIR / "config.json"
        
        # Ensure directory exists
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
            
    except Exception as e:
        raise ConfigError(f"Failed to save config to {config_path}: {e}") from e

def get_system_info() -> Dict[str, str]:
    """
    Get comprehensive system information.
    
    Returns:
        Dictionary containing system information
    """
    return {
        "platform": platform.platform(),
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "architecture": platform.architecture()[0],
        "python_version": platform.python_version(),
        "python_implementation": platform.python_implementation(),
        "hostname": platform.node(),
        "user": os.getenv("USER", os.getenv("USERNAME", "unknown")),
        "home_dir": str(Path.home()),
        "current_dir": str(Path.cwd()),
        "path_separator": os.pathsep,
        "line_separator": os.linesep
    }

def timing_decorator(func: F) -> F:
    """
    Decorator to measure function execution time.
    
    Args:
        func: Function to measure
        
    Returns:
        Wrapped function that logs execution time
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.perf_counter()
        try:
            result = func(*args, **kwargs)
            return result
        finally:
            end_time = time.perf_counter()
            execution_time = end_time - start_time
            logger = logging.getLogger("openclaw")
            logger.debug(f"{func.__name__} executed in {execution_time:.4f} seconds")
    
    return wrapper

def retry_decorator(
    max_attempts: int = 3,
    delay: float = 1.0,
    backoff_factor: float = 2.0,
    exceptions: tuple = (Exception,)
) -> Callable[[F], F]:
    """
    Decorator to retry function execution on failure.
    
    Args:
        max_attempts: Maximum number of retry attempts
        delay: Initial delay between retries in seconds
        backoff_factor: Factor to multiply delay by after each attempt
        exceptions: Tuple of exceptions to catch and retry on
        
    Returns:
        Decorator function
    """
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            current_delay = delay
            
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    logger = logging.getLogger("openclaw")
                    
                    if attempt < max_attempts - 1:
                        logger.warning(
                            f"{func.__name__} attempt {attempt + 1} failed: {e}. "
                            f"Retrying in {current_delay:.2f} seconds..."
                        )
                        time.sleep(current_delay)
                        current_delay *= backoff_factor
                    else:
                        logger.error(
                            f"{func.__name__} failed after {max_attempts} attempts"
                        )
            
            raise last_exception
        
        return wrapper
    return decorator

def safe_file_operation(operation: str, file_path: Path, **kwargs) -> Any:
    """
    Perform file operations safely with proper error handling.
    
    Args:
        operation: Type of operation ('read', 'write', 'delete', 'copy', 'move')
        file_path: Path to the file
        **kwargs: Additional arguments for specific operations
        
    Returns:
        Result of the operation or None
        
    Raises:
        SystemError: If file operation fails
    """
    try:
        if operation == "read":
            with open(file_path, 'r', encoding=kwargs.get('encoding', 'utf-8')) as f:
                return f.read()
                
        elif operation == "write":
            content = kwargs.get('content', '')
            file_path.parent.mkdir(parents=True, exist_ok=True)
            with open(file_path, 'w', encoding=kwargs.get('encoding', 'utf-8')) as f:
                f.write(content)
                
        elif operation == "delete":
            if file_path.exists():
                if file_path.is_file():
                    file_path.unlink()
                elif file_path.is_dir():
                    shutil.rmtree(file_path)
                    
        elif operation == "copy":
            dest = kwargs.get('destination')
            if not dest:
                raise ValueError("Destination path required for copy operation")
            if file_path.is_file():
                shutil.copy2(file_path, dest)
            elif file_path.is_dir():
                shutil.copytree(file_path, dest, dirs_exist_ok=True)
                
        elif operation == "move":
            dest = kwargs.get('destination')
            if not dest:
                raise ValueError("Destination path required for move operation")
            shutil.move(str(file_path), str(dest))
            
        else:
            raise ValueError(f"Unsupported file operation: {operation}")
            
    except Exception as e:
        raise SystemError(f"File operation '{operation}' failed for {file_path}: {e}") from e

def calculate_file_hash(file_path: Path, algorithm: str = "sha256") -> str:
    """
    Calculate hash of a file.
    
    Args:
        file_path: Path to the file
        algorithm: Hash algorithm to use (md5, sha1, sha256, sha512)
        
    Returns:
        Hexadecimal hash string
        
    Raises:
        SystemError: If hash calculation fails
    """
    try:
        hash_obj = hashlib.new(algorithm)
        
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b""):
                hash_obj.update(chunk)
        
        return hash_obj.hexdigest()
        
    except Exception as e:
        raise SystemError(f"Failed to calculate {algorithm} hash for {file_path}: {e}") from e

def run_command(
    command: Union[str, List[str]],
    timeout: Optional[int] = None,
    capture_output: bool = True,
    check: bool = True,
    cwd: Optional[Path] = None,
    env: Optional[Dict[str, str]] = None
) -> subprocess.CompletedProcess:
    """
    Run system command safely with proper error handling.
    
    Args:
        command: Command to run (string or list of arguments)
        timeout: Timeout in seconds
        capture_output: Whether to capture stdout/stderr
        check: Whether to raise exception on non-zero exit code
        cwd: Working directory for the command
        env: Environment variables
        
    Returns:
        CompletedProcess instance
        
    Raises:
        SystemError: If command execution fails
    """
    try:
        logger = logging.getLogger("openclaw")
        logger.debug(f"Running command: {command}")
        
        result = subprocess.run(
            command,
            timeout=timeout,
            capture_output=capture_output,
            check=check,
            cwd=cwd,
            env=env,
            text=True,
            shell=isinstance(command, str)
        )
        
        logger.debug(f"Command completed with exit code: {result.returncode}")
        return result
        
    except subprocess.TimeoutExpired as e:
        raise SystemError(f"Command timed out after {timeout} seconds: {command}") from e
    except subprocess.CalledProcessError as e:
        raise SystemError(f"Command failed with exit code {e.returncode}: {command}") from e
    except Exception as e:
        raise SystemError(f"Failed to run command: {command}. Error: {e}") from e

def cleanup_cache(cache_dir: Optional[Path] = None, max_age_days: int = 7) -> int:
    """
    Clean up old cache files.
    
    Args:
        cache_dir: Cache directory path. If None, uses default
        max_age_days: Maximum age of files to keep in days
        
    Returns:
        Number of files deleted
        
    Raises:
        SystemError: If cleanup fails
    """
    try:
        if cache_dir is None:
            cache_dir = DEFAULT_CACHE_DIR
        
        if not cache_dir.exists():
            return 0
        
        current_time = time.time()
        max_age_seconds = max_age_days * 24 * 60 * 60
        deleted_count = 0
        
        for file_path in cache_dir.rglob("*"):
            if file_path.is_file():
                file_age = current_time - file_path.stat().st_mtime
                if file_age > max_age_seconds:
                    file_path.unlink()
                    deleted_count += 1
        
        logger = logging.getLogger("openclaw")
        logger.info(f"Cleaned up {deleted_count} old cache files")
        return deleted_count
        
    except Exception as e:
        raise SystemError(f"Cache cleanup failed: {e}") from e

def create_temp_file(
    suffix: str = "",
    prefix: str = "openclaw_",
    content: Optional[str] = None
) -> Path:
    """
    Create a temporary file with optional content.
    
    Args:
        suffix: File suffix/extension
        prefix: File prefix
        content: Optional content to write to file
        
    Returns:
        Path to the created temporary file
        
    Raises:
        SystemError: If temp file creation fails
    """
    try:
        fd, temp_path = tempfile.mkstemp(suffix=suffix, prefix=prefix)
        temp_file = Path(temp_path)
        
        try:
            if content:
                with os.fdopen(fd, 'w', encoding='utf-8') as f:
                    f.write(content)
            else:
                os.close(fd)
        except Exception:
            # Clean up on error
            temp_file.