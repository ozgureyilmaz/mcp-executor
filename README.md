# MCP Code Execution Server

A powerful, secure, and stateful code execution server for the Model Context Protocol (MCP).

This server turns your AI assistant into a capable data analyst by providing:
- **Stateful Python Execution**: Define variables and use them in subsequent calls (REPL-style)
- **Data Visualization**: Automatically captures `matplotlib` plots and returns them as images
- **File System Access**: Read and write files securely within a dedicated workspace
- **Package Management**: Install any Python package on the fly

> **Inspired by**: [Code Execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp) - Anthropic's article on implementing code execution with MCP

## Quick Start

### Prerequisites
- [uv](https://github.com/astral-sh/uv) (Recommended) or Python 3.10+

### Installation

```bash
# Clone the repository
git clone https://github.com/ozgureyilmaz/mcp-executor.git
cd mcp-executor

# Create virtual environment and install dependencies
uv venv
uv pip install -e .
```

## Usage

### Running the Server

The server supports two transport mechanisms:

#### 1. stdio (Default)
Communication via standard input/output. Best for local MCP clients like Claude Desktop.

```json
{
  "mcpServers": {
    "executor": {
      "command": "/Users/yourusername/dev/mcp-executor/.venv/bin/python",
      "args": ["-m", "mcp_executor.server"],
      "cwd": "/Users/yourusername/dev/mcp-executor"
    }
  }
}
```

#### 2. SSE (Server-Sent Events)
HTTP-based transport for remote/network-based access.

```bash
# Start the server with SSE transport
mcp-executor --transport sse --host 0.0.0.0 --port 8000

# Or using Python module directly
python -m mcp_executor.server --transport sse --port 8000
```

The SSE server exposes:
- `GET /sse` - SSE endpoint for server-to-client messages
- `POST /messages` - Endpoint for client-to-server messages

**Important**: Replace `/Users/yourusername/dev/mcp-executor` with your actual project path.

### Available Tools

| Tool | Description |
|------|-------------|
| `execute_python` | Execute Python code. Preserves state between calls. Returns text output and plots. |
| `install_package` | Install a Python package (e.g., `pandas`, `numpy`). |
| `read_file` | Read a file from the `./workspace` directory. |
| `write_file` | Write content to a file in the `./workspace` directory. |
| `list_files` | List files in the `./workspace` directory. |

## Examples

Check the [`examples/`](./examples) directory for usage examples.

## Security
- **Workspace Isolation**: File operations are strictly limited to the `./workspace` directory
- **Local Execution**: Code runs locally on your machine. Ensure you trust the code being executed
- **Package Installations**: Packages are installed in the isolated virtual environment

## Project Structure

```
mcp-executor/
├── src/
│   └── mcp_executor/
│       ├── __init__.py       # Package initialization
│       ├── __main__.py       # Direct module execution
│       ├── server.py         # MCP server implementation
│       └── execution.py      # Code execution layer
├── examples/                 # Example scripts
├── pyproject.toml           # Project configuration
└── README.md                # This file
```

## Resources

- [Code Execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp) - Anthropic's article that inspired this project
- [MCP Protocol Documentation](https://modelcontextprotocol.io/)
- [MCP Debugging Guide](https://modelcontextprotocol.io/docs/tools/debugging)

## License

MIT License - See LICENSE file for details
