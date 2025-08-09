"""Tests for security filtering functionality."""

import pytest
from mcp_toolkit.security import SecurityFilter, RuntimeControls


class TestSecurityFiltering:
    """Test suite for security filtering."""
    
    @pytest.fixture
    def security_filter(self):
        """Create SecurityFilter instance for testing."""
        return SecurityFilter()
    
    def test_filter_api_key(self, security_filter):
        """Test filtering of API keys."""
        data = {
            "api_key": "secret123",
            "API_KEY": "secret456",
            "apiKey": "secret789"
        }
        
        filtered = security_filter.filter_request(data)
        
        assert filtered["api_key"] == "[FILTERED]"
        assert filtered["API_KEY"] == "[FILTERED]"
        assert filtered["apiKey"] == "[FILTERED]"
    
    def test_filter_nested_secrets(self, security_filter):
        """Test filtering of nested sensitive data."""
        data = {
            "config": {
                "database": {
                    "password": "secret123"
                }
            },
            "headers": {
                "authorization": "Bearer token123"
            }
        }
        
        filtered = security_filter.filter_request(data)
        
        assert filtered["config"]["database"]["password"] == "[FILTERED]"
        assert filtered["headers"]["authorization"] == "[FILTERED]"
    
    def test_filter_preserves_safe_data(self, security_filter):
        """Test that non-sensitive data is preserved."""
        data = {
            "user_id": "12345",
            "name": "John Doe",
            "preferences": {
                "theme": "dark",
                "language": "en"
            }
        }
        
        filtered = security_filter.filter_request(data)
        
        assert filtered == data  # Should be unchanged
    
    def test_validate_method_name_valid(self, security_filter):
        """Test validation of valid method names."""
        valid_methods = [
            "test_method",
            "tools.list", 
            "resource.get",
            "action123"
        ]
        
        for method in valid_methods:
            assert security_filter.validate_method_name(method) is True
    
    def test_validate_method_name_invalid(self, security_filter):
        """Test validation of invalid method names."""
        invalid_methods = [
            "../evil",  # Path traversal
            "exec_cmd",  # Dangerous pattern
            "eval_code",  # Dangerous pattern
            "system_call"  # Dangerous pattern
        ]
        
        for method in invalid_methods:
            assert security_filter.validate_method_name(method) is False
    
    def test_validate_request_size(self, security_filter):
        """Test request size validation."""
        # Small valid request
        small_request = {"test": "data"}
        assert security_filter.validate_request_size(small_request) is True
        
        # Large request (should be rejected)
        large_request = {"data": "x" * (20 * 1024 * 1024)}  # 20MB
        assert security_filter.validate_request_size(large_request, max_size_mb=10) is False


class TestRuntimeControls:
    """Test suite for runtime security controls."""
    
    def test_get_secure_docker_options(self):
        """Test secure Docker option generation."""
        options = RuntimeControls.get_secure_docker_options()
        
        assert options["mem_limit"] == "2g"
        assert options["cpus"] == "1"
        assert "no-new-privileges:true" in options["security_opt"]
        assert options["cap_drop"] == ["ALL"]
        assert "NET_BIND_SERVICE" in options["cap_add"]
    
    def test_get_environment_whitelist(self):
        """Test environment variable whitelist."""
        whitelist = RuntimeControls.get_environment_whitelist()
        
        expected_vars = ['PORT', 'HOST', 'LOG_LEVEL', 'MCP_SERVER_NAME']
        for var in expected_vars:
            assert var in whitelist
    
    def test_filter_environment(self):
        """Test environment variable filtering."""
        env_vars = {
            "PORT": "8080",  # Allowed
            "SECRET_KEY": "secret123",  # Should be filtered
            "LOG_LEVEL": "INFO",  # Allowed
            "DATABASE_URL": "postgres://..."  # Should be filtered
        }
        
        filtered = RuntimeControls.filter_environment(env_vars)
        
        assert "PORT" in filtered
        assert "LOG_LEVEL" in filtered
        assert "SECRET_KEY" not in filtered
        assert "DATABASE_URL" not in filtered