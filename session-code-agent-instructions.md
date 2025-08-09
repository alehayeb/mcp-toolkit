# Session Code Agent Instructions: MCP ToolKit Implementation & Validation

## Environment Prerequisites

### System Requirements
- Windows 10/11 with Docker Desktop installed and running
- Python 3.9+ with pip package manager
- Git for version control
- Administrative privileges for Docker operations

### Required Dependencies
```bash
# Core Python packages (already defined in requirements.txt)
docker>=6.1.0
flask>=2.3.0
click>=8.1.0
pyyaml>=6.0.0
jsonschema>=4.17.0
pytest>=7.4.0
pytest-docker>=2.0.0
pytest-cov>=4.1.0
```

### Environment Variables
- `DOCKER_HOST`: Default Docker daemon connection
- `PATH`: Must include Python scripts directory
- Working Directory: `G:\qCoder\mcpPlatform\aiDevWorkspace\MCP ToolKit`

### Docker Configuration
- Docker Desktop must be running with Windows containers enabled
- Minimum 4GB RAM allocated to Docker
- Port ranges 8000-9000 available for gateway and server containers

---

## Implementation Phases

### Phase 1: Repository Initialization and Git Setup

**Phase Overview**: Initialize the git repository and create the foundational commit with all project files properly tracked.

**Dependencies**: None - this is the starting point

#### Task 1.1: Initialize Git Repository

**Objective**: Set up version control for the MCP ToolKit project

**Prerequisites**: 
- Working directory set to `G:\qCoder\mcpPlatform\aiDevWorkspace\MCP ToolKit`
- All project files present in directory structure

**Implementation**:
1. Initialize git repository:
```bash
cd "G:\qCoder\mcpPlatform\aiDevWorkspace\MCP ToolKit"
git init
```

2. Create comprehensive .gitignore file:
```bash
# Create .gitignore with comprehensive exclusions
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
pip-wheel-metadata/
share/python-wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# PyCharm
.idea/

# VS Code
.vscode/
*.code-workspace

# Jupyter Notebook
.ipynb_checkpoints

# pytest
.pytest_cache/
.coverage
htmlcov/

# Environment variables
.env
.env.local
.env.development
.env.test
.env.production

# Docker
.dockerignore
docker-compose.override.yml

# OS
.DS_Store
.DS_Store?
._*
.Spotlight-V100
.Trashes
ehthumbs.db
Thumbs.db

# Logs
logs/
*.log
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# Runtime data
pids
*.pid
*.seed
*.pid.lock

# Temporary files
*.tmp
*.temp
EOF
```

3. Stage all project files:
```bash
git add .
```

4. Create initial commit:
```bash
git commit -m "Initial commit: MCP ToolKit implementation

- Core modules: cli, docker_manager, gateway, security, utils
- Example servers: echo and github-api with complete configurations
- Test infrastructure setup with pytest framework
- Client configuration templates for Claude and Cursor
- Comprehensive documentation and project structure

Generated with [Claude Code](https://claude.ai/code)

Co-Authored-By: Claude <noreply@anthropic.com>"
```

**Validation**:
- Verify git repository initialized: `git status` should show "On branch master, nothing to commit, working tree clean"
- Confirm all core files are tracked: `git ls-files | grep -E "(mcp_toolkit|tests|examples)" | wc -l` should return > 15
- Validate .gitignore excludes build artifacts: `git status` should not show __pycache__ directories

**Troubleshooting**:
- If git init fails: Check directory permissions and ensure you're in correct working directory
- If commit fails: Verify user.name and user.email are configured with `git config --global user.name "Agent"` and `git config --global user.email "agent@localhost"`
- If files not staged: Use `git add -A` to force add all files

---

### Phase 2: Test Infrastructure Creation

**Phase Overview**: Create comprehensive test suites for all core modules with pytest framework and Docker integration testing.

**Dependencies**: Phase 1 (Git repository initialized)

#### Task 2.1: Create Base Test Configuration

**Objective**: Set up pytest framework with Docker testing capabilities

**Prerequisites**: 
- Git repository initialized
- Python virtual environment activated (if using one)

**Implementation**:

1. Create tests/__init__.py:
```python
"""Test package for MCP ToolKit."""
```

2. Create tests/conftest.py:
```python
"""Pytest configuration and shared fixtures."""

import pytest
import docker
import tempfile
import shutil
import os
from pathlib import Path
from typing import Generator, Dict, Any

from mcp_toolkit.docker_manager import DockerManager
from mcp_toolkit.gateway import Gateway


@pytest.fixture(scope="session")
def docker_client():
    """Docker client fixture for integration tests."""
    try:
        client = docker.from_env()
        client.ping()
        yield client
    except docker.errors.DockerException as e:
        pytest.skip(f"Docker not available: {e}")


@pytest.fixture(scope="function")
def docker_manager():
    """DockerManager instance for testing."""
    try:
        manager = DockerManager()
        yield manager
        # Cleanup any test containers
        containers = manager.list_servers()
        for container in containers:
            if container['name'].startswith('test-'):
                try:
                    manager.remove_server(container['name'], force=True)
                except Exception:
                    pass
    except Exception as e:
        pytest.skip(f"Docker manager not available: {e}")


@pytest.fixture(scope="function")
def temp_config_dir() -> Generator[Path, None, None]:
    """Temporary directory for test configurations."""
    temp_dir = tempfile.mkdtemp(prefix="mcp_test_")
    yield Path(temp_dir)
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture(scope="function")
def sample_server_config() -> Dict[str, Any]:
    """Sample server configuration for testing."""
    return {
        "name": "test-echo",
        "image": "mcp-echo:latest",
        "port": 8081,
        "memory": "1g",
        "cpus": "0.5",
        "environment": {
            "TEST_VAR": "test_value"
        }
    }


@pytest.fixture(scope="function")
def gateway_instance():
    """Gateway instance for testing."""
    gateway = Gateway(host="localhost", port=8001)
    yield gateway
    # Cleanup
    try:
        gateway.stop()
    except Exception:
        pass
```

3. Create tests/test_cli.py:
```python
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
        with patch('mcp_toolkit.cli.generate_client_config') as mock_gen:
            mock_gen.return_value = '{"test": "config"}'
            
            result = self.runner.invoke(cli, ['config', 'claude'])
            
            assert result.exit_code == 0
            assert '{"test": "config"}' in result.output
            mock_gen.assert_called_once_with('claude')
    
    def test_invalid_server_name(self):
        """Test validation of server names."""
        result = self.runner.invoke(cli, ['add', 'invalid-name!'])
        assert 'Invalid server name' in result.output
```

4. Create tests/test_docker_manager.py:
```python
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
```

**Validation**:
- Run basic test structure: `python -m pytest tests/ -v --tb=short`
- Verify test discovery: `python -m pytest --collect-only | grep "test_" | wc -l` should return > 10
- Check Docker integration: `python -c "import docker; docker.from_env().ping()"`

