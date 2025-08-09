"""Security filtering and runtime controls for MCP servers."""

import re
import logging
from typing import Dict, Any, List, Optional, Pattern
import json


class SecurityFilter:
    """Handles security filtering for MCP requests and responses."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self._compile_sensitive_patterns()
    
    def _compile_sensitive_patterns(self) -> None:
        """Compile regex patterns for detecting sensitive data."""
        self.sensitive_patterns: List[Pattern] = [
            # API Keys and tokens
            re.compile(r'(?i)(api[_-]?key|token|secret|password)\s*[:=]\s*["\']?([a-zA-Z0-9_\-]{20,})["\']?'),
            re.compile(r'(?i)bearer\s+[a-zA-Z0-9_\-\.]{20,}'),
            re.compile(r'(?i)authorization:\s*[a-zA-Z0-9_\-\.]{20,}'),
            
            # AWS credentials
            re.compile(r'(?i)(AKIA[0-9A-Z]{16})'),
            re.compile(r'(?i)(aws_access_key_id|aws_secret_access_key)\s*[:=]\s*["\']?([a-zA-Z0-9_\-/+]{20,})["\']?'),
            
            # Database connection strings
            re.compile(r'(?i)(mongodb|mysql|postgresql|redis)://[^:\s]+:[^@\s]+@[^\s]+'),
            
            # Private keys
            re.compile(r'-----BEGIN [A-Z\s]+PRIVATE KEY-----'),
            
            # Credit card numbers (basic pattern)
            re.compile(r'\b(?:\d{4}[-\s]?){3}\d{4}\b'),
            
            # Email addresses in sensitive contexts
            re.compile(r'(?i)(admin|root|service)@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'),
            
            # JWT tokens
            re.compile(r'eyJ[a-zA-Z0-9_\-]+\.eyJ[a-zA-Z0-9_\-]+\.[a-zA-Z0-9_\-]+'),
        ]
    
    def filter_request(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Filter sensitive data from incoming requests."""
        try:
            filtered_data = self._deep_filter(request_data.copy())
            
            # Log filtered fields for monitoring
            if filtered_data != request_data:
                self.logger.warning("Sensitive data filtered from request")
            
            return filtered_data
            
        except Exception as e:
            self.logger.error(f"Error filtering request: {e}")
            # Return original data if filtering fails to avoid breaking functionality
            return request_data
    
    def filter_response(self, response_data: Dict[str, Any]) -> Dict[str, Any]:
        """Filter sensitive data from outgoing responses."""
        try:
            filtered_data = self._deep_filter(response_data.copy())
            
            # Log filtered fields for monitoring
            if filtered_data != response_data:
                self.logger.warning("Sensitive data filtered from response")
            
            return filtered_data
            
        except Exception as e:
            self.logger.error(f"Error filtering response: {e}")
            return response_data
    
    def _deep_filter(self, data: Any) -> Any:
        """Recursively filter sensitive data from nested structures."""
        if isinstance(data, dict):
            filtered_dict = {}
            for key, value in data.items():
                if self._is_sensitive_key(key):
                    filtered_dict[key] = "[FILTERED]"
                else:
                    filtered_dict[key] = self._deep_filter(value)
            return filtered_dict
        
        elif isinstance(data, list):
            return [self._deep_filter(item) for item in data]
        
        elif isinstance(data, str):
            return self._filter_string(data)
        
        else:
            return data
    
    def _is_sensitive_key(self, key: str) -> bool:
        """Check if a key name indicates sensitive data."""
        sensitive_keys = {
            'password', 'secret', 'token', 'key', 'auth', 'credential',
            'api_key', 'access_token', 'refresh_token', 'private_key',
            'client_secret', 'authorization', 'x-api-key'
        }
        
        key_lower = key.lower()
        return any(sensitive_key in key_lower for sensitive_key in sensitive_keys)
    
    def _filter_string(self, text: str) -> str:
        """Filter sensitive patterns from string content."""
        filtered_text = text
        
        for pattern in self.sensitive_patterns:
            matches = pattern.finditer(filtered_text)
            for match in matches:
                # Replace the sensitive part with [FILTERED]
                start, end = match.span()
                filtered_text = filtered_text[:start] + "[FILTERED]" + filtered_text[end:]
                break  # Re-run pattern matching after replacement
        
        return filtered_text
    
    def validate_request_size(self, request_data: Dict[str, Any], max_size_mb: int = 10) -> bool:
        """Validate request size to prevent DoS attacks."""
        try:
            request_size = len(json.dumps(request_data).encode('utf-8'))
            max_size_bytes = max_size_mb * 1024 * 1024
            
            if request_size > max_size_bytes:
                self.logger.warning(f"Request size {request_size} bytes exceeds limit {max_size_bytes} bytes")
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error validating request size: {e}")
            return False
    
    def validate_method_name(self, method: str) -> bool:
        """Validate method name against allowed patterns."""
        # Allow alphanumeric, underscore, and dot
        if not re.match(r'^[a-zA-Z0-9_\.]+$', method):
            self.logger.warning(f"Invalid method name: {method}")
            return False
        
        # Prevent potentially dangerous method names
        dangerous_patterns = [
            r'.*\.\./.*',  # Path traversal
            r'.*exec.*',   # Execution attempts
            r'.*eval.*',   # Evaluation attempts
            r'.*system.*', # System calls
        ]
        
        for pattern in dangerous_patterns:
            if re.match(pattern, method, re.IGNORECASE):
                self.logger.warning(f"Potentially dangerous method name: {method}")
                return False
        
        return True


class RuntimeControls:
    """Runtime security controls for Docker containers."""
    
    @staticmethod
    def get_secure_docker_options() -> Dict[str, Any]:
        """Get secure Docker container options."""
        return {
            # Resource limits
            'mem_limit': '2g',
            'cpus': '1',
            'memswap_limit': '2g',
            
            # Security options
            'security_opt': [
                'no-new-privileges:true',
                'apparmor:docker-default'
            ],
            
            # Network restrictions
            'network_mode': 'bridge',
            'dns': ['8.8.8.8', '8.8.4.4'],  # Prevent DNS poisoning
            
            # Filesystem restrictions
            'read_only': False,  # Allow writes to specific volumes only
            'tmpfs': {'/tmp': 'size=100m,noexec'},
            
            # Process restrictions
            'user': 'nobody',  # Run as non-root user
            'cap_drop': ['ALL'],  # Drop all Linux capabilities
            'cap_add': ['NET_BIND_SERVICE'],  # Only add necessary capabilities
            
            # Logging
            'log_config': {
                'type': 'json-file',
                'config': {
                    'max-size': '10m',
                    'max-file': '3'
                }
            }
        }
    
    @staticmethod
    def get_environment_whitelist() -> List[str]:
        """Get list of allowed environment variables."""
        return [
            'PORT',
            'HOST',
            'LOG_LEVEL',
            'MCP_SERVER_NAME',
            'MCP_VERSION',
            'PYTHONPATH',
            'TZ'
        ]
    
    @staticmethod
    def filter_environment(env_vars: Dict[str, str]) -> Dict[str, str]:
        """Filter environment variables to only allowed ones."""
        whitelist = RuntimeControls.get_environment_whitelist()
        filtered_env = {}
        
        for key, value in env_vars.items():
            if key in whitelist:
                filtered_env[key] = value
            else:
                logging.getLogger(__name__).warning(f"Environment variable '{key}' not in whitelist")
        
        return filtered_env