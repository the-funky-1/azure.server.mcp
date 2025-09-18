"""Utility modules for Azure MCP server."""

from .naming import generate_resource_names
from .logging_config import setup_logging

__all__ = ["generate_resource_names", "setup_logging"]