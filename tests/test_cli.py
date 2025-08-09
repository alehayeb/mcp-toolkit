"""Tests for CLI interface."""

import pytest
from click.testing import CliRunner
from unittest.mock import patch, MagicMock

from mcp_toolkit.cli import cli


class TestCLI:
    """Test suite for CLI commands."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.runner = CliRunner()
    
    def test_cli_help(self):
        """Test CLI help command."""
        result = self.runner.invoke(cli, ['--help'])
        assert result.exit_code == 0
        assert 'MCP ToolKit' in result.output
        assert 'add' in result.output
        assert 'list' in result.output
    
    @patch('mcp_toolkit.cli.DockerManager')
    def test_add_command_success(self, mock_docker_manager):
        """Test successful server addition."""
        mock_manager = MagicMock()
        mock_manager.start_server.return_value = "container_id_123"
        mock_docker_manager.return_value = mock_manager
        
        result = self.runner.invoke(cli, ['add', 'test-server'])
        
        assert result.exit_code == 0
        assert 'test-server' in result.output
        assert 'container_id_123' in result.output
        mock_manager.start_server.assert_called_once()
    
    @patch('mcp_toolkit.cli.DockerManager')
    def test_add_command_failure(self, mock_docker_manager):
        """Test server addition failure handling."""
        mock_manager = MagicMock()
        mock_manager.start_server.side_effect = Exception("Docker error")
        mock_docker_manager.return_value = mock_manager
        
        result = self.runner.invoke(cli, ['add', 'test-server'])
        
        assert result.exit_code == 0  # Click doesn't exit with error by default
        assert 'Error starting server' in result.output
    
    @patch('mcp_toolkit.cli.DockerManager')
    def test_list_command_empty(self, mock_docker_manager):
        """Test list command with no servers."""
        mock_manager = MagicMock()
        mock_manager.list_servers.return_value = []
        mock_docker_manager.return_value = mock_manager
        
        result = self.runner.invoke(cli, ['list'])
        
        assert result.exit_code == 0
        assert 'No MCP servers running' in result.output
    
    @patch('mcp_toolkit.cli.DockerManager')
    def test_list_command_with_servers(self, mock_docker_manager):
        """Test list command with running servers."""
        mock_manager = MagicMock()
        mock_manager.list_servers.return_value = [
            {'name': 'server1', 'status': 'running', 'port': '8080'},
            {'name': 'server2', 'status': 'stopped', 'port': '8081'}
        ]
        mock_docker_manager.return_value = mock_manager
        
        result = self.runner.invoke(cli, ['list'])
        
        assert result.exit_code == 0
        assert 'server1' in result.output
        assert 'server2' in result.output
    
    def test_config_command_claude(self):
        """Test configuration generation for Claude."""
        with patch('mcp_toolkit.config_templates.generate_client_config') as mock_gen:
            mock_gen.return_value = '{"test": "config"}'
            
            result = self.runner.invoke(cli, ['config', 'claude'])
            
            assert result.exit_code == 0
            assert '{"test": "config"}' in result.output
            mock_gen.assert_called_once_with('claude')
    
    def test_invalid_server_name(self):
        """Test validation of server names."""
        result = self.runner.invoke(cli, ['add', 'invalid-name!'])
        assert 'Invalid server name' in result.output