"""
Simple Echo MCP Server
A basic MCP server that echoes back requests for testing purposes.
"""

from flask import Flask, request, jsonify
import logging
import os
from typing import Dict, Any, Optional


class EchoMCPServer:
    """A simple MCP server that echoes back requests."""
    
    def __init__(self, host: str = '0.0.0.0', port: int = 8080):
        self.host = host
        self.port = port
        self.app = self._create_app()
        self.logger = logging.getLogger(__name__)
    
    def _create_app(self) -> Flask:
        """Create and configure Flask application."""
        app = Flask(__name__)
        app.config['JSON_SORT_KEYS'] = False
        
        @app.route('/health', methods=['GET'])
        def health_check():
            """Health check endpoint."""
            return jsonify({'status': 'healthy', 'service': 'echo-mcp-server'})
        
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
            if method == 'echo':
                return self._handle_echo(request_data)
            elif method == 'echo_uppercase':
                return self._handle_echo_uppercase(request_data)
            elif method == 'echo_reverse':
                return self._handle_echo_reverse(request_data)
            elif method == 'echo_info':
                return self._handle_echo_info(request_data)
            else:
                return self._create_error_response(-32601, "Method not found", f"Unknown method: {method}")
        
        except Exception as e:
            self.logger.error(f"Error handling request: {e}")
            return self._create_error_response(-32603, "Internal error", str(e))
    
    def _handle_echo(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle echo method - returns the input parameters."""
        params = request_data.get('params', {})
        return self._create_success_response(request_data.get('id'), {
            'echo': params,
            'method': 'echo',
            'timestamp': self._get_timestamp()
        })
    
    def _handle_echo_uppercase(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle echo_uppercase method - returns uppercase text."""
        params = request_data.get('params', {})
        text = params.get('text', '') if isinstance(params, dict) else str(params)
        
        return self._create_success_response(request_data.get('id'), {
            'original': text,
            'uppercase': text.upper(),
            'method': 'echo_uppercase',
            'timestamp': self._get_timestamp()
        })
    
    def _handle_echo_reverse(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle echo_reverse method - returns reversed text."""
        params = request_data.get('params', {})
        text = params.get('text', '') if isinstance(params, dict) else str(params)
        
        return self._create_success_response(request_data.get('id'), {
            'original': text,
            'reversed': text[::-1],
            'method': 'echo_reverse',
            'timestamp': self._get_timestamp()
        })
    
    def _handle_echo_info(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle echo_info method - returns server information."""
        return self._create_success_response(request_data.get('id'), {
            'server': 'Echo MCP Server',
            'version': '1.0.0',
            'methods': ['echo', 'echo_uppercase', 'echo_reverse', 'echo_info'],
            'host': self.host,
            'port': self.port,
            'timestamp': self._get_timestamp()
        })
    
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
        self.logger.info(f"Starting Echo MCP Server on {self.host}:{self.port}")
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
    
    server = EchoMCPServer(host=host, port=port)
    server.run()