"""
MCP Sandbox - A stateful code execution server for Model Context Protocol.

This package provides tools for executing Python code, managing files,
and generating visualizations in a secure sandboxed environment.
"""

__version__ = "0.1.0"

from .server import main

__all__ = ["main"]