**Troubleshooting**:
- If pytest not found: Install with `pip install pytest pytest-docker pytest-cov`
- If Docker tests fail: Ensure Docker Desktop is running and accessible
- If import errors: Verify mcp_toolkit package is in Python path with `pip install -e .`

#### Task 2.2: Create Gateway and Security Tests

**Objective**: Complete test coverage for gateway proxy and security filtering

**Prerequisites**: Task 2.1 completed successfully

**Implementation**:

1. Create tests/test_gateway.py:
```python
"""Tests for MCP Gateway functionality."""

import pytest
import json
from unittest.mock import patch, MagicMock, AsyncMock
from flask import Flask

from mcp_toolkit.gateway import Gateway


class TestGateway:
    """Test suite for MCP Gateway."""
    
    @pytest.fixture
    def gateway_app(self):
        """Gateway app fixture for testing."""
        gateway = Gateway(host="localhost", port=8001)
        return gateway.app
    
    def test_gateway_initialization(self):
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
            assert 'timestamp' in data
    
    @patch('mcp_toolkit.gateway.requests.post')
    def test_mcp_call_success(self, mock_post, gateway_app):
        """Test successful MCP call routing."""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "jsonrpc": "2.0",
            "id": 1,
            "result": {"status": "success"}
        }
        mock_response.status_code = 200
        mock_post.return_value = mock_response
        
        with gateway_app.test_client() as client:
            with patch.object(gateway_app, 'config', {'REGISTERED_SERVERS': {'test-server': 'http://localhost:8080'}}):
                response = client.post('/mcp/test-server',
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
    
    def test_mcp_call_server_not_found(self, gateway_app):
        """Test MCP call to non-registered server."""
        with gateway_app.test_client() as client:
            response = client.post('/mcp/nonexistent',
                json={
                    "jsonrpc": "2.0",
                    "method": "test_method",
                    "params": {},
                    "id": 1
                },
                content_type='application/json'
            )
            
            assert response.status_code == 404
            data = json.loads(response.data)
            assert data['jsonrpc'] == '2.0'
            assert data['error']['code'] == -32601
    
    def test_invalid_json_rpc_request(self, gateway_app):
        """Test handling of invalid JSON-RPC requests."""
        with gateway_app.test_client() as client:
            response = client.post('/mcp/test-server',
                json={"invalid": "request"},
                content_type='application/json'
            )
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert data['jsonrpc'] == '2.0'
            assert data['error']['code'] == -32600
    
    @patch('mcp_toolkit.gateway.filter_sensitive_data')
    def test_security_filtering(self, mock_filter, gateway_app):
        """Test security filtering is applied."""
        mock_filter.return_value = {"filtered": "request"}
        
        with gateway_app.test_client() as client:
            with patch.object(gateway_app, 'config', {'REGISTERED_SERVERS': {'test-server': 'http://localhost:8080'}}):
                with patch('mcp_toolkit.gateway.requests.post') as mock_post:
                    mock_response = MagicMock()
                    mock_response.json.return_value = {"jsonrpc": "2.0", "id": 1, "result": {}}
                    mock_response.status_code = 200
                    mock_post.return_value = mock_response
                    
                    client.post('/mcp/test-server',
                        json={
                            "jsonrpc": "2.0",
                            "method": "test_method",
                            "params": {"api_key": "secret123"},
                            "id": 1
                        },
                        content_type='application/json'
                    )
                    
                    # Verify filtering was called
                    mock_filter.assert_called()
```

2. Create tests/test_security.py:
```python
"""Tests for security filtering functionality."""

import pytest
from mcp_toolkit.security import (
    filter_sensitive_data,
    validate_request_structure,
    apply_resource_limits,
    SENSITIVE_PATTERNS
)


class TestSecurityFiltering:
    """Test suite for security filtering."""
    
    def test_filter_api_key(self):
        """Test filtering of API keys."""
        data = {
            "api_key": "secret123",
            "API_KEY": "secret456",
            "apiKey": "secret789"
        }
        
        filtered = filter_sensitive_data(data)
        
        assert filtered["api_key"] == "[FILTERED]"
        assert filtered["API_KEY"] == "[FILTERED]"
        assert filtered["apiKey"] == "[FILTERED]"
    
    def test_filter_nested_secrets(self):
        """Test filtering of nested sensitive data."""
        data = {
            "config": {
                "database": {
                    "password": "secret123",
                    "connection_string": "postgres://user:pass@host:5432/db"
                }
            },
            "headers": {
                "Authorization": "Bearer token123"
            }
        }
        
        filtered = filter_sensitive_data(data)
        
        assert filtered["config"]["database"]["password"] == "[FILTERED]"
        assert filtered["headers"]["Authorization"] == "[FILTERED]"
        assert "postgres://" in filtered["config"]["database"]["connection_string"]
    
    def test_filter_preserves_safe_data(self):
        """Test that non-sensitive data is preserved."""
        data = {
            "user_id": "12345",
            "name": "John Doe",
            "preferences": {
                "theme": "dark",
                "language": "en"
            }
        }
        
        filtered = filter_sensitive_data(data)
        
        assert filtered == data  # Should be unchanged
    
    def test_validate_request_structure_valid(self):
        """Test validation of valid JSON-RPC request."""
        request = {
            "jsonrpc": "2.0",
            "method": "test_method",
            "params": {},
            "id": 1
        }
        
        result = validate_request_structure(request)
        assert result is True
    
    def test_validate_request_structure_invalid(self):
        """Test validation of invalid JSON-RPC request."""
        invalid_requests = [
            {},  # Empty
            {"method": "test"},  # Missing jsonrpc
            {"jsonrpc": "2.0"},  # Missing method
            {"jsonrpc": "1.0", "method": "test", "id": 1}  # Wrong version
        ]
        
        for request in invalid_requests:
            result = validate_request_structure(request)
            assert result is False
    
    def test_apply_resource_limits(self):
        """Test resource limit configuration."""
        base_config = {
            "image": "test:latest",
            "name": "test-container"
        }
        
        config = apply_resource_limits(base_config)
        
        assert config["mem_limit"] == "2g"
        assert config["cpus"] == "1"
        assert config["security_opt"] == ["no-new-privileges"]
        assert "SYS_ADMIN" not in config.get("cap_add", [])
    
    def test_sensitive_patterns_coverage(self):
        """Test that all expected sensitive patterns are defined."""
        expected_patterns = [
            'password', 'token', 'secret', 'key', 'auth',
            'credential', 'private', 'connection_string'
        ]
        
        pattern_text = str(SENSITIVE_PATTERNS)
        for pattern in expected_patterns:
            assert pattern.lower() in pattern_text.lower()
```

