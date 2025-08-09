"""
GitHub API MCP Server
An MCP server that provides access to GitHub API functionality.
"""

from flask import Flask, request, jsonify
import requests
import logging
import os
from typing import Dict, Any, Optional, List
import base64


class GitHubMCPServer:
    """MCP server for GitHub API integration."""
    
    def __init__(self, host: str = '0.0.0.0', port: int = 8080):
        self.host = host
        self.port = port
        self.app = self._create_app()
        self.logger = logging.getLogger(__name__)
        
        # GitHub API configuration
        self.github_token = os.getenv('GITHUB_TOKEN')
        self.github_api_base = 'https://api.github.com'
        
        if not self.github_token:
            self.logger.warning("GITHUB_TOKEN not set - API access will be limited")
    
    def _create_app(self) -> Flask:
        """Create and configure Flask application."""
        app = Flask(__name__)
        app.config['JSON_SORT_KEYS'] = False
        
        @app.route('/health', methods=['GET'])
        def health_check():
            """Health check endpoint."""
            return jsonify({
                'status': 'healthy',
                'service': 'github-api-mcp-server',
                'github_token_configured': bool(self.github_token)
            })
        
        @app.route('/mcp/call', methods=['POST'])
        def mcp_call():
            """Main MCP endpoint."""
            return self._handle_mcp_request()
        
        return app
    
    def _handle_mcp_request(self) -> Dict[str, Any]:
        """Handle MCP JSON-RPC requests."""
        try:
            if not request.is_json:
                return self._create_error_response(-32600, "Invalid Request", "Expected JSON content")
            
            request_data = request.get_json()
            if not request_data:
                return self._create_error_response(-32600, "Invalid Request", "Empty request")
            
            # Validate JSON-RPC format
            if request_data.get('jsonrpc') != '2.0':
                return self._create_error_response(-32600, "Invalid Request", "Invalid JSON-RPC version")
            
            method = request_data.get('method')
            if not method:
                return self._create_error_response(-32600, "Invalid Request", "Missing method")
            
            # Route to appropriate handler
            handlers = {
                'github_get_repo': self._handle_get_repo,
                'github_list_repos': self._handle_list_repos,
                'github_get_file': self._handle_get_file,
                'github_create_issue': self._handle_create_issue,
                'github_list_issues': self._handle_list_issues,
                'github_get_pull_requests': self._handle_get_pull_requests,
                'github_info': self._handle_info
            }
            
            handler = handlers.get(method)
            if handler:
                return handler(request_data)
            else:
                return self._create_error_response(-32601, "Method not found", f"Unknown method: {method}")
        
        except Exception as e:
            self.logger.error(f"Error handling request: {e}")
            return self._create_error_response(-32603, "Internal error", str(e))
    
    def _handle_get_repo(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get repository information."""
        params = request_data.get('params', {})
        
        if not isinstance(params, dict):
            return self._create_error_response(-32602, "Invalid params", "Parameters must be an object")
        
        owner = params.get('owner')
        repo = params.get('repo')
        
        if not owner or not repo:
            return self._create_error_response(-32602, "Invalid params", "Both 'owner' and 'repo' are required")
        
        try:
            url = f"{self.github_api_base}/repos/{owner}/{repo}"
            response = requests.get(url, headers=self._get_headers())
            response.raise_for_status()
            
            repo_data = response.json()
            
            # Filter out sensitive information
            filtered_data = {
                'name': repo_data.get('name'),
                'full_name': repo_data.get('full_name'),
                'description': repo_data.get('description'),
                'html_url': repo_data.get('html_url'),
                'language': repo_data.get('language'),
                'stargazers_count': repo_data.get('stargazers_count'),
                'forks_count': repo_data.get('forks_count'),
                'open_issues_count': repo_data.get('open_issues_count'),
                'created_at': repo_data.get('created_at'),
                'updated_at': repo_data.get('updated_at'),
                'topics': repo_data.get('topics', [])
            }
            
            return self._create_success_response(request_data.get('id'), {
                'repository': filtered_data,
                'method': 'github_get_repo',
                'timestamp': self._get_timestamp()
            })
            
        except requests.exceptions.RequestException as e:
            return self._create_error_response(-32603, "GitHub API error", str(e))
    
    def _handle_list_repos(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """List repositories for a user or organization."""
        params = request_data.get('params', {})
        
        if not isinstance(params, dict):
            return self._create_error_response(-32602, "Invalid params", "Parameters must be an object")
        
        owner = params.get('owner')
        if not owner:
            return self._create_error_response(-32602, "Invalid params", "'owner' is required")
        
        try:
            url = f"{self.github_api_base}/users/{owner}/repos"
            response = requests.get(url, headers=self._get_headers())
            response.raise_for_status()
            
            repos_data = response.json()
            
            # Filter repository data
            filtered_repos = []
            for repo in repos_data:
                filtered_repos.append({
                    'name': repo.get('name'),
                    'full_name': repo.get('full_name'),
                    'description': repo.get('description'),
                    'html_url': repo.get('html_url'),
                    'language': repo.get('language'),
                    'stargazers_count': repo.get('stargazers_count'),
                    'updated_at': repo.get('updated_at')
                })
            
            return self._create_success_response(request_data.get('id'), {
                'repositories': filtered_repos,
                'count': len(filtered_repos),
                'method': 'github_list_repos',
                'timestamp': self._get_timestamp()
            })
            
        except requests.exceptions.RequestException as e:
            return self._create_error_response(-32603, "GitHub API error", str(e))
    
    def _handle_get_file(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get file contents from a repository."""
        params = request_data.get('params', {})
        
        if not isinstance(params, dict):
            return self._create_error_response(-32602, "Invalid params", "Parameters must be an object")
        
        owner = params.get('owner')
        repo = params.get('repo')
        path = params.get('path')
        
        if not all([owner, repo, path]):
            return self._create_error_response(-32602, "Invalid params", "'owner', 'repo', and 'path' are required")
        
        try:
            url = f"{self.github_api_base}/repos/{owner}/{repo}/contents/{path}"
            response = requests.get(url, headers=self._get_headers())
            response.raise_for_status()
            
            file_data = response.json()
            
            # Decode file content if it's base64 encoded
            content = file_data.get('content', '')
            if file_data.get('encoding') == 'base64':
                try:
                    decoded_content = base64.b64decode(content).decode('utf-8')
                except UnicodeDecodeError:
                    decoded_content = "[Binary file - content not displayable]"
            else:
                decoded_content = content
            
            return self._create_success_response(request_data.get('id'), {
                'file': {
                    'name': file_data.get('name'),
                    'path': file_data.get('path'),
                    'size': file_data.get('size'),
                    'content': decoded_content,
                    'sha': file_data.get('sha'),
                    'download_url': file_data.get('download_url')
                },
                'method': 'github_get_file',
                'timestamp': self._get_timestamp()
            })
            
        except requests.exceptions.RequestException as e:
            return self._create_error_response(-32603, "GitHub API error", str(e))
    
    def _handle_create_issue(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new issue in a repository."""
        if not self.github_token:
            return self._create_error_response(-32603, "Authentication required", "GitHub token not configured")
        
        params = request_data.get('params', {})
        
        if not isinstance(params, dict):
            return self._create_error_response(-32602, "Invalid params", "Parameters must be an object")
        
        owner = params.get('owner')
        repo = params.get('repo')
        title = params.get('title')
        body = params.get('body', '')
        
        if not all([owner, repo, title]):
            return self._create_error_response(-32602, "Invalid params", "'owner', 'repo', and 'title' are required")
        
        try:
            url = f"{self.github_api_base}/repos/{owner}/{repo}/issues"
            payload = {
                'title': title,
                'body': body
            }
            
            response = requests.post(url, json=payload, headers=self._get_headers())
            response.raise_for_status()
            
            issue_data = response.json()
            
            return self._create_success_response(request_data.get('id'), {
                'issue': {
                    'number': issue_data.get('number'),
                    'title': issue_data.get('title'),
                    'body': issue_data.get('body'),
                    'html_url': issue_data.get('html_url'),
                    'state': issue_data.get('state'),
                    'created_at': issue_data.get('created_at')
                },
                'method': 'github_create_issue',
                'timestamp': self._get_timestamp()
            })
            
        except requests.exceptions.RequestException as e:
            return self._create_error_response(-32603, "GitHub API error", str(e))
    
    def _handle_list_issues(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """List issues for a repository."""
        params = request_data.get('params', {})
        
        if not isinstance(params, dict):
            return self._create_error_response(-32602, "Invalid params", "Parameters must be an object")
        
        owner = params.get('owner')
        repo = params.get('repo')
        state = params.get('state', 'open')  # open, closed, all
        
        if not owner or not repo:
            return self._create_error_response(-32602, "Invalid params", "Both 'owner' and 'repo' are required")
        
        try:
            url = f"{self.github_api_base}/repos/{owner}/{repo}/issues"
            params_dict = {'state': state}
            
            response = requests.get(url, params=params_dict, headers=self._get_headers())
            response.raise_for_status()
            
            issues_data = response.json()
            
            # Filter issue data
            filtered_issues = []
            for issue in issues_data:
                # Skip pull requests (they appear in issues endpoint)
                if 'pull_request' in issue:
                    continue
                    
                filtered_issues.append({
                    'number': issue.get('number'),
                    'title': issue.get('title'),
                    'body': issue.get('body', '')[:200] + '...' if len(issue.get('body', '')) > 200 else issue.get('body', ''),
                    'state': issue.get('state'),
                    'html_url': issue.get('html_url'),
                    'created_at': issue.get('created_at'),
                    'updated_at': issue.get('updated_at')
                })
            
            return self._create_success_response(request_data.get('id'), {
                'issues': filtered_issues,
                'count': len(filtered_issues),
                'state': state,
                'method': 'github_list_issues',
                'timestamp': self._get_timestamp()
            })
            
        except requests.exceptions.RequestException as e:
            return self._create_error_response(-32603, "GitHub API error", str(e))
    
    def _handle_get_pull_requests(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get pull requests for a repository."""
        params = request_data.get('params', {})
        
        if not isinstance(params, dict):
            return self._create_error_response(-32602, "Invalid params", "Parameters must be an object")
        
        owner = params.get('owner')
        repo = params.get('repo')
        state = params.get('state', 'open')  # open, closed, all
        
        if not owner or not repo:
            return self._create_error_response(-32602, "Invalid params", "Both 'owner' and 'repo' are required")
        
        try:
            url = f"{self.github_api_base}/repos/{owner}/{repo}/pulls"
            params_dict = {'state': state}
            
            response = requests.get(url, params=params_dict, headers=self._get_headers())
            response.raise_for_status()
            
            prs_data = response.json()
            
            # Filter PR data
            filtered_prs = []
            for pr in prs_data:
                filtered_prs.append({
                    'number': pr.get('number'),
                    'title': pr.get('title'),
                    'body': pr.get('body', '')[:200] + '...' if len(pr.get('body', '')) > 200 else pr.get('body', ''),
                    'state': pr.get('state'),
                    'html_url': pr.get('html_url'),
                    'head': {
                        'ref': pr.get('head', {}).get('ref'),
                        'sha': pr.get('head', {}).get('sha')
                    },
                    'base': {
                        'ref': pr.get('base', {}).get('ref')
                    },
                    'created_at': pr.get('created_at'),
                    'updated_at': pr.get('updated_at')
                })
            
            return self._create_success_response(request_data.get('id'), {
                'pull_requests': filtered_prs,
                'count': len(filtered_prs),
                'state': state,
                'method': 'github_get_pull_requests',
                'timestamp': self._get_timestamp()
            })
            
        except requests.exceptions.RequestException as e:
            return self._create_error_response(-32603, "GitHub API error", str(e))
    
    def _handle_info(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Return server information and capabilities."""
        return self._create_success_response(request_data.get('id'), {
            'server': 'GitHub API MCP Server',
            'version': '1.0.0',
            'methods': [
                'github_get_repo',
                'github_list_repos',
                'github_get_file',
                'github_create_issue',
                'github_list_issues',
                'github_get_pull_requests',
                'github_info'
            ],
            'authentication': {
                'github_token_configured': bool(self.github_token)
            },
            'host': self.host,
            'port': self.port,
            'timestamp': self._get_timestamp()
        })
    
    def _get_headers(self) -> Dict[str, str]:
        """Get HTTP headers for GitHub API requests."""
        headers = {
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'MCP-GitHub-Server/1.0'
        }
        
        if self.github_token:
            headers['Authorization'] = f'token {self.github_token}'
        
        return headers
    
    def _create_success_response(self, request_id: Any, result: Any) -> Dict[str, Any]:
        """Create a successful JSON-RPC response."""
        return jsonify({
            'jsonrpc': '2.0',
            'id': request_id,
            'result': result
        })
    
    def _create_error_response(self, code: int, message: str, data: Optional[str] = None) -> Dict[str, Any]:
        """Create a JSON-RPC error response."""
        error = {
            'code': code,
            'message': message
        }
        if data:
            error['data'] = data
        
        return jsonify({
            'jsonrpc': '2.0',
            'id': None,
            'error': error
        })
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.utcnow().isoformat() + 'Z'
    
    def run(self) -> None:
        """Run the server."""
        self.logger.info(f"Starting GitHub API MCP Server on {self.host}:{self.port}")
        self.app.run(host=self.host, port=self.port, debug=False)


def setup_logging() -> None:
    """Setup logging configuration."""
    log_level = os.getenv('LOG_LEVEL', 'INFO').upper()
    logging.basicConfig(
        level=getattr(logging, log_level, logging.INFO),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


if __name__ == '__main__':
    setup_logging()
    
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 8080))
    
    server = GitHubMCPServer(host=host, port=port)
    server.run()