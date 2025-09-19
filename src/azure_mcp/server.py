"""Azure MCP Server - Main server implementation."""

import asyncio
import json
import logging
from typing import Any, Dict, List, Optional, Sequence

from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.types import (
    INVALID_PARAMS,
    INTERNAL_ERROR,
    CallToolRequest,
    CallToolResult,
    ListToolsRequest,
    ListToolsResult,
    TextContent,
    Tool,
    JSONRPCError,
)

from .core.auth import AzureAuthManager
from .core.project_analyzer import ProjectAnalyzer
from .core.azure_client import AzureServiceClient
from .tools.deploy_tool import DeployTool
from .tools.pipeline_tool import PipelineTool
from .tools.manage_tool import ManageTool
from .utils.logging_config import setup_logging

logger = logging.getLogger(__name__)


class AzureMCPServer:
    """Azure MCP Server for simplified Azure deployment and management."""

    def __init__(self):
        """Initialize the Azure MCP Server."""
        self.server = Server("azure-developer-mcp")
        self.auth_manager = None
        self.project_analyzer = None
        self.azure_client = None
        self.tools = {}

        # Setup logging
        setup_logging()

        # Register handlers
        self._register_handlers()

    def _register_handlers(self) -> None:
        """Register MCP handlers."""

        @self.server.list_tools()
        async def handle_list_tools() -> List[Tool]:
            """List available tools."""
            return [
                Tool(
                    name="azure_deploy",
                    description="Deploy applications to Azure with intelligent project analysis and service provisioning",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "project_path": {
                                "type": "string",
                                "description": "Path to the project directory"
                            },
                            "deployment_name": {
                                "type": "string",
                                "description": "Name for the deployment (used for resource naming)"
                            },
                            "environment": {
                                "type": "string",
                                "enum": ["dev", "staging", "production"],
                                "description": "Target environment"
                            },
                            "config": {
                                "type": "object",
                                "description": "Optional deployment configuration overrides",
                                "properties": {
                                    "region": {"type": "string"},
                                    "resource_group": {"type": "string"},
                                    "project_type": {"type": "string"},
                                    "database": {"type": "string"},
                                    "enable_redis": {"type": "boolean"},
                                    "enable_cdn": {"type": "boolean"},
                                    "custom_domain": {"type": "string"},
                                    "scaling": {"type": "string"},
                                    "estimate_only": {"type": "boolean"}
                                },
                                "additionalProperties": True
                            }
                        },
                        "required": ["project_path", "deployment_name", "environment"],
                        "additionalProperties": False
                    }
                ),
                Tool(
                    name="azure_pipeline",
                    description="Create and manage Azure DevOps CI/CD pipelines",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "action": {
                                "type": "string",
                                "enum": ["create", "update", "status", "trigger", "delete"],
                                "description": "Pipeline action to perform"
                            },
                            "project_path": {
                                "type": "string",
                                "description": "Path to the project directory"
                            },
                            "pipeline_name": {
                                "type": "string",
                                "description": "Name of the pipeline"
                            },
                            "config": {
                                "type": "object",
                                "description": "Pipeline configuration",
                                "properties": {
                                    "triggers": {
                                        "type": "array",
                                        "items": {"type": "string"},
                                        "description": "Git branches that trigger the pipeline"
                                    },
                                    "environments": {
                                        "type": "array",
                                        "items": {"type": "string"},
                                        "description": "Target deployment environments"
                                    },
                                    "tests": {"type": "boolean"},
                                    "security_scan": {"type": "boolean"},
                                    "code_quality": {"type": "boolean"},
                                    "approval_required": {"type": "boolean"}
                                },
                                "additionalProperties": True
                            }
                        },
                        "required": ["action"],
                        "additionalProperties": False
                    }
                ),
                Tool(
                    name="azure_manage",
                    description="Manage Azure resources, monitor applications, and analyze costs",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "action": {
                                "type": "string",
                                "enum": ["status", "monitor", "scale", "costs", "logs", "restart", "stop", "start"],
                                "description": "Management action to perform"
                            },
                            "resource_group": {
                                "type": "string",
                                "description": "Azure resource group name"
                            },
                            "resource_name": {
                                "type": "string",
                                "description": "Specific resource name (optional)"
                            },
                            "config": {
                                "type": "object",
                                "description": "Action-specific configuration",
                                "properties": {
                                    "metrics": {
                                        "type": "array",
                                        "items": {"type": "string"},
                                        "description": "Metrics to retrieve (performance, costs, errors, etc.)"
                                    },
                                    "time_range": {"type": "string"},
                                    "scale_instances": {"type": "integer"},
                                    "cost_period": {"type": "string"},
                                    "log_lines": {"type": "integer"}
                                },
                                "additionalProperties": True
                            }
                        },
                        "required": ["action"],
                        "additionalProperties": False
                    }
                )
            ]

        @self.server.call_tool()
        async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Handle tool calls."""
            try:
                # Initialize components if not already done
                await self._ensure_initialized()

                # Route to appropriate tool
                if name == "azure_deploy":
                    result = await self.tools["deploy"].execute(arguments)
                elif name == "azure_pipeline":
                    result = await self.tools["pipeline"].execute(arguments)
                elif name == "azure_manage":
                    result = await self.tools["manage"].execute(arguments)
                else:
                    raise JSONRPCError(INVALID_PARAMS, f"Unknown tool: {name}")

                return [TextContent(type="text", text=result)]

            except Exception as e:
                logger.error(f"Tool execution error: {e}", exc_info=True)
                error_msg = f"Tool execution failed: {str(e)}"
                raise JSONRPCError(INTERNAL_ERROR, error_msg)

    async def _ensure_initialized(self) -> None:
        """Ensure all components are initialized."""
        if self.auth_manager is None:
            logger.info("Initializing Azure MCP Server components...")

            # Initialize authentication
            self.auth_manager = AzureAuthManager()
            await self.auth_manager.initialize()

            # Initialize Azure client
            self.azure_client = AzureServiceClient(self.auth_manager)

            # Initialize project analyzer
            self.project_analyzer = ProjectAnalyzer()

            # Initialize tools
            self.tools = {
                "deploy": DeployTool(self.azure_client, self.project_analyzer),
                "pipeline": PipelineTool(self.azure_client, self.project_analyzer),
                "manage": ManageTool(self.azure_client)
            }

            logger.info("Azure MCP Server components initialized successfully")

    async def run(self, transport_type: str = "stdio") -> None:
        """Run the MCP server."""
        try:
            logger.info(f"Starting Azure MCP Server with {transport_type} transport")

            if transport_type == "stdio":
                # Read from stdin, write to stdout
                async with self.server.stdio_server() as (read_stream, write_stream):
                    await self.server.run(
                        read_stream,
                        write_stream,
                        InitializationOptions(
                            server_name="azure-developer-mcp",
                            server_version="1.0.0",
                            capabilities=self.server.get_capabilities(
                                notification_options=None,
                                experimental_capabilities={}
                            )
                        )
                    )
            else:
                raise ValueError(f"Unsupported transport type: {transport_type}")

        except Exception as e:
            logger.error(f"Server error: {e}", exc_info=True)
            raise


def main() -> None:
    """Main entry point for the server."""
    server = AzureMCPServer()
    asyncio.run(server.run())


if __name__ == "__main__":
    main()