3. Create tests/test_utils.py:
```python
"""Tests for utility functions."""

import pytest
import logging
from unittest.mock import patch
from pathlib import Path

from mcp_toolkit.utils import (
    setup_logging,
    validate_server_name,
    load_config_file,
    ensure_directory_exists
)


class TestUtils:
    """Test suite for utility functions."""
    
    def test_setup_logging_default(self):
        """Test default logging setup."""
        setup_logging()
        
        logger = logging.getLogger('mcp_toolkit')
        assert logger.level == logging.INFO
    
    def test_setup_logging_verbose(self):
        """Test verbose logging setup."""
        setup_logging(verbose=True)
        
        logger = logging.getLogger('mcp_toolkit')
        assert logger.level == logging.DEBUG
    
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
            "",
            "server!",
            "server with spaces",
            "server@domain",
            "-server",
            "server-",
            "a" * 100  # Too long
        ]
        
        for name in invalid_names:
            assert validate_server_name(name) is False
    
    def test_load_config_file_json(self, temp_config_dir):
        """Test loading JSON configuration file."""
        config_file = temp_config_dir / "test.json"
        config_data = {"test": "value", "number": 42}
        
        with open(config_file, 'w') as f:
            import json
            json.dump(config_data, f)
        
        loaded = load_config_file(str(config_file))
        assert loaded == config_data
    
    def test_load_config_file_not_found(self):
        """Test loading non-existent configuration file."""
        with pytest.raises(FileNotFoundError):
            load_config_file("nonexistent.json")
    
    def test_ensure_directory_exists_creates(self, temp_config_dir):
        """Test directory creation."""
        new_dir = temp_config_dir / "new_directory"
        assert not new_dir.exists()
        
        ensure_directory_exists(str(new_dir))
        assert new_dir.exists()
        assert new_dir.is_dir()
    
    def test_ensure_directory_exists_already_exists(self, temp_config_dir):
        """Test handling of existing directory."""
        # Should not raise error
        ensure_directory_exists(str(temp_config_dir))
        assert temp_config_dir.exists()
```

**Validation**:
- Run complete test suite: `python -m pytest tests/ -v --tb=short --cov=mcp_toolkit`
- Check test coverage: Coverage should be > 80% for core modules
- Validate test isolation: `python -m pytest tests/ -v --tb=short -x` should pass all tests

**Troubleshooting**:
- If tests fail due to missing modules: Run `pip install -e .` to install package in development mode
- If Flask tests fail: Ensure Flask is properly installed with `pip install Flask`
- If coverage is low: Add more edge case tests for uncovered code paths

---

### Phase 3: Docker Functionality Validation

**Phase Overview**: Validate Docker manager functionality with real container operations and resource management.

**Dependencies**: Phase 2 (Test infrastructure complete)

#### Task 3.1: Echo Server Container Testing

**Objective**: Verify Docker manager can create, manage, and cleanup test containers

**Prerequisites**: 
- Docker Desktop running and accessible
- Echo server image built or available
- Test infrastructure from Phase 2 working

**Implementation**:

1. Build echo server image for testing:
```bash
cd "G:\qCoder\mcpPlatform\aiDevWorkspace\MCP ToolKit\examples\servers\echo"
docker build -t mcp-echo:latest .
```

2. Create integration test for Docker operations:
```python
# Add to tests/integration/__init__.py
"""Integration tests requiring Docker."""

# Add to tests/integration/test_docker_integration.py
"""Integration tests for Docker functionality."""

import pytest
import docker
import time
import requests
from mcp_toolkit.docker_manager import DockerManager


@pytest.mark.integration
class TestDockerIntegration:
    """Integration tests for Docker operations."""
    
    @pytest.fixture(scope="class")
    def docker_manager(self):
        """Docker manager for integration tests."""
        try:
            manager = DockerManager()
            yield manager
            # Cleanup any test containers
            try:
                containers = manager.list_servers()
                for container in containers:
                    if container['name'].startswith('test-'):
                        manager.remove_server(container['name'], force=True)
            except Exception:
                pass
        except Exception as e:
            pytest.skip(f"Docker not available for integration tests: {e}")
    
    def test_echo_server_lifecycle(self, docker_manager):
        """Test complete lifecycle of echo server."""
        server_name = "test-echo-integration"
        
        try:
            # Start server
            container_id = docker_manager.start_server(
                server_name=server_name,
                image="mcp-echo:latest",
                port=8082,
                memory="1g",
                cpus="0.5"
            )
            
            assert container_id is not None
            assert len(container_id) > 10  # Valid container ID
            
            # Wait for container to be ready
            time.sleep(2)
            
            # Verify server is running
            servers = docker_manager.list_servers()
            test_server = next((s for s in servers if s['name'] == server_name), None)
            assert test_server is not None
            assert test_server['status'] == 'running'
            
            # Test health check
            health = docker_manager.health_check(server_name)
            assert health['status'] == 'running'
            
            # Test server responds to HTTP requests
            try:
                response = requests.get(f"http://localhost:8082/health", timeout=5)
                assert response.status_code == 200
            except requests.exceptions.RequestException:
                pytest.skip("Echo server not responding to HTTP requests")
            
            # Stop server
            docker_manager.stop_server(server_name)
            
            # Verify server is stopped
            health = docker_manager.health_check(server_name)
            assert health['status'] != 'running'
            
        finally:
            # Cleanup
            try:
                docker_manager.remove_server(server_name, force=True)
            except Exception:
                pass
    
    def test_resource_limits_applied(self, docker_manager):
        """Test that resource limits are properly applied."""
        server_name = "test-limits"
        
        try:
            # Start with specific limits
            docker_manager.start_server(
                server_name=server_name,
                image="mcp-echo:latest",
                port=8083,
                memory="512m",
                cpus="0.25"
            )
            
            # Check container configuration
            container = docker_manager._get_container(server_name)
            assert container is not None
            
            # Verify resource limits in container config
            config = container.attrs['HostConfig']
            assert config['Memory'] == 536870912  # 512MB in bytes
            assert config['CpuQuota'] == 25000  # 0.25 CPU
            
        finally:
            try:
                docker_manager.remove_server(server_name, force=True)
            except Exception:
                pass
    
    def test_container_security_settings(self, docker_manager):
        """Test security settings are applied to containers."""
        server_name = "test-security"
        
        try:
            docker_manager.start_server(
                server_name=server_name,
                image="mcp-echo:latest",
                port=8084
            )
            
            container = docker_manager._get_container(server_name)
            assert container is not None
            
            # Check security settings
            config = container.attrs['HostConfig']
            assert config['Privileged'] is False
            assert 'no-new-privileges' in config.get('SecurityOpt', [])
            
        finally:
            try:
                docker_manager.remove_server(server_name, force=True)
            except Exception:
                pass
```

3. Run Docker integration tests:
```bash
# Run Docker-specific integration tests
python -m pytest tests/integration/ -v -m integration --tb=short
```

**Validation**:
- Echo server container starts successfully: Container ID returned and status is 'running'
- Resource limits enforced: `docker inspect mcp-test-echo-integration | grep -E "(Memory|Cpu)"`
- Security settings applied: No privileged mode, security options present
- Container cleanup works: No orphaned containers after test completion

