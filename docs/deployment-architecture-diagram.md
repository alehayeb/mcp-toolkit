# Deployment Architecture Diagram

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
    
    subgraph "Local Development Deployment"
        H[MCP Gateway<br/>localhost:8000]
        I[Echo Server<br/>localhost:8081]
        J[GitHub Server<br/>localhost:8082]
        K[Custom Server<br/>localhost:8083]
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
            S[Shared Networks<br/>Container Communication]
        end
        
        subgraph "Kubernetes (Future)"
            T[K8s Cluster<br/>Container Orchestration]
            U[Gateway Deployment<br/>Service + Ingress]
            V[MCP Server Pods<br/>Auto-scaling]
            W[ConfigMaps/Secrets<br/>Configuration Management]
        end
    end
    
    subgraph "Client Integration"
        X[Claude Desktop<br/>claude_desktop_config.json]
        Y[Cursor IDE<br/>cursor_settings.json]
        Z[Custom LLM Clients<br/>JSON-RPC Compatible]
    end
    
    A --> C
    C --> B
    B --> H
    
    D --> E
    D --> F
    D --> G
    
    E --> I
    F --> J
    G --> K
    
    C --> L
    L --> M
    M --> N
    N --> O
    
    C --> P
    P --> Q
    P --> R
    P --> S
    
    C --> T
    T --> U
    T --> V
    T --> W
    
    H --> X
    H --> Y
    H --> Z
    N --> X
    N --> Y
    N --> Z
    Q --> X
    Q --> Y
    Q --> Z
    U --> X
    U --> Y
    U --> Z
    
    style A fill:#e3f2fd
    style L fill:#e8f5e8
    style P fill:#fff3e0
    style T fill:#f3e5f5
    style H fill:#ffebee
    style N fill:#ffebee
    style Q fill:#ffebee
    style U fill:#ffebee
```

## Deployment Scenarios

### 1. Development Environment
- **Local Docker Desktop** for container management
- **MCP ToolKit CLI** for server lifecycle management  
- **Direct port mapping** for easy testing and debugging
- **Hot reloading** support for development workflow

### 2. Single Server Production
- **Linux server** with Docker Engine
- **Reverse proxy** (nginx/traefik) for SSL termination
- **Process management** with systemd or docker-compose
- **Resource monitoring** and log aggregation

### 3. Docker Compose Deployment
- **Multi-container orchestration** with service dependencies
- **Shared networks** for container communication
- **Volume management** for persistent data
- **Environment-specific configurations** via .env files

### 4. Kubernetes Deployment (Roadmap)
- **Container orchestration** with auto-scaling
- **Service discovery** and load balancing
- **ConfigMaps and Secrets** for secure configuration
- **Ingress controllers** for external access

## Configuration Management

### Environment Variables
```bash
# Gateway Configuration
GATEWAY_PORT=8000
GATEWAY_HOST=0.0.0.0
LOG_LEVEL=INFO

# Server-Specific Configuration
GITHUB_TOKEN=${GITHUB_TOKEN}
DATABASE_URL=${DATABASE_URL}
API_KEYS=${API_KEYS}
```

### Client Configuration Generation
```bash
# Generate configurations for different environments
mcp-toolkit config claude --env production --output config.json
mcp-toolkit config cursor --env development --output settings.json
```