"""Flask proxy server for MCP gateway with request filtering."""

from flask import Flask, request, jsonify, Response
import requests
import json
import logging
from typing import Dict, Any, Optional
from .security import SecurityFilter
from .docker_manager import DockerManager
from .utils import validate_json_rpc_request


class Gateway:
    """MCP Gateway proxy server with security filtering and routing."""
    
    def __init__(self, host: str = 'localhost', port: int = 8000):
        self.host = host
        self.port = port
        self.app = self._create_app()
        self.security_filter = SecurityFilter()
        self.docker_manager = DockerManager()
        self.logger = logging.getLogger(__name__)
    
    def _create_app(self) -> Flask:
        """Create and configure Flask application."""
        app = Flask(__name__)
        app.config['JSON_SORT_KEYS'] = False
        
        @app.route('/health', methods=['GET'])
        def health_check():
            """Health check endpoint."""
            return jsonify({'status': 'healthy', 'service': 'mcp-gateway'})
        
        @app.route('/mcp/call', methods=['POST'])
        def mcp_proxy():
            """Main MCP proxy endpoint."""
            return self._handle_mcp_request()
        
        @app.route('/servers', methods=['GET'])
        def list_servers():
            """List available MCP servers."""
            try:
                servers = self.docker_manager.list_servers()
                return jsonify({'servers': servers})
            except Exception as e:
                self.logger.error(f"Error listing servers: {e}")
                return jsonify({'error': str(e)}), 500
        
        return app
    
    def _handle_mcp_request(self) -> Response:
        """Handle incoming MCP JSON-RPC requests."""
        try:
            # Validate request content type
            if not request.is_json:
                return self._json_rpc_error(-32600, "Invalid Request", "Content-Type must be application/json")
            
            # Get request data
            request_data = request.get_json()
            if not request_data:
                return self._json_rpc_error(-32600, "Invalid Request", "Empty request body")
            
            # Validate JSON-RPC format
            validation_error = validate_json_rpc_request(request_data)
            if validation_error:
                return self._json_rpc_error(-32600, "Invalid Request", validation_error)
            
            # Apply security filtering
            filtered_request = self.security_filter.filter_request(request_data)
            
            # Route to appropriate MCP server
            server_url = self._route_request(filtered_request)
            if not server_url:
                return self._json_rpc_error(-32601, "Method not found", "No server available for this method")
            
            # Forward request to MCP server
            response = self._forward_request(server_url, filtered_request)
            
            # Apply security filtering to response
            filtered_response = self.security_filter.filter_response(response)
            
            return jsonify(filtered_response)
            
        except Exception as e:
            self.logger.error(f"Error handling MCP request: {e}")
            return self._json_rpc_error(-32603, "Internal error", str(e))
    
    def _route_request(self, request_data: Dict[str, Any]) -> Optional[str]:
        """Route request to appropriate MCP server based on method."""
        method = request_data.get('method', '')
        
        # Simple routing logic - can be extended
        if method.startswith('echo_'):
            return self._get_server_url('echo')
        elif method.startswith('github_'):
            return self._get_server_url('github-api')
        
        # Default to first available server
        servers = self.docker_manager.list_servers()
        if servers:
            return f"http://localhost:{servers[0]['port']}/mcp/call"
        
        return None
    
    def _get_server_url(self, server_name: str) -> Optional[str]:
        """Get URL for a specific server."""
        servers = self.docker_manager.list_servers()
        for server in servers:
            if server['name'] == server_name:
                return f"http://localhost:{server['port']}/mcp/call"
        return None
    
    def _forward_request(self, server_url: str, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Forward request to MCP server."""
        try:
            response = requests.post(
                server_url,
                json=request_data,
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error forwarding request to {server_url}: {e}")
            raise Exception(f"Server communication error: {e}")
    
    def _json_rpc_error(self, code: int, message: str, data: Optional[str] = None) -> Response:
        """Create JSON-RPC error response."""
        error_response = {
            "jsonrpc": "2.0",
            "error": {
                "code": code,
                "message": message
            },
            "id": None
        }
        
        if data:
            error_response["error"]["data"] = data
        
        return jsonify(error_response), 400
    
    def run(self, debug: bool = False) -> None:
        """Run the gateway server."""
        self.logger.info(f"Starting MCP Gateway on {self.host}:{self.port}")
        self.app.run(host=self.host, port=self.port, debug=debug)