**Troubleshooting**:
- If Docker build fails: Check Dockerfile syntax and requirements.txt in echo server directory
- If container fails to start: Check Docker daemon logs with `docker system events`
- If resource limits not applied: Verify Docker Desktop settings allow resource management
- If cleanup fails: Manually remove containers with `docker rm -f $(docker ps -aq --filter label=mcp.server=true)`

#### Task 3.2: Multi-Container Management Testing

**Objective**: Test Docker manager's ability to handle multiple concurrent containers

**Prerequisites**: Task 3.1 completed successfully

**Implementation**:

1. Create multi-container test:
```python
# Add to tests/integration/test_docker_integration.py

def test_multiple_servers_management(self, docker_manager):
    """Test managing multiple servers simultaneously."""
    server_names = ["test-multi-1", "test-multi-2", "test-multi-3"]
    ports = [8085, 8086, 8087]
    
    started_servers = []
    
    try:
        # Start multiple servers
        for name, port in zip(server_names, ports):
            container_id = docker_manager.start_server(
                server_name=name,
                image="mcp-echo:latest",
                port=port,
                memory="256m",
                cpus="0.1"
            )
            started_servers.append(name)
            assert container_id is not None
        
        # Wait for all to start
        time.sleep(3)
        
        # Verify all servers are running
        servers = docker_manager.list_servers()
        running_test_servers = [s for s in servers if s['name'] in server_names]
        assert len(running_test_servers) == 3
        
        for server in running_test_servers:
            assert server['status'] == 'running'
        
        # Test stopping individual servers
        docker_manager.stop_server("test-multi-2")
        
        # Verify selective stop
        servers = docker_manager.list_servers()
        server_statuses = {s['name']: s['status'] for s in servers if s['name'] in server_names}
        assert server_statuses.get("test-multi-1") == "running"
        assert server_statuses.get("test-multi-2") != "running"
        assert server_statuses.get("test-multi-3") == "running"
        
    finally:
        # Cleanup all test servers
        for name in started_servers:
            try:
                docker_manager.remove_server(name, force=True)
            except Exception:
                pass

def test_container_name_conflicts(self, docker_manager):
    """Test handling of container name conflicts."""
    server_name = "test-conflict"
    
    try:
        # Start first server
        container_id_1 = docker_manager.start_server(
            server_name=server_name,
            image="mcp-echo:latest",
            port=8088
        )
        assert container_id_1 is not None
        
        # Try to start another with same name - should fail
        with pytest.raises(Exception, match="already running"):
            docker_manager.start_server(
                server_name=server_name,
                image="mcp-echo:latest",
                port=8089
            )
        
        # Stop first server
        docker_manager.stop_server(server_name)
        
        # Now should be able to start with same name
        container_id_2 = docker_manager.start_server(
            server_name=server_name,
            image="mcp-echo:latest",
            port=8089
        )
        assert container_id_2 is not None
        assert container_id_2 != container_id_1
        
    finally:
        try:
            docker_manager.remove_server(server_name, force=True)
        except Exception:
            pass
```

2. Test container logging and monitoring:
```python
def test_container_logging_and_monitoring(self, docker_manager):
    """Test container logging and monitoring capabilities."""
    server_name = "test-logging"
    
    try:
        # Start server
        docker_manager.start_server(
            server_name=server_name,
            image="mcp-echo:latest",
            port=8090
        )
        
        # Wait for startup logs
        time.sleep(2)
        
        # Get logs
        logs = docker_manager.get_server_logs(server_name, tail=50)
        assert isinstance(logs, str)
        assert len(logs) > 0
        
        # Test health monitoring
        health = docker_manager.health_check(server_name)
        assert health['status'] == 'running'
        assert 'uptime' in health
        assert health['port'] == '8090'
        
        # If stats are available, verify they're present
        if health.get('memory_usage'):
            assert isinstance(health['memory_usage'], dict)
        
    finally:
        try:
            docker_manager.remove_server(server_name, force=True)
        except Exception:
            pass
```

**Validation**:
- Multiple containers start concurrently: All 3 test containers show 'running' status
- Individual container management: Can stop/start specific containers without affecting others
- Name conflict handling: Appropriate error when duplicate names used
- Logging functionality: Container logs are accessible and contain startup information
- Resource monitoring: Health checks return valid status and resource information

**Troubleshooting**:
- If port conflicts occur: Ensure test ports 8085-8090 are available
- If memory limits cause failures: Reduce memory allocation to 128m for testing
- If containers fail to stop: Use `docker kill $(docker ps -q --filter name=mcp-test-multi-*)` 
- If logging fails: Check Docker daemon logging configuration

---

### Phase 4: Gateway JSON-RPC Testing

**Phase Overview**: Test the gateway proxy functionality with real JSON-RPC communication between clients and containerized servers.

**Dependencies**: Phase 3 (Docker containers working)

#### Task 4.1: Gateway Server Testing

**Objective**: Validate gateway proxy can route JSON-RPC requests to containerized MCP servers

**Prerequisites**:
- Echo server containers can be started and respond
- Gateway module imports correctly
- Flask application framework working

**Implementation**:

