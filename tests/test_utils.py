"""Tests for utility functions."""

import pytest
import logging
from unittest.mock import patch
from pathlib import Path

from mcp_toolkit.utils import (
    setup_logging,
    validate_server_name,
    validate_json_rpc_request,
    validate_json_rpc_response,
    create_json_rpc_response,
    create_json_rpc_error,
    sanitize_filename,
    parse_memory_string,
    format_bytes
)


class TestUtils:
    """Test suite for utility functions."""
    
    def test_setup_logging_default(self):
        """Test default logging setup."""
        setup_logging()
        
        # Root logger should be set to WARNING level by default
        logger = logging.getLogger()
        assert logger.level == logging.WARNING
    
    def test_setup_logging_verbose(self):
        """Test verbose logging setup."""
        setup_logging(verbose=True)
        
        # Root logger should be set to INFO level when verbose=True
        logger = logging.getLogger()
        assert logger.level == logging.INFO
    
    def test_validate_server_name_valid(self):
        """Test validation of valid server names."""
        valid_names = [
            "echo",
            "github-api",
            "test-server-1",
            "api_server",
            "server123"
        ]
        
        for name in valid_names:
            assert validate_server_name(name) is True
    
    def test_validate_server_name_invalid(self):
        """Test validation of invalid server names."""
        invalid_names = [
            "",  # Empty
            "server!",  # Invalid character
            "server with spaces",  # Spaces not allowed
            "server@domain",  # @ not allowed
            "-server",  # Cannot start with hyphen
            "_server",  # Cannot start with underscore  
            "a",  # Too short (minimum 2 chars)
            "a" * 100  # Too long (maximum 50 chars)
        ]
        
        for name in invalid_names:
            result = validate_server_name(name)
            assert result is False, f"Expected '{name}' to be invalid but got {result}"
    
    def test_validate_json_rpc_request_valid(self):
        """Test validation of valid JSON-RPC requests."""
        valid_request = {
            "jsonrpc": "2.0",
            "method": "test_method",
            "params": {"key": "value"},
            "id": 1
        }
        
        error = validate_json_rpc_request(valid_request)
        assert error is None
    
    def test_validate_json_rpc_request_invalid(self):
        """Test validation of invalid JSON-RPC requests."""
        invalid_requests = [
            {},  # Empty
            {"method": "test"},  # Missing jsonrpc
            {"jsonrpc": "2.0"},  # Missing method
            {"jsonrpc": "1.0", "method": "test", "id": 1}  # Wrong version
        ]
        
        for request in invalid_requests:
            error = validate_json_rpc_request(request)
            assert error is not None
            assert isinstance(error, str)
    
    def test_validate_json_rpc_response_valid(self):
        """Test validation of valid JSON-RPC responses."""
        valid_response = {
            "jsonrpc": "2.0",
            "result": {"status": "success"},
            "id": 1
        }
        
        error = validate_json_rpc_response(valid_response)
        assert error is None
    
    def test_create_json_rpc_response(self):
        """Test JSON-RPC response creation."""
        response = create_json_rpc_response(id_value=1, result={"test": "data"})
        
        assert response["jsonrpc"] == "2.0"
        assert response["id"] == 1
        assert response["result"] == {"test": "data"}
        assert "error" not in response
    
    def test_create_json_rpc_error(self):
        """Test JSON-RPC error response creation."""
        error_response = create_json_rpc_error(-32600, "Invalid Request", id_value=1)
        
        assert error_response["jsonrpc"] == "2.0"
        assert error_response["id"] == 1
        assert error_response["error"]["code"] == -32600
        assert error_response["error"]["message"] == "Invalid Request"
        assert "result" not in error_response
    
    def test_sanitize_filename(self):
        """Test filename sanitization."""
        dangerous_filename = "test<>:\"/\\|?*.txt"
        safe_filename = sanitize_filename(dangerous_filename)
        
        assert "<" not in safe_filename
        assert ">" not in safe_filename
        assert ":" not in safe_filename
        assert "/" not in safe_filename
        assert "\\" not in safe_filename
    
    def test_parse_memory_string(self):
        """Test memory string parsing."""
        assert parse_memory_string("2g") == 2 * 1024 * 1024 * 1024
        assert parse_memory_string("512m") == 512 * 1024 * 1024
        assert parse_memory_string("1024k") == 1024 * 1024
        assert parse_memory_string("1024") == 1024
    
    def test_format_bytes(self):
        """Test bytes formatting."""
        assert "1.0 KB" in format_bytes(1024)
        assert "1.0 MB" in format_bytes(1024 * 1024)
        assert "1.0 GB" in format_bytes(1024 * 1024 * 1024)