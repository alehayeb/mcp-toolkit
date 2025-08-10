# CLI Command Workflow Diagram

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
    
    subgraph "Gateway Management"
        R[Start Flask App<br/>Port 8000]
        S[Register Routes<br/>/health, /servers, /mcp/*]
        T[Discover Servers<br/>Query Docker API]
        U[Route Requests<br/>to Containers]
    end
    
    subgraph "Configuration Generation"
        V[Scan Running<br/>Containers]
        W[Generate JSON<br/>Client-specific Format]
        X[Write Config File<br/>User-specified Path]
    end
    
    %% Add Command Flow
    A --> G
    G --> H
    H --> I
    I --> M
    M --> N
    N --> O
    
    %% List Command Flow
    B --> J
    J --> O
    
    %% Stop Command Flow
    C --> K
    K --> P
    
    %% Remove Command Flow
    D --> L
    L --> Q
    
    %% Gateway Command Flow
    E --> R
    R --> S
    S --> T
    T --> U
    
    %% Config Command Flow
    F --> V
    V --> W
    W --> X
    
    style A fill:#e3f2fd
    style B fill:#e3f2fd
    style C fill:#e3f2fd
    style D fill:#e3f2fd
    style E fill:#e3f2fd
    style F fill:#e3f2fd
    style G fill:#fff3e0
    style H fill:#fff3e0
    style I fill:#fff3e0
    style J fill:#fff3e0
    style K fill:#fff3e0
    style L fill:#fff3e0
    style M fill:#e8f5e8
    style N fill:#e8f5e8
    style O fill:#e8f5e8
    style P fill:#e8f5e8
    style Q fill:#e8f5e8
```

## Server Lifecycle Management

### Add Server Workflow
```bash
mcp-toolkit add github-server --image mcp-github:latest --port 8082 --memory 1g
```
1. **Image Resolution**: Check if image exists locally or pull from registry
2. **Container Creation**: Create container with security configuration:
   - Resource limits (memory: 1g, CPU: default 1 core)
   - Security options (no-new-privileges, dropped capabilities)
   - Port mapping (host:8082 → container:8080)
   - Environment variables and volume mounts
3. **Container Startup**: Start container and wait for health check
4. **Registration**: Container becomes available for gateway routing

### List Servers Workflow
```bash
mcp-toolkit list
```
1. **Container Discovery**: Query Docker API for containers with `mcp-` prefix
2. **Status Collection**: Gather container state, ports, and health status
3. **Format Output**: Display in table format with name, status, port, image, age

### Stop Server Workflow
```bash
mcp-toolkit stop github-server
```
1. **Container Identification**: Find container by server name
2. **Graceful Shutdown**: Send SIGTERM signal to allow clean shutdown
3. **Timeout Handling**: Force kill (SIGKILL) if graceful shutdown times out
4. **Status Update**: Container moves to "stopped" state

### Remove Server Workflow
```bash
mcp-toolkit remove github-server
```
1. **Pre-removal Check**: Ensure container is stopped
2. **Resource Cleanup**: Remove container and associated resources
3. **Network Cleanup**: Remove from Docker networks if applicable
4. **Volume Cleanup**: Remove named volumes if configured

## Gateway Management

### Gateway Startup
```bash
mcp-toolkit gateway --port 8000 --host 0.0.0.0
```
1. **Flask Application**: Initialize web server with routes
2. **Server Discovery**: Scan for running MCP containers
3. **Route Registration**: Dynamic route creation for each server
4. **Health Monitoring**: Periodic health checks of registered servers

### Request Routing
```
POST /mcp/github-server → Container at localhost:8082
POST /mcp/echo-demo → Container at localhost:8081
```

## Configuration Management

### Client Config Generation
```bash
mcp-toolkit config claude --output ~/.config/claude/config.json
```
1. **Server Enumeration**: List all running MCP containers
2. **Template Selection**: Choose client-specific configuration template
3. **Dynamic Generation**: Populate template with current server details
4. **File Output**: Write formatted JSON to specified location

### Supported Client Formats
- **Claude Desktop**: `mcpServers` configuration format
- **Cursor IDE**: MCP server settings format
- **Generic**: Standard JSON-RPC client configuration