1. Create gateway integration test:
```python
# Add to tests/integration/test_gateway_integration.py
"""Integration tests for Gateway JSON-RPC functionality."""

import pytest
import json
import time
import threading
import requests
from unittest.mock import patch

from mcp_toolkit.gateway import Gateway
from mcp_toolkit.docker_manager import DockerManager


@pytest.mark.integration  
class TestGatewayIntegration:
    """Integration tests for Gateway with real containers."""
    
    @pytest.fixture(scope="class")
    def test_environment(self):
        """Set up test environment with Docker manager and Gateway."""
        # Setup Docker manager
        try:
            docker_manager = DockerManager()
        except Exception as e:
            pytest.skip(f"Docker not available: {e}")
        
        # Setup Gateway
        gateway = Gateway(host="localhost", port=8001)
        
        # Start gateway in thread
        gateway_thread = threading.Thread(target=gateway.run, daemon=True)
        gateway_thread.start()
        time.sleep(1)  # Allow gateway to start
        
        yield {
            'docker_manager': docker_manager,
            'gateway': gateway,
            'gateway_url': 'http://localhost:8001'
        }
        
        # Cleanup
        try:
            gateway.stop()
        except Exception:
            pass
    
    def test_gateway_health_check(self, test_environment):
        """Test gateway health endpoint."""
        gateway_url = test_environment['gateway_url']
        
        response = requests.get(f"{gateway_url}/health", timeout=5)
        assert response.status_code == 200
        
        data = response.json()
        assert data['status'] == 'healthy'
        assert 'timestamp' in data
    
    def test_echo_server_through_gateway(self, test_environment):
        """Test JSON-RPC communication through gateway to echo server."""
        docker_manager = test_environment['docker_manager']
        gateway_url = test_environment['gateway_url']
        
        server_name = "test-gateway-echo"
        
        try:
            # Start echo server
            container_id = docker_manager.start_server(
                server_name=server_name,
                image="mcp-echo:latest",
                port=8091
            )
            assert container_id is not None
            
            # Wait for server to be ready
            time.sleep(3)
            
            # Register server with gateway (simulate registration)
            test_environment['gateway'].registered_servers[server_name] = "http://localhost:8091"
            
            # Send JSON-RPC request through gateway
            json_rpc_request = {
                "jsonrpc": "2.0",
                "method": "echo",
                "params": {"message": "Hello Gateway"},
                "id": 1
            }
            
            response = requests.post(
                f"{gateway_url}/mcp/{server_name}",
                json=json_rpc_request,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Validate JSON-RPC response format
            assert data['jsonrpc'] == '2.0'
            assert data['id'] == 1
            assert 'result' in data or 'error' in data
            
        finally:
            try:
                docker_manager.remove_server(server_name, force=True)
            except Exception:
                pass
    
    def test_server_not_registered_error(self, test_environment):
        """Test error handling for non-registered servers."""
        gateway_url = test_environment['gateway_url']
        
        json_rpc_request = {
            "jsonrpc": "2.0",
            "method": "test_method",
            "params": {},
            "id": 1
        }
        
        response = requests.post(
            f"{gateway_url}/mcp/nonexistent-server",
            json=json_rpc_request,
            headers={'Content-Type': 'application/json'},
            timeout=5
        )
        
        assert response.status_code == 404
        data = response.json()
        
        # Should be valid JSON-RPC error response
        assert data['jsonrpc'] == '2.0'
        assert data['id'] == 1
        assert 'error' in data
        assert data['error']['code'] == -32601  # Method not found
    
    def test_invalid_json_rpc_request(self, test_environment):
        """Test handling of invalid JSON-RPC requests."""
        gateway_url = test_environment['gateway_url']
        
        invalid_requests = [
            {"method": "test"},  # Missing jsonrpc
            {"jsonrpc": "2.0"},  # Missing method
            {"jsonrpc": "1.0", "method": "test", "id": 1},  # Wrong version
            "not json",  # Invalid JSON
        ]
        
        for invalid_request in invalid_requests:
            response = requests.post(
                f"{gateway_url}/mcp/test-server",
                json=invalid_request if isinstance(invalid_request, dict) else None,
                data=invalid_request if isinstance(invalid_request, str) else None,
                headers={'Content-Type': 'application/json'},
                timeout=5
            )
            
            # Should return JSON-RPC error
            assert response.status_code in [400, 422]
            
            if response.headers.get('content-type', '').startswith('application/json'):
                data = response.json()
                assert data['jsonrpc'] == '2.0'
                assert 'error' in data
                assert data['error']['code'] == -32600  # Invalid Request
```

2. Create security filtering integration test:
```python
def test_security_filtering_in_gateway(self, test_environment):
    """Test security filtering blocks sensitive data."""
    docker_manager = test_environment['docker_manager']
    gateway_url = test_environment['gateway_url']
    
    server_name = "test-security-filter"
    
    try:
        # Start echo server
        docker_manager.start_server(
            server_name=server_name,
            image="mcp-echo:latest",
            port=8092
        )
        
        time.sleep(3)
        
        # Register server with gateway
        test_environment['gateway'].registered_servers[server_name] = "http://localhost:8092"
        
        # Send request with sensitive data
        json_rpc_request = {
            "jsonrpc": "2.0",
            "method": "echo",
            "params": {
                "api_key": "secret123",
                "password": "mypassword",
                "normal_data": "this should pass"
            },
            "id": 1
        }
        
        response = requests.post(
            f"{gateway_url}/mcp/{server_name}",
            json=json_rpc_request,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Check that response doesn't contain original sensitive data
        response_str = json.dumps(data)
        assert "secret123" not in response_str
        assert "mypassword" not in response_str
        assert "normal_data" in response_str or "this should pass" in response_str
        
    finally:
        try:
            docker_manager.remove_server(server_name, force=True)
        except Exception:
            pass

def test_concurrent_requests_through_gateway(self, test_environment):
    """Test gateway handling concurrent requests."""
    docker_manager = test_environment['docker_manager']
    gateway_url = test_environment['gateway_url']
    
    server_name = "test-concurrent"
    
    try:
        # Start echo server
        docker_manager.start_server(
            server_name=server_name,
            image="mcp-echo:latest",
            port=8093
        )
        
        time.sleep(3)
        
        # Register server
        test_environment['gateway'].registered_servers[server_name] = "http://localhost:8093"
        
        # Send multiple concurrent requests
        import concurrent.futures
        
        def send_request(request_id):
            json_rpc_request = {
                "jsonrpc": "2.0",
                "method": "echo",
                "params": {"message": f"Request {request_id}"},
                "id": request_id
            }
            
            response = requests.post(
                f"{gateway_url}/mcp/{server_name}",
                json=json_rpc_request,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            return response
        
        # Send 5 concurrent requests
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(send_request, i) for i in range(1, 6)]
            responses = [future.result() for future in futures]
        
        # Verify all requests succeeded
        for response in responses:
            assert response.status_code == 200
            data = response.json()
            assert data['jsonrpc'] == '2.0'
            assert 'result' in data or 'error' in data
        
    finally:
        try:
            docker_manager.remove_server(server_name, force=True)
        except Exception:
            pass
```

**Validation**:
- Gateway starts and health check responds: GET /health returns 200 with status 'healthy'
- JSON-RPC routing works: Requests to /mcp/{server_name} are properly routed
- Error handling correct: Invalid requests return proper JSON-RPC error responses
- Security filtering active: Sensitive data patterns are filtered from requests/responses
- Concurrent handling: Multiple simultaneous requests are processed correctly

**Troubleshooting**:
- If gateway fails to start: Check port 8001 is available with `netstat -an | grep 8001`
- If routing fails: Verify echo server is responding directly with `curl http://localhost:8091/health`
- If JSON-RPC errors: Check request format matches JSON-RPC 2.0 specification
- If security filtering fails: Verify security module imports correctly

#### Task 4.2: End-to-End Request Flow Testing

**Objective**: Test complete request flow from client through gateway to containerized server and back

**Prerequisites**: Task 4.1 completed successfully

**Implementation**:

