# Security Model Diagram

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

**Security Features:**

### Data Protection
- **Input Filtering**: Regex-based detection of API keys, tokens, passwords
- **Output Sanitization**: Responses filtered to prevent data leakage
- **Schema Validation**: All JSON-RPC requests validated against specification

### Container Security
- **Resource Isolation**: Memory and CPU limits prevent resource exhaustion
- **Privilege Dropping**: Containers run without unnecessary privileges
- **Network Segmentation**: Controlled port exposure and network access
- **User Security**: Non-root execution with minimal file system access

### Runtime Controls
- **Method Validation**: Only approved JSON-RPC methods allowed
- **Error Handling**: Structured errors without sensitive information disclosure
- **Audit Logging**: Security events logged without exposing sensitive data