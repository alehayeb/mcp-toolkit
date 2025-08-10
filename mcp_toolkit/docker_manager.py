"""Docker container lifecycle management for MCP servers."""

import docker
import logging
from typing import List, Dict, Any, Optional
from docker.errors import DockerException, NotFound, APIError


class DockerManager:
    """Manages Docker containers for MCP servers."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        try:
            self.client = docker.from_env()
            # Test connection
            self.client.ping()
        except DockerException as e:
            self.logger.error(f"Failed to connect to Docker: {e}")
            raise Exception("Docker is not available or not running")
    
    def start_server(self, server_name: str, image: str, port: int = 8080, 
                    memory: str = '2g', cpus: str = '1', 
                    environment: Optional[Dict[str, str]] = None) -> str:
        """Start a new MCP server container."""
        try:
            # Check if container with same name already exists
            existing = self._get_container(server_name)
            if existing:
                if existing.status == 'running':
                    raise Exception(f"Server '{server_name}' is already running")
                else:
                    # Remove stopped container
                    existing.remove()
            
            # Create and start container
            # Convert cpus string to nano_cpus (1 CPU = 1e9 nano_cpus)
            nano_cpus = int(float(cpus) * 1e9)
            
            container = self.client.containers.run(
                image=image,
                name=f"mcp-{server_name}",
                ports={'8080/tcp': port},  # Map container port 8080 to host port
                mem_limit=memory,
                nano_cpus=nano_cpus,
                environment=environment or {},
                network_mode='bridge',
                restart_policy={"Name": "unless-stopped"},
                detach=True,
                labels={
                    'mcp.server': 'true',
                    'mcp.server.name': server_name,
                    'mcp.server.port': str(port)
                }
            )
            
            self.logger.info(f"Started MCP server '{server_name}' with container ID: {container.short_id}")
            return container.id
            
        except DockerException as e:
            self.logger.error(f"Error starting server '{server_name}': {e}")
            raise Exception(f"Failed to start server: {e}")
    
    def stop_server(self, server_name: str) -> None:
        """Stop an MCP server container."""
        try:
            container = self._get_container(server_name)
            if not container:
                raise Exception(f"Server '{server_name}' not found")
            
            if container.status == 'running':
                container.stop(timeout=10)
                self.logger.info(f"Stopped MCP server '{server_name}'")
            else:
                self.logger.warning(f"Server '{server_name}' is not running")
                
        except DockerException as e:
            self.logger.error(f"Error stopping server '{server_name}': {e}")
            raise Exception(f"Failed to stop server: {e}")
    
    def remove_server(self, server_name: str, force: bool = False) -> None:
        """Remove an MCP server container."""
        try:
            container = self._get_container(server_name)
            if not container:
                raise Exception(f"Server '{server_name}' not found")
            
            if container.status == 'running' and not force:
                raise Exception(f"Server '{server_name}' is running. Stop it first or use force=True")
            
            container.remove(force=force)
            self.logger.info(f"Removed MCP server '{server_name}'")
            
        except DockerException as e:
            self.logger.error(f"Error removing server '{server_name}': {e}")
            raise Exception(f"Failed to remove server: {e}")
    
    def list_servers(self) -> List[Dict[str, Any]]:
        """List all MCP server containers."""
        try:
            containers = self.client.containers.list(
                all=True,
                filters={'label': 'mcp.server=true'}
            )
            
            servers = []
            for container in containers:
                server_info = {
                    'name': container.labels.get('mcp.server.name', 'unknown'),
                    'container_id': container.short_id,
                    'status': container.status,
                    'image': container.image.tags[0] if container.image.tags else 'unknown',
                    'port': container.labels.get('mcp.server.port', 'unknown'),
                    'created': container.attrs['Created']
                }
                servers.append(server_info)
            
            return servers
            
        except DockerException as e:
            self.logger.error(f"Error listing servers: {e}")
            raise Exception(f"Failed to list servers: {e}")
    
    def get_server_logs(self, server_name: str, tail: int = 100) -> str:
        """Get logs from an MCP server container."""
        try:
            container = self._get_container(server_name)
            if not container:
                raise Exception(f"Server '{server_name}' not found")
            
            logs = container.logs(tail=tail, timestamps=True).decode('utf-8')
            return logs
            
        except DockerException as e:
            self.logger.error(f"Error getting logs for server '{server_name}': {e}")
            raise Exception(f"Failed to get server logs: {e}")
    
    def restart_server(self, server_name: str) -> None:
        """Restart an MCP server container."""
        try:
            container = self._get_container(server_name)
            if not container:
                raise Exception(f"Server '{server_name}' not found")
            
            container.restart(timeout=10)
            self.logger.info(f"Restarted MCP server '{server_name}'")
            
        except DockerException as e:
            self.logger.error(f"Error restarting server '{server_name}': {e}")
            raise Exception(f"Failed to restart server: {e}")
    
    def _get_container(self, server_name: str):
        """Get container by server name."""
        try:
            return self.client.containers.get(f"mcp-{server_name}")
        except NotFound:
            return None
        except DockerException as e:
            self.logger.error(f"Error getting container for server '{server_name}': {e}")
            return None
    
    def health_check(self, server_name: str) -> Dict[str, Any]:
        """Check health of an MCP server."""
        try:
            container = self._get_container(server_name)
            if not container:
                return {'status': 'not_found'}
            
            container.reload()
            port = container.labels.get('mcp.server.port', '8080')
            
            health_info = {
                'status': container.status,
                'port': port,
                'uptime': container.attrs.get('State', {}).get('StartedAt'),
                'memory_usage': None,
                'cpu_usage': None
            }
            
            # Get resource usage stats if container is running
            if container.status == 'running':
                try:
                    stats = container.stats(stream=False)
                    if stats:
                        health_info['memory_usage'] = stats.get('memory_stats', {})
                        health_info['cpu_usage'] = stats.get('cpu_stats', {})
                except Exception as e:
                    self.logger.warning(f"Could not get stats for {server_name}: {e}")
            
            return health_info
            
        except DockerException as e:
            self.logger.error(f"Error checking health for server '{server_name}': {e}")
            return {'status': 'error', 'error': str(e)}