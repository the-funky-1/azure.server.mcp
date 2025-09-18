"""Command-line interface for Azure MCP server."""

import asyncio
import sys
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from .server import AzureMCPServer
from .utils.logging_config import setup_logging

app = typer.Typer(help="Azure Developer MCP Server")
console = Console()


@app.command()
def serve(
    transport: str = typer.Option("stdio", help="Transport type (stdio)"),
    log_level: str = typer.Option("INFO", help="Logging level"),
    log_file: Optional[str] = typer.Option(None, help="Log file path")
) -> None:
    """Start the Azure MCP server."""
    try:
        # Setup logging
        setup_logging(log_level, log_file)

        # Create and run server
        server = AzureMCPServer()
        asyncio.run(server.run(transport))

    except KeyboardInterrupt:
        console.print("\n[yellow]Server stopped by user[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"[red]Server error: {e}[/red]")
        sys.exit(1)


@app.command()
def config(
    action: str = typer.Argument(help="Action: get, set, list"),
    key: Optional[str] = typer.Option(None, help="Configuration key"),
    value: Optional[str] = typer.Option(None, help="Configuration value")
) -> None:
    """Manage Azure MCP configuration."""

    if action == "list":
        table = Table(title="Azure MCP Configuration")
        table.add_column("Key", style="cyan")
        table.add_column("Value", style="magenta")
        table.add_column("Description", style="green")

        # Sample configuration options
        configs = [
            ("subscription_id", "Not set", "Azure subscription ID"),
            ("default_region", "eastus", "Default Azure region"),
            ("cost_optimization", "standard", "Cost optimization level"),
            ("log_level", "INFO", "Logging level")
        ]

        for config_key, config_value, description in configs:
            table.add_row(config_key, config_value, description)

        console.print(table)

    elif action == "get":
        if not key:
            console.print("[red]Key is required for 'get' action[/red]")
            sys.exit(1)
        console.print(f"[cyan]{key}[/cyan]: Not implemented yet")

    elif action == "set":
        if not key or not value:
            console.print("[red]Both key and value are required for 'set' action[/red]")
            sys.exit(1)
        console.print(f"[green]Set {key} = {value}[/green] (Not implemented yet)")

    else:
        console.print(f"[red]Unknown action: {action}[/red]")
        sys.exit(1)


@app.command()
def version() -> None:
    """Show version information."""
    from . import __version__

    table = Table()
    table.add_column("Component", style="cyan")
    table.add_column("Version", style="magenta")

    table.add_row("Azure MCP Server", __version__)
    table.add_row("Python", f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")

    console.print(table)


@app.command()
def test_auth() -> None:
    """Test Azure authentication."""
    async def _test_auth():
        try:
            from .core.auth import AzureAuthManager

            console.print("[yellow]Testing Azure authentication...[/yellow]")

            auth_manager = AzureAuthManager()
            await auth_manager.initialize()

            console.print("[green]✅ Authentication successful![/green]")
            console.print(f"[cyan]Subscription ID:[/cyan] {auth_manager.get_subscription_id()}")

        except Exception as e:
            console.print(f"[red]❌ Authentication failed: {e}[/red]")
            sys.exit(1)

    asyncio.run(_test_auth())


@app.command()
def validate_project(
    project_path: str = typer.Argument(help="Path to project directory")
) -> None:
    """Validate and analyze a project for Azure deployment."""
    async def _validate_project():
        try:
            from .core.project_analyzer import ProjectAnalyzer

            console.print(f"[yellow]Analyzing project at {project_path}...[/yellow]")

            analyzer = ProjectAnalyzer()
            analysis = await analyzer.analyze_project(project_path)

            # Display results
            console.print(f"[green]✅ Project analysis complete![/green]")
            console.print(f"[cyan]Project Type:[/cyan] {analysis['project_type']}")
            console.print(f"[cyan]Service Type:[/cyan] {analysis['deployment_config']['service_type']}")
            console.print(f"[cyan]Runtime:[/cyan] {analysis['deployment_config']['runtime_stack']}")

            # Show environment configurations
            table = Table(title="Environment Configurations")
            table.add_column("Environment", style="cyan")
            table.add_column("SKU", style="magenta")
            table.add_column("Instances", style="green")
            table.add_column("Features", style="yellow")

            for env, config in analysis['deployment_config']['environment_configs'].items():
                features = []
                if config.get('enable_monitoring'): features.append("Monitoring")
                if config.get('enable_cdn'): features.append("CDN")
                if config.get('enable_ssl'): features.append("SSL")

                table.add_row(
                    env.title(),
                    config.get('sku', 'F1'),
                    str(config.get('instances', 1)),
                    ", ".join(features) or "Basic"
                )

            console.print(table)

        except Exception as e:
            console.print(f"[red]❌ Project validation failed: {e}[/red]")
            sys.exit(1)

    asyncio.run(_validate_project())


@app.command()
def deploy(
    project_path: str = typer.Option(".", help="Path to project directory"),
    deployment_name: str = typer.Option(..., help="Name for the deployment"),
    environment: str = typer.Option(..., help="Target environment (dev/staging/production)"),
    region: Optional[str] = typer.Option("eastus", help="Azure region"),
    estimate_only: bool = typer.Option(False, help="Show cost estimate only"),
    enable_cdn: bool = typer.Option(False, help="Enable CDN"),
    custom_domain: Optional[str] = typer.Option(None, help="Custom domain")
) -> None:
    """Deploy application to Azure with intelligent analysis."""
    async def _deploy():
        try:
            console.print(f"[yellow]🚀 Deploying {deployment_name} to {environment}...[/yellow]")

            server = AzureMCPServer()
            await server._ensure_initialized()

            # Build arguments
            arguments = {
                'project_path': project_path,
                'deployment_name': deployment_name,
                'environment': environment,
                'config': {
                    'region': region,
                    'estimate_only': estimate_only,
                    'enable_cdn': enable_cdn
                }
            }

            if custom_domain:
                arguments['config']['custom_domain'] = custom_domain

            # Execute deployment
            result = await server.tools['deploy'].execute(arguments)

            # Print result with rich formatting
            console.print(result)

        except Exception as e:
            console.print(f"[red]❌ Deployment failed: {e}[/red]")
            sys.exit(1)

    asyncio.run(_deploy())


@app.command()
def pipeline(
    action: str = typer.Option("create", help="Action: create, update, status, trigger, delete"),
    project_path: str = typer.Option(".", help="Path to project directory"),
    pipeline_name: str = typer.Option("ci-cd-pipeline", help="Pipeline name"),
    environments: str = typer.Option("dev,staging,production", help="Target environments (comma-separated)"),
    enable_tests: bool = typer.Option(True, help="Enable testing"),
    enable_security: bool = typer.Option(True, help="Enable security scanning")
) -> None:
    """Create and manage CI/CD pipelines."""
    async def _pipeline():
        try:
            console.print(f"[yellow]⚙️ {action.title()} pipeline: {pipeline_name}...[/yellow]")

            server = AzureMCPServer()
            await server._ensure_initialized()

            # Build arguments
            arguments = {
                'action': action,
                'project_path': project_path,
                'pipeline_name': pipeline_name,
                'config': {
                    'environments': environments.split(','),
                    'tests': enable_tests,
                    'security_scan': enable_security
                }
            }

            # Execute pipeline operation
            result = await server.tools['pipeline'].execute(arguments)

            # Print result
            console.print(result)

        except Exception as e:
            console.print(f"[red]❌ Pipeline operation failed: {e}[/red]")
            sys.exit(1)

    asyncio.run(_pipeline())


@app.command()
def manage(
    action: str = typer.Option(..., help="Action: status, monitor, scale, costs, logs, restart, stop, start"),
    resource_group: Optional[str] = typer.Option(None, help="Azure resource group name"),
    resource_name: Optional[str] = typer.Option(None, help="Specific resource name"),
    time_range: str = typer.Option("24h", help="Time range (1h, 24h, 7d)"),
    scale_instances: Optional[int] = typer.Option(None, help="Number of instances for scaling")
) -> None:
    """Manage and monitor Azure resources."""
    async def _manage():
        try:
            console.print(f"[yellow]📊 {action.title()} operation...[/yellow]")

            server = AzureMCPServer()
            await server._ensure_initialized()

            # Build arguments
            arguments = {
                'action': action,
                'config': {
                    'time_range': time_range
                }
            }

            if resource_group:
                arguments['resource_group'] = resource_group
            if resource_name:
                arguments['resource_name'] = resource_name
            if scale_instances:
                arguments['config']['scale_instances'] = scale_instances

            # Execute management operation
            result = await server.tools['manage'].execute(arguments)

            # Print result
            console.print(result)

        except Exception as e:
            console.print(f"[red]❌ Management operation failed: {e}[/red]")
            sys.exit(1)

    asyncio.run(_manage())


def main() -> None:
    """Main entry point."""
    app()


if __name__ == "__main__":
    main()