"""Tests for MCP Gateway functionality."""

import pytest
import json
from unittest.mock import patch, MagicMock, AsyncMock
from flask import Flask

from mcp_toolkit.gateway import Gateway


class TestGateway:
    """Test suite for MCP Gateway."""
    
    @pytest.fixture
    def gateway_with_mocks(self):
        """Gateway fixture with all necessary mocks."""
        with patch('mcp_toolkit.gateway.DockerManager') as mock_dm_class:
            mock_dm_instance = MagicMock()
            mock_dm_class.return_value = mock_dm_instance
            gateway = Gateway(host="localhost", port=8001)
            return {
                'gateway': gateway,
                'app': gateway.app,
                'docker_manager': mock_dm_instance
            }
    
    @pytest.fixture  
    def gateway_app(self, gateway_with_mocks):
        """Gateway app fixture for testing."""
        return gateway_with_mocks['app']
    
    @patch('mcp_toolkit.gateway.DockerManager')
    def test_gateway_initialization(self, mock_docker_manager):
        """Test Gateway initialization."""
        gateway = Gateway(host="localhost", port=8001)
        assert gateway.host == "localhost"
        assert gateway.port == 8001
        assert isinstance(gateway.app, Flask)
    
    def test_health_endpoint(self, gateway_app):
        """Test health check endpoint."""
        with gateway_app.test_client() as client:
            response = client.get('/health')
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['status'] == 'healthy'
            assert data['service'] == 'mcp-gateway'
    
    @patch('mcp_toolkit.gateway.requests.post')
    def test_mcp_call_success(self, mock_post, gateway_with_mocks):
        """Test successful MCP call routing."""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "jsonrpc": "2.0",
            "id": 1,
            "result": {"status": "success"}
        }
        mock_response.status_code = 200
        mock_post.return_value = mock_response
        
        # Set up the docker manager mock to return a server
        gateway_with_mocks['docker_manager'].list_servers.return_value = [
            {'name': 'test-server', 'port': '8080'}
        ]
        
        with gateway_with_mocks['app'].test_client() as client:
            response = client.post('/mcp/call',
                json={
                    "jsonrpc": "2.0",
                    "method": "test_method",
                    "params": {},
                    "id": 1
                },
                content_type='application/json'
            )
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['jsonrpc'] == '2.0'
            assert data['result']['status'] == 'success'
    
    def test_mcp_call_server_not_found(self, gateway_with_mocks):
        """Test MCP call when no servers available."""
        # Set up docker manager to return no servers
        gateway_with_mocks['docker_manager'].list_servers.return_value = []
        
        with gateway_with_mocks['app'].test_client() as client:
            response = client.post('/mcp/call',
                json={
                    "jsonrpc": "2.0",
                    "method": "test_method",
                    "params": {},
                    "id": 1
                },
                content_type='application/json'
            )
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert data['jsonrpc'] == '2.0'
            assert data['error']['code'] == -32601
    
    def test_invalid_json_rpc_request(self, gateway_app):
        """Test handling of invalid JSON-RPC requests."""
        with gateway_app.test_client() as client:
            response = client.post('/mcp/call',
                json={"invalid": "request"},
                content_type='application/json'
            )
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert data['jsonrpc'] == '2.0'
            assert data['error']['code'] == -32600
    
    def test_security_filtering(self, gateway_with_mocks):
        """Test security filtering is applied."""
        # Set up docker manager to return a server
        gateway_with_mocks['docker_manager'].list_servers.return_value = [
            {'name': 'test-server', 'port': '8080'}
        ]
        
        with gateway_with_mocks['app'].test_client() as client:
            with patch('mcp_toolkit.gateway.requests.post') as mock_post:
                mock_response = MagicMock()
                mock_response.json.return_value = {"jsonrpc": "2.0", "id": 1, "result": {"message": "test"}}
                mock_response.status_code = 200
                mock_post.return_value = mock_response
                
                response = client.post('/mcp/call',
                    json={
                        "jsonrpc": "2.0",
                        "method": "test_method",
                        "params": {"api_key": "secret123"},
                        "id": 1
                    },
                    content_type='application/json'
                )
                
                # Should succeed
                assert response.status_code == 200