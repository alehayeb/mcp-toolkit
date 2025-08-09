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