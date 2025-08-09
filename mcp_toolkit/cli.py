"""CLI interface for MCP ToolKit using Click framework."""

import click
from typing import Optional
from .utils import setup_logging, validate_server_name
from .docker_manager import DockerManager
from .gateway import Gateway


@click.group()
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose logging')
@click.option('--debug', is_flag=True, help='Enable debug logging')
@click.pass_context
def cli(ctx: click.Context, verbose: bool, debug: bool) -> None:
    """MCP ToolKit - Manage containerized MCP servers."""
    ctx.ensure_object(dict)
    ctx.obj['verbose'] = verbose
    ctx.obj['debug'] = debug
    setup_logging(verbose=verbose, debug=debug)


@cli.command()
@click.argument('server_name')
@click.option('--image', '-i', help='Docker image for the MCP server')
@click.option('--port', '-p', type=int, default=8080, help='Port to expose')
@click.option('--memory', '-m', default='2g', help='Memory limit')
@click.option('--cpus', '-c', default='1', help='CPU limit')
@click.pass_context
def add(ctx: click.Context, server_name: str, image: Optional[str], 
        port: int, memory: str, cpus: str) -> None:
    """Add and start a new MCP server container."""
    if not validate_server_name(server_name):
        click.echo(f"Error: Invalid server name '{server_name}'", err=True)
        return
    
    manager = DockerManager()
    try:
        container_id = manager.start_server(
            server_name=server_name,
            image=image or f"mcp-{server_name}:latest",
            port=port,
            memory=memory,
            cpus=cpus
        )
        click.echo(f"Server '{server_name}' started with container ID: {container_id}")
    except Exception as e:
        click.echo(f"Error starting server: {e}", err=True)


@cli.command()
def list() -> None:
    """List all running MCP servers."""
    manager = DockerManager()
    servers = manager.list_servers()
    
    if not servers:
        click.echo("No MCP servers running")
        return
    
    click.echo("Running MCP servers:")
    for server in servers:
        click.echo(f"  {server['name']} - {server['status']} - {server['port']}")


@cli.command()
@click.argument('server_name')
def stop(server_name: str) -> None:
    """Stop an MCP server."""
    manager = DockerManager()
    try:
        manager.stop_server(server_name)
        click.echo(f"Server '{server_name}' stopped")
    except Exception as e:
        click.echo(f"Error stopping server: {e}", err=True)


@cli.command()
@click.argument('server_name')
def remove(server_name: str) -> None:
    """Remove an MCP server container."""
    manager = DockerManager()
    try:
        manager.remove_server(server_name)
        click.echo(f"Server '{server_name}' removed")
    except Exception as e:
        click.echo(f"Error removing server: {e}", err=True)


@cli.command()
@click.option('--port', '-p', type=int, default=8000, help='Gateway port')
@click.option('--host', '-h', default='localhost', help='Gateway host')
def gateway(port: int, host: str) -> None:
    """Start the MCP gateway proxy server."""
    gateway_server = Gateway(host=host, port=port)
    click.echo(f"Starting MCP gateway on {host}:{port}")
    try:
        gateway_server.run()
    except KeyboardInterrupt:
        click.echo("\nGateway stopped")
    except Exception as e:
        click.echo(f"Error running gateway: {e}", err=True)


@cli.command()
@click.argument('client_type', type=click.Choice(['claude', 'cursor']))
@click.option('--output', '-o', help='Output file path')
def config(client_type: str, output: Optional[str]) -> None:
    """Generate client configuration for MCP servers."""
    from .config_templates import generate_client_config
    
    try:
        config_data = generate_client_config(client_type)
        if output:
            with open(output, 'w') as f:
                f.write(config_data)
            click.echo(f"Configuration written to {output}")
        else:
            click.echo(config_data)
    except Exception as e:
        click.echo(f"Error generating config: {e}", err=True)


if __name__ == '__main__':
    cli()