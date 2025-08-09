# GitHub API MCP Server

An MCP server that provides secure access to GitHub API functionality, enabling LLM clients to interact with GitHub repositories, issues, pull requests, and files.

## Features

- **Repository Information**: Get repository details and list repositories
- **File Access**: Read file contents from repositories
- **Issue Management**: Create and list issues
- **Pull Request Access**: List and examine pull requests
- **Secure Authentication**: Uses GitHub personal access tokens
- **Rate Limiting Aware**: Respects GitHub API rate limits

## Prerequisites

- GitHub Personal Access Token with appropriate permissions
- Docker (for containerized deployment)

## Available Methods

### `github_get_repo`
Get detailed information about a specific repository.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "github_get_repo",
  "params": {
    "owner": "octocat",
    "repo": "Hello-World"
  }
}
```

### `github_list_repos`
List repositories for a user or organization.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "github_list_repos",
  "params": {
    "owner": "octocat"
  }
}
```

### `github_get_file`
Get file contents from a repository.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "github_get_file",
  "params": {
    "owner": "octocat",
    "repo": "Hello-World",
    "path": "README.md"
  }
}
```

### `github_create_issue`
Create a new issue in a repository (requires authentication).

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "method": "github_create_issue",
  "params": {
    "owner": "octocat",
    "repo": "Hello-World",
    "title": "Bug report",
    "body": "Description of the issue"
  }
}
```

### `github_list_issues`
List issues for a repository.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 5,
  "method": "github_list_issues",
  "params": {
    "owner": "octocat",
    "repo": "Hello-World",
    "state": "open"
  }
}
```

### `github_get_pull_requests`
List pull requests for a repository.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 6,
  "method": "github_get_pull_requests",
  "params": {
    "owner": "octocat",
    "repo": "Hello-World",
    "state": "open"
  }
}
```

### `github_info`
Get server information and capabilities.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "id": 7,
  "method": "github_info"
}
```

## Setup and Configuration

### 1. GitHub Personal Access Token

Create a GitHub Personal Access Token:

1. Go to GitHub Settings → Developer settings → Personal access tokens
2. Generate a new token with the following scopes:
   - `repo` (for repository access)
   - `public_repo` (for public repositories only)
   - `issues` (for issue management)
   - `pull_requests` (for PR access)

### 2. Environment Variables

Configure the server with these environment variables:

- `GITHUB_TOKEN` (required): Your GitHub personal access token
- `HOST`: Server host address (default: `0.0.0.0`)
- `PORT`: Server port (default: `8080`)
- `LOG_LEVEL`: Logging level (default: `INFO`)

## Building and Running

### Using Docker

1. **Build the image:**
   ```bash
   docker build -t mcp-github-api:latest .
   ```

2. **Run with GitHub token:**
   ```bash
   docker run -p 8080:8080 -e GITHUB_TOKEN=your_token_here mcp-github-api:latest
   ```

3. **Run with custom configuration:**
   ```bash
   docker run -p 8081:8081 \
     -e PORT=8081 \
     -e GITHUB_TOKEN=your_token_here \
     -e LOG_LEVEL=DEBUG \
     mcp-github-api:latest
   ```

### Using MCP ToolKit

1. **Add the server:**
   ```bash
   mcp-toolkit add github-api --image mcp-github-api:latest --port 8080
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

2. **Set environment variables:**
   ```bash
   export GITHUB_TOKEN=your_token_here
   ```

3. **Run the server:**
   ```bash
   python server.py
   ```

## Security Features

- **Token Security**: GitHub tokens are never logged or exposed in responses
- **Input Validation**: All parameters are validated before API calls
- **Rate Limit Handling**: Respects GitHub API rate limits
- **Non-root Container**: Runs as non-privileged user in Docker
- **Filtered Responses**: Sensitive data is filtered from API responses

## Testing

### Health Check
```bash
curl http://localhost:8080/health
```

### Get Repository Info
```bash
curl -X POST http://localhost:8080/mcp/call \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "github_get_repo",
    "params": {
      "owner": "octocat",
      "repo": "Hello-World"
    }
  }'
```

### List Repositories
```bash
curl -X POST http://localhost:8080/mcp/call \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 2,
    "method": "github_list_repos",
    "params": {
      "owner": "octocat"
    }
  }'
```

## Error Handling

The server provides detailed error messages for common scenarios:

- **Authentication errors**: When GitHub token is missing or invalid
- **API rate limit**: When GitHub API rate limit is exceeded
- **Repository not found**: When specified repository doesn't exist
- **Permission denied**: When token doesn't have required permissions

## Rate Limits

GitHub API has rate limits:
- **Authenticated requests**: 5,000 requests per hour
- **Unauthenticated requests**: 60 requests per hour

The server respects these limits and provides appropriate error messages when limits are exceeded.

## Troubleshooting

### Common Issues

1. **"GitHub token not configured"**
   - Set the `GITHUB_TOKEN` environment variable

2. **"Repository not found"**
   - Check repository owner and name
   - Ensure repository is public or token has access

3. **"API rate limit exceeded"**
   - Wait for rate limit reset
   - Consider using authenticated requests

4. **"Permission denied"**
   - Check token permissions/scopes
   - Ensure token hasn't expired