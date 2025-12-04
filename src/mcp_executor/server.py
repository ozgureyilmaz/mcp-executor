from mcp.server.fastmcp import FastMCP, Image
from .execution import CodeExecutionLayer
import sys
import argparse


def create_mcp_server(host: str = "127.0.0.1", port: int = 8000) -> FastMCP:
    """Create and configure the FastMCP server with tools."""
    mcp = FastMCP("Code Execution Sandbox", host=host, port=port)
    execution_layer = CodeExecutionLayer()

    @mcp.tool()
    def execute_python(code: str) -> list:
        """
        Execute a Python code snippet in a stateful environment.
        Variables defined in one call are available in subsequent calls.

        Args:
            code: The Python code to execute.

        Returns:
            A list of content (Text and Images).
        """
        output, images = execution_layer.execute_python(code)

        result = [output]
        for img_data in images:
            result.append(Image(data=img_data, format="png"))

        return result

    @mcp.tool()
    def install_package(package_name: str) -> str:
        """
        Install a Python package into the execution environment.

        Args:
            package_name: The name of the package to install (e.g., "requests", "numpy").

        Returns:
            The installation output.
        """
        return execution_layer.install_package(package_name)

    @mcp.tool()
    def read_file(path: str) -> str:
        """
        Read a file from the workspace.

        Args:
            path: Path to the file (relative to workspace).
        """
        try:
            return execution_layer.read_file(path)
        except Exception as e:
            return f"Error reading file: {str(e)}"

    @mcp.tool()
    def write_file(path: str, content: str) -> str:
        """
        Write content to a file in the workspace.

        Args:
            path: Path to the file (relative to workspace).
            content: The content to write.
        """
        try:
            return execution_layer.write_file(path, content)
        except Exception as e:
            return f"Error writing file: {str(e)}"

    @mcp.tool()
    def list_files(path: str = ".") -> str:
        """
        List files in the workspace.

        Args:
            path: Subdirectory to list (default is root workspace).
        """
        try:
            return execution_layer.list_files(path)
        except Exception as e:
            return f"Error listing files: {str(e)}"

    return mcp


# Default server instance for stdio transport
mcp = create_mcp_server()


def main():
    parser = argparse.ArgumentParser(description="MCP Code Execution Server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse"],
        default="stdio",
        help="Transport mechanism to use (default: stdio)"
    )
    parser.add_argument(
        "--host",
        type=str,
        default="0.0.0.0",
        help="Host to bind to for SSE transport (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to listen on for SSE transport (default: 8000)"
    )
    args = parser.parse_args()

    if args.transport == "sse":
        print(f"Starting Code Execution Sandbox MCP server on SSE (http://{args.host}:{args.port})...", file=sys.stderr)
        server = create_mcp_server(host=args.host, port=args.port)
    else:
        print("Starting Code Execution Sandbox MCP server on stdio...", file=sys.stderr)
        server = mcp
    print("Press Ctrl+C to stop.", file=sys.stderr)

    try:
        server.run(transport=args.transport)
    except KeyboardInterrupt:
        print("\nServer stopped by user.", file=sys.stderr)
        sys.exit(0)


if __name__ == "__main__":
    main()