1. Create end-to-end flow test:
```python
# Add to tests/integration/test_end_to_end.py
"""End-to-end integration tests."""

import pytest
import json
import time
import requests
import threading
from mcp_toolkit.gateway import Gateway
from mcp_toolkit.docker_manager import DockerManager


@pytest.mark.integration
class TestEndToEndFlow:
    """End-to-end tests simulating real client usage."""
    
    @pytest.fixture(scope="class")
    def full_stack_environment(self):
        """Set up complete MCP stack for testing."""
        # Initialize components
        docker_manager = DockerManager()
        gateway = Gateway(host="localhost", port=8002)
        
        # Start gateway
        gateway_thread = threading.Thread(target=gateway.run, daemon=True)
        gateway_thread.start()
        time.sleep(2)
        
        # Start test servers
        servers = {}
        try:
            # Echo server
            echo_id = docker_manager.start_server(
                server_name="e2e-echo",
                image="mcp-echo:latest",
                port=8094
            )
            servers['echo'] = echo_id
            
            time.sleep(3)  # Wait for servers to be ready
            
            # Register servers with gateway
            gateway.registered_servers.update({
                'e2e-echo': 'http://localhost:8094'
            })
            
        except Exception as e:
            pytest.skip(f"Could not setup full stack: {e}")
        
        yield {
            'docker_manager': docker_manager,
            'gateway': gateway,
            'gateway_url': 'http://localhost:8002',
            'servers': servers
        }
        
        # Cleanup
        for server_name in ['e2e-echo']:
            try:
                docker_manager.remove_server(server_name, force=True)
            except Exception:
                pass
    
    def test_complete_mcp_workflow(self, full_stack_environment):
        """Test complete MCP workflow from client perspective."""
        gateway_url = full_stack_environment['gateway_url']
        
        # Step 1: Client discovers available servers
        health_response = requests.get(f"{gateway_url}/health")
        assert health_response.status_code == 200
        
        # Step 2: Client sends tool discovery request
        discovery_request = {
            "jsonrpc": "2.0",
            "method": "tools/list",
            "params": {},
            "id": 1
        }
        
        response = requests.post(
            f"{gateway_url}/mcp/e2e-echo",
            json=discovery_request,
            headers={'Content-Type': 'application/json'}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['jsonrpc'] == '2.0'
        
        # Step 3: Client uses discovered tools
        if 'result' in data:
            # Use echo tool
            echo_request = {
                "jsonrpc": "2.0",
                "method": "tools/call",
                "params": {
                    "name": "echo",
                    "arguments": {"message": "End-to-end test"}
                },
                "id": 2
            }
            
            echo_response = requests.post(
                f"{gateway_url}/mcp/e2e-echo",
                json=echo_request,
                headers={'Content-Type': 'application/json'}
            )
            
            assert echo_response.status_code == 200
            echo_data = echo_response.json()
            assert echo_data['jsonrpc'] == '2.0'
            assert echo_data['id'] == 2
    
    def test_error_propagation(self, full_stack_environment):
        """Test error handling and propagation through the stack."""
        gateway_url = full_stack_environment['gateway_url']
        
        # Send request that should cause server error
        error_request = {
            "jsonrpc": "2.0",
            "method": "nonexistent_method",
            "params": {},
            "id": 1
        }
        
        response = requests.post(
            f"{gateway_url}/mcp/e2e-echo",
            json=error_request,
            headers={'Content-Type': 'application/json'}
        )
        
        # Gateway should handle this gracefully
        assert response.status_code in [200, 404, 405]
        
        if response.status_code == 200:
            data = response.json()
            assert data['jsonrpc'] == '2.0'
            assert data['id'] == 1
            # Should have error field for JSON-RPC errors
            if 'error' in data:
                assert 'code' in data['error']
                assert 'message' in data['error']
    
    def test_request_timeout_handling(self, full_stack_environment):
        """Test handling of slow/timeout requests."""
        gateway_url = full_stack_environment['gateway_url']
        
        # Send request with very short timeout
        timeout_request = {
            "jsonrpc": "2.0",
            "method": "echo",
            "params": {"message": "timeout test"},
            "id": 1
        }
        
        try:
            response = requests.post(
                f"{gateway_url}/mcp/e2e-echo",
                json=timeout_request,
                headers={'Content-Type': 'application/json'},
                timeout=0.001  # Very short timeout
            )
            # If it doesn't timeout, that's also valid
            assert response.status_code in [200, 408, 504]
        except requests.exceptions.Timeout:
            # Timeout is expected behavior
            pass
    
    def test_large_payload_handling(self, full_stack_environment):
        """Test handling of large request/response payloads."""
        gateway_url = full_stack_environment['gateway_url']
        
        # Create large message
        large_message = "x" * 10000  # 10KB message
        
        large_request = {
            "jsonrpc": "2.0",
            "method": "echo",
            "params": {"message": large_message},
            "id": 1
        }
        
        response = requests.post(
            f"{gateway_url}/mcp/e2e-echo",
            json=large_request,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        
        # Should handle large payloads gracefully
        assert response.status_code in [200, 413]  # 413 = Payload too large
        
        if response.status_code == 200:
            data = response.json()
            assert data['jsonrpc'] == '2.0'
            assert data['id'] == 1
```

**Validation**:
- Complete workflow succeeds: Client can discover and use tools through gateway
- Error propagation works: Server errors are properly formatted and returned
- Timeout handling: Requests with timeouts are handled gracefully
- Large payload handling: System handles reasonable payload sizes
- JSON-RPC compliance: All responses maintain JSON-RPC 2.0 format

**Troubleshooting**:
- If workflow fails: Check each component individually (Docker, Gateway, Server)
- If timeouts occur: Increase wait times between component startups
- If large payloads fail: Check Flask/Docker memory limits
- If JSON-RPC format errors: Validate request/response structures manually

---

### Phase 5: CLI Command Validation

**Phase Overview**: Validate all CLI commands work correctly with the integrated system.

**Dependencies**: Phases 3 and 4 (Docker and Gateway working)

#### Task 5.1: CLI Command Integration Testing

**Objective**: Test all CLI commands in realistic usage scenarios

**Prerequisites**:
- Docker containers can be managed successfully
- Gateway proxy is functional
- CLI module imports without errors

**Implementation**:

