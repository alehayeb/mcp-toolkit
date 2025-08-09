"""Tests for Docker manager functionality."""

import pytest
import docker
from unittest.mock import patch, MagicMock
from docker.errors import DockerException, NotFound

from mcp_toolkit.docker_manager import DockerManager


class TestDockerManager:
    """Test suite for DockerManager."""
    
    @patch('mcp_toolkit.docker_manager.docker.from_env')
    def test_init_success(self, mock_docker):
        """Test successful DockerManager initialization."""
        mock_client = MagicMock()
        mock_client.ping.return_value = True
        mock_docker.return_value = mock_client
        
        manager = DockerManager()
        assert manager.client == mock_client
        mock_client.ping.assert_called_once()
    
    @patch('mcp_toolkit.docker_manager.docker.from_env')
    def test_init_failure(self, mock_docker):
        """Test DockerManager initialization failure."""
        mock_docker.side_effect = DockerException("Docker not running")
        
        with pytest.raises(Exception, match="Docker is not available"):
            DockerManager()
    
    def test_start_server_success(self, docker_manager, sample_server_config):
        """Test successful server start."""
        with patch.object(docker_manager, 'client') as mock_client:
            mock_container = MagicMock()
            mock_container.id = "test_container_id"
            mock_container.short_id = "test123"
            mock_client.containers.get.side_effect = NotFound("Container not found")
            mock_client.containers.run.return_value = mock_container
            
            container_id = docker_manager.start_server(
                server_name="test-echo",
                image="mcp-echo:latest",
                port=8080
            )
            
            assert container_id == "test_container_id"
            mock_client.containers.run.assert_called_once()
            call_args = mock_client.containers.run.call_args
            assert call_args[1]['name'] == 'mcp-test-echo'
            assert call_args[1]['mem_limit'] == '2g'
            assert call_args[1]['cpus'] == '1'
    
    def test_start_server_already_running(self, docker_manager):
        """Test starting server that's already running."""
        with patch.object(docker_manager, 'client') as mock_client:
            mock_existing = MagicMock()
            mock_existing.status = 'running'
            mock_client.containers.get.return_value = mock_existing
            
            with pytest.raises(Exception, match="already running"):
                docker_manager.start_server("test-echo", "mcp-echo:latest")
    
    def test_list_servers(self, docker_manager):
        """Test listing MCP servers."""
        with patch.object(docker_manager, 'client') as mock_client:
            mock_container = MagicMock()
            mock_container.short_id = "abc123"
            mock_container.status = "running"
            mock_container.image.tags = ["mcp-echo:latest"]
            mock_container.labels = {
                'mcp.server.name': 'test-echo',
                'mcp.server.port': '8080'
            }
            mock_container.attrs = {'Created': '2024-01-01T00:00:00Z'}
            
            mock_client.containers.list.return_value = [mock_container]
            
            servers = docker_manager.list_servers()
            
            assert len(servers) == 1
            assert servers[0]['name'] == 'test-echo'
            assert servers[0]['status'] == 'running'
            assert servers[0]['port'] == '8080'
    
    def test_stop_server_success(self, docker_manager):
        """Test successful server stop."""
        with patch.object(docker_manager, '_get_container') as mock_get:
            mock_container = MagicMock()
            mock_container.status = 'running'
            mock_get.return_value = mock_container
            
            docker_manager.stop_server("test-echo")
            
            mock_container.stop.assert_called_once_with(timeout=10)
    
    def test_stop_server_not_found(self, docker_manager):
        """Test stopping non-existent server."""
        with patch.object(docker_manager, '_get_container', return_value=None):
            with pytest.raises(Exception, match="not found"):
                docker_manager.stop_server("nonexistent")
    
    def test_health_check_running(self, docker_manager):
        """Test health check for running server."""
        with patch.object(docker_manager, '_get_container') as mock_get:
            mock_container = MagicMock()
            mock_container.status = 'running'
            mock_container.labels = {'mcp.server.port': '8080'}
            mock_container.attrs = {'State': {'StartedAt': '2024-01-01T00:00:00Z'}}
            mock_container.stats.return_value = {
                'memory_stats': {'usage': 1000000},
                'cpu_stats': {'cpu_usage': {'total_usage': 5000000}}
            }
            mock_get.return_value = mock_container
            
            health = docker_manager.health_check("test-echo")
            
            assert health['status'] == 'running'
            assert health['port'] == '8080'
            assert 'memory_usage' in health