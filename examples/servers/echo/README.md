# Echo MCP Server

A simple MCP server implementation that echoes back requests for testing and demonstration purposes.

## Features

- **Basic Echo**: Returns input parameters unchanged
- **Text Transformation**: Uppercase and reverse text operations
- **Server Information**: Provides server metadata and capabilities
- **Health Checks**: Built-in health monitoring endpoint

## Available Methods

### `echo`
Echoes back the provided parameters.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "echo",
  "params": {"message": "Hello, World!"}
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "echo": {"message": "Hello, World!"},
    "method": "echo",
    "timestamp": "2024-01-01T12:00:00Z"
  }
}
```

### `echo_uppercase`
Converts text to uppercase.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "echo_uppercase",
  "params": {"text": "hello world"}
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "original": "hello world",
    "uppercase": "HELLO WORLD",
    "method": "echo_uppercase",
    "timestamp": "2024-01-01T12:00:00Z"
  }
}
```

### `echo_reverse`
Reverses the provided text.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "echo_reverse",
  "params": {"text": "hello"}
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "original": "hello",
    "reversed": "olleh",
    "method": "echo_reverse",
    "timestamp": "2024-01-01T12:00:00Z"
  }
}
```

### `echo_info`
Returns server information and capabilities.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "method": "echo_info"
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "result": {
    "server": "Echo MCP Server",
    "version": "1.0.0",
    "methods": ["echo", "echo_uppercase", "echo_reverse", "echo_info"],
    "host": "0.0.0.0",
    "port": 8080,
    "timestamp": "2024-01-01T12:00:00Z"
  }
}
```

## Building and Running

### Using Docker

1. **Build the image:**
   ```bash
   docker build -t mcp-echo:latest .
   ```

2. **Run the container:**
   ```bash
   docker run -p 8080:8080 mcp-echo:latest
   ```

3. **Run with custom configuration:**
   ```bash
   docker run -p 8081:8081 -e PORT=8081 -e LOG_LEVEL=DEBUG mcp-echo:latest
   ```

### Using MCP ToolKit

1. **Add the server:**
   ```bash
   mcp-toolkit add echo --image mcp-echo:latest --port 8080
   ```

2. **Check status:**
   ```bash
   mcp-toolkit list
   ```

### Direct Python Execution

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the server:**
   ```bash
   python server.py
   ```

## Configuration

The server can be configured using environment variables:

- `HOST`: Server host address (default: `0.0.0.0`)
- `PORT`: Server port (default: `8080`)
- `LOG_LEVEL`: Logging level (default: `INFO`)
- `MCP_SERVER_NAME`: Server identifier (default: `echo`)
- `MCP_VERSION`: MCP protocol version (default: `1.0.0`)

See `config.schema.json` for the complete configuration schema.

## Health Check

The server provides a health check endpoint at `/health`:

```bash
curl http://localhost:8080/health
```

Response:
```json
{
  "status": "healthy",
  "service": "echo-mcp-server"
}
```

## Testing

Test the server using curl:

```bash
# Test echo method
curl -X POST http://localhost:8080/mcp/call \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "echo",
    "params": {"test": "data"}
  }'

# Test echo_uppercase method
curl -X POST http://localhost:8080/mcp/call \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 2,
    "method": "echo_uppercase",
    "params": {"text": "hello world"}
  }'
```

## Security Features

- Runs as non-root user in container
- Multi-stage Docker build for minimal attack surface
- Input validation for all JSON-RPC requests
- Structured error handling with appropriate error codes
- Health check monitoring