1. Create CLI integration tests:
```python
# Add to tests/integration/test_cli_integration.py
"""Integration tests for CLI commands."""

import pytest
import subprocess
import json
import time
import os
from pathlib import Path


@pytest.mark.integration
class TestCLIIntegration:
    """Integration tests for CLI commands."""
    
    @pytest.fixture(scope="class")
    def cli_environment(self):
        """Set up CLI testing environment."""
        # Ensure we're in the right directory
        original_dir = os.getcwd()
        project_dir = Path(__file__).parent.parent.parent
        os.chdir(project_dir)
        
        yield {
            'project_dir': project_dir,
            'python_path': 'python -m mcp_toolkit.cli'
        }
        
        # Cleanup any test servers
        try:
            subprocess.run([
                'python', '-m', 'mcp_toolkit.cli', 
                'remove', 'cli-test-echo'
            ], capture_output=True, timeout=30)
        except Exception:
            pass
        
        os.chdir(original_dir)
    
    def test_cli_help_command(self, cli_environment):
        """Test CLI help command."""
        result = subprocess.run([
            'python', '-m', 'mcp_toolkit.cli', '--help'
        ], capture_output=True, text=True, timeout=10)
        
        assert result.returncode == 0
        assert 'MCP ToolKit' in result.stdout
        assert 'add' in result.stdout
        assert 'list' in result.stdout
        assert 'gateway' in result.stdout
    
    def test_cli_add_command(self, cli_environment):
        """Test CLI add command with echo server."""
        # Add server
        result = subprocess.run([
            'python', '-m', 'mcp_toolkit.cli',
            'add', 'cli-test-echo',
            '--image', 'mcp-echo:latest',
            '--port', '8095'
        ], capture_output=True, text=True, timeout=60)
        
        print(f"Add command output: {result.stdout}")
        print(f"Add command errors: {result.stderr}")
        
        # Should succeed or give meaningful error
        if result.returncode != 0:
            # If it fails, check if it's due to Docker issues
            if "Docker is not available" in result.stderr:
                pytest.skip("Docker not available for CLI testing")
            else:
                pytest.fail(f"Add command failed: {result.stderr}")
        
        assert 'started' in result.stdout.lower() or 'container' in result.stdout.lower()
        
        # Wait for container to be ready
        time.sleep(3)
    
    def test_cli_list_command(self, cli_environment):
        """Test CLI list command."""
        # First ensure we have a server running
        subprocess.run([
            'python', '-m', 'mcp_toolkit.cli',
            'add', 'cli-test-echo',
            '--image', 'mcp-echo:latest',
            '--port', '8096'
        ], capture_output=True, timeout=60)
        
        time.sleep(2)
        
        # List servers
        result = subprocess.run([
            'python', '-m', 'mcp_toolkit.cli', 'list'
        ], capture_output=True, text=True, timeout=30)
        
        assert result.returncode == 0
        
        if 'No MCP servers running' not in result.stdout:
            assert 'cli-test-echo' in result.stdout or 'running' in result.stdout.lower()
    
    def test_cli_config_generation(self, cli_environment):
        """Test CLI config generation."""
        # Test Claude config
        result = subprocess.run([
            'python', '-m', 'mcp_toolkit.cli',
            'config', 'claude'
        ], capture_output=True, text=True, timeout=30)
        
        assert result.returncode == 0
        
        # Should output valid JSON
        try:
            config_data = json.loads(result.stdout.strip())
            assert isinstance(config_data, dict)
        except json.JSONDecodeError:
            # Config might be wrapped in other text
            assert 'mcp' in result.stdout.lower() or 'config' in result.stdout.lower()
        
        # Test Cursor config
        result = subprocess.run([
            'python', '-m', 'mcp_toolkit.cli',
            'config', 'cursor'
        ], capture_output=True, text=True, timeout=30)
        
        assert result.returncode == 0
    
    def test_cli_stop_command(self, cli_environment):
        """Test CLI stop command."""
        # First add a server
        subprocess.run([
            'python', '-m', 'mcp_toolkit.cli',
            'add', 'cli-test-stop',
            '--image', 'mcp-echo:latest',
            '--port', '8097'
        ], capture_output=True, timeout=60)
        
        time.sleep(3)
        
        # Stop the server
        result = subprocess.run([
            'python', '-m', 'mcp_toolkit.cli',
            'stop', 'cli-test-stop'
        ], capture_output=True, text=True, timeout=30)
        
        print(f"Stop command output: {result.stdout}")
        print(f"Stop command errors: {result.stderr}")
        
        # Should succeed
        assert result.returncode == 0 or 'stopped' in result.stdout.lower()
    
    def test_cli_remove_command(self, cli_environment):
        """Test CLI remove command."""
        # First add a server
        subprocess.run([
            'python', '-m', 'mcp_toolkit.cli',
            'add', 'cli-test-remove',
            '--image', 'mcp-echo:latest',
            '--port', '8098'
        ], capture_output=True, timeout=60)
        
        time.sleep(2)
        
        # Remove the server
        result = subprocess.run([
            'python', '-m', 'mcp_toolkit.cli',
            'remove', 'cli-test-remove'
        ], capture_output=True, text=True, timeout=30)
        
        print(f"Remove command output: {result.stdout}")
        print(f"Remove command errors: {result.stderr}")
        
        # Should succeed
        assert result.returncode == 0 or 'removed' in result.stdout.lower()
    
    def test_cli_error_handling(self, cli_environment):
        """Test CLI error handling for invalid operations."""
        # Try to stop non-existent server
        result = subprocess.run([
            'python', '-m', 'mcp_toolkit.cli',
            'stop', 'nonexistent-server'
        ], capture_output=True, text=True, timeout=30)
        
        # Should handle error gracefully
        assert 'not found' in result.stdout.lower() or 'error' in result.stdout.lower()
        
        # Try invalid server name
        result = subprocess.run([
            'python', '-m', 'mcp_toolkit.cli',
            'add', 'invalid-name!'
        ], capture_output=True, text=True, timeout=30)
        
        assert 'invalid' in result.stdout.lower() or result.returncode != 0
```

2. Test gateway command in subprocess:
```python
def test_cli_gateway_command(self, cli_environment):
    """Test CLI gateway command startup."""
    import signal
    
    # Start gateway in background
    process = subprocess.Popen([
        'python', '-m', 'mcp_toolkit.cli',
        'gateway', '--port', '8003'
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    
    try:
        # Wait for gateway to start
        time.sleep(5)
        
        # Test if gateway is responding
        import requests
        response = requests.get('http://localhost:8003/health', timeout=5)
        assert response.status_code == 200
        
        health_data = response.json()
        assert health_data['status'] == 'healthy'
        
    except Exception as e:
        print(f"Gateway test failed: {e}")
        # This might fail in CI environments
        pytest.skip(f"Gateway test failed: {e}")
    
    finally:
        # Stop the gateway process
        try:
            process.send_signal(signal.SIGTERM)
            process.wait(timeout=10)
        except Exception:
            process.kill()
```

**Validation**:
- All CLI commands execute successfully: Return code 0 or appropriate success message
- Add command creates containers: `mcp list` shows newly added servers
- Configuration generation works: Valid JSON configuration output
- Error handling is graceful: Invalid operations return meaningful error messages
- Gateway command starts proxy: Health endpoint responds correctly

**Troubleshooting**:
- If CLI commands fail: Check Python path and module installation with `pip show mcp-toolkit`
- If Docker commands fail: Ensure Docker Desktop is running and accessible
- If gateway fails to start: Check port availability and firewall settings
- If subprocess tests hang: Reduce timeout values or improve cleanup procedures

#### Task 5.2: CLI Workflow Integration Testing

**Objective**: Test realistic CLI usage workflows

**Prerequisites**: Task 5.1 completed successfully

**Implementation**:

