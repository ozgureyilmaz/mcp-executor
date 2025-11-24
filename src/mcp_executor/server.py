from mcp.server.fastmcp import FastMCP, Image
from .execution import CodeExecutionLayer
import sys

# Initialize FastMCP server
mcp = FastMCP("Code Execution Sandbox")

# Initialize the execution layer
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


def main():
    print("Starting Code Execution Sandbox MCP server on stdio...", file=sys.stderr)
    print("Press Ctrl+C to stop.", file=sys.stderr)
    try:
        mcp.run()
    except KeyboardInterrupt:
        print("\nServer stopped by user.", file=sys.stderr)
        sys.exit(0)


if __name__ == "__main__":
    main()
