# System Flow Diagram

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

**Flow Description:**
1. **Client Request**: LLM client sends JSON-RPC request to gateway
2. **Security Layer**: Incoming requests filtered for sensitive data
3. **Validation**: JSON-RPC 2.0 format and method validation
4. **Routing**: Request routed to appropriate MCP server container
5. **Processing**: Server executes method and returns result
6. **Response Filter**: Outgoing responses filtered for security
7. **Client Response**: Formatted JSON-RPC response returned to client