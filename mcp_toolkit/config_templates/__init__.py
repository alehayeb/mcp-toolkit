"""Configuration template generators for various MCP clients."""

import json
from typing import Dict, Any, List
from ..docker_manager import DockerManager


def generate_client_config(client_type: str) -> str:
    """Generate client configuration for the specified client type."""
    if client_type == 'claude':
        return generate_claude_config()
    elif client_type == 'cursor':
        return generate_cursor_config()
    else:
        raise ValueError(f"Unsupported client type: {client_type}")


def generate_claude_config() -> str:
    """Generate Claude Desktop configuration."""
    docker_manager = DockerManager()
    servers = docker_manager.list_servers()
    
    config = {
        "mcpServers": {
            "mcp-gateway": {
                "command": "python",
                "args": ["-m", "mcp_toolkit.gateway"],
                "env": {
                    "MCP_GATEWAY_HOST": "localhost",
                    "MCP_GATEWAY_PORT": "8000"
                }
            }
        }
    }
    
    # Add individual servers if no gateway is preferred
    for server in servers:
        if server['status'] == 'running':
            server_name = server['name']
            config['mcpServers'][f"mcp-{server_name}"] = {
                "command": "curl",
                "args": [
                    "-X", "POST",
                    f"http://localhost:{server['port']}/mcp/call",
                    "-H", "Content-Type: application/json",
                    "-d", "@-"
                ]
            }
    
    return json.dumps(config, indent=2)


def generate_cursor_config() -> str:
    """Generate Cursor IDE configuration."""
    docker_manager = DockerManager()
    servers = docker_manager.list_servers()
    
    config = {
        "mcp": {
            "gateway": {
                "url": "http://localhost:8000",
                "timeout": 30000
            },
            "servers": []
        }
    }
    
    for server in servers:
        if server['status'] == 'running':
            server_config = {
                "name": server['name'],
                "url": f"http://localhost:{server['port']}",
                "timeout": 30000
            }
            config['mcp']['servers'].append(server_config)
    
    return json.dumps(config, indent=2)