# JSON-RPC Protocol Flow Diagram

```mermaid
sequenceDiagram
    participant Client as LLM Client<br/>(Claude Desktop)
    participant Gateway as MCP Gateway<br/>:8000
    participant Filter as Security Filter
    participant Validator as JSON-RPC Validator
    participant Router as Request Router
    participant Server as MCP Server<br/>(Echo/GitHub)
    
    Note over Client,Server: JSON-RPC 2.0 Request Flow
    
    Client->>Gateway: POST /mcp/echo-server
    Note right of Client: {"jsonrpc":"2.0",<br/>"method":"echo",<br/>"params":{"message":"Hello"},<br/>"id":1}
    
    Gateway->>Filter: Filter Request
    Note right of Filter: Check for:<br/>- API keys<br/>- Tokens<br/>- Passwords
    
    Filter->>Validator: Validate JSON-RPC
    Note right of Validator: Validate:<br/>- jsonrpc: "2.0"<br/>- method: string<br/>- params: object<br/>- id: number/string
    
    Validator->>Router: Route Request
    Note right of Router: Route based on:<br/>- URL path: /mcp/echo-server<br/>- Method prefix matching<br/>- Server availability
    
    Router->>Server: Forward Request
    Note right of Router: POST localhost:8081/mcp/call
    
    Server->>Server: Process Method
    Note right of Server: Execute "echo" method<br/>with provided parameters
    
    Server->>Router: JSON-RPC Response
    Note left of Server: {"jsonrpc":"2.0",<br/>"id":1,<br/>"result":{"echo":"Hello","timestamp":"..."}}
    
    Router->>Filter: Filter Response
    Note right of Filter: Remove sensitive data<br/>from response payload
    
    Filter->>Gateway: Filtered Response
    Gateway->>Client: HTTP 200 OK
    Note left of Gateway: {"jsonrpc":"2.0",<br/>"id":1,<br/>"result":{"echo":"Hello"}}
    
    Note over Client,Server: Error Handling Flow
    
    Client->>Gateway: POST /mcp/invalid-server
    Gateway->>Router: Route Request
    Router->>Gateway: Server Not Found
    Gateway->>Client: HTTP 200 OK
    Note left of Gateway: {"jsonrpc":"2.0",<br/>"id":1,<br/>"error":{"code":-32601,<br/>"message":"Server not found"}}
```

## JSON-RPC 2.0 Examples

### Successful Request/Response

**Request:**
```json
POST /mcp/echo-server HTTP/1.1
Content-Type: application/json

{
  "jsonrpc": "2.0",
  "method": "echo",
  "params": {
    "message": "Hello, MCP ToolKit!",
    "timestamp": true
  },
  "id": 1
}
```

**Response:**
```json
HTTP/1.1 200 OK
Content-Type: application/json

{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "echo": {
      "message": "Hello, MCP ToolKit!",
      "timestamp": true
    },
    "method": "echo",
    "timestamp": "2024-01-01T12:00:00Z",
    "server": "echo-server"
  }
}
```

### Error Response Examples

#### Server Not Found
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {
    "code": -32601,
    "message": "Server not found: nonexistent-server",
    "data": {
      "requested_server": "nonexistent-server",
      "available_servers": ["echo-server", "github-server"]
    }
  }
}
```

#### Method Not Found
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "error": {
    "code": -32601,
    "message": "Method not found: invalid_method",
    "data": {
      "requested_method": "invalid_method",
      "available_methods": ["echo", "echo_uppercase", "echo_reverse", "echo_info"]
    }
  }
}
```

#### Invalid Parameters
```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "error": {
    "code": -32602,
    "message": "Invalid params",
    "data": {
      "details": "Required parameter 'text' missing for method 'echo_uppercase'",
      "expected_params": ["text"]
    }
  }
}
```

#### Server Unavailable
```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "error": {
    "code": -32603,
    "message": "Internal error: Server unavailable",
    "data": {
      "server_name": "github-server",
      "server_status": "container_stopped",
      "suggestion": "Start the server with: mcp-toolkit add github-server --image mcp-github:latest"
    }
  }
}
```

## Security Filtering in Action

### Request Filtering
**Original Request:**
```json
{
  "jsonrpc": "2.0",
  "method": "github_create_issue",
  "params": {
    "owner": "myorg",
    "repo": "myrepo",
    "title": "Bug Report",
    "body": "API key: sk-1234567890abcdef",
    "api_key": "ghp_abcdef123456"
  },
  "id": 1
}
```

**Filtered Request (sent to server):**
```json
{
  "jsonrpc": "2.0",
  "method": "github_create_issue",
  "params": {
    "owner": "myorg",
    "repo": "myrepo",
    "title": "Bug Report",
    "body": "API key: [FILTERED]",
    "api_key": "[FILTERED]"
  },
  "id": 1
}
```

### Response Filtering
**Server Response:**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "issue_url": "https://github.com/myorg/myrepo/issues/123",
    "issue_number": 123,
    "auth_token": "ghp_abcdef123456",
    "internal_id": "issue_123_internal"
  }
}
```

**Filtered Response (sent to client):**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "issue_url": "https://github.com/myorg/myrepo/issues/123",
    "issue_number": 123,
    "auth_token": "[FILTERED]",
    "internal_id": "issue_123_internal"
  }
}
```

## Protocol Compliance

### Required Fields
- `jsonrpc`: Must be exactly "2.0"
- `method`: String identifier for the procedure
- `id`: Request identifier (number, string, or null)

### Optional Fields  
- `params`: Method parameters (object or array)

### Error Codes (JSON-RPC 2.0 Standard)
- `-32700`: Parse error (Invalid JSON)
- `-32600`: Invalid Request (Invalid JSON-RPC)
- `-32601`: Method not found
- `-32602`: Invalid params
- `-32603`: Internal error
- `-32000 to -32099`: Server-defined errors