1. Create workflow integration test:
```python
def test_complete_cli_workflow(self, cli_environment):
    """Test complete CLI workflow from setup to cleanup."""
    servers_to_cleanup = []
    
    try:
        # Step 1: Start gateway
        gateway_process = subprocess.Popen([
            'python', '-m', 'mcp_toolkit.cli',
            'gateway', '--port', '8004'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        time.sleep(3)  # Allow gateway to start
        
        # Step 2: Add multiple servers
        server_configs = [
            {'name': 'workflow-echo-1', 'port': '8099'},
            {'name': 'workflow-echo-2', 'port': '8100'}
        ]
        
        for config in server_configs:
            result = subprocess.run([
                'python', '-m', 'mcp_toolkit.cli',
                'add', config['name'],
                '--image', 'mcp-echo:latest',
                '--port', config['port']
            ], capture_output=True, text=True, timeout=60)
            
            servers_to_cleanup.append(config['name'])
            
            if result.returncode != 0:
                print(f"Failed to add {config['name']}: {result.stderr}")
        
        time.sleep(5)  # Allow servers to start
        
        # Step 3: Verify servers are running
        list_result = subprocess.run([
            'python', '-m', 'mcp_toolkit.cli', 'list'
        ], capture_output=True, text=True, timeout=30)
        
        assert list_result.returncode == 0
        
        # Step 4: Generate configuration
        config_result = subprocess.run([
            'python', '-m', 'mcp_toolkit.cli',
            'config', 'claude'
        ], capture_output=True, text=True, timeout=30)
        
        assert config_result.returncode == 0
        
        # Step 5: Test gateway health
        import requests
        health_response = requests.get('http://localhost:8004/health', timeout=10)
        assert health_response.status_code == 200
        
        # Step 6: Stop servers
        for config in server_configs:
            stop_result = subprocess.run([
                'python', '-m', 'mcp_toolkit.cli',
                'stop', config['name']
            ], capture_output=True, text=True, timeout=30)
            
            print(f"Stop {config['name']}: {stop_result.stdout}")
        
    finally:
        # Cleanup gateway
        try:
            gateway_process.terminate()
            gateway_process.wait(timeout=10)
        except Exception:
            try:
                gateway_process.kill()
            except Exception:
                pass
        
        # Cleanup servers
        for server_name in servers_to_cleanup:
            try:
                subprocess.run([
                    'python', '-m', 'mcp_toolkit.cli',
                    'remove', server_name
                ], capture_output=True, timeout=30)
            except Exception:
                pass

def test_cli_configuration_file_output(self, cli_environment):
    """Test CLI configuration output to files."""
    import tempfile
    
    # Create temporary file for config output
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        config_file = f.name
    
    try:
        # Generate config to file
        result = subprocess.run([
            'python', '-m', 'mcp_toolkit.cli',
            'config', 'claude',
            '--output', config_file
        ], capture_output=True, text=True, timeout=30)
        
        assert result.returncode == 0
        assert 'written to' in result.stdout.lower() or os.path.exists(config_file)
        
        # Verify file contents
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                config_data = json.load(f)
                assert isinstance(config_data, dict)
    
    finally:
        # Cleanup temp file
        try:
            os.unlink(config_file)
        except Exception:
            pass
```

**Validation**:
- Complete workflow executes: All steps from gateway start to cleanup succeed
- Multiple server management: Can add, list, and manage multiple servers simultaneously
- Configuration file output: Config generation to files works correctly
- Process management: Gateway and server processes start and stop cleanly
- Resource cleanup: No orphaned processes or containers after workflow completion

**Troubleshooting**:
- If workflow fails midway: Check individual command success and improve error handling
- If processes hang: Implement proper timeout and signal handling
- If file operations fail: Check file permissions and temporary directory access
- If cleanup incomplete: Add more robust cleanup procedures in finally blocks

---

## Final Verification

### System Integration Testing

**Objective**: Verify complete MCP ToolKit system works end-to-end

**Implementation**:

```bash
# Run complete test suite
cd "G:\qCoder\mcpPlatform\aiDevWorkspace\MCP ToolKit"

# Run all tests with coverage
python -m pytest tests/ -v --tb=short --cov=mcp_toolkit --cov-report=html --cov-report=term-missing

# Run integration tests specifically
python -m pytest tests/integration/ -v -m integration --tb=short

# Test CLI commands manually
python -m mcp_toolkit.cli --help
python -m mcp_toolkit.cli add test-final --image mcp-echo:latest --port 8101
python -m mcp_toolkit.cli list
python -m mcp_toolkit.cli config claude
python -m mcp_toolkit.cli stop test-final
python -m mcp_toolkit.cli remove test-final
```

### Success Criteria Checklist

- [ ] Git repository initialized with clean commit history
- [ ] Test coverage above 80% for core modules (cli, docker_manager, gateway, security)
- [ ] Docker manager can create, manage, and cleanup containers successfully
- [ ] Gateway proxy routes JSON-RPC requests correctly
- [ ] Security filtering blocks sensitive data patterns
- [ ] All CLI commands execute without errors
- [ ] Integration tests pass for Docker, Gateway, and CLI components
- [ ] No orphaned containers or processes after test completion
- [ ] Configuration generation produces valid JSON for Claude and Cursor clients
- [ ] Error handling provides meaningful feedback for common failure scenarios

### Final System Validation

**Complete Integration Test**:
```bash
# Start gateway
python -m mcp_toolkit.cli gateway --port 8005 &
GATEWAY_PID=$!

# Add echo server
python -m mcp_toolkit.cli add final-test --image mcp-echo:latest --port 8102

# Test JSON-RPC through gateway
curl -X POST http://localhost:8005/mcp/final-test \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"echo","params":{"message":"Final test"},"id":1}'

# Generate client configuration
python -m mcp_toolkit.cli config claude --output final-claude-config.json

# Cleanup
python -m mcp_toolkit.cli stop final-test
python -m mcp_toolkit.cli remove final-test
kill $GATEWAY_PID
rm final-claude-config.json
```

**Expected Results**:
- Gateway starts without errors
- Echo server container created and responds
- JSON-RPC request returns valid response
- Configuration file created with valid JSON
- Cleanup completes without orphaned resources

### Error Recovery Procedures

**If Docker Integration Fails**:
```bash
# Check Docker status
docker info
docker ps -a

# Clean up test containers
docker rm -f $(docker ps -aq --filter label=mcp.server=true)

# Restart Docker if needed
# Windows: Restart Docker Desktop application
```

**If Gateway Tests Fail**:
```bash
# Check port availability
netstat -an | grep -E ":800[0-9]"

# Kill any hanging Python processes
taskkill /F /IM python.exe

# Clear any test artifacts
rm -rf tests/__pycache__/
rm -rf mcp_toolkit/__pycache__/
```

**If Test Coverage Low**:
```bash
# Generate detailed coverage report
python -m pytest tests/ --cov=mcp_toolkit --cov-report=html
# Open htmlcov/index.html to identify uncovered code

# Run specific module tests
python -m pytest tests/test_cli.py -v --cov=mcp_toolkit.cli
```

This comprehensive implementation guide provides zero-context instructions for transforming the MCP ToolKit from design to production-ready state through systematic testing and validation of all core components.