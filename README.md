## Automated Code Agent Workflow Test / Not intended to represent a complete functional repo (but it would be pretty cool if it did ദ്ദി・ᴗ・)✧ )
# MCP ToolKit 

**Production-Ready** Python CLI toolkit for managing containerized Model Context Protocol (MCP) servers. This system enables Large Language Models (LLMs) to securely interact with external tools and services through a scalable, containerized infrastructure.

[![Python](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org)
[![Docker](https://img.shields.io/badge/docker-required-blue)](https://www.docker.com)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-67%25%20coverage-yellow)](htmlcov/index.html)

## 🎯 What is MCP ToolKit?

MCP ToolKit is a comprehensive infrastructure solution that bridges the gap between AI language models and external tools through the **Model Context Protocol (MCP)**. It provides:

- **🐳 Container Management**: Deploy and manage MCP servers as isolated Docker containers with resource controls
- **🛡️ Enterprise Security**: Built-in sensitive data filtering and runtime security controls
- **🌐 Gateway Proxy**: Centralized JSON-RPC routing and request filtering for multiple MCP servers
- **🔧 Client Integration**: Pre-built configuration templates for Claude Desktop, Cursor IDE, and other LLM clients
- **📊 Production Features**: Health monitoring, comprehensive logging, and error handling

## 🏗️ System Architecture

```
┌─────────────────────────┐    ┌─────────────────────────┐    ┌─────────────────────────┐
│      LLM Clients        │    │     MCP Gateway         │    │     MCP Servers         │
│   Claude Desktop        │    │      (Proxy)            │    │    (Docker Containers)  │
│   Cursor IDE            │◄───┤   JSON-RPC Router       ├───►│   • Echo Server         │
│   Custom Clients        │    │   Security Filter       │    │   • GitHub API Server   │
│                         │    │   Request Validation    │    │   • Custom Servers      │
└─────────────────────────┘    └─────────────────────────┘    └─────────────────────────┘
                                           │
                                ┌─────────────────────────┐
                                │    Docker Manager       │
                                │   • Container Lifecycle │
                                │   • Resource Controls   │
                                │   • Health Monitoring   │
                                └─────────────────────────┘
```

### 🔄 Request Flow Visualization

The following diagram shows how requests flow from LLM clients through the gateway to containerized MCP servers:

```mermaid
flowchart TD
    A[LLM Client<br/>Claude Desktop/Cursor] --> B[JSON-RPC Request<br/>POST /mcp/server-name]
    B --> C{MCP Gateway<br/>:8000}
    C --> D[Security Filter<br/>Sensitive Data Detection]
    D --> E[Request Validation<br/>JSON-RPC 2.0 Format]
    E --> F[Server Router<br/>Route by Method/Name]
    F --> G[Echo Server<br/>Container :8081]
    F --> H[GitHub API Server<br/>Container :8082]
    F --> I[Custom Server<br/>Container :8083]
    G --> J[JSON-RPC Response]
    H --> J
    I --> J
    J --> K[Response Filter<br/>Remove Sensitive Data]
    K --> L[JSON-RPC 2.0<br/>Formatted Response]
    L --> A

    style C fill:#e1f5fe
    style D fill:#f3e5f5
    style E fill:#f3e5f5
    style F fill:#e8f5e8
    style G fill:#fff3e0
    style H fill:#fff3e0
    style I fill:#fff3e0
    style K fill:#f3e5f5
```

**Flow Steps:**
1. **Client Request**: LLM sends JSON-RPC request to gateway endpoint
2. **Security Layer**: Incoming requests filtered for sensitive data (API keys, tokens)
3. **Validation**: JSON-RPC 2.0 format and method validation
4. **Routing**: Request routed to appropriate MCP server container
5. **Processing**: Server executes method and returns result
6. **Response Filter**: Outgoing responses filtered for security
7. **Client Response**: Formatted JSON-RPC response returned to client

## 🚀 Quick Start

### Prerequisites

- **Python 3.8+** with pip
- **Docker Engine** (Desktop or CLI)
- **Git** for repository management

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd mcp-toolkit

# Install in development mode
pip install -e .[dev]

# Or install from PyPI (when available)
pip install mcp-toolkit
```

### Basic Workflow

1. **Start the gateway proxy**:
   ```bash
   mcp-toolkit gateway --port 8000
   ```

2. **Build and add an MCP server**:
   ```bash
   # Build the echo server example
   cd examples/servers/echo
   docker build -t mcp-echo:latest .
   cd ../../..

   # Add the server to your toolkit
   mcp-toolkit add echo-demo --image mcp-echo:latest --port 8081
   ```

3. **Verify servers are running**:
   ```bash
   mcp-toolkit list
   # Expected output:
   # NAME       STATUS   PORT  IMAGE           CREATED
   # echo-demo  running  8081  mcp-echo:latest 2 minutes ago
   ```

4. **Generate LLM client configuration**:
   ```bash
   # For Claude Desktop
   mcp-toolkit config claude --output ~/.config/claude/claude_desktop_config.json

   # For Cursor IDE
   mcp-toolkit config cursor --output ~/.cursor/settings.json
   ```

5. **Test the system**:
   ```bash
   # Test gateway health
   curl http://localhost:8000/health

   # Send JSON-RPC request through gateway
   curl -X POST http://localhost:8000/mcp/echo-demo \
     -H "Content-Type: application/json" \
     -d '{"jsonrpc":"2.0","method":"echo","params":{"message":"Hello MCP!"},"id":1}'
   ```

## 📋 Command Reference

### Server Management

| Command | Description | Example |
|---------|-------------|---------|
| `add <name>` | Add and start new MCP server | `mcp add github --image mcp-github:latest --port 8082` |
| `list` | List all running MCP servers | `mcp list` |
| `stop <name>` | Stop a running MCP server | `mcp stop github` |
| `remove <name>` | Remove MCP server container | `mcp remove github` |

### Gateway Operations

| Command | Description | Example |
|---------|-------------|---------|
| `gateway` | Start MCP gateway proxy server | `mcp gateway --port 8000 --host 0.0.0.0` |

### Configuration Generation

| Command | Description | Example |
|---------|-------------|---------|
| `config claude` | Generate Claude Desktop configuration | `mcp config claude --output config.json` |
| `config cursor` | Generate Cursor IDE configuration | `mcp config cursor --output settings.json` |

### 🔄 CLI Workflow Visualization

The following diagram shows the server lifecycle management workflow:

```mermaid
flowchart TD
    subgraph "CLI Commands"
        A[mcp-toolkit add<br/>server-name]
        B[mcp-toolkit list]
        C[mcp-toolkit stop<br/>server-name]
        D[mcp-toolkit remove<br/>server-name]
        E[mcp-toolkit gateway]
        F[mcp-toolkit config<br/>client-type]
    end
    
    subgraph "Docker Operations"
        G[Pull/Build Image]
        H[Create Container<br/>with Security Config]
        I[Start Container<br/>Health Check]
        J[List Containers<br/>with mcp- prefix]
        K[Stop Container<br/>Graceful Shutdown]
        L[Remove Container<br/>and Resources]
    end
    
    subgraph "Server States"
        M[Image Available<br/>Repository/Local]
        N[Container Created<br/>Not Started]
        O[Container Running<br/>Health: Healthy]
        P[Container Stopped<br/>Exit Code: 0]
        Q[Container Removed<br/>Resources Cleaned]
    end
    
    A --> G --> H --> I
    I --> M --> N --> O
    
    B --> J --> O
    
    C --> K --> P
    
    D --> L --> Q
    
    E --> R[Start Flask App<br/>Port 8000]
    R --> S[Register Routes<br/>/health, /servers, /mcp/*]
    
    F --> T[Scan Running Containers]
    T --> U[Generate JSON Config]
    
    style A fill:#e3f2fd
    style B fill:#e3f2fd
    style C fill:#e3f2fd
    style D fill:#e3f2fd
    style E fill:#e3f2fd
    style F fill:#e3f2fd
    style O fill:#e8f5e8
```

**Server Lifecycle:**
1. **📦 Add**: Pull image → Create container → Start with health checks
2. **📋 List**: Query Docker API → Filter MCP containers → Display status
3. **⏹️ Stop**: Graceful shutdown → Container stopped state
4. **🗑️ Remove**: Stop if running → Remove container and resources

### Advanced Options

```bash
# Add server with custom resource limits
mcp add heavy-server --image custom:latest --port 8083 --memory 4g --cpus 2

# Start gateway with debug logging
mcp-toolkit --debug gateway --port 8000

# List servers with detailed information
mcp list --format detailed
```

## 🛡️ Security Features

### Data Protection
- **Sensitive Data Filtering**: Automatically detects and filters API keys, tokens, passwords, and credentials
- **Request Sanitization**: Validates JSON-RPC format and sanitizes method names
- **Response Filtering**: Ensures no sensitive information leaks through responses

### Container Security
- **Resource Limits**: Default 2GB memory and 1 CPU core per container (configurable)
- **Security Options**: `no-new-privileges` flag and dropped capabilities
- **Network Isolation**: Controlled port mapping and container network access
- **Non-Root Execution**: Containers run with minimal privileges

### Runtime Controls
- **Input Validation**: Comprehensive parameter validation for all endpoints
- **Error Handling**: Structured error responses without information disclosure
- **Audit Logging**: Security events logged without sensitive data

### 🔒 Security Model Visualization

The following diagram illustrates the multi-layered security architecture:

```mermaid
flowchart TB
    subgraph "Host Environment"
        A[MCP Gateway Process<br/>Port 8000]
        B[Docker Manager<br/>Container Control]
    end
    
    subgraph "Security Layers"
        C[Request Filter<br/>API Keys, Tokens<br/>Passwords, URLs]
        D[Response Filter<br/>Sensitive Data<br/>Error Information]
        E[Method Validation<br/>JSON-RPC 2.0<br/>Schema Validation]
    end
    
    subgraph "Container Isolation"
        direction TB
        F[Resource Limits<br/>Memory: 2GB<br/>CPU: 1 Core]
        G[Security Options<br/>--no-new-privileges<br/>--cap-drop=ALL]
        H[Network Isolation<br/>Specific Port Mapping<br/>No Host Network]
        I[Non-Root User<br/>UID: 1000<br/>Minimal Permissions]
    end
    
    subgraph "Container 1: Echo Server"
        J[MCP Server Process<br/>Port 8080 Internal]
        K[Health Endpoint<br/>/health]
    end
    
    subgraph "Container 2: GitHub API"
        L[GitHub MCP Server<br/>Port 8080 Internal]
        M[Token Management<br/>Environment Only]
    end
    
    A --> C
    C --> E
    E --> D
    D --> A
    
    B --> F
    B --> G
    B --> H
    B --> I
    
    F --> J
    G --> J
    H --> J
    I --> J
    
    F --> L
    G --> L
    H --> L
    I --> L
    
    style C fill:#ffebee
    style D fill:#ffebee
    style E fill:#ffebee
    style F fill:#e8f5e8
    style G fill:#e8f5e8
    style H fill:#e8f5e8
    style I fill:#e8f5e8
    style J fill:#fff3e0
    style L fill:#fff3e0
```

**Security Layers:**
- **🔍 Data Filtering**: Regex-based detection of API keys, tokens, passwords
- **✅ Schema Validation**: All JSON-RPC requests validated against specification  
- **🐳 Container Isolation**: Resource limits, privilege dropping, network segmentation
- **👤 User Security**: Non-root execution with minimal file system access

## 🔧 Use Cases & Examples

### 1. GitHub Integration for LLMs
```bash
# Set up GitHub API server
cd examples/servers/github-api
docker build -t mcp-github:latest .
mcp-toolkit add github --image mcp-github:latest --port 8082

# Configure with authentication
docker run -d --name mcp-github \
  -p 8082:8080 \
  -e GITHUB_TOKEN=your_token_here \
  mcp-github:latest
```

**Available GitHub Operations:**
- Repository information and file access
- Issue creation and management
- Pull request listing and analysis
- Secure authentication with rate limiting

### 2. Custom Tool Integration
```bash
# Create your custom MCP server
mkdir my-custom-server
cd my-custom-server

# Use the echo server as a template
cp -r ../examples/servers/echo/* .
# Modify server.py to implement your tools

# Build and deploy
docker build -t mcp-custom:latest .
mcp-toolkit add custom --image mcp-custom:latest --port 8083
```

### 3. Multi-Server Environment
```bash
# Deploy multiple specialized servers
mcp-toolkit add database --image mcp-postgres:latest --port 8084
mcp-toolkit add analytics --image mcp-analytics:latest --port 8085
mcp-toolkit add notifications --image mcp-slack:latest --port 8086

# Single gateway routes to all servers
mcp-toolkit gateway --port 8000

# Generate unified client configuration
mcp-toolkit config claude --output multi_server_config.json
```

## 🧪 Development & Testing

### Development Setup
```bash
# Install development dependencies
make dev-setup

# Run code formatting
make format

# Run linting and type checking
make lint

# Run security scanning
make security
```

### Testing
```bash
# Run all tests
make test

# Run tests with coverage report
make test-cov

# Run specific test categories
pytest tests/test_security.py -v           # Security tests
pytest -m "integration" -v                 # Integration tests
pytest -k "test_docker" -v                 # Docker-related tests
```

### Code Quality Standards
- **Type Hints**: All code includes comprehensive type annotations
- **Code Formatting**: Black and isort for consistent style
- **Security Scanning**: Bandit for security analysis
- **Test Coverage**: Target >80% coverage for core modules

## 📁 Project Structure

```
mcp_toolkit/
├── cli.py                    # Click-based command interface
├── gateway.py               # Flask proxy server with JSON-RPC routing
├── docker_manager.py        # Container lifecycle management
├── security.py             # Data filtering and security controls
├── utils.py                 # Logging, validation, error handling
└── config_templates/        # Client configuration templates

examples/servers/
├── echo/                   # Simple echo server for testing
│   ├── server.py          # 4 JSON-RPC methods (echo, uppercase, reverse, info)
│   ├── Dockerfile         # Multi-stage build with security hardening
│   └── README.md          # Complete usage documentation
└── github-api/            # GitHub API integration server
    ├── server.py          # 6 GitHub methods (repos, files, issues, PRs)
    ├── Dockerfile         # Secure container with token management
    └── README.md          # Authentication and API documentation

tests/                     # Comprehensive test suite (67% coverage)
├── test_cli.py           # CLI command testing
├── test_gateway.py       # Gateway proxy testing
├── test_docker_manager.py # Container management testing
├── test_security.py      # Security filtering testing
└── test_utils.py         # Utility function testing
```

## 🔄 Production Deployment

### 🏗️ Deployment Architecture

The following diagram shows different deployment scenarios from development to production:

```mermaid
flowchart TD
    subgraph "Development Environment"
        A[Developer Machine<br/>Windows/Linux/macOS]
        B[Docker Desktop<br/>Container Runtime]
        C[MCP ToolKit CLI<br/>mcp-toolkit]
    end
    
    subgraph "Container Registry"
        D[Docker Hub<br/>or Private Registry]
        E[mcp-echo:latest<br/>Echo Server Image]
        F[mcp-github:latest<br/>GitHub API Image]
        G[Custom Images<br/>User-built Servers]
    end
    
    subgraph "Production Deployment Options"
        subgraph "Single Server"
            L[Production Host<br/>Linux Server]
            M[Docker Engine<br/>Container Runtime]
            N[MCP Gateway<br/>:8000]
            O[Load Balancer<br/>nginx/traefik]
        end
        
        subgraph "Docker Compose"
            P[docker-compose.yml<br/>Multi-container Setup]
            Q[Gateway Service<br/>Port 8000]
            R[MCP Services<br/>Ports 8081-8090]
        end
        
        subgraph "Kubernetes (Roadmap)"
            T[K8s Cluster<br/>Container Orchestration]
            U[Gateway Deployment<br/>Service + Ingress]
            V[MCP Server Pods<br/>Auto-scaling]
        end
    end
    
    subgraph "Client Integration"
        X[Claude Desktop<br/>claude_desktop_config.json]
        Y[Cursor IDE<br/>cursor_settings.json]
        Z[Custom LLM Clients<br/>JSON-RPC Compatible]
    end
    
    A --> C --> B
    D --> E & F & G
    
    C --> L --> M --> N --> O
    C --> P --> Q & R
    C --> T --> U --> V
    
    N --> X & Y & Z
    Q --> X & Y & Z
    U --> X & Y & Z
    
    style A fill:#e3f2fd
    style L fill:#e8f5e8
    style P fill:#fff3e0
    style T fill:#f3e5f5
    style N fill:#ffebee
    style Q fill:#ffebee
    style U fill:#ffebee
```

**Deployment Options:**
- **💻 Development**: Local Docker Desktop with CLI management
- **🖥️ Single Server**: Production Linux server with reverse proxy
- **🐳 Docker Compose**: Multi-container orchestration with dependencies
- **☸️ Kubernetes**: Container orchestration with auto-scaling (roadmap)

### Docker Compose Example
```yaml
version: '3.8'
services:
  mcp-gateway:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
    environment:
      - LOG_LEVEL=INFO
      - GATEWAY_PORT=8000

  mcp-echo:
    build: ./examples/servers/echo
    ports:
      - "8081:8080"
    environment:
      - LOG_LEVEL=INFO

  mcp-github:
    build: ./examples/servers/github-api
    ports:
      - "8082:8080"
    environment:
      - GITHUB_TOKEN=${GITHUB_TOKEN}
      - LOG_LEVEL=INFO
```

### Health Monitoring
```bash
# Gateway health
curl http://localhost:8000/health

# Individual server health
curl http://localhost:8081/health

# Server list through gateway
curl http://localhost:8000/servers
```

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Make your changes** following our code standards
4. **Run the test suite**: `make ci`
5. **Commit your changes**: `git commit -m 'Add amazing feature'`
6. **Push to the branch**: `git push origin feature/amazing-feature`
7. **Open a Pull Request**

### Development Guidelines
- Follow existing code patterns and architecture
- Add tests for new functionality
- Update documentation for user-facing changes
- Ensure all CI checks pass
- Security-first approach for all changes

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support & Community

- **🐛 Bug Reports**: [GitHub Issues](https://github.com/mcp-toolkit/mcp-toolkit/issues)
- **💡 Feature Requests**: [GitHub Discussions](https://github.com/mcp-toolkit/mcp-toolkit/discussions)
- **📖 Documentation**: [Full Documentation](https://mcp-toolkit.readthedocs.io/)
- **💬 Community**: [Discord Server](https://discord.gg/mcp-toolkit)

## 🗺️ Roadmap

- **v0.2.0**: Web-based management interface
- **v0.3.0**: Kubernetes deployment support
- **v0.4.0**: Built-in server marketplace
- **v1.0.0**: Enterprise features and SLA support

## 📊 Visual Documentation

For detailed technical diagrams and visualizations, see our comprehensive documentation:

- **[System Flow Diagram](docs/system-flow-diagram.md)** - Complete request routing visualization
- **[Security Model Diagram](docs/security-model-diagram.md)** - Multi-layered security architecture
- **[Deployment Architecture](docs/deployment-architecture-diagram.md)** - Production deployment scenarios  
- **[CLI Workflow Diagram](docs/cli-workflow-diagram.md)** - Server lifecycle management
- **[JSON-RPC Protocol Flow](docs/jsonrpc-protocol-diagram.md)** - Protocol examples and error handling

## 🔄 JSON-RPC Protocol Examples

### Successful Request Flow

```json
// Request to Echo Server
POST /mcp/echo-server
{
  "jsonrpc": "2.0",
  "method": "echo",
  "params": {"message": "Hello MCP!"},
  "id": 1
}

// Filtered Response
{
  "jsonrpc": "2.0", 
  "id": 1,
  "result": {
    "echo": {"message": "Hello MCP!"},
    "timestamp": "2024-01-01T12:00:00Z"
  }
}
```

### Security Filtering Example

```json
// Original Request (with sensitive data)
{
  "jsonrpc": "2.0",
  "method": "github_create_issue", 
  "params": {
    "title": "Bug Report",
    "api_key": "ghp_abcdef123456"
  },
  "id": 1
}

// Filtered Request (sent to server)
{
  "jsonrpc": "2.0",
  "method": "github_create_issue",
  "params": {
    "title": "Bug Report", 
    "api_key": "[FILTERED]"
  },
  "id": 1
}
```

---

**Ready to enhance your LLM with external tools?** Start with `pip install -e .` and follow our Quick Start guide!
