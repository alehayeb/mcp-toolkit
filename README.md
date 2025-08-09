# MCP ToolKit

A Python-based CLI toolkit for managing containerized Model Context Protocol (MCP) servers. This system enables LLMs to interact with external tools and services through a secure, scalable container infrastructure.

## Overview

The MCP ToolKit provides a comprehensive solution for:
- **Container Management**: Deploy and manage MCP servers as Docker containers
- **Security**: Built-in filtering for sensitive data and runtime security controls
- **Gateway Proxy**: Centralized routing and request filtering for multiple MCP servers
- **Client Integration**: Configuration templates for Claude Desktop, Cursor, and other LLM clients

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   LLM Client    │    │  MCP Gateway    │    │  MCP Servers    │
│  (Claude/Cursor)│────│   (Proxy)       │────│  (Containers)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                       ┌─────────────────┐
                       │ Docker Manager  │
                       │ Security Filter │
                       └─────────────────┘
```

## Quick Start

### Prerequisites

- Python 3.8+
- Docker Engine
- Git

### Installation

```bash
git clone https://github.com/mcp-toolkit/mcp-toolkit.git
cd mcp-toolkit
pip install -r requirements.txt
pip install -e .
```

### Basic Usage

1. **Start the gateway**:
   ```bash
   mcp-toolkit gateway
   ```

2. **Add an MCP server**:
   ```bash
   mcp-toolkit add echo --image mcp-echo:latest --port 8081
   ```

3. **List running servers**:
   ```bash
   mcp-toolkit list
   ```

4. **Generate client configuration**:
   ```bash
   mcp-toolkit config claude --output claude_desktop_config.json
   ```

## Commands

### Server Management

- `mcp-toolkit add <name>` - Add and start a new MCP server
- `mcp-toolkit list` - List all MCP server containers
- `mcp-toolkit stop <name>` - Stop an MCP server
- `mcp-toolkit remove <name>` - Remove an MCP server container

### Gateway

- `mcp-toolkit gateway` - Start the MCP gateway proxy server

### Configuration

- `mcp-toolkit config <client>` - Generate client configuration files

## Security Features

- **Data Filtering**: Automatic detection and filtering of sensitive information (API keys, tokens, passwords)
- **Runtime Controls**: Docker resource limits and security constraints
- **Request Validation**: JSON-RPC 2.0 format validation and method name sanitization
- **Container Isolation**: Secure container defaults with minimal privileges

## Development

### Setup Development Environment

```bash
pip install -r requirements-dev.txt
pre-commit install
```

### Running Tests

```bash
pytest
pytest --cov=mcp_toolkit  # With coverage
```

### Code Formatting

```bash
black mcp_toolkit/
isort mcp_toolkit/
flake8 mcp_toolkit/
mypy mcp_toolkit/
```

### Security Scanning

```bash
bandit -r mcp_toolkit/
safety check
```

## Examples

See the `examples/` directory for:
- Echo server implementation
- GitHub API server
- Custom server templates

## Configuration Templates

The toolkit includes pre-built configuration templates for:
- Claude Desktop (`mcp_toolkit/config_templates/claude_desktop.json`)
- Cursor IDE (`mcp_toolkit/config_templates/cursor_settings.json`)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Support

- GitHub Issues: [Report bugs and request features](https://github.com/mcp-toolkit/mcp-toolkit/issues)
- Documentation: [Read the full documentation](https://mcp-toolkit.readthedocs.io/)
- Community: [Join our discussions](https://github.com/mcp-toolkit/mcp-toolkit/discussions)