# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

The MCP ToolKit is a production-ready Python CLI for managing containerized Model Context Protocol (MCP) servers. It provides a complete ecosystem for deploying, managing, and routing requests to MCP servers through Docker containers with built-in security controls and client integration.

## System Architecture

The system implements a multi-layered architecture with clear separation of concerns:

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

### Core Components

- **CLI (`cli.py`)**: Click-based command interface with server lifecycle management
- **Gateway (`gateway.py`)**: Flask proxy server handling JSON-RPC routing and security filtering
- **Docker Manager (`docker_manager.py`)**: Container lifecycle management with resource controls
- **Security (`security.py`)**: Sensitive data filtering and runtime security controls
- **Utils (`utils.py`)**: Logging, validation, and error handling utilities
- **Config Templates (`config_templates/`)**: Client-specific JSON configurations for Claude Desktop and Cursor

## Development Commands

### Essential Commands
```bash
# Development setup
make dev-setup                    # Complete development environment setup
pip install -e .[dev]            # Install in development mode

# Testing
make test                         # Run all tests
make test-cov                     # Run tests with coverage report
pytest tests/test_cli.py -v       # Run specific test file
pytest -k "test_docker" -v        # Run tests matching pattern

# Code Quality
make format                       # Format code with black and isort
make lint                        # Run flake8 and mypy linting
make format-check                 # Check formatting without changes
make security                     # Run bandit security scan and safety check
make ci                          # Run all CI checks (format-check, lint, test, security)

# Building and Deployment
make build                        # Build Python package
make docker-build                 # Build Docker development image
make clean                        # Clean all build artifacts
```

### Running the System
```bash
# Install and use CLI
pip install -e .
mcp-toolkit --help              # Show all available commands
mcp add echo --image mcp-echo:latest --port 8081  # Add MCP server
mcp list                        # List running servers
mcp gateway --port 8000         # Start gateway proxy
mcp config claude --output config.json            # Generate client config
```

## Architecture Patterns and Security

### JSON-RPC 2.0 Protocol
All MCP communication uses JSON-RPC 2.0 format. The gateway validates requests and maintains protocol compliance:
- Request validation ensures proper `jsonrpc`, `method`, `params`, and `id` fields
- Error responses follow JSON-RPC 2.0 error format with structured error codes
- Security filtering occurs on both requests and responses

### Container Security Model
Docker containers run with strict security controls:
- Resource limits: Default 2GB memory, 1 CPU core
- Security options: `no-new-privileges` flag, dropped capabilities
- Network isolation with specific port mappings
- Non-root user execution where possible

### Sensitive Data Filtering
The security module implements regex-based filtering for:
- API keys (`api_key`, `API_KEY`, `apiKey` patterns)
- Authentication tokens (`token`, `auth_token`, `bearer` patterns)
- Database credentials (`password`, `connection_string` patterns)
- AWS and cloud provider credentials

## Configuration Management

### Client Integration
The toolkit generates configuration files for major LLM clients:
- **Claude Desktop**: `claude_desktop.json` with `mcpServers` configuration
- **Cursor IDE**: `cursor_settings.json` with MCP server definitions

### Docker Resource Management
Default container settings can be overridden per server:
- Memory limits: `--memory 1g` (supports k, m, g suffixes)
- CPU limits: `--cpus 0.5` (fractional CPUs supported)
- Port mapping: `--port 8081` (host port to container port 8080)

## Testing Strategy

The codebase includes comprehensive test coverage:
- **Unit Tests**: Mock-based testing for all core components
- **Integration Tests**: Docker-dependent tests for container operations
- **Security Tests**: Validation of data filtering and security controls
- **CLI Tests**: Command-line interface testing with Click test runner

### Running Specific Test Categories
```bash
pytest tests/test_security.py -v                    # Security tests
pytest -m "not integration" -v                      # Skip Docker integration tests  
pytest tests/ --cov=mcp_toolkit --cov-report=html   # Coverage report
```

## Error Handling and Debugging

### Logging Configuration
The system uses structured logging with configurable levels:
- Default: INFO level with structured output
- Verbose: DEBUG level with detailed trace information
- All sensitive data is filtered from logs automatically

### Common Debugging Patterns
- Docker connection issues: Check `docker info` and daemon status
- Port conflicts: Use `netstat` to identify conflicting processes  
- Container startup: Examine `docker logs mcp-<server-name>` for errors
- Gateway routing: Check server registration in gateway endpoint `/servers`

### Development Workflow
1. Make changes to source code
2. Run `make format` to ensure consistent code style
3. Run `make lint` to catch static analysis issues
4. Run `make test` to verify functionality
5. Run `make security` to check for security issues
6. Use `make ci` to run all checks together

The codebase follows strict typing requirements with mypy validation and maintains security-first principles throughout all components.