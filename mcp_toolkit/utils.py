"""Utility functions for logging, error handling, and validation."""

import logging
import sys
import re
from typing import Dict, Any, Optional
from pathlib import Path


def setup_logging(verbose: bool = False, debug: bool = False, log_file: Optional[str] = None) -> None:
    """Setup logging configuration."""
    log_level = logging.DEBUG if debug else (logging.INFO if verbose else logging.WARNING)
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Setup console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(log_level)
    
    # Setup root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(console_handler)
    
    # Setup file handler if log_file is specified
    if log_file:
        try:
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            file_handler.setLevel(log_level)
            root_logger.addHandler(file_handler)
        except Exception as e:
            logging.error(f"Failed to setup file logging: {e}")
    
    # Suppress overly verbose third-party loggers
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('docker').setLevel(logging.WARNING)
    logging.getLogger('requests').setLevel(logging.WARNING)


def validate_server_name(name: str) -> bool:
    """Validate MCP server name."""
    if not name:
        return False
    
    # Allow alphanumeric, hyphens, and underscores
    if not re.match(r'^[a-zA-Z0-9_-]+$', name):
        return False
    
    # Must start with letter or number
    if not re.match(r'^[a-zA-Z0-9]', name):
        return False
    
    # Length limits
    if len(name) < 2 or len(name) > 50:
        return False
    
    return True


def validate_json_rpc_request(request_data: Dict[str, Any]) -> Optional[str]:
    """Validate JSON-RPC 2.0 request format."""
    # Check required fields
    if 'jsonrpc' not in request_data:
        return "Missing 'jsonrpc' field"
    
    if request_data['jsonrpc'] != '2.0':
        return "Invalid 'jsonrpc' version. Must be '2.0'"
    
    if 'method' not in request_data:
        return "Missing 'method' field"
    
    if not isinstance(request_data['method'], str):
        return "'method' must be a string"
    
    # 'id' is optional for notifications, but if present must be string, number, or null
    if 'id' in request_data:
        id_value = request_data['id']
        if not (isinstance(id_value, (str, int, float)) or id_value is None):
            return "'id' must be a string, number, or null"
    
    # 'params' is optional, but if present must be object or array
    if 'params' in request_data:
        params = request_data['params']
        if not isinstance(params, (dict, list)):
            return "'params' must be an object or array"
    
    return None


def validate_json_rpc_response(response_data: Dict[str, Any]) -> Optional[str]:
    """Validate JSON-RPC 2.0 response format."""
    # Check required fields
    if 'jsonrpc' not in response_data:
        return "Missing 'jsonrpc' field"
    
    if response_data['jsonrpc'] != '2.0':
        return "Invalid 'jsonrpc' version. Must be '2.0'"
    
    if 'id' not in response_data:
        return "Missing 'id' field"
    
    # Must have either 'result' or 'error', but not both
    has_result = 'result' in response_data
    has_error = 'error' in response_data
    
    if has_result and has_error:
        return "Response cannot have both 'result' and 'error'"
    
    if not has_result and not has_error:
        return "Response must have either 'result' or 'error'"
    
    # Validate error format if present
    if has_error:
        error = response_data['error']
        if not isinstance(error, dict):
            return "'error' must be an object"
        
        if 'code' not in error:
            return "Error object missing 'code' field"
        
        if not isinstance(error['code'], int):
            return "Error 'code' must be an integer"
        
        if 'message' not in error:
            return "Error object missing 'message' field"
        
        if not isinstance(error['message'], str):
            return "Error 'message' must be a string"
    
    return None


def create_json_rpc_response(id_value: Any, result: Any = None, error: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Create a valid JSON-RPC 2.0 response."""
    response = {
        "jsonrpc": "2.0",
        "id": id_value
    }
    
    if error:
        response["error"] = error
    else:
        response["result"] = result
    
    return response


def create_json_rpc_error(code: int, message: str, data: Any = None, id_value: Any = None) -> Dict[str, Any]:
    """Create a JSON-RPC 2.0 error response."""
    error = {
        "code": code,
        "message": message
    }
    
    if data is not None:
        error["data"] = data
    
    return create_json_rpc_response(id_value, error=error)


def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe filesystem operations."""
    # Remove or replace dangerous characters
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Remove leading/trailing spaces and dots
    sanitized = sanitized.strip(' .')
    
    # Limit length
    if len(sanitized) > 200:
        sanitized = sanitized[:200]
    
    # Ensure not empty
    if not sanitized:
        sanitized = 'unnamed'
    
    return sanitized


def parse_memory_string(memory_str: str) -> int:
    """Parse memory string (e.g., '2g', '512m') to bytes."""
    memory_str = memory_str.lower().strip()
    
    if memory_str.endswith('g'):
        return int(float(memory_str[:-1]) * 1024 * 1024 * 1024)
    elif memory_str.endswith('m'):
        return int(float(memory_str[:-1]) * 1024 * 1024)
    elif memory_str.endswith('k'):
        return int(float(memory_str[:-1]) * 1024)
    else:
        # Assume bytes
        return int(memory_str)


def format_bytes(bytes_value: int) -> str:
    """Format bytes value to human readable string."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_value < 1024.0:
            return f"{bytes_value:.1f} {unit}"
        bytes_value /= 1024.0
    return f"{bytes_value:.1f} PB"


class MCPError(Exception):
    """Base exception for MCP ToolKit errors."""
    pass


class ServerError(MCPError):
    """Exception for server-related errors."""
    pass


class ValidationError(MCPError):
    """Exception for validation errors."""
    pass


class SecurityError(MCPError):
    """Exception for security-related errors."""
    pass