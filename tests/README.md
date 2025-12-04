# MCP Sandbox Tests

This directory contains test files for the MCP Sandbox server.

## Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=mcp_sandbox

# Run a specific test file
uv run pytest tests/test_practical.py
```

## Test Files

- `test_client.py`: Tests for MCP client interactions
- `test_practical.py`: Tests for file I/O and plotting features
- `test_stateful.py`: Tests for stateful code execution
